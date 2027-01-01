"""RA4: execute the immutable checker and retain interrupted captures safely."""

import subprocess
from pathlib import Path

import pytest

from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.validation import frozen_release_proof as proof

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_capture_ignores_replaced_version_blob(tmp_path, monkeypatch):
    monkeypatch.delenv("GIT_NO_REPLACE_OBJECTS", raising=False)
    objects = proof.git(ROOT, "rev-parse", "--path-format=absolute", "--git-path", "objects")
    subprocess.run(["git", "init", "--quiet", str(tmp_path)], check=True)
    (tmp_path / ".git/objects/info/alternates").write_bytes(objects)

    def git(*args, data=None):
        return subprocess.check_output(["git", *args], cwd=tmp_path, input=data)

    ref = proof.REVISION + ":.python-version"
    original = git("--no-replace-objects", "show", ref)
    old = git("rev-parse", ref).decode().strip()
    new = git("hash-object", "-w", "--stdin", data=original + b"\n").decode().strip()
    git("replace", old, new)
    assert git("show", ref) == original + b"\n"

    captured = proof.frozen_root(tmp_path)
    assert (captured / ".python-version").read_bytes() == original


def test_frozen_capture_checks_payload_even_if_batch_header_matches(monkeypatch):
    oid = proof.git(ROOT, "rev-parse", proof.REVISION + ":.python-version").strip()
    check_output = subprocess.check_output

    def substitute(cmd, **kwargs):
        result = check_output(cmd, **kwargs)
        header = oid + b" blob "
        if "cat-file" in cmd and header in result:
            start = result.index(b"\n", result.index(header)) + 1
            return result[:start] + bytes([result[start] ^ 1]) + result[start + 1 :]
        return result

    monkeypatch.setattr(subprocess, "check_output", substitute)
    with pytest.raises(ValueError, match="historical blob content differs"):
        proof.snapshot_files(ROOT)


def test_working_tree_checker_cannot_replace_saved_checker(monkeypatch):
    def working_checker(*args, **kwargs):
        raise AssertionError("working-tree checker was executed")

    monkeypatch.setattr(native, "load_review", working_checker)
    # An altered working CAS checker must not supply the historical verdict.
    monkeypatch.setattr(native, "_safe_identifiers", lambda row: None)
    loaded = proof.load_frozen_review(ROOT)
    assert len(loaded["rows"]) == 3014
    assert loaded["frozen_checker"]["revision"] == proof.REVISION
    assert loaded["frozen_checker"]["src"] == str(proof.frozen_root(ROOT) / "src")
    assert "export/reviewed_sssom.py" in loaded["frozen_checker"]["modules"]


@pytest.fixture
def small_capture(tmp_path, monkeypatch):
    subprocess.run(["git", "init", "--quiet", str(tmp_path)], check=True)
    files = {
        "data/ingredients/unmapped/Probe.yaml": b"mim_id: MIM:0000001\n",
        "data/ingredients/mapped/Other.yaml": b"mim_id: MIM:0000002\n",
        "MAPPING_SEMANTICS.md": b"fixed semantics\n",
        "src/checker.py": b"# fixed\n",
    }
    monkeypatch.setattr(proof, "snapshot_files", lambda root: files)
    return tmp_path, files


def test_interrupted_capture_can_be_retried_without_deletion(small_capture, monkeypatch):
    root, files = small_capture
    original = Path.open
    interrupted = []

    def fail_once(path, mode="r", *args, **kwargs):
        if path.name == "Probe.yaml" and mode == "xb" and not interrupted:
            interrupted.append(path)
            raise OSError("simulated interrupted first capture")
        return original(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", fail_once)
    with pytest.raises((OSError, ValueError)):
        proof.frozen_root(root)
    captured = proof.frozen_root(root)
    assert interrupted and interrupted[0].parent.exists()
    assert not interrupted[0].is_relative_to(captured)
    assert all((captured / name).read_bytes() == raw for name, raw in files.items())


def test_changed_capture_names_preserving_recovery_step(small_capture):
    root, _ = small_capture
    captured = proof.frozen_root(root)
    (captured / "src/checker.py").write_bytes(b"changed checker\n")
    with pytest.raises(ValueError, match="rename.*retry"):
        proof.frozen_root(root)
    assert (captured / "src/checker.py").read_bytes() == b"changed checker\n"


def test_semantics_and_actual_checker_bytes_are_in_git_capture():
    captured = proof.frozen_root(ROOT)
    files = proof.snapshot_files(ROOT)
    assert files["MAPPING_SEMANTICS.md"] == (captured / "MAPPING_SEMANTICS.md").read_bytes()
    assert (
        files["src/mediaingredientmech/export/reviewed_sssom.py"]
        == (captured / "src/mediaingredientmech/export/reviewed_sssom.py").read_bytes()
    )
    for name in ("uv.lock", "pyproject.toml", ".python-version"):
        assert files[name] == (captured / name).read_bytes()


@pytest.mark.parametrize("name", ["extra.py", "nested/injected.py"])
def test_unexpected_saved_source_is_refused(small_capture, name):
    root, _ = small_capture
    captured = proof.frozen_root(root)
    extra = captured / "src" / name
    extra.parent.mkdir(parents=True, exist_ok=True)
    extra.write_text("# not pinned\n")
    with pytest.raises(ValueError, match="source inventory changed"):
        proof.frozen_root(root)
    assert extra.read_text() == "# not pinned\n"


def test_concurrent_first_builds_share_one_capture(small_capture, monkeypatch):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from time import sleep

    root, _ = small_capture
    original = proof._populate
    entered = []
    ready = Barrier(2)

    def populate(*args):
        entered.append(args[1])
        sleep(0.1)
        original(*args)

    def capture():
        ready.wait(timeout=10)
        return proof.frozen_root(root)

    monkeypatch.setattr(proof, "_populate", populate)
    with ThreadPoolExecutor(max_workers=2) as workers:
        futures = [workers.submit(capture) for _ in range(2)]
        results = [f.result(timeout=30) for f in futures]
    assert results[0] == results[1]
    assert len(entered) == 1
    assert not list(results[0].parent.glob("*.building-*"))


def test_retained_companion_import_needs_no_historical_objects(monkeypatch):
    import runpy

    def unavailable(*args, **kwargs):
        raise AssertionError("historical object read during collection")

    monkeypatch.setattr(proof, "frozen_root", unavailable)
    namespace = runpy.run_path(str(ROOT / "tests/test_retained_companion.py"))
    assert "test_real_native_export_and_capability_refusal" in namespace
