"""Required checks must report on every PR and its actual merge queue candidate."""

import os
import re
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR_PIN = (ROOT / "scripts" / ".vendored_canon_ref").read_text().strip()
# #1442: this reviewed producer is independent of the native governance pin.
ADDITIONAL_ASSERTION_PIN = "7070392fcb5e31282499a599f7147b56b96e5aca"
# Job/check names are an external ruleset contract. Renames require coordinated
# settings changes; deriving this list from the workflows would hide a deletion.
REQUIRED_JOBS = {
    "curation-history.yaml": {"history": "history"},
    "instruction-refs.yaml": {"instruction-refs": "instruction-refs"},
    "label-correspondence.yaml": {"id-label-gate": "id-label-gate"},
    "qc-component-partonomy.yaml": {"qc": "qc-component-partonomy"},
    "qc-duplicate-ids.yaml": {"qc": "qc-duplicate-ids"},
    "qc-evidence.yaml": {"qc": "qc-evidence"},
    "qc-flat-coverage.yaml": {"qc": "qc-flat-coverage"},
    "qc-roundtrip.yaml": {"roundtrip": "roundtrip"},
    "qc-sssom.yaml": {"qc": "qc-sssom"},
    "quality.yaml": {"check": "check"},
    "tests.yaml": {"pytest": "pytest"},
    "validate-strict.yaml": {"validate-strict": "validate-strict"},
    "vendored-sync.yaml": {"vendored-sync": "vendored-sync"},
}


def _load(name):
    return yaml.safe_load((ROOT / ".github" / "workflows" / name).read_text())


def _assert_native_adoption_dependency(document, job):
    """#1323/#1442: pytest captures both pinned roles beside its event candidate."""
    steps = job["steps"]
    checkouts = [step for step in steps if step.get("uses", "").startswith("actions/checkout@")]
    assert len(checkouts) == 3, "pytest needs its candidate and exactly two Claw roles"
    dependencies = [step for step in checkouts
                    if step.get("with", {}).get("repository") == "CultureBotAI/culturebotai-claw"]
    assert len(dependencies) == 2, "pytest needs both real Claw source roles"
    native = [step for step in dependencies
              if step["with"].get("path") == ".temp/native-claw"]
    additional = [step for step in dependencies
                  if step["with"].get("path") == ".temp/additional-assertion-claw"]
    assert len(native) == len(additional) == 1, "one checkout per distinct Claw role required"
    dependency, additional = native[0], additional[0]
    candidates = [step for step in checkouts
                  if step.get("with", {}).get("repository") in (None, "${{ github.repository }}")]
    assert len(candidates) == 1, "one event-bound MIM candidate required"
    candidate = candidates[0]
    assert candidate.get("with", {}).get("path") in (None, "."), "keep the candidate at the job root"
    assert candidate.get("with", {}).get("fetch-depth") == 0, "retain the full candidate history"
    options = dependency["with"]
    assert re.fullmatch(r"[0-9a-f]{40}", VALIDATOR_PIN)
    assert options.get("ref") == "${{ steps.native-claw-pin.outputs.ref }}", "native source must read the existing pin"
    assert options.get("path") == ".temp/native-claw", "native source must be isolated and ignored"
    assert options.get("persist-credentials") is False
    additional_options = additional["with"]
    assert additional_options.get("ref") == ADDITIONAL_ASSERTION_PIN, "additional source must use its reviewed revision"
    assert additional_options.get("path") == ".temp/additional-assertion-claw", "additional source must stay separate"
    assert additional_options.get("persist-credentials") is False
    readers = [step for step in steps if step.get("id") == "native-claw-pin"]
    runners = [step for step in steps if step.get("name") == "Run pytest"]
    assert len(readers) == len(runners) == 1, "one pin reader and complete pytest invocation required"
    reader, runner = readers[0], runners[0]
    assert steps.index(candidate) < steps.index(reader) < steps.index(dependency) < steps.index(runner)
    assert steps.index(candidate) < steps.index(additional) < steps.index(runner)
    assert reader.get("shell") == "bash"
    assert runner.get("env", {}).get("CLAW_SRC") == "${{ github.workspace }}/.temp/native-claw/src"
    assert runner.get("env", {}).get("MIM_ADDITIONAL_ASSERTION_CLAW_SRC") == "${{ github.workspace }}/.temp/additional-assertion-claw/src"
    assert runner.get("run") == (
        "uv run --with pytest --with pytest-cov --with pytest-xdist==3.8.0 "
        "pytest -n 4 --dist loadfile "
        "-o tmp_path_retention_policy=failed -o tmp_path_retention_count=1"
    ), "retain every native and pure test with file-scoped parallelism"
    coverage = [s for s in steps if s.get("name") == "Enforce maintained-package coverage"]
    assert len(coverage) == 1
    assert coverage[0].get("run") == (
        "uv run --with coverage coverage report --include='src/mediaingredientmech/*' --fail-under=35"
    ), "retain the combined maintained-package coverage floor"
    assert "if" not in coverage[0] and not coverage[0].get("continue-on-error")
    assert "CLAW_SRC" not in document.get("env", {}) and "CLAW_SRC" not in job.get("env", {})
    for scope in (document, job):
        assert "MIM_ADDITIONAL_ASSERTION_CLAW_SRC" not in scope.get("env", {})
        assert "PYTHONPATH" not in scope.get("env", {}), "source capture must not broaden package imports"
    for step in steps:
        if step is not runner:
            assert not (
                {"CLAW_SRC", "MIM_ADDITIONAL_ASSERTION_CLAW_SRC"} & step.get("env", {}).keys()
            ), "source selectors belong only to the complete pytest invocation"
    assert "PYTHONPATH" not in runner.get("env", {}), "source capture must not broaden package imports"
    for step in (candidate, reader, dependency, additional, runner):
        assert "if" not in step and not step.get("continue-on-error"), "native setup and tests cannot silently skip"


