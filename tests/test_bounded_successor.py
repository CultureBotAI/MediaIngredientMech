"""Exercise the versioned successor through native adoption and correction (#2150)."""

import json
import resource
import sys
from contextlib import contextmanager
from hashlib import sha256
from importlib import import_module
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import bounded_preparation as public
from mediaingredientmech.curate import bounded_successor_producer as loader
from mediaingredientmech.curate import curation_successor as standard
from mediaingredientmech.curate import stable_sssom_publication as publisher
from tests import test_curation_successor as fixtures
from tests import test_curation_successor_transition as transition
from tests.test_stable_id_adoption import ROOT


def bounded(root=ROOT):
    capture, native = loader.load(root, (root / loader.LOADER).read_bytes())
    assert all(name in capture.sources for name in loader.MODULES)
    assert native._bounded() is capture.load(loader.MODULES[0])
    assert loader.LOADER not in standard._CAPTURE.files
    return native


def test_loader_bytes_must_match():
    with pytest.raises(ValueError):
        loader.load(ROOT, (ROOT / loader.LOADER).read_bytes() + b"\n")


def test_selected_loader_runs_instead_of_imported_copy(tmp_path):
    path = tmp_path / loader.LOADER
    path.parent.mkdir(parents=True)
    path.write_bytes(
        b"def _load(root, loader_bytes):\n    raise ValueError('selected successor')\n"
    )
    with pytest.raises(ValueError, match="selected successor"):
        loader.load(tmp_path, path.read_bytes())


def test_existing_handoff_remains_pinned():
    assert sha256((ROOT / publisher.SOURCE_HANDOFF_SOURCE).read_bytes()).hexdigest() == (
        publisher.SOURCE_HANDOFF_SOURCE_SHA
    )
    assert loader.LOADER not in publisher._CAPTURE.files


def test_cross_installation_refused_before_any_mutation():
    left, right = bounded(), bounded()
    ordinary = standard._CAPTURE.load(loader.ENTRY)
    for installer, target in [
        (public, ordinary),
        (public, left),
        (left._bounded(), right),
        (left._bounded(), left),
        (left._bounded(), ordinary),
    ]:
        before = (target.Predecessor, target.prepare, target._prepared, target.apply)
        with pytest.raises(ValueError, match="distinct private capture"):
            installer.install(target)
        assert before == (target.Predecessor, target.prepare, target._prepared, target.apply)


@pytest.mark.parametrize("value", [None, "", True, "a" * 63, "A" * 64, "a" * 64 + "\n"])
def test_missing_or_invalid_proof_pin(value):
    with pytest.raises(ValueError, match="unbound preparation digest"):
        public._pin(value)


def test_pilot_covers_both_producers_and_counts(monkeypatch, tmp_path):
    monkeypatch.setenv("MIM_BENCH", str(tmp_path))
    monkeypatch.setenv("MIM_CACHE_RUN", str(tmp_path))
    monkeypatch.syspath_prepend(str(ROOT / "scripts/adhoc"))
    for module in ("mim_history_inputs", "mim_compare_reviews", "qualify_bounded_successor"):
        monkeypatch.delitem(sys.modules, module, raising=False)
    driver = import_module("qualify_bounded_successor")
    context = {"git": "new", "history": {"git": "old"}}
    stats = {
        "parses": 2,
        "max_entries": 2,
        "hits": 0,
        "capacity": 8,
        "stages": {"git_provenance": {"calls": 2, "failed": 0}},
    }
    prior = {
        "context": context,
        "scope": "pilot",
        "count": 1,
        "production_approval": False,
        "stats": stats,
    }
    driver.require_pilot(prior, context, b"[1]", [1])
    with pytest.raises(ValueError, match="matching pilot"):
        driver.require_pilot(prior, {**context, "history": {"git": "moved"}}, b"[1]", [1])
    stats["stages"]["git_provenance"]["calls"] = 1
    with pytest.raises(ValueError, match="matching pilot"):
        driver.require_pilot(prior, context, b"[1]", [1])


@pytest.mark.parametrize("file", ["reservation.json", "before-00000.bin"])
def test_late_proof_mutation_blocks_seal(file, tmp_path, monkeypatch):
    native, f = fixture(tmp_path, monkeypatch)
    f.seal()
    stage = f.target / ".temp/proof-failure"
    before = transition.maintained(f.target)
    policy = native._bounded()
    verify = policy.verify
    changed = []

    def alter(*args):
        proof = verify(*args)
        path = stage / "backup-proof" / file
        path.write_bytes(path.read_bytes() + b"x")
        changed.append(file)
        return proof

    monkeypatch.setattr(policy, "verify", alter)
    with pytest.raises(ValueError):
        native.prepare(f.target, f.path, stage)
    assert changed and not (stage / "manifest.json").exists()
    assert transition.maintained(f.target) == before


def test_corrupt_application_copy_rejected_before_write(tmp_path, monkeypatch):
    native, f = fixture(tmp_path, monkeypatch)
    stage, acceptance, _ = transition.prepared(f)
    before = transition.maintained(f.target)
    receipt = f.target / ".temp/failed-backup"
    original = native.FrozenFile.capture
    changed = []

    def capture(path):
        if path.parent == receipt and path.name.startswith("before-") and not changed:
            previous = path.stat().st_ino
            path.write_bytes(b"same inode, wrong backup")
            assert previous == path.stat().st_ino
            changed.append(path)
        return original(path)

    monkeypatch.setattr(native.FrozenFile, "capture", staticmethod(capture))
    with pytest.raises(ValueError, match="recovery copy differs"):
        native.apply(f.target, stage, acceptance, receipt, enabled=True)
    assert changed and transition.maintained(f.target) == before
    assert native._bounded().resource.getrlimit(resource.RLIMIT_NOFILE) == (6, 32768)


