"""Read-only v7 qualification with private backup output.

Stop at the preflight boundary. A native candidate must never become visible
before its own final verification and measurement can complete (#2129).
"""

import json
import os
import resource
import shutil
import sys
import time
from contextlib import contextmanager
from typing import TextIO

from .review_metrics import Measurements, peak_bytes

MIN_FILES = 16384
CAPABILITY = "reviewed-four-owner-correction-after-qualified-intake-v7"
OLD = "data/ingredients/mapped/Levorin.yaml"
NEW = "data/ingredients/unmapped/Levorin.yaml"
# Conservative additional metadata allowance for this frozen inventory. The
# candidate budget separately reserves at least one entire uncompressed set.
RECEIPT_BYTES = 16 * 1024**2
MARKER = "data/curation_successor.json"
REQUEST_SHA = "18619f391d1d0c0c6cfc8847b42a7ba588a3abdc82048a8a6dbb4a954e670b6f"
MARKER_SHA = "2272ae571e3e6f70726227c0f2a28ec240731e24c89ae7955bb823d475ace2c1"


def _check(ok, why):
    if not ok:
        raise ValueError(why)


@contextmanager
def _limit(n):
    """Only change this serial process. Keep higher or unlimited soft limits."""
    original = resource.getrlimit(resource.RLIMIT_NOFILE)
    soft, hard = original
    required = max(MIN_FILES, n + 64)
    _check(hard == resource.RLIM_INFINITY or hard >= required, "file hard limit too low")
    change = soft != resource.RLIM_INFINITY and soft < required
    if change:
        resource.setrlimit(resource.RLIMIT_NOFILE, (required, hard))
    try:
        current, ceiling = resource.getrlimit(resource.RLIMIT_NOFILE)
        _check(
            ceiling == hard and (current == resource.RLIM_INFINITY or current >= required),
            "file limit not in effect",
        )
        yield current
    finally:
        if change:
            resource.setrlimit(resource.RLIMIT_NOFILE, original)


def _states(request):
    """Match curation_successor._states for this exact pinned request."""
    _check(request["capability"] == CAPABILITY, "wrong generation")
    states: dict[str, str | None] = {}
    for group in (
        request["target_inventory"],
        request["target_inputs"],
        request["predecessor"]["publication_beforeimages"],
        {MARKER: MARKER_SHA},
    ):
        _check(states.keys().isdisjoint(group), "overlapping backup paths")
        states.update(group)
    _check(OLD in states and NEW not in states, "move collision")
    states[NEW] = None
    _check(
        len(states) == 9990 and sum(pin is not None for pin in states.values()) == 9987,
        "v7 backup inventory differs",
    )
    return states