def _assert_required_workflow(document, expected_jobs):
    events = document.get("on", document.get(True, {}))
    assert "pull_request" in events, "missing PR trigger"
    assert events["pull_request"] in (None, {}), "required PR checks cannot be filtered"
    assert events.get("merge_group") == {"types": ["checks_requested"]}, "missing queue trigger"
    for job_id, check_name in expected_jobs.items():
        job = document["jobs"][job_id]
        assert job.get("name", job_id) == check_name, "required check renamed"
        assert "if" not in job, "required job cannot skip the candidate"
        assert not job.get("continue-on-error"), "required job must fail on errors"
        if expected_jobs == {"pytest": "pytest"}:
            _assert_native_adoption_dependency(document, job)
        for step in job.get("steps", []):
            if step.get("uses", "").startswith("actions/checkout@"):
                options = step.get("with", {})
                if options.get("repository") == "CultureBotAI/culturebotai-claw":
                    if expected_jobs == {"pytest": "pytest"}:
                        # This distinct layout was checked above. The evidence
                        # validator keeps every original assertion below.
                        continue
                    assert re.fullmatch(r"[0-9a-f]{40}", VALIDATOR_PIN)
                    assert options.get("ref") == "${{ steps.claw-pin.outputs.ref }}", "validator must read the consumer pin"
                    assert options.get("path") == "claw", "validator must be separate"
                    pin_steps = [other for other in job["steps"] if other.get("id") == "claw-pin"]
                    assert len(pin_steps) == 1, "validator needs exactly one pin reader"
                    assert job["steps"].index(pin_steps[0]) < job["steps"].index(step), "read pin before checkout"
                    assert any(
                        other.get("uses", "").startswith("actions/checkout@")
                        and other.get("with") == {"path": "mech", "persist-credentials": False}
                        for other in job["steps"]
                    ), "validator requires the separate event-bound MIM candidate"
                else:
                    assert options.get("repository") in (None, "${{ github.repository }}")
                    assert "ref" not in options, "must check out the event's candidate"
    concurrency = document.get("concurrency")
    if concurrency:
        assert "github.run_id" in concurrency["group"], "queue runs need distinct groups"
        assert concurrency["cancel-in-progress"] == "${{ github.event_name == 'pull_request' }}"


@pytest.mark.parametrize("workflow", REQUIRED_JOBS)
def test_required_workflow_runs_for_pr_and_merge_group(workflow):
    _assert_required_workflow(_load(workflow), REQUIRED_JOBS[workflow])