@pytest.mark.parametrize(
    "function", ["_prepared", "verify_completed", "_acceptance", "_prepared_budget"]
)
def test_substituted_historical_code_rejected(monkeypatch, function):
    native = bounded()
    api = native.native()
    monkeypatch.setattr(api, function, lambda *args: None)
    with pytest.raises(ValueError, match="historical function"):
        native._bounded().Replay(api, api._CAPTURE)


def test_late_restore_failure_never_exposes_candidate(tmp_path, monkeypatch):
    native, f = fixture(tmp_path, monkeypatch)
    f.seal()
    stage = f.target / ".temp/restore-failure"
    before = transition.maintained(f.target)
    policy = native._bounded()
    original = policy.checks._limit
    limits = resource.getrlimit(resource.RLIMIT_NOFILE)
    observed = []
    captured = []
    timed_scans = []
    evidence = policy._evidence
    profile = native._profile

    def trace_evidence(*args):
        proof = evidence(*args)
        scan = proof.verify

        def verify():
            scan()
            captured.append(True)

        proof.verify = verify
        return proof

    def trace_profile(*args):
        start = len(captured)
        result = profile(*args)
        timed_scans.append(len(captured) - start)
        return result

    @contextmanager
    def fail_after_profile(n):
        with original(n) as limit:
            yield limit
        assert (stage / "fit-context.json").is_file()
        assert not (stage / "manifest.json").exists()
        observed.append("no provisional manifest")
        raise RuntimeError("synthetic restoration failure")

    monkeypatch.setattr(policy.checks, "_limit", fail_after_profile)
    monkeypatch.setattr(policy, "_evidence", trace_evidence)
    monkeypatch.setattr(native, "_profile", trace_profile)
    with pytest.raises(RuntimeError, match="synthetic restoration failure"):
        native.prepare(f.target, f.path, stage)
    assert resource.getrlimit(resource.RLIMIT_NOFILE) == limits
    assert observed and not (stage / "manifest.json").exists()
    assert len(timed_scans) == 1 and timed_scans[0] >= 2
    assert json.loads((stage / "FAILED.json").read_bytes())["maintained_writes"] is False
    assert transition.maintained(f.target) == before


def fixture(tmp_path, monkeypatch):
    native = bounded()
    policy = native._bounded()
    assert policy.FLOOR == 15 * 2**30 and policy.checks.MIN_FILES == 16384
    monkeypatch.setattr(policy, "FLOOR", 0)
    limits = [(6, 32768)]
    synthetic = SimpleNamespace(
        getrlimit=lambda _: limits[-1],
        setrlimit=lambda _, pair: limits.append(pair),
        RLIMIT_NOFILE=resource.RLIMIT_NOFILE,
        RLIM_INFINITY=resource.RLIM_INFINITY,
    )
    monkeypatch.setattr(policy, "resource", synthetic)
    monkeypatch.setattr(policy.checks, "resource", synthetic)
    monkeypatch.setattr(fixtures, "successor", native)
    monkeypatch.setattr(transition, "successor", native)
    return native, fixtures.SuccessorFixture(tmp_path, monkeypatch)


def test_checked_prepare_apply_and_reopen(tmp_path, monkeypatch):
    previous = resource.getrlimit(resource.RLIMIT_NOFILE)
    native, f = fixture(tmp_path, monkeypatch)
    predecessor = transition.maintained(f.predecessor)
    before = transition.maintained(f.target)
    stage, acceptance, manifest = transition.prepared(f)
    assert json.loads((stage / "manifest.json").read_bytes()) == manifest
    assert loader.LOADER in manifest["producer"]["files"]
    assert resource.getrlimit(resource.RLIMIT_NOFILE) == previous
    report = manifest["operational_budget"]["measurement"]["checked_preparation"]
    assert len(report["passes"]) == 3
    assert all(row["hits"] > 0 for row in report["passes"])
    assert report["backups"] == len(list((stage / "backup-proof").glob("before-*.bin")))
    assert report["timings"]["profile"]["calls"] == 1
    assert transition.maintained(f.target) == before
    receipt = f.target / ".temp/test-bounded-application"
    with pytest.raises(ValueError):
        standard.apply(f.target, stage, acceptance, receipt, enabled=False)
    assert not receipt.exists()
    policy = native._bounded()
    reserve = native.reserve_receipt_outputs
    seen = []

    def observe(path, **kwargs):
        seen.append((path.name, policy.resource.getrlimit(resource.RLIMIT_NOFILE)[0]))
        return reserve(path, **kwargs)

    monkeypatch.setattr(native, "reserve_receipt_outputs", observe)
    assert native.apply(f.target, stage, acceptance, receipt, enabled=True)["state"] == "COMPLETE"
    assert seen == [("fit.json", 16384), ("application.json", 16384)]
    assert policy.resource.getrlimit(resource.RLIMIT_NOFILE) == (6, 32768)
    fresh = bounded()
    checked = fresh.verify_completed(f.target, stage, receipt / "application.json")
    assert checked["status"] == "COMPLETE_CURRENT_SOURCE_SUCCESSOR"
    assert checked["release_approval_added"] is False
    assert transition.maintained(f.predecessor) == predecessor
