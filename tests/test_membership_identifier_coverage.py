"""Regression checks for material-only coverage on the paired December profiles (#2034)."""

import json
from pathlib import Path

import pytest

from scripts import check_membership_identifier_coverage as coverage

ROOT = Path(__file__).resolve().parents[1]


def test_complete_material_coverage_counts_match_the_independent_readback():
    result = coverage.verify(ROOT)
    assert result["published_material_ids"] == result["native_identifiers"] == 948
    assert result["missing_active_owners"] == 0
    assert result["reviewed_hydrate_ids"] == ["MIM:0001827", "MIM:0002928"]
    assert result["recipe_products_built"] is False


@pytest.mark.parametrize("historical_ledger", [False, True])
def test_mixed_unified_inputs_are_refused(monkeypatch, historical_ledger):
    """Both historical/corrected cross-pairings must fail their original lineage checks."""
    original_sha = coverage.reviewed.sha
    receipt = json.loads((ROOT / coverage.reviewed.RECEIPT).read_bytes())

    def selected_sha(path):
        if historical_ledger and path == ROOT / coverage.LEDGER:
            return receipt["native_freshness_policy"][path.name]
        if not historical_ledger and path == ROOT / coverage.UNIFIED:
            return receipt["output_sha256"]
        return original_sha(path)

    monkeypatch.setattr(coverage.reviewed, "sha", selected_sha)
    with pytest.raises(ValueError, match="ordinary source comparison|revised unified table"):
        coverage.reviewed_groups(ROOT)


def test_receipt_scope_swap_fails(tmp_path):
    folder = ROOT / "reports/culturemech_membership_2029"
    wrong = tmp_path / "producer-full.json"
    wrong.write_bytes((folder / "producer-canary.json").read_bytes())
    with pytest.raises(ValueError, match="digest changed for producer-full.json"):
        coverage.checked_json(wrong, coverage.RECEIPTS["full"][0])


def test_canary_on_historical_ledger_stops_before_full_inventory(tmp_path, monkeypatch):
    ledger = tmp_path / coverage.LEDGER
    ledger.parent.mkdir()
    ledger.write_text("historical or unsupported ledger")
    monkeypatch.setattr(
        coverage.reviewed, "load_scope", lambda _: pytest.fail("loaded historical inventory")
    )
    with pytest.raises(ValueError, match="one-material canary requires the revised"):
        coverage.verify(tmp_path, canary=True)


def test_changed_freshness_stamp_cannot_select_the_revised_profile(tmp_path):
    original = ROOT / "UNIFIED_INGREDIENT_MAPPING.provenance.json"
    modified = tmp_path / original.name
    modified.write_bytes(original.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="digest changed"):
        coverage.checked_json(modified, coverage.REVISED_STAMP)
