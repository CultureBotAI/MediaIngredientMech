"""Coordinate authorization is separate from whole-source identity (#1798)."""

import copy
import json
from pathlib import Path

import pytest
import yaml

from mediaingredientmech.export import reviewed_sssom
from mediaingredientmech.export import source_bindings as binding
from mediaingredientmech.export.sssom_release_package import archive
from tests.test_source_bindings import Fixture, write_json


def pin(f, path):
    return {"path": str(path), "sha256": reviewed_sssom.digest(f.root / path)}


def make_request(f):
    raw, manifest = reviewed_sssom.expected_products(f.root, f.root / "external-review.json")
    manifest["successor_selection"] = {
        "mapping_review": "external-review.json",
        "mapping_review_sha256": manifest["review_sha256"],
    }
    raw["manifest.json"] = json.dumps(manifest).encode()
    raw.update(
        {name: name.encode() for name in ("README.md", "LICENSE-DATA", "subject-id-migration.tsv")}
    )
    raw["SHA256SUMS"] = "".join(
        binding._sha(raw[k]) + "  " + k + "\n" for k in sorted(raw)
    ).encode()
    (f.root / "release.tar.gz").write_bytes(archive(raw))
    solution = {
        "id": 11,
        "name": "Synthetic fixture",
        "recipe": [
            {"compound_id": 4, "as_given": "first"},
            {"compound_id": 4, "as_given": "second"},
        ],
    }
    write_json(f.root / "compounds.json", {"4": {"compound_id": 4, "name": "fixture water"}})
    write_json(f.root / "solutions.json", {"11": solution})
    write_json(f.root / "media.json", {"42": {"solutions": [solution]}})
    owner_path = next(iter(f.records))
    refs = {
        "archive": "release.tar.gz",
        "mapping_review": "external-review.json",
        "canonical": binding.EXTERNAL_SOURCE,
        "owner": owner_path,
        "registry": binding.REGISTRY_PATH,
        "lifecycle": binding.LIFECYCLE_PATH,
        "compounds": "compounds.json",
        "solutions": "solutions.json",
        "media_detailed": "media.json",
    }
    return {
        "schema_version": 1,
        "capability": binding.coordinates.CAPABILITY,
        "source_id": "mediadive.ingredient:4",
        "owner_id": f.records[owner_path]["mim_id"],
        "selected_coordinates": ["mediadive.solution:11#recipe/1"],
        "remainder": "OPEN",
        "sources": {role: pin(f, path) for role, path in refs.items()},
        "primary": None,
        "skeptic": None,
    }


def vote(f, request, role, inspection, template):
    report = copy.deepcopy(template)
    report["review_id"] += "-coordinates"
    target = inspection["targets"][0]
    report["targets"] = [target]
    report["source"] = f.native.inspect_source(f.root, [target], list(inspection["inputs"]))[
        "source"
    ]
    report["scope"].update(population_size=1, reviewed_target_ids=[target["target_id"]])
    report["checks"][0]["target_ids"] = [target["target_id"]]
    report["evidence"][0].update(
        reference="solutions.json", snapshot_sha256=request["sources"]["solutions"]["sha256"]
    )
    assessment = report["assessments"][0]
    report["assessments"] = [assessment]
    assessment.update(assessment_id="disposition", target_ids=[target["target_id"]])
    dim = assessment["dimensions"][0]
    dim["value"] = "listed_source_coordinates"
    assessment["dimensions"].extend(
        [
            {**dim, "name": "source_remainder", "value": "OPEN"},
            {**dim, "name": "external_mapping_effect", "value": "preserve_selected_archive"},
        ]
    )
    path = f.root / "reviews/structured" / report["review_id"] / "review.yaml"
    path.parent.mkdir()
    path.write_text(yaml.safe_dump(json.loads(json.dumps(report)), sort_keys=False))
    path.with_name("review.md").write_text(f.native.render_markdown(report))
    request[role] = {
        **pin(f, path.relative_to(f.root)),
        "markdown_sha256": reviewed_sssom.digest(path.with_name("review.md")),
        "target_id": target["target_id"],
        "assessment_id": "disposition",
    }


