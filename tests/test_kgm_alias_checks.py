"""Independent checks on a staged historical lookup (#2137, #2138, #2139)."""

import mmap
import os
from pathlib import Path

import pytest

from mediaingredientmech.curate import kgm_alias_checks as checks
from mediaingredientmech.curate.publication_guard import FrozenFile

KEY = "kgmicrobe.compound:one"
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def snapshot(tmp_path):
    stage = tmp_path / "stage"
    files = {}
    for name in ("manifest.json", "candidate/data/ingredients/mapped/One.yaml"):
        path = stage / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"original")
        files[name] = FrozenFile.capture(path)
    return stage, files


@pytest.mark.parametrize("extra", ["file", "directory", "link", "broken", "hardlink", "fifo"])
def test_unexpected_members_even_if_hidden(snapshot, tmp_path, extra):
    stage, files = snapshot
    checks.verify_stage(stage, files)
    path = stage / "candidate/.extra"
    if extra == "directory":
        path.mkdir()
    elif extra == "file":
        path.touch()
    elif extra == "link":
        path.symlink_to(tmp_path, target_is_directory=True)
    elif extra == "broken":
        path.symlink_to(tmp_path / "absent")
    elif extra == "hardlink":
        os.link(stage / "manifest.json", tmp_path / "link")
    else:
        os.mkfifo(path)
    with pytest.raises(ValueError):
        checks.verify_stage(stage, files)


@pytest.mark.parametrize("change", ["missing", "same-bytes", "retarget", "edit", "parent"])
def test_expected_member_must_stay_put(snapshot, tmp_path, change):
    stage, files = snapshot
    path = stage / "manifest.json"
    if change == "edit":
        path.write_bytes(b"modified")
    elif change == "parent":
        (stage / "candidate").rename(tmp_path / "moved")
        (stage / "candidate").symlink_to(tmp_path / "moved", target_is_directory=True)
    else:
        path.rename(tmp_path / "moved")
        if change == "same-bytes":
            path.write_bytes(b"original")
        if change == "retarget":
            path.symlink_to(tmp_path / "moved")
    with pytest.raises((OSError, ValueError)):
        checks.verify_stage(stage, files)


def test_errors_and_late_members_fail_closed(snapshot, monkeypatch):
    stage, files = snapshot
    real = os.listdir

    def limited(fd):
        if os.path.samestat(os.fstat(fd), (stage / "candidate").stat()):
            raise PermissionError("enumeration denied")
        return real(fd)

    with monkeypatch.context() as m:
        m.setattr(os, "listdir", limited)
        with pytest.raises(PermissionError):
            checks.verify_stage(stage, files)
    original = FrozenFile.verify

    def mutate(item):
        original(item)
        (stage / ".unexpected").touch()

    monkeypatch.setattr(FrozenFile, "verify", mutate)
    with pytest.raises(ValueError, match="stage contents"):
        checks.verify_stage(stage, files)


@pytest.mark.parametrize("restore_mtime", [False, True])
def test_mixed_versions(tmp_path, monkeypatch, restore_mtime):
    """Neither state matches the frozen pair, even with the original inodes (#2188)."""
    first, last = tmp_path / "manifest.json", tmp_path / "candidate.yaml"
    first.write_bytes(b"AAAA")
    last.write_bytes(b"BBBB")
    files = {p.name: FrozenFile.capture(p) for p in (first, last)}
    last.write_bytes(b"XXXX")
    initial = {p: p.stat() for p in (first, last)}
    original = os.open
    switched = False

    def switch(path, *args, **kwargs):
        nonlocal switched
        if path == last:
            first.write_bytes(b"YYYY")
            last.write_bytes(b"BBBB")
            if restore_mtime:
                for p, info in initial.items():
                    os.utime(p, ns=(info.st_atime_ns, info.st_mtime_ns))
            switched = True
        return original(path, *args, **kwargs)

    monkeypatch.setattr(os, "open", switch)
    with pytest.raises(ValueError, match="changed during verification"):
        checks.verify_stage(tmp_path, files)
    assert switched
    assert all(os.path.samestat(p.stat(), info) for p, info in initial.items())


