"""Local v7 preflight tests. No registered preparation, acceptance or application."""

import json
import os
import resource
import sys
from contextlib import contextmanager
from pathlib import Path
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import checked_preparation as prep
from mediaingredientmech.curate import curation_successor as public_native
from mediaingredientmech.curate import review_metrics
from mediaingredientmech.curate.review_metrics import Measurements


@pytest.fixture(scope="module")
def captured():
    public_native._CAPTURE.verify()
    yield public_native
    public_native._CAPTURE.verify()


def fake_limits(monkeypatch, soft, hard):
    limits = [(soft, hard)]
    monkeypatch.setattr(resource, "getrlimit", lambda kind: limits[-1])
    monkeypatch.setattr(resource, "setrlimit", lambda kind, value: limits.append(value))
    return limits


def test_prior_failure_and_restore(monkeypatch):
    limits = fake_limits(monkeypatch, 256, 32000)
    with pytest.raises(RuntimeError):
        with prep._limit(9990) as limit:
            assert limits[-1] == (limit, 32000) and limit == 16384
            raise RuntimeError
    assert limits[-1] == (256, 32000)


@pytest.mark.parametrize("initial", [32768, resource.RLIM_INFINITY])
def test_never_lower_high_limit(monkeypatch, initial):
    limits = fake_limits(monkeypatch, initial, resource.RLIM_INFINITY)
    with prep._limit(9990) as limit:
        assert limit == initial
    assert len(limits) == 1


def test_low_hard_limit_fails_before_io(monkeypatch):
    limits = fake_limits(monkeypatch, 256, 1024)
    with pytest.raises(ValueError, match="hard limit"):
        with prep._limit(9990):
            pytest.fail("entered preparation")
    assert len(limits) == 1


def test_soft_limit_must_be_effective(monkeypatch):
    fake_limits(monkeypatch, 256, 65536)
    monkeypatch.setattr(resource, "setrlimit", lambda kind, value: None)
    with pytest.raises(ValueError, match="not in effect"):
        with prep._limit(9990):
            pytest.fail("entered preparation")


@pytest.fixture
def files(tmp_path, captured):
    root = tmp_path.resolve()
    native = captured
    states = {"absent": None}
    for name in ("left", "right"):
        raw = (name + "\n").encode()
        (root / name).write_bytes(raw)
        states[name] = native.native().sha(raw)
    folder = root / "evidence"
    folder.mkdir(mode=0o700)
    return native, root, folder, states, 16384, Measurements()


def test_native_reserve_readback(files):
    native, root, folder, states, limit, metrics = files
    result = prep._reserve(*files)
    assert result["backups"] == 2 and result["total_bytes"] == 11
    assert json.loads((folder / "reservation.json").read_bytes()) == {
        k: v for k, v in result.items() if k != "space"
    }
    for i, name in enumerate(result["order"]):
        assert (folder / f"before-{i:05d}.bin").read_bytes() == (root / name).read_bytes()
    assert not (root / "absent").exists()
    assert metrics.totals["backup_verify"]["calls"] == 1
    assert all(m["peak_rss_bytes"] > 0 and m["wall_ns"] > 0 for m in metrics.totals.values())


@pytest.mark.parametrize("fault", ["existing", "hash", "absent", "link", "fsync", "replaced"])
def test_preflight_failure_keeps_sources(files, fault, monkeypatch):
    native, root, folder, states, _, metrics = files
    occupied = folder / "before-00001.bin"
    if fault == "existing":
        occupied.write_bytes(b"sentinel")
    if fault == "hash":
        states["right"] = "0" * 64
    if fault == "absent":
        (root / "absent").touch()
    if fault == "link":
        (root / "absent").symlink_to("missing")
    if fault == "fsync":

        def full(fd):
            raise OSError("disk full")

        monkeypatch.setattr(os, "fsync", full)
    if fault == "replaced":
        original = native.check_reserved

        def disturb(handle, path):
            if path == occupied:
                path.rename(path.with_suffix(".retained"))
                path.write_bytes(b"new")
            original(handle, path)

        monkeypatch.setattr(native, "check_reserved", disturb)
    with pytest.raises((ValueError, OSError)):
        prep._reserve(*files)
    assert (root / "left").read_bytes() == b"left\n" and (root / "right").read_bytes() == b"right\n"
    if fault == "existing":
        assert occupied.read_bytes() == b"sentinel"
    assert any(m["failed"] for m in metrics.totals.values())


@pytest.mark.skipif(not hasattr(sys, "monitoring"), reason="registered CPython 3.13 runtime")
def test_stage_hooks_restore_on_success_and_exception(captured):
    native = captured
    assert len(prep._stages(native)) == 9

    def outer(fail):
        return inner(fail)

    def inner(fail):
        if fail:
            raise RuntimeError
        return 4

    metrics = Measurements()
    hooks = {"outer": outer, "inner": inner}
    slots = [sys.monitoring.get_tool(i) for i in (3, 4)]
    with prep._observe(hooks, metrics):
        assert outer(False) == 4
    with pytest.raises(RuntimeError):
        with prep._observe(hooks, metrics):
            outer(True)
    assert [sys.monitoring.get_tool(i) for i in (3, 4)] == slots
    outer(False)
    for row in metrics.totals.values():
        assert row["failed"] == 1 and row["calls"] == 2


