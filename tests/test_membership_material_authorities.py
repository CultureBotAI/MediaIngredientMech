"""Regression for precise chemical authority closure during the #1806 proposal rehearsal."""

import hashlib
from pathlib import Path

import pytest

from scripts.adhoc import prepare_membership_material_proposals as preparation


def test_document_and_receipt_use_one_authenticated_read(tmp_path, monkeypatch):
    path = tmp_path / "current.json"
    raw = b'{"material":"observed"}'
    path.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    original_read = Path.read_bytes

    def read_once(selected):
        before = original_read(selected)
        selected.write_bytes(b'{"material":"changed"}')
        return before

    monkeypatch.setattr(Path, "read_bytes", read_once)
    assert preparation.pinned_document(path, digest) == (
        {"material": "observed"},
        digest,
    )
    assert original_read(path) != raw


def test_provider_selenium_abbreviation_has_no_new_owner_draft():
    action, owner, reason = preparation.CASES["Selenic acid"]
    assert (action, owner) == ("existing_owner_proposal", "MIM:0002901")
    assert "Se-acid" in reason and "UNMAPPED" in reason
    assert "Selenic acid" not in preparation.NEW


@pytest.mark.parametrize("changed", ["4356", "50453", "CID62881"])
def test_identical_accession_with_different_original_bytes_is_refused(
    tmp_path, monkeypatch, changed
):
    originals = {
        name: ('{"id":"' + name + '"}').encode()
        for name in ("4356", "50453", "CID62881")
    }
    pins = {name: hashlib.sha256(raw).hexdigest() for name, raw in originals.items()}
    for name, raw in originals.items():
        (tmp_path / f"{name}.json").write_bytes(raw)
    monkeypatch.setattr(
        preparation, "ALTERNATE_PINS", {k: pins[k] for k in ("50453", "CID62881")}
    )
    selected = {
        "CHEBI:4356": {"source_chemical": {"original_response_sha256": pins["4356"]}}
    }
    captured = preparation.freeze_authorities(tmp_path, selected)
    path = tmp_path / f"{changed}.json"
    path.write_bytes(originals[changed] + b" ")
    assert captured == originals
    with pytest.raises(ValueError, match=f"chemical authority bytes differ: {changed}"):
        preparation.freeze_authorities(tmp_path, selected)
