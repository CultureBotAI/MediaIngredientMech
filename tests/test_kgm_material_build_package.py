"""Regression checks for candidate input integrity and per-accession comparison (#1683, #1684)."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/adhoc/package_kgm_material_build_inputs.py"
SPEC = importlib.util.spec_from_file_location("material_build_inputs", SCRIPT)
package = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(package)


def test_authenticated_bytes_survive_path_replacement(tmp_path):
    path = tmp_path / "readback.json"
    original = b'{"source_keys":1}\n'
    pin = hashlib.sha256(original).hexdigest()
    path.write_bytes(original)
    frozen = package.verified(path, pin)
    path.write_bytes(b'{"source_keys":0}\n')
    assert frozen == original
    with pytest.raises(ValueError, match="Verification receipt differs"):
        package.verified(path, pin)


def test_all_source_inventory_requires_the_same_registry_and_unique_producer_keys(tmp_path):
    census = {
        "native_revision": "a" * 40,
        "input_sha256": {"registered_materials": "b" * 64},
        "source_keys": 2,
    }
    raw = b"producer\tsource_id\nBacDive\tmaterial:1\nRhea\tmaterial:1\n"
    target = tmp_path / "material-source-status.tsv"
    target.write_bytes(raw)
    census["source_table_sha256"] = hashlib.sha256(raw).hexdigest()
    receipt = tmp_path / "aggregate.json"
    receipt.write_text(json.dumps(census))
    checksum = hashlib.sha256(receipt.read_bytes()).hexdigest()
    files, count = package.all_source_members(
        tmp_path, checksum, census["native_revision"], census["input_sha256"], raw
    )
    assert count == 2 and files["candidate/material-source-status.tsv"] == raw
    with pytest.raises(ValueError, match="different build input"):
        package.all_source_members(tmp_path, checksum, "c" * 40, census["input_sha256"], raw)
    with pytest.raises(ValueError, match="verified membership"):
        package.all_source_members(
            tmp_path,
            checksum,
            census["native_revision"],
            census["input_sha256"],
            raw + b"Madin\tmaterial:3\n",
        )
    target.write_bytes(raw.replace(b"Rhea", b"BacDive"))
    census["source_table_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
    receipt.write_text(json.dumps(census))
    with pytest.raises(ValueError, match="repeated producer/source key"):
        package.all_source_members(
            tmp_path,
            hashlib.sha256(receipt.read_bytes()).hexdigest(),
            census["native_revision"],
            census["input_sha256"],
            raw,
        )


def test_comparison_joins_permanent_id_and_keeps_published_decisions():
    previous = {"MIM:0000001": "UNMAPPED", "MIM:0000002": "MAPPED"}
    current = {"MIM:0000001": "MAPPED", "MIM:0000003": "UNMAPPED"}
    result = package.comparison(previous, current)
    assert result["new_accessions_by_mapping_status"] == {"UNMAPPED": 1}
    assert result["released_accessions_by_candidate_status"] == [
        {"release": "MAPPED", "candidate": "NO_ACTIVE_OWNER", "accessions": 1},
        {"release": "UNMAPPED", "candidate": "MAPPED", "accessions": 1},
    ]
    decisions = (
        b"source_position\trow_sha256\tsubject_id\tpredicate_id\tobject_id\tdisposition\towner_record_sha256\n"
        b"1\ta\tMIM:0000001\tmatch\tA\tWITHHOLD\tc\n"
        b"2\tb\tMIM:0000002\tmatch\tB\tSUPPORTED\td\n"
    )
    raw, counts = package.compare_released_mapping_owners(
        decisions, {"MIM:0000001": "c", "MIM:0000002": "e"}
    )
    assert counts == {"WITHHOLD": {"unchanged": 1}, "SUPPORTED": {"changed": 1}}
    assert b"\tWITHHOLD\tc\tc\tunchanged\n" in raw
