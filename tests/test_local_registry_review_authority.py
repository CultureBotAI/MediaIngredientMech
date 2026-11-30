"""A local self-assertion is preserved evidence, never external approval (#1589)."""

from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mediaingredientmech import cohort_review_input as ri
from tests.test_cohort_review_input import local_authority_fixture, no_authority_read, pin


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