@pytest.mark.parametrize("defect", ["queue", "paths", "skip", "cancel", "checkout"])
def test_the_guard_rejects_a_broken_workflow(defect):
    name = "vendored-sync.yaml"
    document = _load(name)
    _assert_required_workflow(document, REQUIRED_JOBS[name])  # unmutated control
    broken = deepcopy(document)
    events = broken.get("on", broken.get(True))
    job = broken["jobs"]["vendored-sync"]
    if defect == "queue":
        del events["merge_group"]
    elif defect == "paths":
        events["pull_request"] = {"paths": ["src/**"]}
    elif defect == "skip":
        job["if"] = "github.event_name == 'pull_request'"
    elif defect == "cancel":
        broken["concurrency"]["cancel-in-progress"] = True
    else:
        job["steps"][0]["with"] = {"ref": "main"}
    with pytest.raises(AssertionError):
        _assert_required_workflow(broken, REQUIRED_JOBS[name])


def test_required_job_names_are_unambiguous():
    names = [
        _load(workflow)["jobs"][job_id].get("name", job_id)
        for workflow, jobs in REQUIRED_JOBS.items()
        for job_id in jobs
    ]
    assert len(names) == len(set(names)), "different required workflows report the same check"


@pytest.mark.parametrize("defect", ["unpinned", "mutable", "hardcoded", "overlap", "candidate-ref", "pin-order", "pin-reader"])
def test_evidence_validator_cannot_drift_or_replace_candidate(defect):
    name = "qc-evidence.yaml"
    document = _load(name)
    _assert_required_workflow(document, REQUIRED_JOBS[name])
    broken = deepcopy(document)
    steps = broken["jobs"]["qc"]["steps"]
    candidate, validator = [step for step in steps if step.get("uses", "").startswith("actions/checkout@")]
    if defect == "unpinned":
        del validator["with"]["ref"]
    elif defect == "mutable":
        validator["with"]["ref"] = "main"
    elif defect == "hardcoded":
        validator["with"]["ref"] = VALIDATOR_PIN
    elif defect == "overlap":
        validator["with"]["path"] = candidate["with"]["path"]
    elif defect in {"pin-order", "pin-reader"}:
        reader = next(step for step in steps if step.get("id") == "claw-pin")
        steps.remove(reader)
        if defect == "pin-order":
            steps.append(reader)
    else:
        candidate["with"]["ref"] = "main"
    with pytest.raises(AssertionError):
        _assert_required_workflow(broken, REQUIRED_JOBS[name])


def _run_evidence_pin_reader(root, pin):
    path = root / "mech/scripts/.vendored_canon_ref"
    path.parent.mkdir(parents=True)
    if pin is not None:
        path.write_bytes(pin)
    reader = next(step for step in _load("qc-evidence.yaml")["jobs"]["qc"]["steps"]
                  if step.get("id") == "claw-pin")
    output = root / "github-output"
    result = subprocess.run(
        ["bash", "-c", reader["run"]], cwd=root, capture_output=True, text=True,
        env={**os.environ, "GITHUB_OUTPUT": str(output)}, timeout=15,
    )
    return result, output


def test_evidence_pin_reader_uses_each_actual_consumer_pin(tmp_path):
    for index, pin in enumerate([b"a" * 40 + b"\n", b"b" * 40]):
        result, output = _run_evidence_pin_reader(tmp_path / str(index), pin)
        assert result.returncode == 0, result.stderr
        assert output.read_text() == "ref=" + pin.decode().strip() + "\n"


@pytest.mark.parametrize("pin", [None, b"main\n", b"A" * 40, b"a" * 40 + b"\nother=x"])
def test_evidence_pin_reader_rejects_missing_mutable_or_malformed_pin(tmp_path, pin):
    result, output = _run_evidence_pin_reader(tmp_path, pin)
    assert result.returncode != 0
    assert not output.exists()


@pytest.mark.parametrize("defect", ["dependency", "mutable", "hardcoded", "overlap", "pin-order",
                                  "pin-reader", "source-env", "broad-path", "skip", "test-filter"])
