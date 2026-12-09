import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
from stage_december_correction_inputs import stage_evidence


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
