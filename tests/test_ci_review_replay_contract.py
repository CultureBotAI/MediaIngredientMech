"""Clean workflow producers must satisfy committed review prerequisites."""

import json
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from tests.test_record_review_contract import reviews as reviews
from tests.test_record_review_contract import sample as sample

ROOT = Path(__file__).resolve().parents[1]


def workflow_commands(workflow, job, module):
    steps = yaml.safe_load((ROOT / workflow).read_text())["jobs"][job]["steps"]
    result = []
    for step in steps:
        # Workflow shell continuation lines belong to the same native command.
        script = step.get("run", "").replace("\\\n", "")
        for line in script.splitlines():
            if "-m " + module + " " in line:
                result.append(shlex.split(line))
    return result


def test_committed_semantic_review_uses_workflow_full_graph():
    workflow = ".github/workflows/qc-supported-kgx.yaml"
    producers = workflow_commands(workflow, "supported-graph", "mediaingredientmech.export.kgx")
    assert len(producers) == 1
    producer = producers[0]
    bundle = producer[producer.index("--output") + 1]
    consumers = workflow_commands(
        workflow, "supported-graph", "mediaingredientmech.export.supported_kgx"
    )
    assert consumers
    for command in consumers:
        report_path = command[command.index("--report") + 1]
        report = json.loads((ROOT / report_path).read_text())
        assert report["bundle"] == bundle, "Committed review binds a graph absent from clean CI"
        assert bundle + "/manifest.json" in report["inputs"]


def test_reviewed_sssom_checkout_retains_native_review_history():
    workflow = yaml.safe_load((ROOT / ".github/workflows/qc-reviewed-sssom.yaml").read_text())
    checkouts = [
        step
        for step in workflow["jobs"]["reviewed-sssom"]["steps"]
        if step.get("uses", "").startswith("actions/checkout@")
    ]
    assert len(checkouts) == 1
    assert str(checkouts[0].get("with", {}).get("fetch-depth")) == "0"


def test_successor_ci_replays_december_and_validates_candidate_artifacts():
    workflow = ".github/workflows/qc-reviewed-sssom.yaml"
    job = "reviewed-sssom"
    steps = yaml.safe_load((ROOT / workflow).read_text())["jobs"][job]["steps"]
    runs = [step.get("run", "") for step in steps]
    acquisition = (
        "scripts/fetch_native_proof_history.py --manifest conf/frozen-release-proof-history.json"
    )
    acquire = next(i for i, run in enumerate(runs) if acquisition in run)
    # Even --help imports the native history helper in the workflow's script mode.
    acquire_command = shlex.split(runs[acquire])
    acquisition_script = acquire_command[acquire_command.index("python") + 1]
    subprocess.run(
        [sys.executable, acquisition_script, "--help"], cwd=ROOT, check=True, capture_output=True
    )
    frozen = workflow_commands(workflow, job, "mediaingredientmech.validation.frozen_release_proof")
    historical = "reports/stable_ids_1265_20261108"
    assert len(frozen) == 2
    assert frozen[0][frozen[0].index("--review") + 1] == historical + "/mapping-review.json"
    for command in frozen:
        assert (
            command[command.index("--companion-review") + 1]
            == historical + "/companion-review.json"
        )
    assert (
        frozen[1][frozen[1].index("--export-companion") + 1]
        == "output/mim-historical-ingredient-proof"
    )
    assert all(
        i > acquire for i, run in enumerate(runs) if "validation.frozen_release_proof" in run
    )

    mapping = "reports/successor_sssom_20261208/mapping-review.json"
    for module, output in [
        ("reviewed_sssom_release", "output/mim-reviewed-sssom"),
        ("sssom_release_package", "output/mim-reviewed-sssom-package"),
    ]:
        produce, validate = workflow_commands(workflow, job, "mediaingredientmech.export." + module)
        assert produce[produce.index("--review") + 1] == mapping
        assert produce[produce.index("--output") + 1] == output
        assert "--validate-only" not in produce
        assert validate == [*produce, "--validate-only"]
    assert any(
        "scripts/validate_reviewed_sssom_schema.py output/mim-reviewed-sssom" in r for r in runs
    )
    uploads = [s["with"] for s in steps if s.get("uses", "").startswith("actions/upload-artifact@")]
    expected = {
        "mim-reviewed-sssom",
        "mim-reviewed-sssom-package",
        "mim-reviewed-ingredient-bundle",
        "mim-historical-ingredient-proof",
    }
    assert {upload["name"] for upload in uploads} == expected
    for upload in uploads:
        assert upload["path"] == "output/" + upload["name"] + "/"
        assert upload["if-no-files-found"] == "error"


def test_native_review_refuses_shallow_missing_base_then_accepts_fetched_base(
    reviews, sample, tmp_path
):
    repository, record = sample

    def git(root, *args):
        return subprocess.check_output(["git", "-C", str(root), *args]).decode().strip()

    path = reviews.save_review(repository, record)
    relative = str(path.relative_to(repository))
    durable_base = record["source"]["git_revision"]
    git(repository, "add", ".")
    git(repository, "commit", "-qm", "Preserve synthetic native review above its durable base")
    head = git(repository, "rev-parse", "HEAD")
    clone = tmp_path / "depth-one"
    subprocess.run(
        ["git", "clone", "--quiet", "--depth", "1", repository.as_uri(), str(clone)],
        check=True,
        capture_output=True,
    )
    assert git(clone, "rev-parse", "--is-shallow-repository") == "true"
    missing = subprocess.run(
        ["git", "-C", str(clone), "cat-file", "-e", durable_base + "^{commit}"],
        capture_output=True,
    )
    assert missing.returncode != 0
    assert reviews.source_provenance(clone, record)["status"] == "unverified"
    with pytest.raises(reviews.ReviewError, match="source provenance unverified"):
        reviews.read_review(clone, relative)
    before = {
        name: (clone / name).read_bytes()
        for name in ("record.yaml", relative, str(Path(relative).with_name("review.md")))
    }
    git(clone, "fetch", "--quiet", "--depth", "1", repository.as_uri(), durable_base)
    assert git(clone, "rev-parse", "HEAD") == head
    assert reviews.source_provenance(clone, record)["status"] == "working_tree_attestation"
    assert reviews.read_review(clone, relative) == record
    assert all((clone / name).read_bytes() == data for name, data in before.items())
