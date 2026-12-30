"""Bounded successor preparation v1 (#2150). Only for a direct, captured adoption."""

import resource
import time
import uuid
from collections.abc import Callable
from types import CodeType, FunctionType
from typing import Any

from mediaingredientmech.curate import checked_preparation as checks
from mediaingredientmech.curate import checked_review_pass as reviews
from mediaingredientmech.curate.review_metrics import Measurements

VERSION = "bounded-successor-preparation-v1"
FLOOR = 15 * 2**30


class Replay:
    """Call original verification code with a private reader for each admission.

    No changes to the historical module, its loader or any shared globals.
    The enclosing successor, never the adoption, attests the adapter.
    """

    def __init__(self, api, capture):
        self.api = api
        self.capture = capture
        self.passes: list[dict] = []
        self._verify()

    def _verify(self):
        api, capture = self.api, self.capture
        capture.verify()
        api.require(
            api._CAPTURE is capture
            and capture.load("mediaingredientmech.curate.stable_id_adoption") is api,
            "different adoption module",
        )
        reviews._bind(api, capture)
        code = compile(
            capture.files[reviews.ADMISSION][0],
            str(capture.root / reviews.ADMISSION),
            "exec",
            dont_inherit=True,
        )
        functions = {c.co_name: c for c in code.co_consts if isinstance(c, CodeType)}
        for name, defaults in (("_prepared", {"before": None}), ("verify_completed", None)):
            function = getattr(api, name)
            api.require(
                isinstance(function, FunctionType)
                and function.__globals__ is vars(api)
                and function.__code__ == functions[name]
                and function.__defaults__ is None
                and function.__kwdefaults__ == defaults,
                "different historical function " + name,
            )

    def admit(self, loaded):
        self._verify()
        api = self.api
        seen = []
        stats = reviews.validate_reviews(
            api, self.capture, loaded, lambda payload: seen.append(payload["operation_id"])
        )
        count = len(loaded.payloads)
        api.require(
            seen == [p["operation_id"] for p in loaded.payloads]
            and len(set(seen)) == len(loaded.decisions) == count
            and stats["hits"] + stats["parses"] == 2 * count
            and stats["stages"]["git_provenance"]["calls"] == 2 * count
            and stats["max_entries"] <= stats["capacity"] == 8,
            "incomplete checked admission",
        )
        loaded.inputs.verify()
        self._verify()
        self.passes.append(dict(decisions=count, payloads=api.digest(loaded.payloads), **stats))

    def _call(self, root, stage, *, before=None, receipt=None):
        self._verify()
        api = self.api
        api.require(root == self.capture.root, "adoption root changed")
        prepared = reviews._private(api._prepared, _admitted=self.admit)
        count = len(self.passes)
        if receipt is None:
            result = prepared(root, stage, before=before)
        else:
            verify = reviews._private(api.verify_completed, _prepared=prepared)
            result = verify(root, stage, receipt)
        self._verify()
        api.require(len(self.passes) == count + 1, "unexpected admission count")
        return result

    def _prepared(self, root, stage, *, before):
        return self._call(root, stage, before=before)

    def verify_completed(self, root, stage, receipt):
        return self._call(root, stage, receipt=receipt)

    def inventory(self, root):
        return self.api.inventory(root)

    def _acceptance(self, loaded, held, path):
        return self.api._acceptance(loaded, held, path)


def _initial_states(native, api, root):
    owners = api.inventory(root)
    extra = (*api.AGGREGATES, *native.LEDGERS, *native.PUBLICATION, native.MARKER)
    return native._optional_hashes({**owners, **native._optional(root, extra)})


def _expected_states(native, loaded):
    states = native._optional_hashes(native._states(loaded))
    # A new destination is verified absent by native admission and the fit.
    # It has no beforeimage to reserve before reading the correction request.
    for name in loaded.moves.values():
        if name not in loaded.owners:
            native.require(states.pop(name) is None, "unexpected existing destination")
    return states


def _timings(api, rows, names):
    api.keys(rows, set(names))
    for counters in rows.values():
        api.keys(
            counters,
            {"calls", "failed", "wall_ns", "cpu_ns", "peak_rss_bytes", "peak_growth_bytes"},
        )
        api.require(
            all(type(value) is int and value >= 0 for value in counters.values())
            and counters["failed"] == 0
            and counters["calls"] > 0
            and counters["peak_rss_bytes"] > 0,
            "invalid preparation measurements",
        )


