"""December intake source guards for the original pairing and immutable evidence boundary."""

import threading
from concurrent.futures import ThreadPoolExecutor
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import intake_source_expansion as op


@pytest.mark.parametrize("failure", ["before", "after", "replaced", "preexisting"])
def test_failed_installer_allows_exact_retry_and_preserves_foreign_inode(tmp_path, failure):
    leaf = tmp_path / op.APPLICATION
    value = {"state": "COMPLETE"}
    if failure == "preexisting":
        leaf.parent.mkdir(parents=True)
        leaf.write_bytes(op.api.encoded(value))
    calls = []

    def check():
        calls.append(1)
        if (failure == "before" and len(calls) == 1) or len(calls) == 2:
            if failure == "replaced":
                leaf.unlink()
                leaf.write_bytes(b"other owner")
            raise ValueError("late or early drift")

    with pytest.raises(ValueError, match="drift"):
        op.store(SimpleNamespace(root=tmp_path, check=check), op.APPLICATION, value)
    if failure == "replaced":
        assert leaf.read_bytes() == b"other owner"
    else:
        assert leaf.exists() == (failure == "preexisting")
        op.store(SimpleNamespace(root=tmp_path, check=lambda: None), op.APPLICATION, value)
        assert leaf.read_bytes() == op.api.encoded(value)


@pytest.mark.parametrize("retry_kind", ["writer", "reader"])
def test_retry_waits_for_original_writer_terminal_failure(tmp_path, monkeypatch, retry_kind):
    published, waiting, release = threading.Event(), threading.Event(), threading.Event()
    path = tmp_path / op.APPLICATION
    value = {"acceptance": {"path": "review.yaml"}, "state": "COMPLETE"}
    shared = []
    locked = op.fcntl.flock

    def observe(fd, flags):
        if published.is_set():
            shared.append(flags)
            waiting.set()
        locked(fd, flags)

    monkeypatch.setattr(op.fcntl, "flock", observe)

    def reject_after_install():
        if path.exists():
            published.set()
            assert release.wait(5)
            raise ValueError("creator failed")

    first = SimpleNamespace(root=tmp_path, check=reject_after_install)
    retry = SimpleNamespace(
        root=tmp_path,
        check=lambda: None,
        inputs=op.api.Inputs(tmp_path),
        complete=lambda name: value,
    )
    with ThreadPoolExecutor(max_workers=2) as pool:
        failed = pool.submit(op.store, first, op.APPLICATION, value)
        assert published.wait(5)
        future = (
            pool.submit(op.store, retry, op.APPLICATION, value)
            if retry_kind == "writer"
            else pool.submit(op.reopen, retry, op.api.sha(op.api.encoded(value)))
        )
        try:
            assert waiting.wait(5) and not future.done()
        finally:
            release.set()
        with pytest.raises(ValueError, match="creator failed"):
            failed.result(timeout=5)
        if retry_kind == "reader":
            with pytest.raises(FileNotFoundError):
                future.result(timeout=5)
            assert shared == [op.fcntl.LOCK_SH] and not path.exists()
        else:
            future.result(timeout=5)
            assert shared == [op.fcntl.LOCK_EX] and path.read_bytes() == op.api.encoded(value)


def test_preparation_and_historical_observation_cannot_serve_as_application():
    assert op.MANIFEST != op.APPLICATION and op.DIMS["release_authority"] == "none"
    assert op.DIMS["historical_component_authority"] == "absent"
    assert op.DIMS["action"] != op.scope.APPLY_ACTION


def test_captured_generation_adapter_keeps_the_scoped_source_producer():
    from mediaingredientmech.curate import stable_sssom_publication as publication

    ordinary = publication.successor_native()
    bounded = publication._intake_implementation().source
    assert bounded.successor._CAPTURE.files.keys() == ordinary._CAPTURE.files.keys()
    assert bounded.successor._CAPTURE.files.keys() < publication._CAPTURE.files.keys()
    assert {n: raw for n, (raw, _) in bounded.successor._CAPTURE.files.items()} == {
        n: raw for n, (raw, _) in ordinary._CAPTURE.files.items()
    }
    assert bounded.scope.Acquisition.__module__ != op.scope.Acquisition.__module__


