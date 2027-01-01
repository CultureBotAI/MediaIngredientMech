"""Regression checks for material-only coverage on the paired December profiles (#2034)."""

import hashlib
import json
from collections import Counter
from pathlib import Path

import pytest

from scripts import check_membership_identifier_coverage as coverage

ROOT = Path(__file__).resolve().parents[1]


def test_complete_material_coverage_counts_match_the_independent_readback():
    result = coverage.verify(ROOT)
    assert result == json.loads(
        (ROOT / "reports/culturemech_membership_2034/full.json").read_bytes()
    )
    assert result["published_material_ids"] == result["native_identifiers"] == 948
    assert result["missing_active_owners"] == 0
    assert result["reviewed_hydrate_ids"] == ["MIM:0001827", "MIM:0002928"]
    assert result["recipe_products_built"] is False


def test_redistributing_one_withdrawal_preserves_grand_totals_but_fails_native_projection():
    before_pairs = Counter({"CHEBI:53258": 21, "CHEBI:86477": 12})
    before_counts = Counter({"CHEBI:53258": 26, "CHEBI:86477": 15})
    actual = Counter({"CHEBI:53258": 4, "CHEBI:86477": 2})
    redistributed = Counter({"CHEBI:53258": 3, "CHEBI:86477": 3})
    expected_pairs, expected_counts = before_pairs - actual, before_counts - actual
    other_pairs, other_counts = before_pairs - redistributed, before_counts - redistributed
    assert (len(other_pairs), other_pairs.total(), other_counts.total()) == (
        len(expected_pairs),
        expected_pairs.total(),
        expected_counts.total(),
    )
    expected = coverage.material_digest(expected_pairs, expected_counts)
    with pytest.raises(ValueError, match="per-material projection differs"):
        coverage.reconcile_withdrawals(before_pairs, before_counts, redistributed, expected)


def test_changed_withdrawal_line_fails_the_original_native_bytes():
    archive = coverage.checked_json(ROOT / coverage.WITHDRAWALS, coverage.WITHDRAWALS_SHA)
    fingerprints = list(archive["withdrawn_row_sha256"])
    fingerprints[0] = "0" * 64
    with pytest.raises(ValueError, match="both original and native product bytes"):
        coverage.native_material_digest(ROOT, fingerprints)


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


def test_superseded_stamp_for_same_lookup_is_refused(tmp_path):
    """#2245: the old and new stamps differ only in the source catalog digest."""
    name = "UNIFIED_INGREDIENT_MAPPING.provenance.json"
    current = (ROOT / name).read_bytes()
    old = current.replace(
        coverage.reviewed.CATALOG_DIGEST.encode("ascii"),
        b"ab7108bf283e656799825c62185edcd2f154bb3bbb08ae736d7d35fcc9926d1d",
    )
    assert hashlib.sha256(old).hexdigest() == (
        "a6ab6cc5887d1931a41a7c5e6d568e7a153f0e16612319c7effaef2f7d313898"
    )
    (tmp_path / name).write_bytes(old)
    with pytest.raises(ValueError, match="digest changed"):
        coverage.checked_json(tmp_path / name, coverage.REVISED_STAMP)