def _headroom(folder, paths, floor_bytes, stage_bytes):
    _check(min(floor_bytes, stage_bytes) >= 0, "negative capacity budget")
    block = os.statvfs(folder).f_frsize
    allocated = 0
    for path in paths:
        info = path.lstat()
        allocated += max(info.st_blocks * 512, ((info.st_size + block - 1) // block) * block, block)
    required = floor_bytes + allocated + max(allocated, stage_bytes) + RECEIPT_BYTES
    available = shutil.disk_usage(folder).free
    _check(available >= required, "insufficient remaining space for native profile and stage")
    return {
        "backup_bytes": allocated,
        "stage_bytes": max(allocated, stage_bytes),
        "floor_bytes": floor_bytes,
        "receipt_bytes": RECEIPT_BYTES,
        "available_bytes": available,
        "required_bytes": required,
    }


def _reserve(native, root, folder, states, limit, metrics, *, floor_bytes=0, stage_bytes=0):
    """Exercise the native simultaneous reserve and durable readback in private storage."""
    api = native.native()
    protected = native._parents(folder, ("reservation.json",))
    native._check_parents(protected)
    _check(
        folder in protected and folder.stat().st_dev == root.stat().st_dev,
        "backup proof must use the source volume",
    )
    originals = {}
    absent = []
    with metrics.stage("source_hashes"):
        for name, pin in states.items():
            api.relative(name)
            path = native._path(root, name)
            if pin is None:
                _check(not os.path.lexists(path), "unexpected existing target: " + name)
                absent.append(path)
                continue
            frozen = api.FrozenFile.capture(path)
            _check(api.sha(frozen.content) == pin, "backup source changed: " + name)
            originals[name] = frozen
    paths = tuple(folder / f"before-{i:05d}.bin" for i in range(len(originals)))
    receipt = folder / "reservation.json"

    def verify_files():
        native._check_parents(protected)
        for name, backup in zip(originals, held, strict=True):
            originals[name].verify()
            backup.verify()
        for path in absent:
            api.no_alias(path)
            _check(not os.path.lexists(path), "absent target appeared")
        native._check_parents(protected)

    held = []
    with metrics.stage("backup_reservation_and_io"):
        native._check_parents(protected)
        with native.reserve_receipt_outputs(receipt, backup_paths=paths) as handles:
            log, *backups = handles
            _check(
                len(backups) == len(paths) and len({h.fileno() for h in handles}) == len(handles),
                "partial backup reservation",
            )
            with metrics.stage("backup_write"):
                for handle, frozen in zip(backups, originals.values(), strict=True):
                    _check(handle.write(frozen.content) == len(frozen.content), "short backup")
                    handle.flush()
                    os.fsync(handle.fileno())
            with metrics.stage("backup_verify"):
                for handle, path, name in zip(backups, paths, originals, strict=True):
                    native.check_reserved(handle, path)
                    backup = api.FrozenFile.capture(path)
                    held.append(backup)
                    _check(
                        api.sha(backup.content) == states[name],
                        "backup digest mismatch: " + name,
                    )
                    originals[name].verify()
                _check(not any(os.path.lexists(p) for p in absent), "absent target appeared")
            details = {
                "backups": len(paths),
                "total_bytes": sum(len(f.content) for f in originals.values()),
                "soft_limit": limit,
                "largest_open_fd": max(h.fileno() for h in handles),
                "state_sha256": api.digest(states),
                "order": list(originals),
                "application": False,
            }
            verify_files()
            for handle, path in zip(backups, paths, strict=True):
                native.check_reserved(handle, path)
            native.check_reserved(log, receipt)
            log.write(json.dumps(details, sort_keys=True) + "\n")
            log.flush()
            os.fsync(log.fileno())
            native.check_reserved(log, receipt)
            saved = api.FrozenFile.capture(receipt)
    with metrics.stage("closed_readback"):
        saved.verify()
        _check(json.loads(saved.content) == details, "reservation receipt differs")
        verify_files()
        saved.verify()
    with metrics.stage("remaining_space"):
        details["space"] = _headroom(folder, paths, floor_bytes, stage_bytes)
    return details


@contextmanager
def _observe(stages, metrics):
    """Local events only on the listed synchronous functions, never replace them."""
    monitoring = getattr(sys, "monitoring", None)
    if monitoring is None:
        raise ValueError("stage observer requires Python 3.12 or later")
    tool = next((i for i in (3, 4) if monitoring.get_tool(i) is None), None)
    _check(tool is not None, "monitoring slots busy")
    codes = {fn.__code__: name for name, fn in stages.items()}
    stack = []

    def start(code, offset):
        phase = metrics.stage(codes[code])
        phase.__enter__()
        stack.append((code, phase))

    def end(code, offset, result):
        _check(stack and stack[-1][0] is code, "stage sequence differs")
        stack.pop()[1].__exit__(None, None, None)

    monitoring.use_tool_id(tool, "mim-prepare")
    events = monitoring.events
    try:
        monitoring.register_callback(tool, events.PY_START, start)
        monitoring.register_callback(tool, events.PY_RETURN, end)
        for code in codes:
            monitoring.set_local_events(tool, code, events.PY_START | events.PY_RETURN)
        yield
        _check(
            not stack and all(name in metrics.totals for name in stages),
            "incomplete preparation timings",
        )
    finally:
        for code in codes:
            monitoring.set_local_events(tool, code, 0)
        monitoring.register_callback(tool, events.PY_START, None)
        monitoring.register_callback(tool, events.PY_RETURN, None)
        monitoring.free_tool_id(tool)
        while stack:
            stack.pop()[1].__exit__(*sys.exc_info())


class _Journal(Measurements):
    """Retain the last stage reached even if a process is terminated abruptly."""

    stream: TextIO | None = None

    def _record(self, name, event):
        if self.stream is None:
            return
        item = {
            "stage": name,
            "event": event,
            "utc_ns": time.time_ns(),
            "process_peak_rss_bytes": peak_bytes(),
            "totals": self.totals.get(name),
        }
        self.stream.write(json.dumps(item, sort_keys=True) + "\n")
        self.stream.flush()
        os.fsync(self.stream.fileno())

    @contextmanager
    def stage(self, name):
        self._record(name, "started")
        try:
            with super().stage(name):
                yield
        except BaseException:
            self._record(name, "failed")
            raise
        self._record(name, "returned")


def _stages(native):
    return {
        "load": native.Loaded.__init__,
        "admission": native._admitted,
        "terminal_replay": native.Predecessor.verify_native,
        "outputs": native._outputs,
        "roundtrip": native._roundtrip,
        "dry_run": native.native()._dry_run,
        "manifest": native._manifest,
        "profile": native._profile,
        "final_checks": native.Loaded.check,
    }


def preflight(native, root, folder, states, *, floor_bytes, stage_bytes=0):
    """Write only a private backup proof. Never call a writer or issue a manifest."""
    api = native.native()
    root = api.root_path(root, "offline inventory")
    folder = api.root_path(folder, "offline evidence")
    _check(
        not folder.is_relative_to(root) and not root.is_relative_to(folder),
        "evidence and inventory must be separate",
    )
    tree = api.PreparationTree(folder.parent, folder)
    metrics = _Journal()
    previous = resource.getrlimit(resource.RLIMIT_NOFILE)
    fd = os.open(folder, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        tree.check()
        _check(os.path.samestat(os.fstat(fd), folder.stat()), "changed probe directory")
        logfd = os.open(
            "progress.jsonl", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=fd
        )
        with os.fdopen(logfd, "w") as stream:
            metrics.stream = stream
            with _limit(len(states)) as limit, metrics.stage("preflight"):
                tree.check()
                result = _reserve(
                    native,
                    root,
                    folder,
                    states,
                    limit,
                    metrics,
                    floor_bytes=floor_bytes,
                    stage_bytes=stage_bytes,
                )
            native.check_reserved(stream, folder / "progress.jsonl")
            tree.check()
    finally:
        os.close(fd)
    _check(resource.getrlimit(resource.RLIMIT_NOFILE) == previous, "limit not restored")
    native._CAPTURE.verify()
    tree.put("stages.json", api.encoded(metrics.totals))
    tree.check()
    return tree, result