def test_generation_only_selection_refuses_canonical_or_unaccepted_preparation(
    tmp_path, monkeypatch
):
    from mediaingredientmech.curate import stable_sssom_publication as publication

    root = tmp_path
    (root / op.MANIFEST).parent.mkdir(parents=True)
    raw = op.api.encoded({"capability": op.CAPABILITY, "state": "PREPARED"})
    (root / op.MANIFEST).write_bytes(raw)
    ref = {"path": op.MANIFEST, "sha256": op.api.sha(raw)}
    with pytest.raises(ValueError, match="generation only"):
        publication._successor(root, ref, op.api.Inputs(root))
    module = publication._intake_implementation()
    monkeypatch.setattr(module.source.successor, "_identity", lambda root: {"head": op.scope.HEAD})
    with pytest.raises(ValueError, match="actual complete source application"):
        module.Endpoint(root, ref, op.api.document(raw))


def test_generation_verification_and_closure_recheck_the_live_predecessor():
    from mediaingredientmech.curate import stable_sssom_publication as publication

    endpoint_type = publication._intake_implementation().Endpoint
    endpoint = object.__new__(endpoint_type)
    calls = []
    endpoint.acquisition = SimpleNamespace(
        predecessor=SimpleNamespace(
            verify_native=lambda: calls.append("verify"), closure=lambda: {"selected": True}
        ),
        lineage={"protected_cas_owner_sha256": {}},
    )
    endpoint.held = SimpleNamespace(read=lambda path: b"test application")
    endpoint.reference = {"manifest": {}}
    endpoint.target_identity = {}
    endpoint.check = lambda: calls.append("check")
    endpoint.verify_native()
    assert calls == ["verify", "check"]
    assert endpoint.closure()["predecessor"] == {"selected": True}

    endpoint.acquisition.predecessor = None
    for read in (endpoint.verify_native, endpoint.closure):
        with pytest.raises(ValueError, match="accepted predecessor is missing"):
            read()
    assert calls == ["verify", "check"]


def test_original_cas_correction_is_required_under_expanded_source():
    from mediaingredientmech.curate import stable_sssom_publication as publication

    envelope = SimpleNamespace(
        reference={"capability": op.CAPABILITY}, check=lambda: None, root="current"
    )
    owner = "owner.yaml"
    pin = op.api.sha(b"unchanged")
    endpoint = SimpleNamespace(
        root=op.scope.Path("/original"), manifest={"after_inventory": {owner: pin}}
    )
    endpoint.loaded = SimpleNamespace(
        request={"operations": []},
        owners={owner: SimpleNamespace(content=b"unchanged")},
        predecessor=SimpleNamespace(reference={"kind": "adoption"}),
    )
    envelope.acquisition = SimpleNamespace(
        prior_owners={owner: pin},
        owners={owner: pin, "new.yaml": "added"},
        lineage={"protected_cas_owner_sha256": {owner: pin}},
        predecessor=SimpleNamespace(endpoint=endpoint),
    )
    steps = publication._cas_correction_steps(envelope)
    assert len(steps) == 2 and steps[1]["operations"] == []
    assert steps[0]["after"] == steps[1]["before"]
    claims = {
        "entries": [
            {
                "owner": {"path": owner, "sha256": pin, "mim_id": "MIM:7"},
                "action": "RETIRE_INVALID_CAS",
            }
        ]
    }
    with pytest.raises(ValueError, match="reviewed corrective"):
        publication._cas_source_withdrawals(claims, steps)
    envelope.acquisition.owners[owner] = "changed"
    with pytest.raises(ValueError, match="protected CAS owner changed"):
        publication._cas_correction_steps(envelope)
