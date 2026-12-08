"""Exercise source/role/owner binding in both native entry points for issue #1661."""

from pathlib import Path

import pytest
import yaml

from mediaingredientmech.inventory_categories import REACTION_ACTION, REACTION_CATEGORY
from mediaingredientmech.validation.schema_validator import validate_data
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


def source_polymer():
    """Use the original standalone endpoint, name digest and material role projection."""
    rec = owner()
    rec.update(
        identifier="UNMAPPED_0001",
        preferred_term="linear maltodextrin",
        ingredient_type="CHEMICAL_CLASS",
        mapping_status="UNMAPPED",
    )
    rec["curation_history"][0]["inventory_category_evidence"].update(
        source_material_id="rheav:Compound_14707",
        original_source_key="KGMVOCABv1:492db3bbd3f615b4b4aea78d30239129cf0c534df290b1f749de5fc384a4e7ea",
        source_name_sha256="bd1b48a44715dd4f26ca606440d592b20da5b3c31838a908ae14a98e2ebfd4da",
        polymer_index="n",
        source_evidence_sha256="4c55e13d618e90f11ae96e1799a2649063cb7db7f85fc87b6d62a1563f72af25",
    )
    return rec


def test_source_polymer_native_roundtrip(tmp_path):
    rec = source_polymer()
    path = tmp_path / "owner.yaml"
    write_validated_ingredient(rec, path)
    assert yaml.safe_load(path.read_bytes()) == rec
    assert validate_data(rec).is_valid
    assert not validate_one(path)


@pytest.mark.parametrize(
    ("component", "key", "value"),
    [
        ("evidence", "original_source_key", "KGMVOCABv1:" + "0" * 64),
        ("evidence", "source_material_id", "rheav:Compound_1"),
        ("evidence", "source_material_id", "rheav:Compound_014707"),
        ("evidence", "source_material_id", "CHEBI:18398"),
        ("evidence", "source_name_sha256", None),
        ("evidence", "polymer_index", "12"),
        ("record", "preferred_term", "maltodextrin"),
        ("record", "ingredient_type", "SINGLE_INGREDIENT"),
        ("record", "mapping_status", "MAPPED"),
        ("record", "identifier", "rheav:Compound_14707"),
        ("record", "ontology_mapping", {"ontology_id": "CHEBI:18398"}),
        ("record", "additional_ontology_mappings", [{"ontology_id": "CHEBI:18398"}]),
        ("record", "chemical_properties", {"molecular_formula": "C6H12O6"}),
        ("record", "components", [{"name": "glucose"}]),
    ],
)
def test_source_polymer_requires_whole_named_unmapped_class(tmp_path, component, key, value):
    rec = source_polymer()
    fields = (
        rec if component == "record" else rec["curation_history"][0]["inventory_category_evidence"]
    )
    if value is None:
        del fields[key]
    else:
        fields[key] = value
    path = tmp_path / "owner.yaml"
    with pytest.raises(ValidationFailedError) as exc:
        write_validated_ingredient(rec, path)
    assert any(e.type == "inventory_category_evidence" for e in exc.value.errors)
    assert not path.exists()


def test_adoption_and_successor_capture_actual_category_validator():
    from mediaingredientmech.curate import curation_successor, stable_id_adoption

    member = "src/mediaingredientmech/inventory_categories.py"
    for api in (stable_id_adoption, curation_successor):
        capture = api._CAPTURE
        raw = (capture.root / member).read_bytes()
        assert capture.files[member][0] == raw
        missing = owner()
        del missing["curation_history"]
        validator = capture.load("mediaingredientmech.validation.write_validated")
        errors = validator.validate_ingredient(missing)
        assert any(r.type == "inventory_category_evidence" for r in errors)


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
        assert validate_data(value).is_valid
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
        "missing_curator",
        "missing_timestamp",
        "empty_curator",
        "invalid_date",
        "date_without_time",
        "invalid_offset",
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
    elif problem == "missing_curator":
        del event["curator"]
    elif problem == "missing_timestamp":
        del event["timestamp"]
    elif problem == "empty_curator":
        event["curator"] = "   "
    elif problem == "invalid_date":
        event["timestamp"] = "2026-02-29T00:00:00Z"
    elif problem == "date_without_time":
        event["timestamp"] = "2026-12-08"
    elif problem == "invalid_offset":
        event["timestamp"] = "2026-12-08T00:00:00+03:99"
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
    assert not validate_data(record).is_valid
    assert any(r.type == "inventory_category_evidence" for r in exc.value.errors)
    assert not target.exists()
    target.write_text(yaml.safe_dump({"ingredients": [record]}))
    assert any(r["category"] == "inventory_category_evidence" for r in validate_one(target))