def test_journal_survives_interruption(tmp_path):
    path = tmp_path / "progress.jsonl"
    metrics = prep._Journal()
    with path.open("x") as stream:
        metrics.stream = stream
        with pytest.raises(KeyboardInterrupt):
            with metrics.stage("preflight"):
                assert json.loads(path.read_bytes())["event"] == "started"
                raise KeyboardInterrupt
    events = [json.loads(line) for line in path.read_text().splitlines()]
    assert [event["event"] for event in events] == ["started", "failed"]
    assert events[1]["totals"]["failed"] == 1
    assert events[1]["totals"]["wall_ns"] > 0


@pytest.mark.parametrize("platform,expected", [("linux", 3072), ("darwin", 3)])
def test_rss_is_in_bytes(platform, expected, monkeypatch):
    monkeypatch.setattr(review_metrics, "sys", SimpleNamespace(platform=platform))
    monkeypatch.setattr(resource, "getrusage", lambda who: SimpleNamespace(ru_maxrss=3))
    assert review_metrics.peak_bytes() == expected


def test_probe_cli_rejects_a_provisional_pilot(tmp_path, monkeypatch):
    import importlib

    base = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(base / "scripts/adhoc"))
    monkeypatch.chdir(base)
    helper = importlib.import_module("mim_backup_probe")
    root, out = tmp_path.resolve() / "source", tmp_path.resolve() / "results"
    root.mkdir()
    out.mkdir()
    request = root / "request.json"
    request.write_bytes(b"{}\n")
    api = public_native.native()
    pin = api.sha(request.read_bytes())
    monkeypatch.setattr(prep, "REQUEST_SHA", pin)
    monkeypatch.setattr(prep, "_states", lambda request: {"request.json": pin})
    monkeypatch.setattr(prep.shutil, "disk_usage", lambda p: SimpleNamespace(free=64 * 1024**3))
    monkeypatch.setenv("MIM_V7_SOURCE", str(root))
    monkeypatch.setenv("MIM_CACHE_RUN", str(out))
    monkeypatch.setenv("MIM_V7_PREFLIGHT_REQUEST", str(request))
    helper.run("pilot", "test")
    path = out / "testpilot/verified.json"
    pilot = json.loads(path.read_bytes())
    assert pilot.pop("verified") is True
    assert pilot["result"]["reservation_only"] is True
    path.write_text(json.dumps(pilot))
    with pytest.raises(ValueError, match="incomplete pilot"):
        helper.run("all", "test")
    assert not (out / "testall").exists()


@pytest.mark.skipif(not hasattr(sys, "monitoring"), reason="requires CPython monitoring")
def test_caught_exception_ends_inner_measurement():
    def inner():
        raise LookupError("expected")

    def outer():
        try:
            inner()
        except LookupError:
            return 7

    slots = [sys.monitoring.get_tool(i) for i in (3, 4)]
    metrics = Measurements()
    with prep._observe({"outer": outer, "inner": inner}, metrics):
        assert outer() == 7
        assert metrics.totals["inner"]["failed"] == 1
    assert metrics.totals["outer"]["failed"] == 0
    assert [sys.monitoring.get_tool(i) for i in (3, 4)] == slots


def test_post_write_reservation_failure_invalidates_receipt(files, monkeypatch):
    native, _, folder, *_ = files
    receipt = folder / "reservation.json"
    original = native.check_reserved

    def fail_after_write(handle, path):
        original(handle, path)
        if path == receipt and path.stat().st_size:
            raise ValueError("late check")

    monkeypatch.setattr(native, "check_reserved", fail_after_write)
    with pytest.raises(ValueError, match="late check"):
        prep._reserve(*files)
    assert receipt.read_bytes() == b""


@pytest.mark.parametrize("target", ["source", "backup", "absent", "receipt", "journal"])
@pytest.mark.parametrize("during_write", [False, True])
def test_final_check_rejects_late_changes(tmp_path, captured, target, during_write, monkeypatch):
    root = tmp_path.resolve() / "inventory"
    root.mkdir()
    folder = root.parent / "probe"
    record = root / "record"
    record.write_bytes(b"sample")
    states = {"record": captured.native().sha(b"sample"), "absent": None}
    probe, _ = prep.preflight(captured, root, folder, states, floor_bytes=0)
    probe.check()
    marker = folder / "verified.json"

    def change():
        if target == "absent":
            (root / "absent").touch()
            return
        path = {
            "source": record,
            "backup": folder / "before-00000.bin",
            "receipt": folder / "reservation.json",
            "journal": folder / "progress.jsonl",
        }[target]
        kept = path.with_suffix(".retained")
        path.rename(kept)
        path.write_bytes(kept.read_bytes())

    if during_write:
        original = captured.check_reserved

        def disturb(handle, path):
            original(handle, path)
            if path == marker and path.stat().st_size:
                assert json.loads(path.read_bytes())["verified"] is True
                change()
                monkeypatch.setattr(captured, "check_reserved", original)

        monkeypatch.setattr(captured, "check_reserved", disturb)
    else:
        change()
    with pytest.raises(ValueError, match="identity changed|absent target appeared"):
        probe.finish({"count": 1})
    if during_write:
        assert marker.read_bytes() == b""
    else:
        assert not marker.exists()


