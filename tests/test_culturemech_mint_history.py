"""MIM #2180, 2026-12-31. Exercise review lineage without a release checkout or a real assignment."""

import pytest

from scripts.adhoc import check_culturemech_mint_history as audit


def samples():
    old = b"identifier: TEST:1\n"
    minted = old + b"mim_id: MIM:0000001\nmapping_status: MAPPED\n"
    trial = minted + b"synonyms: [other]\n"
    receipt = {
        "mim_id": "MIM:0000001",
        "before_sha256": audit.digest(old),
        "after_sha256": audit.digest(minted),
    }
    return receipt, old, minted, trial


def test_exact_mint_preserves_identity_and_reports_fields():
    receipt, old, minted, trial = samples()
    result = audit.material(receipt, old, old, minted, trial)
    assert result["changed_after_mint"] == "synonyms"
    assert result["referenced_record_id"] == "MIM:0000001"
    assert result["original_identifier"] == result["trial_identifier"] == "TEST:1"


@pytest.mark.parametrize("position", [0, 1, 2, 3])
def test_identical_path_cannot_replace_evidence(position):
    receipt, old, minted, trial = samples()
    inputs = [old, old, minted, trial]
    if position == 3:
        inputs[position] = trial.replace(b"MIM:0000001", b"MIM:0000002")
    else:
        inputs[position] += b"\n"
    with pytest.raises(ValueError):
        audit.material(receipt, *inputs)


def example():
    receipt, old, minted, trial = samples()
    h = {
        "case_id": "case",
        "source_id": "source",
        "label": "label",
        "producer_target": "TEST:1",
        "positive_occurrences": "1",
        "context_only_mentions": "0",
        "held_source_mentions": "0",
        "historical_decision": "SUPPORTED",
        "review_basis": "authored",
        "historical_owner_path": "old.yaml",
        "historical_owner_sha256": audit.digest(old),
        "earlier_continuity_id": "",
    }
    previous = {
        "source_id": "source",
        "source_target": "TEST:1",
        "historical_owner_sha256": audit.digest(old),
        "native_owner_sha256": audit.digest(minted),
        "mim_id": "",
    }
    doc = dict(
        audit.material(receipt, old, old, minted, trial),
        trial_path="new.yaml",
        original_sha256=audit.digest(old),
        december_owner_sha256=audit.digest(minted),
    )
    exact = {
        ("MIM:0000001", "TEST:1"): {
            "trial_position": "14",
            "trial_owner_path": "new.yaml",
            "trial_owner_sha256": audit.digest(trial),
            "prior_disposition": "WITHHOLD",
            "reason": "owner_only",
        }
    }
    return h, previous, doc, exact


def test_shared_record_never_transfers_case_support():
    h, previous, doc, exact = example()
    doc["changed_since_december"] = "synonyms"
    positive = audit.trace_case(h, previous, doc, exact)
    assert positive["december_owner_sha256"] == previous["native_owner_sha256"]
    assert positive["changed_since_december"] == "synonyms"
    assert positive["prior_disposition"] == "WITHHOLD"
    assert positive["trial_exact_position"] == "14"
    assert positive["assignment_authorized"] == "false"
    held = dict(h, historical_decision="WITHHOLD", case_id="other")
    negative = audit.trace_case(held, None, doc, exact)
    assert negative["reference_role"] == "held_record_reference"
    assert "december_owner_sha256" not in negative
    assert "changed_since_december" not in negative
    assert audit.trace_case(h, previous, doc, exact) == positive
    assert "trial_exact_position" not in negative
    assert negative["assignment_authorized"] == "false"
    with pytest.raises(ValueError, match="Held source"):
        audit.trace_case(held, previous, doc, exact)


def test_no_owner_for_manifest_and_no_approval_by_label():
    h, _, _, exact = example()
    h["historical_owner_path"] = audit.MANIFEST_ONLY
    with pytest.raises(ValueError, match="Source-only"):
        audit.trace_case(h, None, None, exact)
    h["historical_decision"] = "WITHHOLD"
    result = audit.trace_case(h, None, None, exact)
    assert result["reference_role"] == "source_manifest_only"
    assert "referenced_record_id" not in result
    assert result["assignment_authorized"] == "false"


def test_exact_pair_is_owner_and_target_specific():
    h, previous, doc, exact = example()
    with pytest.raises(ValueError, match="Historical continuity"):
        audit.trace_case(h, dict(previous, native_owner_sha256="wrong"), doc, exact)
    with pytest.raises(ValueError, match="different owner"):
        audit.trace_case(h, previous, dict(doc, trial_sha256="edited"), exact)
    other = {("MIM:0000002", "TEST:1"): next(iter(exact.values()))}
    assert audit.trace_case(h, previous, doc, other)["assertion_comparison"] == "no_exact_pair"


def test_verify_actual_trial_and_withdrawals():
    current = {
        "subject_id": "MIM:0000001",
        "predicate_id": "skos:exactMatch",
        "object_id": "TEST:new",
        "comment": "full payload",
    }
    proposed = dict(
        current,
        trial_position="1",
        reason="new_to_previous",
        trial_row_sha256=audit.native.payload_sha256(current),
    )
    removed = dict(
        proposed, trial_position="", object_id="TEST:old", reason="withdrawal", trial_row_sha256=""
    )
    audit.check_positions([current], [removed, proposed])
    for changed in (
        [removed, dict(proposed, object_id="TEST:other")],
        [removed, dict(proposed, trial_position="2")],
        [removed, proposed, proposed],
        [removed],
        [dict(removed, object_id="TEST:new"), proposed],
    ):
        with pytest.raises(ValueError):
            audit.check_positions([current], changed)
    with pytest.raises(ValueError):
        audit.check_positions([dict(current, comment="different")], [removed, proposed])
