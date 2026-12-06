"""Reviewed subset export must retain original coordinates and both scientific roles."""

import json
from copy import deepcopy

import pytest

from mediaingredientmech.export import source_bindings as binding
from tests.culturemech_replay_fixture import make_package, write_json
from tests.test_source_bindings import Fixture


@pytest.fixture
def paired(tmp_path):
    current = Fixture(tmp_path)
    current.review["culturemech_intake_replay"] = make_package(tmp_path)["reference"]
    current.review["cases"][3].update(owner_record=None, holds=["No common source owner"])
    current.seal(withheld=(4,))
    request = deepcopy(current.review)
    full = request.pop("cases")
    request["capability"] = binding.SUBSET_CAPABILITY
    request["reviewed_cases"] = [dict(full[i - 1], source_id=f"SOURCE:{i}") for i in (2, 4)]
    return current, request, tmp_path / "reviewed-subset.json"


def test_paired_subset_keeps_original_evidence_and_unreviewed_coverage(paired):
    current, request, path = paired
    inspected = binding.inspect_candidates(current.root, current.review_path)
    write_json(path, request)
    manifest = binding.export_reviewed_subset(current.root, path, current.output)
    assert binding.validate_reviewed_subset(current.root, path, current.output) == manifest
    assert manifest["production_authorized"] is False
    assert manifest["semantic_status"] == "REVIEWED_SUBSET_CANDIDATE_ONLY"
    assert binding.SUBSET_CAPABILITY in manifest["required_capabilities"]
    assert binding.culturemech_replay.CAPABILITY in manifest["required_capabilities"]
    package = json.loads((current.root / request["culturemech_intake_replay"]["path"]).read_bytes())
    proof = manifest["culturemech_intake_replay"]
    assert proof["reviewed_intake"]["sha256"] == package["reviewed_sha256"]
    assert manifest["coverage"] == {
        "source_entities": 4,
        "source_occurrences": 5,
        "reviewed_positions": [2, 4],
        "reviewed_entities": 2,
        "reviewed_occurrences": 3,
        "unreviewed_entities": 2,
        "unreviewed_occurrences": 2,
    }
    assert manifest["counts"] == {
        "source_entities": 2,
        "source_occurrences": 3,
        "supported": 1,
        "withheld": 1,
        "withheld_without_owner": 1,
    }
    decisions = json.loads((current.output / "source-decisions.json").read_bytes())
    assert [case["payload"] for case in decisions] == [inspected["payloads"][i] for i in (1, 3)]
    assert [case["payload_sha256"] for case in decisions] == [
        inspected["targets"][i]["semantic_digest"]["sha256"] for i in (1, 3)
    ]
    assert [case["disposition"] for case in decisions] == ["SUPPORTED", "WITHHOLD"]
    assert decisions[1]["payload"]["owner_record"] is None
    assert (
        len(binding._sssom_rows((current.output / "source-bindings.sssom.tsv").read_bytes())) == 1
    )
    assert not binding._sssom_rows(
        (current.output / "withheld-source-bindings.sssom.tsv").read_bytes()
    )
    for check in (binding.validate_candidate, binding.export_candidate):
        dest = current.output if check == binding.validate_candidate else current.root / "forbidden"
        with pytest.raises(ValueError, match="unexpected/missing fields"):
            check(current.root, path, dest)
    (current.output / "source-decisions.json").write_text("[]\n")
    with pytest.raises(ValueError, match="candidate bytes differ"):
        binding.validate_reviewed_subset(current.root, path, current.output)


def test_subset_refuses_misbound_decisions_and_late_unreviewed_evidence(paired):
    current, request, path = paired
    first, second = request["reviewed_cases"]
    for altered in (
        [first, first],
        [second, first],
        [dict(first, source_position=True)],
        [dict(first, source_id=second["source_id"])],
        [dict(first, skeptic=first["primary"])],
        [dict(first, primary=second["primary"])],
        [dict(first, holds=["later hold"])],
    ):
        write_json(path, dict(request, reviewed_cases=altered))
        with pytest.raises(ValueError):
            binding.export_reviewed_subset(current.root, path, current.output)
        assert not current.output.exists()
    extra = current.root / "late.txt"
    extra.write_text("New evidence was not reviewed by the signed pair.\n")
    request["inputs"][extra.name] = binding._sha(extra.read_bytes())
    write_json(path, request)
    with pytest.raises(ValueError, match="native report omits"):
        binding.export_reviewed_subset(current.root, path, current.output)
