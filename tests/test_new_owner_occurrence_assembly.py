"""Regression for #2071: apply historical usage evidence only on matching current inputs."""

import hashlib
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "adhoc"))

import assemble_new_owner_occurrence_2066 as assembly  # noqa: E402


@pytest.fixture
def sources(tmp_path, monkeypatch):
    pins = {}
    for name in assembly.CURRENT_INPUTS:
        target = tmp_path / name
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = (
            b"# culturemech_rev=test\nmim_identifier\trecipe_id\toccurrences\nCHEBI:test\trecipe:test\t1\n"
            if name == assembly.MEMBERSHIP
            else b"fixture\n"
        )
        target.write_bytes(raw)
        pins[name] = hashlib.sha256(raw).hexdigest()
    monkeypatch.setattr(assembly, "CURRENT_INPUTS", pins)
    return tmp_path


@pytest.mark.parametrize("changed", assembly.CURRENT_INPUTS)
def test_changed_material_source_is_rejected_before_audit(sources, changed):
    with (sources / changed).open("ab") as stream:
        stream.write(b"\n")
    with pytest.raises(ValueError, match="Wrong digest") as exc:
        assembly.current_sources(sources, {})
    assert str(exc.value) == f"Wrong digest for {changed}"


def test_live_table_must_agree_with_independent_key_witness(sources):
    witness = {
        "source": assembly.MEMBERSHIP,
        "source_sha256": assembly.CURRENT_INPUTS[assembly.MEMBERSHIP],
        "column": "mim_identifier",
        "scanned_data_rows": 1,
        "distinct_material_keys": 1,
        "sorted_material_keys_sha256": hashlib.sha256(b'["CHEBI:test"]').hexdigest(),
        "declared_culturemech_revision": "test",
    }
    assembly.current_sources(sources, witness)
    witness["sorted_material_keys_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="Rhea key witness"):
        assembly.current_sources(sources, witness)
