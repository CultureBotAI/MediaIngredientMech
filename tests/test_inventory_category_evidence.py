"""Exercise source/role/owner binding in both native entry points for issue #1661."""

from pathlib import Path

import pytest
import yaml

from mediaingredientmech.inventory_categories import REACTION_ACTION, REACTION_CATEGORY
from mediaingredientmech.validation.write_validated import (
    ValidationFailedError,
    write_validated_ingredient,
)
from scripts.validate_strict import validate_one


def owner():
    return {
        "mim_id": "MIM:0000001",
        "identifier": "CHEBI:15377",
        "preferred_term": "Water",
        "mapping_status": "MAPPED",
        "inventory_categories": [REACTION_CATEGORY],
        "curation_history": [
            {
                "timestamp": "2026-12-08T00:00:00Z",
                "curator": "fixture",
                "action": REACTION_ACTION,
                "inventory_category_evidence": {
                    "category": REACTION_CATEGORY,
                    "source": "Rhea",
                    "source_role": "reaction_input",
                    "source_material_id": "CHEBI:15377",
                    "source_evidence_sha256": "a" * 64,
                    "identity_evidence_sha256": "b" * 64,
                },
            }
        ],
    }


@pytest.mark.parametrize("as_collection", [False, True])
def test_old_and_evidence_backed_records_roundtrip(tmp_path: Path, as_collection):
    target = tmp_path / "owner.yaml"
    record = owner()
    for status in ["MAPPED", "UNMAPPED", "legacy"]:
        if status == "UNMAPPED":
            record.update(mapping_status="UNMAPPED", identifier="UNMAPPED_0001")
        if status == "legacy":
            del record["inventory_categories"]
            del record["curation_history"]
        value = {"ingredients": [record]} if as_collection else record
        write_validated_ingredient(value, target)
        assert yaml.safe_load(target.read_text()) == value
        assert not validate_one(target)


@pytest.mark.parametrize(
    "problem",
    [
        "no_event",
        "wrong_action",
        "duplicate",
        "missing_sha",
        "wrong_role",
        "wrong_source",
        "wrong_category",
        "wrong_subject",
        "non_material",
        "upper_hash",
        "mapped_exact_conflict",
        "unexpected_field",
    ],
)
def test_all_native_entry_points_refuse_bad_source_evidence(tmp_path, problem):
    record = owner()
    event = record["curation_history"][0]
    evidence = event["inventory_category_evidence"]
    if problem == "no_event":
        record.pop("curation_history")
    elif problem == "wrong_action":
        event["action"] = "ADDED"
    elif problem == "duplicate":
        record["inventory_categories"].append(REACTION_CATEGORY)
    elif problem == "missing_sha":
        evidence.pop("identity_evidence_sha256")
    elif problem == "mapped_exact_conflict":
        record["ontology_mapping"] = {
            "ontology_id": "CHEBI:9999",
            "ontology_label": "different fixture material",
            "ontology_source": "CHEBI",
            "mapping_quality": "EXACT_MATCH",
        }
    else:
        key, value = {
            "wrong_role": ("source_role", "output"),
            "wrong_source": ("source", "unknown"),
            "wrong_category": ("category", "UNKNOWN"),
            "wrong_subject": ("source_material_id", "CHEBI:1"),
            "non_material": ("source_material_id", "RHEA:1"),
            "upper_hash": ("source_evidence_sha256", "F" * 64),
            "unexpected_field": ("other", "unknown"),
        }[problem]
        evidence[key] = value
    target = tmp_path / "refused.yaml"
    with pytest.raises(ValidationFailedError) as exc:
        write_validated_ingredient(record, target)
    assert any(r.type == "inventory_category_evidence" for r in exc.value.errors)
    assert not target.exists()
    target.write_text(yaml.safe_dump({"ingredients": [record]}))
    assert any(r["category"] == "inventory_category_evidence" for r in validate_one(target))
