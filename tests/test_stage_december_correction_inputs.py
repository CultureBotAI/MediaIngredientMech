import hashlib
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import stage_december_correction_inputs as staging
from stage_december_correction_inputs import stage_evidence


@pytest.mark.parametrize("change", ["runtime", "publication-only file"])
def test_prospective_fit_refuses_drift_from_the_original_capture(monkeypatch, change):
    source = {"files": {"correction": "one"}, "runtime": {"python": "3.13.2"}}
    release = {
        "files": {"correction": "one", "publication": "two"},
        "runtime": dict(source["runtime"]),
    }
    earlier = {
        "scope": "committed correction and publication operators",
        "operator_revision": staging.VALIDATOR_OPERATOR,
        "source_files": source["files"],
        "publication_files": release["files"],
        "runtime": source["runtime"],
    }
    expected = staging.api.sha((json.dumps(earlier, sort_keys=True, indent=2) + "\n").encode())
    monkeypatch.setattr(staging, "VALIDATOR_CAPTURE", expected)
    staging.check_validator_capture(source, release)
    if change == "runtime":
        for receipt in (source, release):
            receipt["runtime"]["python"] = "3.13.12"
    else:
        release["files"]["publication"] = "changed"
    with pytest.raises(ValueError, match="differ from the reviewed capture"):
        staging.check_validator_capture(source, release)


@pytest.mark.parametrize("incomplete", ["target", "executing"])
def test_prospective_input_operator_checks_both_histories(monkeypatch, incomplete):
    target, executing = Path("target"), Path("executing")
    valid_history = b"expected Git history\n"
    monkeypatch.setattr(staging, "VALIDATOR_HISTORY", staging.api.sha(valid_history))

    def read_git(root, *args):
        if args == ("rev-parse", "--is-shallow-repository"):
            return b"false\n"
        assert args == ("--no-replace-objects", "rev-list", "HEAD")
        return b"short history\n" if root.name == incomplete else valid_history

    monkeypatch.setattr(staging.api, "git", read_git)
    with pytest.raises(ValueError, match="complete Git history in both checkouts"):
        staging.input_operator(target, executing, True)
    assert staging.input_operator(target, executing, False) == staging.OPERATOR


@pytest.fixture
def evidence(tmp_path):
    source, target = tmp_path / "source", tmp_path / "target"
    target.mkdir()
    name = ".temp/original/policy.json"
    path = source / name
    path.parent.mkdir(parents=True)
    path.write_bytes(b"original")
    return source, target, {"path": name, "sha256": hashlib.sha256(b"original").hexdigest()}


def test_retry_preserves_original_file(evidence):
    source, target, ref = evidence
    stage_evidence(target, source, [ref, ref])
    installed = target / ref["path"]
    first = installed.stat()
    stage_evidence(target, source, [ref])
    assert installed.read_bytes() == b"original"
    assert installed.stat().st_ino == first.st_ino


def test_tampered_input_refuses_installation(evidence):
    source, target, ref = evidence
    (source / ref["path"]).write_bytes(b"altered")
    with pytest.raises(ValueError, match="input hash differs"):
        stage_evidence(target, source, [ref])
    assert not (target / ".temp").exists()


def test_conflicting_previous_file_preserved(evidence):
    source, target, ref = evidence
    installed = target / ref["path"]
    installed.parent.mkdir(parents=True)
    installed.write_bytes(b"another source")
    with pytest.raises(ValueError, match="input hash differs"):
        stage_evidence(target, source, [ref])
    assert installed.read_bytes() == b"another source"


def test_parent_alias_refused(evidence):
    source, target, ref = evidence
    (target / ".temp").symlink_to(source / ".temp", target_is_directory=True)
    with pytest.raises(ValueError, match="alias"):
        stage_evidence(target, source, [ref])


def test_later_file_change_invalidates_installed_evidence(evidence):
    source, target, ref = evidence
    verify = stage_evidence(target, source, [ref])
    (target / ref["path"]).write_bytes(b"changed during inventory check")
    with pytest.raises(ValueError, match="changed"):
        verify()


def test_later_addition_invalidates_directory_membership(evidence):
    source, target, ref = evidence
    verify = stage_evidence(target, source, [ref])
    (target / ref["path"]).with_name("unexpected.json").write_bytes(b"extra")
    with pytest.raises(ValueError, match="directory differs"):
        verify()
