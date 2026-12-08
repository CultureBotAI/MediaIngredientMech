"""Protect selected chemical owners and the earlier published rows, #1653."""

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import export_selected_substrate_flat_rows as selected  # noqa: E402


def test_dsmz_unmapped_requires_original_readback_and_empty_target(tmp_path, monkeypatch):
    owner, source = "MIM:0003442", "mediadive.ingredient:1035"
    record = {
        "mim_id": owner,
        "identifier": "UNMAPPED_0853",
        "preferred_term": "NaHSeO3",
        "mapping_status": "UNMAPPED",
        "ingredient_type": "SINGLE_INGREDIENT",
    }
    member = "data/ingredients/unmapped/NaHSeO3.yaml"
    raw = yaml.safe_dump(record).encode()
    previous = b"mim_id\tlabel_at_minting\tstatus\n"
    ledger = previous + f"{owner}\tNaHSeO3\tactive\n".encode()
    base, revision = "a" * 40, "b" * 40
    proof = {
        "baseline": base,
        "registry_sha256": hashlib.sha256(ledger).hexdigest(),
        "owners": {
            source: {
                "mim_id": owner,
                "kgm_id": "MIM.ingredient:0003442",
                "owner_path": member,
                "owner_sha256": hashlib.sha256(raw).hexdigest(),
                "native_identifier": "UNMAPPED_0853",
                "record_mapping_status": "UNMAPPED",
                "external_target": None,
                "source_binding_decision": None,
            }
        },
    }
    path = tmp_path / "proof.json"
    frozen = json.dumps(proof).encode()
    path.write_bytes(frozen)
    files = {
        (base, selected.REGISTRY): previous,
        (revision, selected.REGISTRY): ledger,
        (revision, member): raw,
        (revision, "reports/mediadive_owner_intake_20261208/native-readback.json"): frozen,
    }
    monkeypatch.setattr(selected, "blob", lambda revision, name: files[revision, name])
    monkeypatch.setattr(selected, "git", lambda *args: b"")
    args = SimpleNamespace(
        base=base, revision=revision, flat_base=base, native_readback=[path], only=None
    )
    assert selected.new_owners(args) == [(record, "unmapped/NaHSeO3.yaml")]
    proof["owners"][source]["external_target"] = "CHEBI:1"
    changed = json.dumps(proof).encode()
    path.write_bytes(changed)
    with pytest.raises(ValueError, match="selected native revision"):
        selected.new_owners(args)
    files[revision, "reports/mediadive_owner_intake_20261208/native-readback.json"] = changed
    with pytest.raises(ValueError, match="empty target"):
        selected.new_owners(args)


def test_existing_label_precedence_and_multiline_rows_are_preserved():
    header = b"label,match_type,identifier\n"
    before = (
        header
        + b'"Apple\nfruit",synonym,CHEBI:10\nPear,preferred_term,CHEBI:20\npear,synonym,CHEBI:21\n'
    )
    new = header + b"Orange,preferred_term,CHEBI:15\n"
    actual = selected.label_export(before, new)
    expected = before.replace(
        b"Pear,preferred_term", b"Orange,preferred_term,CHEBI:15\nPear,preferred_term"
    )
    assert actual == expected
    collision = header + b"PEAR,preferred_term,CHEBI:32\n"
    with pytest.raises(ValueError, match="precedence"):
        selected.label_export(before, collision)


def test_omitted_counts_and_historic_column_order():
    historical = b"identifier,total_occurrences,media_count\nCHEBI:20,0,0\n"
    native = (
        b"identifier,total_occurrences,media_count,occurrence_statistics_state,occurrence_statistics_reason\n"
        b"CHEBI:21,,,MISSING,No validated occurrence coverage declaration\n"
    )
    assert selected.csv_payload(historical, native) == b"CHEBI:21,,\n"
    with pytest.raises(ValueError, match="counts"):
        selected.csv_payload(
            historical, native.replace(b"CHEBI:21,,,MISSING", b"CHEBI:21,0,0,RECORDED")
        )
    with pytest.raises(ValueError, match="columns"):
        selected.csv_payload(
            historical, native.replace(b"occurrence_statistics_reason", b"unrecognized")
        )


def test_failed_publication_can_retry_the_same_directory(tmp_path):
    from mediaingredientmech.curate.adoption_filesystem import _rename_exclusive

    target = tmp_path / "finished"
    outputs = {"one.csv": b"header\n", "two.json": b"[]"}

    def interrupt(parent, staged, _dest_fd, _dest):
        assert (tmp_path / staged / "two.json").read_bytes() == b"[]"
        raise OSError("benign interrupted rename")

    with pytest.raises(OSError, match="interrupted"):
        selected.publish(outputs, target, interrupt)
    assert not target.exists()
    assert not list(tmp_path.iterdir())
    selected.publish(outputs, target, _rename_exclusive)
    assert {p.name: p.read_bytes() for p in target.iterdir()} == outputs


def test_concurrent_empty_destination_remains(tmp_path):
    from mediaingredientmech.curate.adoption_filesystem import _rename_exclusive

    target = tmp_path / "already-here"

    def occupy(parent, stage, dest_fd, name):
        target.mkdir()
        _rename_exclusive(parent, stage, dest_fd, name)

    with pytest.raises(FileExistsError):
        selected.publish({"one.csv": b"new rows"}, target, occupy)
    assert target.is_dir() and list(target.iterdir()) == []
    assert list(tmp_path.iterdir()) == [target]