def verify(native, loaded, stage, budget):
    """Reconstruct scope on prepare, apply and readback. Measurements are observational."""
    api = native.native()
    api.keys(budget["measurement"], {"path", "sha256", "checked_preparation"})
    report = budget["measurement"]["checked_preparation"]
    api.require(isinstance(report, dict), "missing bounded preparation evidence")
    api.keys(report, {"version", "states", "backups", "limit", "passes", "timings", "reservation"})
    states = _expected_states(native, loaded)
    count = sum(value is not None for value in states.values())
    limit = report["limit"]
    api.require(
        report["version"] == VERSION
        and report["states"] == api.digest(states)
        and type(report["backups"]) is int
        and report["backups"] == count
        and type(limit) is int
        and (limit == resource.RLIM_INFINITY or limit >= max(checks.MIN_FILES, len(states) + 64)),
        "bounded preparation scope changed",
    )
    _timings(
        api,
        report["timings"],
        {
            *checks._stages(native),
            "source_hashes",
            "backup_reservation_and_io",
            "backup_write",
            "backup_verify",
            "closed_readback",
            "remaining_space",
            "preflight",
            "restore_and_recheck",
        },
    )
    passes = report["passes"]
    replay = loaded.predecessor.replay
    api.require(
        isinstance(passes, list) and len(passes) == 3 and len(replay.passes) >= 2,
        "incomplete historical replay",
    )
    expected = {k: v for k, v in replay.passes[0].items() if k != "stages"}
    for row in passes:
        api.keys(row, {*expected, "stages"})
        api.require(
            api.encoded({k: row[k] for k in expected}) == api.encoded(expected),
            "historical replay evidence differs",
        )
        _timings(api, row["stages"], replay.passes[0]["stages"])
        api.require(
            all(
                stage["calls"] == replay.passes[0]["stages"][name]["calls"]
                for name, stage in row["stages"].items()
            ),
            "historical measurement counts differ",
        )
    proof = api.Inputs(loaded.root)
    receipt = stage / "backup-proof" / "reservation.json"
    reservation = api.document(
        proof.read(str(receipt.relative_to(loaded.root)), report["reservation"])
    )
    names = reservation["order"]
    api.require(
        reservation["reservation_only"] is True
        and reservation["application"] is False
        and reservation["state_sha256"] == report["states"]
        and reservation["backups"] == count
        and reservation["soft_limit"] == limit
        and len(names) == count
        and set(names) == {n for n, pin in states.items() if pin},
        "backup receipt differs",
    )
    for i, name in enumerate(names):
        path = receipt.parent / f"before-{i:05d}.bin"
        proof.read(str(path.relative_to(loaded.root)), states[name])
    proof.verify()
    return proof


def _candidate(native, root, request_path, started, tree):
    """Perform the native prepare steps up to, but excluding, manifest installation."""
    api = native.native()
    loaded = native.Loaded(root, request_path)
    native._admitted(loaded)
    replay_started = time.perf_counter()
    loaded.predecessor.verify_native()
    terminal_replay = time.perf_counter() - replay_started
    outputs = native._outputs(loaded)
    staged = {name: tree.put("candidate/" + name, raw) for name, raw in outputs.items()}
    validation = {
        "roundtrip": native._roundtrip(loaded, staged),
        "native_write_dry_run": api._dry_run(loaded, outputs),
    }
    manifest = native._manifest(loaded, outputs, validation)
    context = tree.put("fit-context.json", api.encoded(manifest))
    startup = time.perf_counter() - started + terminal_replay
    measurement, fit = native._profile(
        loaded, staged, context, root / ".temp" / ("curation-fit-" + uuid.uuid4().hex)
    )
    counts = native._counts(loaded, outputs)
    manifest["operational_budget"] = {
        "policy": loaded.request["operational_policy"],
        "policy_value": loaded.policy,
        "lease_namespace": api._lease_namespace(loaded),
        "counts": counts,
        "startup_seconds": startup,
        "terminal_predecessor_replay_seconds": terminal_replay,
        "measurement": native._ref(root, fit.path, fit.content),
        "forecast_seconds": api._forecast(loaded.policy, counts, measurement, startup),
        "limitations": [
            *api.FIT_LIMITATIONS,
            "The non-scan startup term also includes a separately measured strict predecessor terminal replay; no future runtime guarantee.",
        ],
    }
    return loaded, manifest, fit


