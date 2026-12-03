"""A local self-assertion is preserved evidence, never external approval (#1589)."""

import json
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mediaingredientmech import cohort_review_input as ri
from tests.test_cohort_review_input import (
    additional_assertion,
    local_authority_fixture,
    no_authority_read,
    pin,
)


def self_fixture(root, prefix="kgmicrobe.ingredient", status="MAPPED"):
    owners, spec = local_authority_fixture(root, status)
    item = next(iter(owners.values()))
    value = item["value"]
    value["identifier"] = prefix + ":synthetic_material"
    value["ontology_mapping"] = {
        "ontology_id": value["identifier"],
        "ontology_label": "Synthetic material",
        "mapping_quality": "FALLBACK_REGISTRY",
        "evidence": [{"notes": "Recorded assertion only; scientific review remains required."}],
    }
    rebind(owners, spec)
    spec["local_records"][0].update(
        scope="CURRENT_LOCAL_REGISTRY_SELF_ASSERTION_ONLY",
        registry_self_target=value["identifier"],
    )
    return owners, spec


def rebind(owners, spec):
    item = next(iter(owners.values()))
    item["raw"] = yaml.safe_dump(item["value"], sort_keys=False)
    item["ref"] = pin(Path(item["ref"]["path"]), item["raw"].encode())
    spec["local_records"][0]["owner"] = deepcopy(item["ref"])


@pytest.mark.parametrize("prefix", ["kgmicrobe.ingredient", "kgmicrobe.compound"])
@pytest.mark.parametrize("status", ["MAPPED", "UNMAPPED", "NEEDS_EXPERT", "REJECTED"])
def test_local_self_assertion_preserves_full_record_without_external_support(
    tmp_path, prefix, status
):
    owners, spec = self_fixture(tmp_path, prefix, status)
    before = deepcopy((owners, spec))
    result = ri.select_review_authorities(spec, no_authority_read, owners)
    item = next(iter(owners.values()))
    assert result["local_records"] == [
        {**spec["local_records"][0], "complete_raw_utf8": item["raw"]}
    ]
    assert result["declarations"] == result["documents"] == result["tables"] == []
    assert result["local_records"][0]["external_target"] is None
    assert result["local_records"][0]["scientific_support"] is False
    assert (owners, spec) == before


@pytest.mark.parametrize(
    "target",
    [
        "CHEBI:42",
        "MIM:0000042",
        "kgmicrobe.ingredient:different",
        "kgmicrobe.compound:synthetic_material",
        "KGMICROBE.ingredient:synthetic_material",
    ],
)
def test_nonself_target_cannot_use_local_self_authority(tmp_path, target):
    owners, spec = self_fixture(tmp_path)
    next(iter(owners.values()))["value"]["ontology_mapping"]["ontology_id"] = target
    rebind(owners, spec)
    with pytest.raises(ValueError, match="Local authority owner coverage differs"):
        ri.select_review_authorities(spec, no_authority_read, owners)
    spec["local_records"] = []
    with pytest.raises(ValueError, match="Missing/extra authority target coverage"):
        ri.select_review_authorities(spec, no_authority_read, owners)


@pytest.mark.parametrize(
    "identifier",
    [
        "kgmicrobe.ingredient:",
        "kgmicrobe.ingredient:two words",
        "kgmicrobe.ingredient:a:b",
        "kgmicrobe.ingredient:../other",
        "kgmicrobe.ingredient:é",
        "CHEBI:42",
        "kgmicrobe.other:synthetic_material",
    ],
)
def test_malformed_or_external_self_target_is_not_local_authority(tmp_path, identifier):
    owners, spec = self_fixture(tmp_path)
    value = next(iter(owners.values()))["value"]
    value["identifier"] = value["ontology_mapping"]["ontology_id"] = identifier
    rebind(owners, spec)
    spec["local_records"][0]["registry_self_target"] = identifier
    with pytest.raises(ValueError):
        ri.select_review_authorities(spec, no_authority_read, owners)


@pytest.mark.parametrize(
    "mutation",
    [
        "missing_target",
        "wrong_target",
        "wrong_scope",
        "external_claim",
        "support_true",
        "support_zero",
        "support_none",
        "wrong_mim",
        "wrong_status",
        "stale_raw",
        "stale_parsed",
        "wrong_sha",
        "wrong_bytes",
        "missing_entry",
        "duplicate_entry",
        "extra_field",
        "invalid_mim",
        "invalid_status",
    ],
)
def test_local_self_authority_refuses_changed_bindings_and_promotion(tmp_path, mutation):
    owners, spec = self_fixture(tmp_path)
    item = next(iter(owners.values()))
    entry = spec["local_records"][0]
    if mutation == "missing_target":
        del entry["registry_self_target"]
    elif mutation == "wrong_target":
        entry["registry_self_target"] += "_different"
    elif mutation == "wrong_scope":
        entry["scope"] = "CURRENT_LOCAL_RECORD_ONLY"
    elif mutation == "external_claim":
        entry["external_target"] = entry["registry_self_target"]
    elif mutation.startswith("support_"):
        entry["scientific_support"] = {
            "support_true": True,
            "support_zero": 0,
            "support_none": None,
        }[mutation]
    elif mutation == "wrong_mim":
        entry["mim_id"] = "MIM:0000043"
    elif mutation == "wrong_status":
        entry["mapping_status"] = "REJECTED"
    elif mutation == "stale_raw":
        item["raw"] += "# changed evidence\n"
    elif mutation == "stale_parsed":
        item["value"]["ontology_mapping"]["evidence"] = []
    elif mutation == "wrong_sha":
        entry["owner"]["sha256"] = "a" * 64
    elif mutation == "wrong_bytes":
        entry["owner"]["bytes"] += 1
    elif mutation == "missing_entry":
        spec["local_records"] = []
    elif mutation == "duplicate_entry":
        spec["local_records"].append(deepcopy(entry))
    elif mutation == "extra_field":
        entry["approved"] = True
    else:
        field, bad = (
            ("mim_id", "MIM:42") if mutation == "invalid_mim" else ("mapping_status", "APPROVED")
        )
        item["value"][field] = entry[field] = bad
        rebind(owners, spec)
    with pytest.raises(ValueError):
        ri.select_review_authorities(spec, no_authority_read, owners)


