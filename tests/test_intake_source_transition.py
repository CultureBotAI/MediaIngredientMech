"""Regression checks for the #1734 source-evidence boundary and #1738 coverage."""

import copy
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

from mediaingredientmech.validation import intake_source_transition as native

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports/successor_owner_intake_continuity_20261209/intake-steps.json"
REVIEW = ROOT / "reviews/structured/20261209T050419Z-cyclopentanol-catalog-component/review.yaml"


def audit_module():
    spec = importlib.util.spec_from_file_location(
        "intake_continuity_audit", ROOT / "scripts/adhoc/audit_successor_owner_intake_continuity.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_missing_registry_receipt_changes_coverage_independently():
    audit = audit_module()
    rows = json.loads(REPORT.read_bytes())["steps"]
    full = audit.receipt_coverage(rows, True)
    assert full["registry_appends"] == {
        "matched": 16,
        "total": 16,
        "complete": True,
        "missing_revisions": [],
    }
    assert full["historical_owner_postimages"]["matched"] == 6774
    assert full["historical_owner_postimages"]["total"] == 6775
    removed = copy.deepcopy(rows)
    step = next(r for r in removed if r["registry_changed"])
    step["registry_digest_receipts"] = []
    partial = audit.receipt_coverage(removed, True)
    assert partial["registry_appends"] == {
        "matched": 15,
        "total": 16,
        "complete": False,
        "missing_revisions": [step["revision"]],
    }
    assert (
        partial["complete_commit_sequence"]
        and partial["historical_owner_postimages"] == full["historical_owner_postimages"]
    )


def test_current_review_cannot_substitute_for_historical_receipt():
    report = json.loads(REPORT.read_bytes())
    review = yaml.safe_load(REVIEW.read_bytes())
    (gap,) = [g for r in report["steps"] for g in r["owners_without_indexed_postimage"]]
    pin = native.sha(REVIEW.read_bytes())
    receipt = native.validate_current_scope_review(review, pin, gap, report["candidate"])
    assert receipt["historical_application_receipt"] is None
    changed = dict(gap, postimage_sha256="0" * 64)
    with pytest.raises(ValueError, match="bind this candidate owner"):
        native.validate_current_scope_review(review, pin, changed, report["candidate"])


def test_pure_python_loader_preserves_nested_duplicate_key_rejection(monkeypatch):
    monkeypatch.delattr(yaml, "CSafeLoader", raising=False)
    spec = importlib.util.spec_from_file_location("intake_python_loader", native.__file__)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert issubclass(module.UniqueLoader, yaml.SafeLoader)
    assert module.load_record(b"owner: {id: first}") == {"owner": {"id": "first"}}
    with pytest.raises(ValueError, match="Duplicate"):
        module.load_record(b"owner: {id: first, id: second}")


def test_reject_duplicate_yaml_keys_and_a_wrong_unchanged_aggregate_member():
    with pytest.raises(ValueError, match="Duplicate"):
        native.load_record(b"mim_id: MIM:0000001\nmim_id: MIM:0000002\n")
    from mediaingredientmech.validation.semantic_owner_transition import check_aggregate_members

    record = {"mim_id": "MIM:0000001", "mapping_status": "MAPPED", "preferred_term": "material"}
    records = {"data/ingredients/mapped/Test.yaml": record}
    collection = {
        "total_count": 1,
        "mapped_count": 1,
        "unmapped_count": 0,
        "ingredients": [record.copy()],
    }
    check_aggregate_members(collection, records, "mapped", ())
    collection["ingredients"][0]["preferred_term"] = "changed material"
    with pytest.raises(ValueError, match="lost or changed owner"):
        check_aggregate_members(collection, records, "mapped", ())


def test_withdrawal_requires_original_beforeimage_and_native_rejected_alias():
    name = "data/ingredients/mapped/D-limonene.yaml"
    mid = "MIM:0000862"
    original = "cas:138-86-7"
    raw = f"legacy_identifiers:\n- {original}\n".encode()
    before = native.sha(raw)
    after = "1" * 64
    endpoint = {"path": "endpoint", "sha256": "2" * 64}
    claims = {
        "source_correction": endpoint,
        "entries": [
            {
                "owner": {"path": name, "mim_id": mid, "sha256": after},
                "action": "RETIRE_INVALID_CAS",
                "row": {"object_id": original},
            }
        ],
    }
    op = {
        "mim_id": mid,
        "before": {"path": name, "sha256": before},
        "after_path": name,
        "proposal": {"sha256": after},
        "rejected_identifiers": [original],
    }
    manifest = {"before_inventory": {name: before}, "after_inventory": {name: after}}
    receipt = {"beforeimages": {name: {"path": "old.bin", "sha256": before}}}
    request = {"operations": [op]}
    native.verify_cas_withdrawals(claims, endpoint, manifest, request, receipt, lambda p: raw)
    with pytest.raises(ValueError, match="archived owner beforeimage differs"):
        native.verify_cas_withdrawals(
            claims, endpoint, manifest, request, receipt, lambda p: b"altered"
        )
    op["rejected_identifiers"] = []
    with pytest.raises(ValueError, match="lacks actual reviewed corrective owner/rejection"):
        native.verify_cas_withdrawals(claims, endpoint, manifest, request, receipt, lambda p: raw)


def test_terminal_inventory_detects_changed_bytes_at_same_path(tmp_path):
    from mediaingredientmech.curate.publication_guard import FrozenFile

    owner = tmp_path / "owner.yaml"
    owner.write_bytes(b"before")
    expected = {"owner.yaml": native.sha(b"before")}
    native.check_live_owner_inventory({"owner.yaml": FrozenFile.capture(owner)}, expected)
    owner.write_bytes(b"changed")
    with pytest.raises(ValueError, match="paths or bytes differ"):
        native.check_live_owner_inventory({"owner.yaml": FrozenFile.capture(owner)}, expected)