def test_native_adoption_dependency_cannot_drift_or_skip(defect):
    document = _load("tests.yaml")
    _assert_required_workflow(document, REQUIRED_JOBS["tests.yaml"])
    broken = deepcopy(document)
    job = broken["jobs"]["pytest"]
    steps = job["steps"]
    dependency = next(step for step in steps
                      if step.get("with", {}).get("path") == ".temp/native-claw")
    reader = next(step for step in steps if step.get("id") == "native-claw-pin")
    runner = next(step for step in steps if step.get("name") == "Run pytest")
    if defect == "dependency":
        steps.remove(dependency)
    elif defect == "mutable":
        dependency["with"]["ref"] = "main"
    elif defect == "hardcoded":
        dependency["with"]["ref"] = VALIDATOR_PIN
    elif defect == "overlap":
        dependency["with"]["path"] = "."
    elif defect in {"pin-order", "pin-reader"}:
        steps.remove(reader)
        if defect == "pin-order":
            steps.append(reader)
    elif defect == "source-env":
        del runner["env"]["CLAW_SRC"]
    elif defect == "broad-path":
        runner["env"]["PYTHONPATH"] = ".temp/native-claw/src"
    elif defect == "skip":
        dependency["if"] = "false"
    else:
        runner["run"] += " -k 'not stable_id_adoption'"
    with pytest.raises(AssertionError):
        _assert_required_workflow(broken, REQUIRED_JOBS["tests.yaml"])


def test_both_claw_roles_are_identified_independently_of_checkout_order():
    """#1442: the additional producer cannot become the native role by position."""
    document = _load("tests.yaml")
    _assert_required_workflow(document, REQUIRED_JOBS["tests.yaml"])
    reordered = deepcopy(document)
    steps = reordered["jobs"]["pytest"]["steps"]
    native = next(i for i, step in enumerate(steps)
                  if step.get("with", {}).get("path") == ".temp/native-claw")
    additional = next(i for i, step in enumerate(steps)
                      if step.get("with", {}).get("path") == ".temp/additional-assertion-claw")
    steps[native], steps[additional] = steps[additional], steps[native]
    _assert_required_workflow(reordered, REQUIRED_JOBS["tests.yaml"])


@pytest.mark.parametrize("defect", [
    "missing", "duplicate", "extra", "missing-pin", "mutable", "wrong-pin",
    "wrong-repository", "candidate-overlap", "native-overlap", "nested-path",
    "crossed-paths", "crossed-refs", "missing-env", "wrong-env", "crossed-env",
    "global-env", "job-env", "global-pythonpath", "job-pythonpath",
    "other-step-additional-env", "other-step-native-env",
    "credentials", "order", "skip", "ignored-failure",
])
def test_additional_assertion_dependency_cannot_drift_or_skip(defect):
    """#1442: both source roles are required without weakening any original gate."""
    document = _load("tests.yaml")
    _assert_required_workflow(document, REQUIRED_JOBS["tests.yaml"])
    broken = deepcopy(document)
    job = broken["jobs"]["pytest"]
    steps = job["steps"]
    native = next(step for step in steps
                  if step.get("with", {}).get("path") == ".temp/native-claw")
    additional = next(step for step in steps
                      if step.get("with", {}).get("path") == ".temp/additional-assertion-claw")
    runner = next(step for step in steps if step.get("name") == "Run pytest")
    options = additional["with"]
    variable = "MIM_ADDITIONAL_ASSERTION_CLAW_SRC"
    if defect == "missing":
        steps.remove(additional)
    elif defect == "duplicate":
        # Keep exactly three checkouts; cardinality alone must not admit this.
        steps[steps.index(native)] = deepcopy(additional)
    elif defect == "extra":
        extra = deepcopy(additional)
        extra["with"]["path"] = ".temp/extra-claw"
        steps.insert(steps.index(runner), extra)
    elif defect == "missing-pin":
        del options["ref"]
    elif defect == "mutable":
        options["ref"] = "main"
    elif defect == "wrong-pin":
        options["ref"] = "a" * 40
    elif defect == "wrong-repository":
        options["repository"] = "other/culturebotai-claw"
    elif defect == "candidate-overlap":
        options["path"] = "."
    elif defect == "native-overlap":
        options["path"] = native["with"]["path"]
    elif defect == "nested-path":
        options["path"] = native["with"]["path"] + "/additional"
    elif defect == "crossed-paths":
        options["path"], native["with"]["path"] = native["with"]["path"], options["path"]
    elif defect == "crossed-refs":
        options["ref"], native["with"]["ref"] = native["with"]["ref"], options["ref"]
    elif defect == "missing-env":
        del runner["env"][variable]
    elif defect == "wrong-env":
        runner["env"][variable] += "/elsewhere"
    elif defect == "crossed-env":
        runner["env"][variable], runner["env"]["CLAW_SRC"] = (
            runner["env"]["CLAW_SRC"], runner["env"][variable]
        )
    elif defect in {"global-env", "job-env"}:
        scope = broken if defect == "global-env" else job
        scope.setdefault("env", {})[variable] = runner["env"][variable]
    elif defect in {"global-pythonpath", "job-pythonpath"}:
        scope = broken if defect == "global-pythonpath" else job
        scope.setdefault("env", {})["PYTHONPATH"] = ".temp/additional-assertion-claw/src"
    elif defect in {"other-step-additional-env", "other-step-native-env"}:
        name = variable if defect == "other-step-additional-env" else "CLAW_SRC"
        additional.setdefault("env", {})[name] = runner["env"][name]
    elif defect == "credentials":
        options["persist-credentials"] = True
    elif defect == "order":
        steps.remove(additional)
        steps.append(additional)
    elif defect == "skip":
        additional["if"] = "false"
    else:
        assert defect == "ignored-failure"
        additional["continue-on-error"] = True
    with pytest.raises(AssertionError):
        _assert_required_workflow(broken, REQUIRED_JOBS["tests.yaml"])