def prepare(native, root, request_path, stage):
    """Keep the native manifest absent until resource restoration and final readback."""
    started = time.perf_counter()
    api = native.native()
    root = api.root_path(root, "successor")
    stage = api._stage_path(root, native._path(root, stage))
    native._CAPTURE.verify()
    api.require(native._identity(root)["root"] == str(root), "different target")
    metrics = Measurements()
    original = resource.getrlimit(resource.RLIMIT_NOFILE)
    states = _initial_states(native, api, root)
    checks._headroom(root, [root / n for n, pin in states.items() if pin], FLOOR, 0)
    tree = api.PreparationTree(root, stage)
    retained: list[Callable[[], None]] = []
    try:
        with checks._limit(len(states)) as limit:
            with metrics.stage("preflight"):
                folder = stage / "backup-proof"
                tree.ensure(folder, exclusive=True)
                proof = checks._reserve(
                    native, root, folder, states, limit, metrics, floor_bytes=FLOOR, retain=retained
                )
                tree.check()
            with checks._observe(checks._stages(native), metrics):
                loaded, manifest, fit = _candidate(native, root, request_path, started, tree)
                loaded.check()
        with metrics.stage("restore_and_recheck"):
            api.require(
                resource.getrlimit(resource.RLIMIT_NOFILE) == original, "limit not restored"
            )
            api.require(states == _expected_states(native, loaded), "preflight state differs")
            for check in retained:
                check()
            fit.verify()
            loaded.check()
            tree.check()
        budget = manifest["operational_budget"]
        budget["measurement"]["checked_preparation"] = {
            "version": VERSION,
            "reservation": api.sha(api.FrozenFile.capture(folder / "reservation.json").content),
            "states": proof["state_sha256"],
            "backups": proof["backups"],
            "limit": proof["soft_limit"],
            "passes": list(loaded.predecessor.replay.passes),
            "timings": metrics.totals,
        }
        evidence = verify(native, loaded, stage, budget)
        # PreparationTree rechecks these files even inside its exclusive new-file
        # installation. Keep the first reservation identities alive as well.
        tree.files.update(evidence.files)
        tree.files["profile"] = fit
        for check in retained:
            check()
        loaded.check()
        tree.put("manifest.json", api.encoded(manifest))
        return manifest
    except BaseException as error:
        try:
            tree.put(
                "FAILED.json",
                api.encoded(
                    {"state": "FAILED_PREPARATION", "error": str(error), "maintained_writes": False}
                ),
            )
        except (OSError, ValueError):
            pass
        raise


def _checked_apply(native, original, root, stage, acceptance, receipt_dir, *, enabled):
    """Guard the measured profile and all native recovery files in a single limit scope."""
    if not enabled:
        return original(root, stage, acceptance, receipt_dir, enabled=False)
    api = native.native()
    root = api.root_path(root, "successor")
    directory = native._path(root, receipt_dir)
    scope = _initial_states(native, api, root)
    previous = resource.getrlimit(resource.RLIMIT_NOFILE)
    expected = {}

    def states(loaded):
        current = native._states(loaded)
        api.require(_expected_states(native, loaded) == scope, "application inventory changed")
        for i, item in enumerate(current.values()):
            if item:
                expected[directory / f"before-{i:05d}.bin"] = item.content
        return current

    class Recovery:
        @staticmethod
        def capture(path):
            frozen = native.FrozenFile.capture(path)
            if path.parent == directory and path.name.startswith("before-"):
                api.require(expected.get(path) == frozen.content, "recovery copy differs")
            return frozen

    with checks._limit(len(scope)):
        checks._headroom(root, [root / name for name, pin in scope.items() if pin], FLOOR, 0)
        # Change only this invocation's two bindings, never the captured module.
        guarded = reviews._private(original, _states=states, FrozenFile=Recovery)
        result = guarded(root, stage, acceptance, directory, enabled=True)
    api.require(resource.getrlimit(resource.RLIMIT_NOFILE) == previous, "limit not restored")
    return result


def install(native):
    """Configure only a fresh, distinctly attested successor namespace (#2151)."""
    old_prepared, old_apply = native._prepared, native.apply

    original_predecessor: Any = native.Predecessor

    class Predecessor(original_predecessor):
        api: Any

        def verify_native(self):
            if not isinstance(self.api, Replay):
                self.replay = Replay(self.api, self.capture)
                self.api = self.replay
            return super().verify_native()

    def bounded_prepared(root, stage, *, before=None, publication=None):
        result = old_prepared(root, stage, before=before, publication=publication)
        loaded, manifest, held, _, _ = result
        evidence = verify(native, loaded, held.path.parent, manifest["operational_budget"])
        original = loaded.check

        def check(*args, **kwargs):
            original(*args, **kwargs)
            evidence.verify()

        loaded.check = check
        check()
        return result

    def apply(root, stage, acceptance_path, receipt_dir, *, enabled=False):
        return _checked_apply(
            native, old_apply, root, stage, acceptance_path, receipt_dir, enabled=enabled
        )

    native.Predecessor = Predecessor
    native._prepared = bounded_prepared
    native.prepare = lambda root, request_path, stage: prepare(native, root, request_path, stage)
    native.apply = apply
    native._bounded = lambda: native._CAPTURE.load("mediaingredientmech.curate.bounded_preparation")
