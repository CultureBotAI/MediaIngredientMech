"""An audit receipt cannot renew a scientific review after owner bytes change."""

import hashlib
import importlib.util
import json
from pathlib import Path

import pytest

from tests.pre_mint_state import pre_mint_catalogue as pre_mint_catalogue

ROOT = Path(__file__).resolve().parents[1]
ASSEMBLER_PATH = ROOT / "reports/sssom_completion_20260921/assemble_review.py"
SPEC = importlib.util.spec_from_file_location("strict_approval_chain_assembler", ASSEMBLER_PATH)
assembler = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(assembler)


@pytest.fixture
def complete_pre_mint_catalogue(monkeypatch, pre_mint_catalogue):
    """Discover the same complete fixed-base inventory whose bytes are overlaid.

    Later owners must not enter the historical replay, and a renamed or removed
    historical path remains present in this read-only view. The authenticated
    selection comes from the existing fixed-commit Git reader, not current rows
    or a hand-picked subset that could omit a competing historical owner.
    """
    directory = ROOT / "data/ingredients"
    owners = tuple(
        sorted(
            ROOT / name
            for name in pre_mint_catalogue
            if name.startswith("data/ingredients/") and name.endswith(".yaml")
        )
    )
    owner_set = set(owners)
    original_rglob = Path.rglob
    original_is_file = Path.is_file

    def rglob(path, pattern, *args, **kwargs):
        if path == directory and pattern == "*.yaml":
            return iter(owners)
        return original_rglob(path, pattern, *args, **kwargs)

    def is_file(path, *args, **kwargs):
        if path.is_relative_to(directory):
            return path in owner_set
        return original_is_file(path, *args, **kwargs)

    monkeypatch.setattr(Path, "rglob", rglob)
    monkeypatch.setattr(Path, "is_file", is_file)
    return pre_mint_catalogue


def test_complete_historical_selection_binds_corrected_identity_owners(complete_pre_mint_catalogue):
    """Check the original prerequisites, without replaying unrelated later reviews."""
    assert assembler.digest(ROOT / assembler.SOURCE) == assembler.REVIEWED_SOURCE
    _, _, mappings = assembler.read_sssom(ROOT / assembler.SOURCE)
    owners, _ = assembler._owners(ROOT, mappings)
    chain = assembler.verify_mapping_chain(ROOT)
    refreshes = assembler.RecordRefreshes(ROOT)
    reviewed = {
        entry["source_record"]: entry["after_yaml_sha256"]
        for entry in assembler.read("trait_synonyms/decisions.json")["records"]
    }
    for position, stem in ((437, "Aromatic_Compound"), (439, "Arsenate")):
        owner = f"data/ingredients/mapped/{stem}.yaml"
        current_position = chain["forward"][position - 1]
        assert current_position is not None
        assert mappings[current_position - 1]["subject_id"] == f"MIM:{stem}"
        assert owners[current_position - 1] == owner
        assert reviewed[owner] == hashlib.sha256(
            complete_pre_mint_catalogue[owner]
        ).hexdigest()
        assert refreshes.matches(owner, reviewed[owner])


@pytest.mark.parametrize("stem", ["Aromatic_Compound", "Arsenate"])
def test_mapping_change_receipt_cannot_renew_corrected_identity_approval(
    monkeypatch, stem, complete_pre_mint_catalogue
):
    """Keep the row and parsed record unchanged, but change its exact YAML bytes.

    A later mapping-change receipt can account for the new owner hash in the
    audit chain. It must not extend the earlier, explicit identity approval.
    Mock reads only: the real records and historical receipts remain intact.
    """
    owner = ROOT / f"data/ingredients/mapped/{stem}.yaml"
    before = owner.read_bytes()
    after = before + b"\n"
    before_sha = hashlib.sha256(before).hexdigest()
    after_sha = hashlib.sha256(after).hexdigest()
    receipt_dir = ASSEMBLER_PATH.parent / "mapping_changes"
    receipt_path = max(
        receipt_dir.glob("*.json"), key=lambda path: json.loads(path.read_text())["sequence"]
    )
    receipt_before = receipt_path.read_bytes()
    receipt = json.loads(receipt_before)
    receipt["records"].append(
        {
            "source_record": str(owner.relative_to(ROOT)),
            "before_yaml_sha256": before_sha,
            "after_yaml_sha256": after_sha,
        }
    )
    receipt_after = (json.dumps(receipt, indent=2) + "\n").encode()
    replacements = {owner: after, receipt_path: receipt_after}
    original_read_bytes = Path.read_bytes
    original_read_text = Path.read_text

    def read_bytes(path):
        return replacements[path] if path in replacements else original_read_bytes(path)

    def read_text(path, *args, **kwargs):
        if path in replacements:
            return replacements[path].decode()
        return original_read_text(path, *args, **kwargs)

    with monkeypatch.context() as reads:
        # Isolate the stale explicit-identity guard. The mock receipt edit would
        # otherwise trip an unrelated, correctly bound form checkpoint first.
        # Native form lineage is exercised in test_form_mapping_followup.py.
        reads.setattr(assembler, "FORM_FOLLOWUP_FILES", ())
        reads.setattr(Path, "read_bytes", read_bytes)
        reads.setattr(Path, "read_text", read_text)
        with pytest.raises(
            ValueError, match="Explicit corrected identity review has stale owner bytes"
        ):
            assembler.assemble()

    assert owner.read_bytes() == before
    assert receipt_path.read_bytes() == receipt_before
