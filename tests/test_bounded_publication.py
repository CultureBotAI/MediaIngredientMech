"""Full synthetic native source, publication and archived verification for #2157."""

import json
import resource
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import bounded_publication_producer as reader
from mediaingredientmech.curate import bounded_successor_producer as source
from mediaingredientmech.curate import stable_sssom_publication as ordinary
from tests import test_curation_successor as fixtures
from tests import test_curation_successor_publication as chain
from tests import test_curation_successor_transition as transition
from tests import test_stable_sssom_publication as publications
from tests.test_stable_id_adoption import ROOT


def load():
    return reader.load(ROOT, (ROOT / reader.LOADER).read_bytes())


def test_separate_producer_choices():
    capture, publisher = load()
    assert reader.LOADER in capture.files
    assert source.LOADER in capture.files
    assert source.LOADER in publisher.successor_native()._CAPTURE.files
    assert reader.LOADER not in publisher.successor_native()._CAPTURE.files
    assert reader.LOADER not in ordinary._CAPTURE.files
    assert source.LOADER not in ordinary.successor_native()._CAPTURE.files
    with pytest.raises(ValueError, match="Different bounded publication loader"):
        reader.load(ROOT, b"substitute")


def test_selected_loader_runs(tmp_path):
    path = tmp_path / reader.LOADER
    path.parent.mkdir(parents=True)
    path.write_bytes(
        b"def _load(root, loader_bytes):\n    raise ValueError('selected publisher')\n"
    )
    with pytest.raises(ValueError, match="selected publisher"):
        reader.load(tmp_path, path.read_bytes())


def test_rejects_adoption_only_publication(tmp_path):
    _, publisher = load()
    with pytest.raises(ValueError, match="explicit bounded successor"):
        publisher.generate(tmp_path, tmp_path, tmp_path, "stage", "receipt", tmp_path / "output")
    with pytest.raises(ValueError, match="explicit bounded successor"):
        publisher._generation_check(tmp_path, {"adoption": {}}, None)
    assert not (tmp_path / "output").exists()


def test_closed_references_require_digests():
    _, publisher = load()
    for bad in (None, "", "0" * 63, "A" * 64, "x" * 64, 0):
        ref = {"path": "source/endpoint.json", "sha256": bad}
        with pytest.raises(ValueError, match="SHA-256"):
            publisher._read_ref(None, ref)
        with pytest.raises(ValueError, match="SHA-256"):
            publisher._generation_check(None, {"adoption": None, "curation_successor": ref}, None)


def test_completion_interrupted_after_installation(tmp_path, monkeypatch):
    _, publisher = load()
    api = publisher.native()
    stage = tmp_path / "interrupted"
    held = api.PreparationTree(tmp_path, stage).put("manifest.json", b"{}")
    original = api.PreparationTree.put

    def interrupt(tree, name, raw):
        result = original(tree, name, raw)
        assert result.path.read_bytes() == raw
        raise OSError("after provisional installation")

    with monkeypatch.context() as context:
        context.setattr(api.PreparationTree, "put", interrupt)
        with pytest.raises(OSError, match="after provisional installation"):
            reader._promote(publisher, stage, held, b"provisional")
    assert (stage / "bounded-ready/pending.json").read_bytes() == b"provisional"
    assert not (stage / "bounded-ready/completion.json").exists()
    with pytest.raises((FileNotFoundError, ValueError), match="completion.json"):
        publisher._prepared(tmp_path, stage)

    success = tmp_path / "complete"
    held = api.PreparationTree(tmp_path, success).put("manifest.json", b"{}")
    reader._promote(publisher, success, held, b"checked")
    assert (success / "bounded-ready/completion.json").read_bytes() == b"checked"
    assert not (success / "bounded-ready/pending.json").exists()


def test_end_to_end_publication_and_historical_readback(tmp_path, monkeypatch):
    _, publisher = load()
    successor = publisher.successor_native()
    # Isolate synthetic capacity from the host. Native backup files are real.
    policy = successor._bounded()
    monkeypatch.setattr(policy, "FLOOR", 0)
    limits = [(8, 32768)]
    simulated = SimpleNamespace(
        getrlimit=lambda _: limits[-1],
        setrlimit=lambda _, pair: limits.append(pair),
        RLIMIT_NOFILE=resource.RLIMIT_NOFILE,
        RLIM_INFINITY=resource.RLIM_INFINITY,
    )
    monkeypatch.setattr(policy, "resource", simulated)
    monkeypatch.setattr(policy.checks, "resource", simulated)
    for module in (chain, transition, fixtures):
        monkeypatch.setattr(module, "successor", successor)
    for module in (fixtures, publications, chain):
        monkeypatch.setattr(module, "pub", publisher)
    f, endpoint = chain.corrected(tmp_path, monkeypatch)
    assert limits[-1] == limits[0]
    before = transition.maintained(f.predecessor)
    value = json.loads(endpoint.read_bytes())
    assert source.LOADER in value["producer"]["files"]
    with pytest.raises(ValueError):
        ordinary.successor_native().Endpoint(f.target, value)
    p = chain.publication(f, endpoint, tmp_path)
    assert p.generated["adoption"] is None
    request, stage, _ = p.prepare()
    assert (stage / "bounded-ready/completion.json").stat().st_size > 0
    acceptance = p.accept(request, stage)
    receipt = p.destination(request, "bounded-applied")
    marker = stage / "FAILED.json"
    marker.symlink_to(stage / "absent")
    with pytest.raises(ValueError, match="failed bounded publication"):
        publisher.apply(f.target, stage, acceptance, receipt, enabled=False)
    marker.unlink()
    assert not receipt.exists()
    corrupt = p.destination(request, "corrupt-copy")
    outputs = transition.maintained(f.target)
    changed = []
    original = publisher.FrozenFile.capture

    def capture(path):
        if path.parent == corrupt and path.name.startswith("before-") and not changed:
            inode = path.stat().st_ino
            path.write_bytes(b"damaged recovery copy")
            assert inode == path.stat().st_ino
            changed.append(path)
        return original(path)

    with monkeypatch.context() as context:
        context.setattr(publisher.FrozenFile, "capture", staticmethod(capture))
        with pytest.raises(ValueError, match="publication recovery copy differs"):
            publisher.apply(f.target, stage, acceptance, corrupt, enabled=True)
    assert changed and transition.maintained(f.target) == outputs
    assert json.loads((corrupt / "application.json").read_bytes())["state"] == "FAILED"
    result = publisher.apply(f.target, stage, acceptance, receipt, enabled=True)
    assert result["state"] == "COMPLETE" and result["scientific_approval_added"] is False
    _, fresh = load()
    proof = fresh.verify_completed(f.target, stage, receipt / "application.json")
    assert proof["status"] == "COMPLETE_CURRENT_CANONICAL_CANDIDATE"
    assert proof["ordinary_release_review_required"] is True
    assert transition.maintained(f.predecessor) == before