def _run_native_pin_reader(root, pin, *, symlink=False):
    path = root / "scripts/.vendored_canon_ref"
    path.parent.mkdir(parents=True)
    if symlink:
        target = root / "real-pin"
        target.write_bytes(pin)
        path.symlink_to(target)
    elif pin is not None:
        path.write_bytes(pin)
    reader = next(step for step in _load("tests.yaml")["jobs"]["pytest"]["steps"]
                  if step.get("id") == "native-claw-pin")
    output = root / "github-output"
    result = subprocess.run(
        ["bash", "-c", reader["run"]], cwd=root, capture_output=True, text=True,
        env={**os.environ, "GITHUB_OUTPUT": str(output)}, timeout=15,
    )
    return result, output


def test_native_pin_reader_uses_each_actual_consumer_pin(tmp_path):
    for index, pin in enumerate([b"a" * 40 + b"\n", b"b" * 40]):
        result, output = _run_native_pin_reader(tmp_path / str(index), pin)
        assert result.returncode == 0, result.stderr
        assert output.read_text() == "ref=" + pin.decode().strip() + "\n"


@pytest.mark.parametrize("pin", [None, b"main\n", b"A" * 40, b"a" * 40 + b"\nother=x"])
def test_native_pin_reader_rejects_missing_mutable_or_malformed_pin(tmp_path, pin):
    result, output = _run_native_pin_reader(tmp_path, pin)
    assert result.returncode != 0
    assert not output.exists()


def test_native_pin_reader_refuses_symlink(tmp_path):
    result, output = _run_native_pin_reader(tmp_path, b"a" * 40, symlink=True)
    assert result.returncode != 0
    assert not output.exists()


@pytest.mark.parametrize("defect", ["coverage-floor", "coverage-skip", "serial", "distribution"])
def test_parallel_suite_preserves_complete_coverage_gate(defect):
    document = _load("tests.yaml")
    _assert_required_workflow(document, REQUIRED_JOBS["tests.yaml"])
    steps = document["jobs"]["pytest"]["steps"]
    runner = next(s for s in steps if s.get("name") == "Run pytest")
    coverage = next(s for s in steps if s.get("name") == "Enforce maintained-package coverage")
    if defect == "coverage-floor":
        coverage["run"] = coverage["run"].replace("--fail-under=35", "--fail-under=0")
    elif defect == "coverage-skip":
        coverage["if"] = "false"
    elif defect == "serial":
        runner["run"] = runner["run"].replace("-n 4", "-n 0")
    else:
        runner["run"] = runner["run"].replace("--dist loadfile", "--dist each")
    with pytest.raises(AssertionError):
        _assert_required_workflow(document, REQUIRED_JOBS["tests.yaml"])