def test_absent_mapping_cannot_be_relabelled_registry_self_assertion(tmp_path):
    owners, spec = local_authority_fixture(tmp_path, mapping_present=False)
    spec["local_records"][0].update(
        scope="CURRENT_LOCAL_REGISTRY_SELF_ASSERTION_ONLY",
        registry_self_target="kgmicrobe.ingredient:invented",
    )
    with pytest.raises(ValueError, match="local record authority: fields differ"):
        ri.select_review_authorities(spec, no_authority_read, owners)


def external_declarations(root, spec, targets):
    values = {target: {"id": target, "label": "Synthetic declaration"} for target in targets}
    raw = json.dumps(values).encode()
    source = pin(root / "additional-declarations.json", raw)
    spec["declarations"] = [{"source": source, "ids": targets}]

    def read(ref):
        assert ref == source
        return raw

    return read, values


@pytest.mark.parametrize("primary", ["self", "null", "absent", "external"])
@pytest.mark.parametrize("status", ["SUPPORTED", "WITHHOLD"])
def test_additional_claims_require_complete_coverage_without_losing_status(
    tmp_path, primary, status
):
    owners, spec = (
        self_fixture(tmp_path) if primary == "self" else local_authority_fixture(tmp_path)
    )
    value = next(iter(owners.values()))["value"]
    if primary == "absent":
        value.pop("ontology_mapping")
    elif primary == "external":
        value["ontology_mapping"] = {"ontology_id": "CHEBI:99"}
    value["additional_ontology_mappings"] = [
        additional_assertion(status),
        additional_assertion("WITHHOLD", "FOODON:0000043", "skos:closeMatch"),
    ]
    rebind(owners, spec)
    if primary == "external":
        spec["local_records"] = []
    before = deepcopy(owners)
    with pytest.raises(ValueError, match="Missing/extra authority target coverage"):
        ri.select_review_authorities(spec, no_authority_read, owners)
    targets = ["CHEBI:42", "FOODON:0000043"] + (["CHEBI:99"] if primary == "external" else [])
    for incomplete in [targets[:-1], targets + ["CHEBI:44"], ["CHEBI:44"] + targets[1:]]:
        read, _ = external_declarations(tmp_path, spec, incomplete)
        with pytest.raises(ValueError, match="Missing/extra authority target coverage"):
            ri.select_review_authorities(spec, read, owners)
    read, values = external_declarations(tmp_path, spec, targets)
    result = ri.select_review_authorities(spec, read, owners)
    assert result["declarations"] == [
        {"source": spec["declarations"][0]["source"], "declarations": values}
    ]
    assert owners == before
    if primary != "external":
        entry = result["local_records"][0]
        assert entry["scientific_support"] is False
        assert entry["external_target"] is None
        assert entry["complete_raw_utf8"] == next(iter(owners.values()))["raw"]
        assert (
            yaml.safe_load(entry["complete_raw_utf8"])["additional_ontology_mappings"]
            == value["additional_ontology_mappings"]
        )
    else:
        assert result["local_records"] == []


@pytest.mark.parametrize(
    "invalid",
    [
        {},
        {"ontology_id": "CHEBI:42"},
        "CHEBI:42",
        False,
        0,
        [None],
        ["CHEBI:42"],
        [{}],
        [{"ontology_id": None}],
        [{"ontology_id": ""}],
        [{"ontology_id": "   "}],
        [{"ontology_id": False}],
        [{"ontology_id": 42}],
    ],
)
@pytest.mark.parametrize("primary", ["self", "external"])
def test_malformed_additional_assertions_refuse_before_authority_selection(
    tmp_path, invalid, primary
):
    owners, spec = self_fixture(tmp_path)
    value = next(iter(owners.values()))["value"]
    value["additional_ontology_mappings"] = invalid
    if primary == "external":
        value["ontology_mapping"] = {"ontology_id": "CHEBI:99"}
    rebind(owners, spec)
    if primary == "external":
        spec["local_records"] = []
    with pytest.raises(ValueError, match="additional ontology"):
        ri.select_review_authorities(spec, no_authority_read, owners)


@pytest.mark.parametrize("presence", ["absent", "null", "empty"])
def test_optional_additional_field_preserves_exact_raw_distinction(tmp_path, presence):
    owners, spec = self_fixture(tmp_path)
    value = next(iter(owners.values()))["value"]
    if presence != "absent":
        value["additional_ontology_mappings"] = None if presence == "null" else []
    rebind(owners, spec)
    before = deepcopy((owners, spec))
    result = ri.select_review_authorities(spec, no_authority_read, owners)
    assert result["declarations"] == result["documents"] == []
    raw = result["local_records"][0]["complete_raw_utf8"]
    assert raw == next(iter(owners.values()))["raw"]
    assert yaml.safe_load(raw) == value
    assert (owners, spec) == before