@pytest.mark.parametrize("mapped", [False, True])
def test_mixed_versions_with_indistinguishable_timestamps(tmp_path, monkeypatch, mapped):
    """Same-tick writes and dirty shared pages must not depend on stat resolution."""
    first, last = tmp_path / "first", tmp_path / "last"
    first.write_bytes(b"AAAA")
    last.write_bytes(b"BBBB")
    files = {p.name: FrozenFile.capture(p) for p in (first, last)}
    last.write_bytes(b"XXXX")
    stable = {p.name: p.stat() for p in (first, last)}
    real_stat, real_open = os.stat, os.open

    def coarse_stat(path, *args, **kwargs):
        if kwargs.get("dir_fd") is not None and path in stable:
            return stable[path]
        return real_stat(path, *args, **kwargs)

    with first.open("r+b") as a, last.open("r+b") as b:
        with mmap.mmap(a.fileno(), 0) as left, mmap.mmap(b.fileno(), 0) as right:
            switched = False

            def switch(path, *args, **kwargs):
                nonlocal switched
                if path == last and not switched:
                    if mapped:
                        left[:] = b"YYYY"
                        right[:] = b"BBBB"
                    else:
                        first.write_bytes(b"YYYY")
                        last.write_bytes(b"BBBB")
                    switched = True
                return real_open(path, *args, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(os, "stat", coarse_stat)
                patch.setattr(os, "open", switch)
                with pytest.raises(ValueError, match="changed during verification"):
                    checks.verify_stage(tmp_path, files)
            assert switched and left[:] == b"YYYY" and right[:] == b"BBBB"


def test_metadata_only_change_after_byte_passes(snapshot, monkeypatch):
    stage, files = snapshot
    original = FrozenFile.verify
    calls = []

    def touch_after_last_read(item):
        original(item)
        calls.append(item)
        if len(calls) == 2 * len(files):
            before = item.path.stat()
            os.utime(item.path, ns=(before.st_atime_ns, before.st_mtime_ns - 10**10))

    monkeypatch.setattr(FrozenFile, "verify", touch_after_last_read)
    with pytest.raises(ValueError, match="Stage changed during verification"):
        checks.verify_stage(stage, files)
    assert calls == [*files.values(), *reversed(files.values())]


def test_only_exact_relative_members(snapshot):
    stage, files = snapshot
    for wrong in ("../manifest.json", "/manifest.json", "candidate//name", "other", "."):
        with pytest.raises(ValueError):
            checks.verify_stage(stage, {wrong: files["manifest.json"]})
    with pytest.raises(ValueError):
        checks.verify_stage(stage, {})


@pytest.mark.parametrize("source,target", [(KEY, "MIM:0000001"), ("MIM:Old", KEY)])
def test_new_key_is_neither_redirect_source_nor_target(source, target):
    raw = f"old_curie\tcurrent_curie\n{source}\t{target}\n".encode()
    with pytest.raises(ValueError, match="competing"):
        checks._check_redirects(raw, {KEY})


@pytest.mark.parametrize("missing", [True, False])
def test_missing_or_modified_table(tmp_path, missing):
    table = tmp_path / checks.REDIRECTS
    if not missing:
        table.parent.mkdir()
        table.write_bytes(b"old_curie\tcurrent_curie\n")
    with pytest.raises((OSError, ValueError)):
        checks.AliasInputs.capture([Path(__file__)], tmp_path)


@pytest.mark.parametrize("which", ["code", "redirects", "runtime"])
def test_change_during_derivation(tmp_path, monkeypatch, which):
    table = tmp_path / checks.REDIRECTS
    table.parent.mkdir()
    table.write_bytes((ROOT / checks.REDIRECTS).read_bytes())
    code = tmp_path / "operator.py"
    code.write_bytes(b"original")
    held = checks.AliasInputs.capture([code], tmp_path)
    held.check_keys({KEY})
    assert held.fingerprint()["redirects"] == {checks.REDIRECTS: checks.REDIRECT_SHA256}
    if which == "runtime":
        monkeypatch.setattr(checks, "_runtime", lambda: ("changed",))
    else:
        (table if which == "redirects" else code).write_bytes(b"changed")
    with pytest.raises(ValueError):
        held.fingerprint()


@pytest.mark.parametrize("phase", ["capture", "fingerprint"])
@pytest.mark.parametrize("change", ["code", "runtime"])
def test_operator_checks_bracket_the_whole_input_set(tmp_path, monkeypatch, phase, change):
    table = tmp_path / checks.REDIRECTS
    table.parent.mkdir()
    raw = (ROOT / checks.REDIRECTS).read_bytes()
    table.write_bytes(raw)
    modules = [tmp_path / "operator.py", tmp_path / "resolver.py"]
    for module in modules:
        module.write_bytes(b"original")
    held = checks.AliasInputs.capture(modules, tmp_path)
    if change == "code":
        table.write_bytes(b"invalid")
    original = os.open
    switched = False
    reads = []
    verify = FrozenFile.verify

    def track(item):
        reads.append(item.path)
        verify(item)

    def switch(path, *args, **kwargs):
        nonlocal switched
        if path == table and not switched:
            switched = True
            if change == "runtime":
                monkeypatch.setattr(checks, "_runtime", lambda: ("different",))
            else:
                modules[0].write_bytes(b"modified")
                table.write_bytes(raw)
        return original(path, *args, **kwargs)

    monkeypatch.setattr(os, "open", switch)
    monkeypatch.setattr(FrozenFile, "verify", track)
    message = "Operator runtime changed" if change == "runtime" else "Captured input changed"
    with pytest.raises(ValueError, match=message):
        if phase == "capture":
            checks.AliasInputs.capture(modules, tmp_path)
        else:
            held.fingerprint()
    assert switched
    forward = [] if phase == "capture" else [*modules, table]
    assert reads == [*forward, table, *reversed(modules)]
