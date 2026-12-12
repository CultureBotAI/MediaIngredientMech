"""Original-position source inspection never substitutes for full native admission."""

import json
import subprocess
import sys
from copy import deepcopy

import pytest

from mediaingredientmech.export import source_bindings as binding
from tests.culturemech_replay_fixture import fingerprint, make_package, write_json
from tests.test_source_bindings import ROOT, Fixture


def selected_request(review, positions):
    request = deepcopy(review)
    full = request.pop("cases")
    request["inspection_cases"] = [
        {
            "source_position": position,
            "source_id": f"SOURCE:{position}",
            "owner_record": full[position - 1]["owner_record"],
            "holds": full[position - 1]["holds"],
        }
        for position in positions
    ]
    return request


def test_native_targets_and_coordinates_match_full_inspection_with_the_same_inputs(tmp_path):
    current = Fixture(tmp_path)
    package = make_package(current.root)
    current.review["culturemech_intake_replay"] = package["reference"]
    current.review["inputs"] = {
        "primary-source.txt": fingerprint(tmp_path / "primary-source.txt")["sha256"]
    }
    for case in current.review["cases"]:
        case.update(primary=None, skeptic=None)
    current.review["cases"][3].update(
        owner_record=None, holds=["Synthetic unresolved source identity"]
    )
    current.save()
    full = binding.inspect_candidates(current.root, current.review_path)
    sparse = selected_request(current.review, [2, 4])
    path = tmp_path / "selected.json"
    write_json(path, sparse)
    inspected = binding.inspect_selected_candidates(tmp_path, path)
    assert inspected["status"] == "selected_inspection_only"
    assert inspected["scope"] == {
        "source_entities": 4,
        "source_occurrences": 5,
        "selected_cases": 2,
    }
    assert inspected["inputs"] == full["inputs"]
    for key in ("targets", "payloads"):
        assert inspected[key] == [full[key][1], full[key][3]]
    assert [r["position"] for r in inspected["payloads"][0]["occurrences"]] == [2, 3]
    assert inspected["payloads"][1]["owner_record"] is None
    # A later complete review may require new evidence for both reviewers.
    late = tmp_path / "late-evidence.txt"
    late.write_text("Synthetic additional evidence for a different proposed case.\n")
    current.review["inputs"][late.name] = fingerprint(late)["sha256"]
    current.save()
    later = binding.inspect_candidates(tmp_path, current.review_path)
    assert later["targets"][1] == inspected["targets"][0]
    assert later["inputs"][late.name] == fingerprint(late)["sha256"]
    assert late.name not in inspected["inputs"]
    # Full-table hashes protect unselected bytes as well.
    with (tmp_path / "nodes.tsv").open("a") as stream:
        stream.write("SOURCE:5\tother\tother\n")
    with pytest.raises(ValueError, match="stale input"):
        binding.inspect_selected_candidates(tmp_path, path)


def test_cli_inspection_cannot_export_or_validate_partial_cases(tmp_path):
    current = Fixture(tmp_path)
    binding.export_candidate(tmp_path, current.review_path, current.output)
    products = {path.name: fingerprint(path) for path in current.output.iterdir()}
    sparse_path = tmp_path / "selected.json"
    write_json(sparse_path, selected_request(current.review, [2]))
    command = [
        sys.executable,
        "-B",
        "-m",
        "mediaingredientmech.export.source_bindings",
        "--root",
        str(tmp_path),
        "--review",
        str(sparse_path),
    ]
    inspection = subprocess.run(
        [*command, "--inspect-selected"], cwd=ROOT, capture_output=True, check=True, text=True
    )
    assert json.loads(inspection.stdout)["targets"][0]["target_id"] == "source-2"
    for flags in (
        ["--output", str(tmp_path / "forbidden")],
        ["--validate-only", "--output", str(current.output)],
    ):
        failure = subprocess.run([*command, *flags], cwd=ROOT, capture_output=True, text=True)
        assert failure.returncode != 0 and "unexpected/missing fields" in failure.stderr
    assert not (tmp_path / "forbidden").exists()
    assert {path.name: fingerprint(path) for path in current.output.iterdir()} == products

    incomplete = deepcopy(current.review)
    incomplete["cases"] = incomplete["cases"][1:2]
    write_json(sparse_path, incomplete)
    with pytest.raises(ValueError, match="cases must cover every source row"):
        binding.export_candidate(tmp_path, sparse_path, tmp_path / "forbidden")
    with pytest.raises(ValueError, match="cases must cover every source row"):
        binding.validate_candidate(tmp_path, sparse_path, current.output)


def test_selected_inspection_refuses_ambiguous_positions_and_report_fields(tmp_path):
    current = Fixture(tmp_path)
    sparse = selected_request(current.review, [2, 4])
    cases = sparse["inspection_cases"]
    for invalid in (
        [],
        [cases[1], cases[0]],
        [cases[0], cases[0]],
        [dict(cases[0], source_position=True)],
        [dict(cases[0], source_position=0)],
        [dict(cases[0], source_position=5)],
        [dict(cases[0], source_id="SOURCE:1")],
        [dict(cases[0], primary=None)],
        [dict(cases[0], owner_record="unknown.yaml")],
    ):
        write_json(current.review_path, dict(sparse, inspection_cases=invalid))
        with pytest.raises(ValueError):
            binding.inspect_selected_candidates(tmp_path, current.review_path)