def test_synthetic_inventory_collision():
    req = {
        "capability": prep.CAPABILITY,
        "target_inventory": {prep.OLD: "value"},
        "target_inputs": {prep.OLD: "value"},
        "predecessor": {"publication_beforeimages": {}},
    }
    with pytest.raises(ValueError, match="overlapping"):
        prep._states(req)
    req["target_inputs"] = {prep.NEW: "value"}
    with pytest.raises(ValueError, match="move collision"):
        prep._states(req)
    req["target_inputs"] = {}
    with pytest.raises(ValueError, match="inventory"):
        prep._states(req)


def test_private_pinned_inventory(captured):
    path = os.getenv("MIM_V7_PREFLIGHT_REQUEST")
    if not path:
        pytest.skip("original v7 request not supplied")
    native = captured
    api = native.native()
    raw = Path(path).read_bytes()
    assert api.sha(raw) == prep.REQUEST_SHA
    states = prep._states(api.document(raw))
    assert len(states) == 9990 and sum(v is not None for v in states.values()) == 9987
    assert states[prep.NEW] is None and states[prep.OLD]
    assert states[prep.MARKER] == prep.MARKER_SHA


@pytest.mark.parametrize("when", ["during", "after", "late_source", "late_absence"])
def test_recheck_late_substitution(files, monkeypatch, when):
    native, root, folder, *_ = files
    first = folder / "before-00000.bin"

    def replace(path):
        path.rename(path.with_suffix(".retained"))
        path.write_bytes(path.with_suffix(".retained").read_bytes())

    original = native.check_reserved

    def disturb(handle, path):
        if (
            when == "during"
            and path.name == "before-00001.bin"
            and not first.with_suffix(".retained").exists()
        ):
            replace(first)
        original(handle, path)

    reserve = native.reserve_receipt_outputs

    @contextmanager
    def close_then_change(*args, **kwargs):
        with reserve(*args, **kwargs) as handles:
            yield handles
        if when == "after":
            replace(first)
        elif when == "late_source":
            replace(root / "left")
        elif when == "late_absence":
            (root / "absent").touch()

    monkeypatch.setattr(native, "check_reserved", disturb)
    monkeypatch.setattr(native, "reserve_receipt_outputs", close_then_change)
    with pytest.raises(ValueError):
        prep._reserve(*files)


@pytest.mark.parametrize("fault", ["ok", "space", "swap", "summary", "after", "limit"])
def test_preflight_has_no_writer_path(tmp_path, captured, monkeypatch, fault):
    native = captured

    def forbidden(*args, **kwargs):
        pytest.fail("an offline preflight must never enter candidate preparation")

    monkeypatch.setattr(native, "prepare", forbidden)
    root = tmp_path.resolve() / "inventory"
    root.mkdir()
    folder = root.parent / "probe"
    (root / "record").write_bytes(b"sample")
    states = {"record": native.native().sha(b"sample")}
    original = prep._reserve

    def after(*args, **kwargs):
        result = original(*args, **kwargs)
        if fault == "after":
            raise ValueError("post-reservation verification failed")
        if fault == "summary":
            (folder / "stages.json").write_bytes(b"sentinel")
        if fault == "swap":
            folder.rename(folder.with_suffix(".retained"))
            folder.mkdir()
        return result

    monkeypatch.setattr(prep, "_reserve", after)
    if fault == "space":
        monkeypatch.setattr(prep.shutil, "disk_usage", lambda path: SimpleNamespace(free=4096))
    if fault == "limit":
        fake_limits(monkeypatch, 256, 1024)
    if fault == "ok":
        tree, result = prep.preflight(native, root, folder, states, floor_bytes=1024)
        tree.check()
        assert result["space"]["required_bytes"] >= 1024 + 8192 + prep.RECEIPT_BYTES
        assert (folder / "stages.json").stat().st_size > 0
    else:
        with pytest.raises((OSError, ValueError)):
            prep.preflight(native, root, folder, states, floor_bytes=1024)
    assert not list(root.parent.rglob("manifest.json"))
    assert not (folder / "verified.json").exists()
    if fault == "swap":
        assert not list(folder.iterdir())
    if fault == "summary":
        assert (folder / "stages.json").read_bytes() == b"sentinel"
