"""Synthetic native method contracts; no scientific or human attestations (#1990)."""

import copy
import json

import pytest

from mediaingredientmech.export import reviewed_sssom as external
from mediaingredientmech.export import source_bindings as binding
from tests.test_source_bindings import Fixture


@pytest.fixture
def fixture(tmp_path):
    return Fixture(tmp_path)


def request_mapping_review(fixture):
    fixture.review.update(schema_version=2, capability=binding.CAPABILITY_V2)
    fixture.review["cases"][0]["mapping_justification"] = "semapv:MappingReview"
    fixture.save()
    return binding.inspect_candidates(fixture.root, fixture.review_path)


def seal_method_fixture(fixture, *, alter=None, withheld=()):
    """Create explicitly synthetic agent fixtures through native review parsing."""
    inspection = request_mapping_review(fixture)
    requirement = inspection["mapping_review_requirements"][0]
    method_path = "synthetic-method-evidence.json"
    (fixture.root / method_path).write_text(
        json.dumps(
            {
                "status": "SYNTHETIC_TEST_ONLY",
                "activity": "review_of_preselected_pair",
                "mapping": json.loads(requirement["dimension_value"]),
                "scientific_approval": False,
                "human_attestation": False,
            },
            sort_keys=True,
        )
        + "\n"
    )

    def attach(role, report):
        report["reviewer"].update(kind="agent", model="Synthetic test fixture, not a model run")
        report["source"] = fixture.native.inspect_source(
            fixture.root,
            report["targets"],
            [item["path"] for item in report["source"]["inputs"]] + [method_path],
        )["source"]
        report["evidence"].append(
            {
                "evidence_id": "method",
                "kind": "primary_source",
                "reference": method_path,
                "snapshot_sha256": external.digest(fixture.root / method_path),
                "accessed_at": "2026-01-01T00:00:00Z",
                "support": "supports",
                "summary": "Synthetic preselected-pair method evidence; no real approval",
            }
        )
        assessment = report["assessments"][0]
        assessment["evidence_ids"].append("method")
        assessment["dimensions"].append(
            {
                "name": requirement["dimension_name"],
                "value": requirement["dimension_value"],
                "definition": "Synthetic attestation that the specified mapping was reviewed",
                "evidence_ids": ["method"],
            }
        )
        if alter:
            alter(role, report)

    fixture.seal(alter=attach, withheld=withheld)


def test_mapping_review_opt_in_exports_exact_pair_and_native_claim(fixture):
    fixture.review.update(schema_version=2, capability=binding.CAPABILITY_V2)
    fixture.save()
    before, _ = binding.expected_products(fixture.root, fixture.review_path)
    payloads = [case["payload"] for case in json.loads(before["source-decisions.json"])]
    seal_method_fixture(fixture)
    manifest = binding.export_candidate(fixture.root, fixture.review_path, fixture.output)
    assert manifest["counts"]["supported"] == 4
    assert manifest["production_authorized"] is False
    assert binding.validate_candidate(fixture.root, fixture.review_path, fixture.output) == manifest
    cases = json.loads((fixture.output / "source-decisions.json").read_bytes())
    assert [case["payload"] for case in cases] == payloads
    assert cases[0]["binding"]["mapping_justification"] == "semapv:MappingReview"
    assert cases[0]["binding"]["subject_id"] == "SOURCE:1"
    assert cases[0]["binding"]["predicate_id"] == "skos:exactMatch"
    assert cases[0]["binding"]["object_id"] == "MIM:0000001"
    assert cases[1]["binding"]["mapping_justification"] == "semapv:ManualMappingCuration"
    claims = binding.consumer_claims(
        fixture.root, fixture.review_path, fixture.output, capabilities={binding.CAPABILITY_V2}
    )
    assert claims[0]["mapping_justification"] == "semapv:MappingReview"
    for name, raw in before.items():
        if name.startswith("external-"):
            assert (fixture.output / name).read_bytes() == raw


