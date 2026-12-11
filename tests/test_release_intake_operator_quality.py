"""Release-branch regressions from the prospective operator repair, #2055."""

import importlib.util
from types import SimpleNamespace

import pytest
import yaml

from mediaingredientmech.validation import intake_source_transition as native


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


def test_pure_python_loader_preserves_nested_duplicate_key_rejection(monkeypatch):
    monkeypatch.delattr(yaml, "CSafeLoader", raising=False)
    spec = importlib.util.spec_from_file_location("intake_python_loader", native.__file__)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert issubclass(module.UniqueLoader, yaml.SafeLoader)
    assert module.load_record(b"owner: {id: first}") == {"owner": {"id": "first"}}
    with pytest.raises(ValueError, match="Duplicate"):
        module.load_record(b"owner: {id: first, id: second}")
