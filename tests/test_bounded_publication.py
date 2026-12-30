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
    acceptance = p.accept(request, stage)
    receipt = p.destination(request, "bounded-applied")
    result = publisher.apply(f.target, stage, acceptance, receipt, enabled=True)
    assert result["state"] == "COMPLETE" and result["scientific_approval_added"] is False
    _, fresh = load()
    proof = fresh.verify_completed(f.target, stage, receipt / "application.json")
    assert proof["status"] == "COMPLETE_CURRENT_CANONICAL_CANDIDATE"
    assert proof["ordinary_release_review_required"] is True
    assert transition.maintained(f.predecessor) == before