@pytest.mark.parametrize("version", [1, 2])
def test_no_method_opt_in_retains_legacy_rows_and_inspection(fixture, version):
    fixture.review.update(
        schema_version=version,
        capability=binding.CAPABILITY if version == 1 else binding.CAPABILITY_V2,
    )
    fixture.save()
    inspected = binding.inspect_candidates(fixture.root, fixture.review_path)
    assert set(inspected) == {"status", "targets", "payloads", "inputs"}
    products, _ = binding.expected_products(fixture.root, fixture.review_path)
    cases = json.loads(products["source-decisions.json"])
    assert all(
        case["binding"]["mapping_justification"] == "semapv:ManualMappingCuration" for case in cases
    )
    assert all(set(case["binding"]) == set(binding.SOURCE_FIELDS) for case in cases)
    assert products == binding.expected_products(fixture.root, fixture.review_path)[0]


@pytest.mark.parametrize("role_without_method", ["primary", "skeptic"])
def test_opt_in_requires_each_independent_assessment(fixture, role_without_method):
    def omit(role, report):
        if role == role_without_method:
            report["assessments"][0]["dimensions"].pop()

    seal_method_fixture(fixture, alter=omit)
    with pytest.raises(ValueError, match="must bind MappingReview"):
        binding.export_candidate(fixture.root, fixture.review_path, fixture.output)
    assert not fixture.output.exists()


@pytest.mark.parametrize(
    "attack",
    ["subject_id", "object_id", "predicate_id", "mapping_justification", "activity", "duplicate"],
)
def test_method_attestation_cannot_change_pair_or_activity(fixture, attack):
    def corrupt(role, report):
        if role != "skeptic":
            return
        dimension = report["assessments"][0]["dimensions"][-1]
        if attack == "duplicate":
            report["assessments"][0]["dimensions"].append(copy.deepcopy(dimension))
        else:
            value = json.loads(dimension["value"])
            value[attack] = "different"
            dimension["value"] = json.dumps(value, sort_keys=True, separators=(",", ":"))

    if attack == "duplicate":
        with pytest.raises(fixture.native.ReviewError, match="dimension names contains duplicates"):
            seal_method_fixture(fixture, alter=corrupt)
        return
    seal_method_fixture(fixture, alter=corrupt)
    with pytest.raises(ValueError, match="must bind MappingReview"):
        binding.expected_products(fixture.root, fixture.review_path)


@pytest.mark.parametrize(
    "attack", ["empty", "unlinked", "context", "refutes", "unhashed", "record"]
)
def test_method_requires_its_own_captured_support(fixture, attack):
    def corrupt(role, report):
        if role != "primary":
            return
        assessment = report["assessments"][0]
        evidence = report["evidence"][-1]
        if attack == "empty":
            assessment["dimensions"][-1]["evidence_ids"] = []
        elif attack == "unlinked":
            assessment["evidence_ids"].remove("method")
        elif attack in {"context", "refutes"}:
            evidence["support"] = "context_only" if attack == "context" else "refutes"
        elif attack == "unhashed":
            del evidence["snapshot_sha256"]
        else:
            evidence["kind"] = "record_content"

    seal_method_fixture(fixture, alter=corrupt)
    with pytest.raises(ValueError, match="captured supporting method evidence"):
        binding.expected_products(fixture.root, fixture.review_path)


@pytest.mark.parametrize("attack", ["v1", "manual", "unknown", "ownerless"])
def test_method_request_requires_v2_supported_activity_and_owner(fixture, attack):
    request_mapping_review(fixture)
    if attack == "v1":
        fixture.review.update(schema_version=1, capability=binding.CAPABILITY)
    elif attack == "ownerless":
        fixture.review["cases"][0]["owner_record"] = None
    else:
        fixture.review["cases"][0]["mapping_justification"] = (
            "semapv:ManualMappingCuration" if attack == "manual" else "semapv:UnspecifiedMatching"
        )
    fixture.save()
    with pytest.raises(ValueError, match="explicit source method requires v2"):
        binding.inspect_candidates(fixture.root, fixture.review_path)


def test_review_activity_does_not_clear_withheld_identity(fixture):
    fixture.review["cases"][0]["holds"] = ["Synthetic unresolved identity condition"]
    seal_method_fixture(fixture, withheld={1})
    products, manifest = binding.expected_products(fixture.root, fixture.review_path)
    cases = json.loads(products["source-decisions.json"])
    assert cases[0]["disposition"] == "WITHHOLD"
    assert cases[0]["binding"]["mapping_justification"] == "semapv:MappingReview"
    assert cases[0]["payload"]["holds"] == ["Synthetic unresolved identity condition"]
    assert manifest["counts"]["supported"] == 3
    assert manifest["counts"]["withheld"] == 1