def claims_after_replacement(f, name, capability, monkeypatch):
    # The original file contents are authenticated in the native validation loop.
    # A later replacement cannot supply the claims returned to the reader.
    target = f.output / name
    read_bytes = Path.read_bytes
    original = read_bytes(target)
    reads = []

    def replace_after_read(path):
        content = read_bytes(path)
        if path == target:
            reads.append(path)
            target.write_bytes(b"replacement after valid read")
        return content

    with monkeypatch.context() as patch:
        patch.setattr(Path, "read_bytes", replace_after_read)
        claims = binding.consumer_claims(f.root, f.review_path, f.output, capabilities={capability})
    assert reads == [target]
    assert read_bytes(target) != original
    target.write_bytes(original)
    return claims


def test_whole_source_consumer_uses_validated_claims(tmp_path, monkeypatch):
    f = Fixture(tmp_path)
    binding.export_candidate(f.root, f.review_path, f.output)
    claims = claims_after_replacement(f, "source-decisions.json", binding.CAPABILITY, monkeypatch)
    assert len(claims) == 4


def test_coordinate_selection_and_complement_survive_ordinary_export(tmp_path, monkeypatch):
    f = Fixture(tmp_path)
    request = make_request(f)
    write_json(f.review_path, request)
    inspection = binding.inspect_candidates(f.root, f.review_path)
    assert [r["scope"] for r in inspection["payloads"][0]["coverage"]] == ["SELECTED", "OPEN"]
    with pytest.raises(ValueError, match="review"):
        binding.export_candidate(f.root, f.review_path, f.output)
    assert not f.output.exists()
    for role, report in zip(("primary", "skeptic"), f.reports, strict=True):
        vote(f, request, role, inspection, report)
    write_json(f.review_path, request)
    m = binding.export_candidate(f.root, f.review_path, f.output)
    assert m["counts"] == {"source_occurrences": 2, "supported": 1, "withheld": 0, "open": 1}
    assert {p.name for p in f.output.iterdir()} == {
        "manifest.json",
        "producer.json",
        "source-coordinate-coverage.json",
    }
    coverage = json.loads((f.output / "source-coordinate-coverage.json").read_bytes())["coverage"]
    assert [(r["disposition"], r["owner_id"]) for r in coverage] == [
        ("SUPPORTED", request["owner_id"]),
        ("OPEN", None),
    ]
    with pytest.raises(ValueError, match="capability"):
        binding.consumer_claims(f.root, f.review_path, f.output, capabilities={binding.CAPABILITY})
    claims = claims_after_replacement(
        f, "source-coordinate-coverage.json", binding.coordinates.CAPABILITY, monkeypatch
    )
    assert (
        len(claims) == 1
        and claims[0]["coordinate"] == request["selected_coordinates"][0]
        and "predicate_id" not in claims[0]
    )
    request["selected_coordinates"] = ["mediadive.solution:11#recipe/2"]
    write_json(f.review_path, request)
    with pytest.raises(ValueError, match="complete coordinate cohort"):
        binding.validate_candidate(f.root, f.review_path, f.output)


def test_complete_or_drifted_coordinate_inventory_refused(tmp_path):
    f = Fixture(tmp_path)
    request = make_request(f)
    request["selected_coordinates"].append("mediadive.solution:11#recipe/2")
    write_json(f.review_path, request)
    with pytest.raises(ValueError, match="proper subset"):
        binding.inspect_candidates(f.root, f.review_path)
    request["selected_coordinates"].pop()
    raw = json.loads((f.root / "media.json").read_bytes())
    raw["42"]["solutions"][0]["recipe"][1]["as_given"] = "different"
    write_json(f.root / "media.json", raw)
    request["sources"]["media_detailed"] = pin(f, "media.json")
    write_json(f.review_path, request)
    with pytest.raises(ValueError, match="changed source ingredient"):
        binding.inspect_candidates(f.root, f.review_path)
