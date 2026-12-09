"""Regression for precise chemical authority closure during the #1806 proposal rehearsal."""

import hashlib

import pytest

from scripts.adhoc import prepare_membership_material_proposals as preparation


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
