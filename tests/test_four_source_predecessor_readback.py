"""Regression checks for late changes in the #1780 physical source audit (#1783)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import check_four_source_predecessor_state as audit


@pytest.mark.parametrize(
    "change", ["unchanged", "unselected_owner", "added_owner", "absent_mapping", "receipt", "index"]
)
def test_final_source_readback(tmp_path, monkeypatch, change):
    root = tmp_path.resolve()
    mapped = root / "data/ingredients/mapped"
    mapped.mkdir(parents=True)
    (root / "data/ingredients/unmapped").mkdir()
    owned = mapped / "another.yaml"
    owned.write_text("original")
    original = audit.native.inventory(root)
    receipt = root / "receipt.json"
    receipt.write_text("{}")
    inputs = audit.native.Inputs(root)
    inputs.read("receipt.json")
    absent = root / "publication.json"
    identity = ("same-head", "same-index")
    monkeypatch.setattr(audit, "git_identity", lambda _: identity)

    if change == "unchanged":
        audit.verify_readback(root, identity, original, (inputs,), {absent})
        return
    if change == "unselected_owner":
        replacement = root / "replacement"
        replacement.write_bytes(owned.read_bytes())
        replacement.replace(owned)
    elif change == "added_owner":
        (mapped / "extra.yaml").write_text("new")
    elif change == "absent_mapping":
        absent.write_text("{}")
    elif change == "receipt":
        receipt.write_text('{"changed": true}')
    elif change == "index":
        monkeypatch.setattr(audit, "git_identity", lambda _: ("same-head", "new-index"))

    with pytest.raises(ValueError, match="changed|appeared"):
        audit.verify_readback(root, identity, original, (inputs,), {absent})
