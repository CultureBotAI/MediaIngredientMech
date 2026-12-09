"""Check pre-execution authentication of historical four-owner qualification code."""

from copy import deepcopy
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import expanded_source_qualification, qualified_correction
from mediaingredientmech.curate import qualified_correction_producer as replay
from mediaingredientmech.curate import stable_sssom_publication as publication
from tests.test_stable_id_adoption import commit, initialize


@pytest.fixture
def operator(tmp_path, monkeypatch):
    root = tmp_path / "original"
    initialize(root)
    qualifier, dependency = "original.py", "publisher.py"
    for name in (qualifier, dependency):
        (root / name).write_text("original bytes for " + name)
    head = commit(root)
    api = publication.native()
    native = publication.successor_native()
    pins = {dependency: api.sha((root / dependency).read_bytes())}
    qualifier_sha = api.sha((root / qualifier).read_bytes())
    monkeypatch.setattr(replay, "QUALIFICATION", qualifier)
    monkeypatch.setattr(replay, "ORIGINAL_CORRECTION_FILES", {qualifier: qualifier_sha})
    monkeypatch.setattr(replay, "ORIGINAL_REVISION", head)
    monkeypatch.setattr(replay, "ORIGINAL_PUBLISHER_FILES", api.digest(pins))
    capture = SimpleNamespace(root=root, runtime={"python": "test-runtime"})
    publisher = SimpleNamespace(
        require=publication.require,
        native=lambda: api,
        successor_native=lambda: native,
        _CAPTURE=capture,
    )
    reference = {
        "identity": native._identity(root),
        "module_sha256": qualifier_sha,
        "captured_original_runtime": capture.runtime,
        "captured_original_files": pins,
    }
    return publisher, reference, root


@pytest.mark.parametrize(
    "field", ["module", "runtime", "rev", "added file", "file digest", "index"]
)
def test_refuses_different_selected_operator_before_historical_loading(operator, field):
    publisher, reference, _ = operator
    selected = deepcopy(reference)
    if field == "module":
        selected["module_sha256"] = "0" * 64
    elif field == "runtime":
        selected["captured_original_runtime"]["python"] = "different"
    elif field == "rev":
        selected["identity"]["head"] = "0" * 40
    elif field == "added file":
        selected["captured_original_files"]["other.py"] = "0" * 64
    elif field == "file digest":
        selected["captured_original_files"]["publisher.py"] = "0" * 64
    else:
        selected["identity"]["index_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="operator, file map or runtime|Git identity differs"):
        replay.recorded_operator_inputs(publisher, selected)


def test_checks_the_physical_historical_files_and_rejects_later_edits(operator):
    publisher, selected, root = operator
    inputs = replay.recorded_operator_inputs(publisher, selected)
    assert set(inputs.files) == {"original.py", "publisher.py"}
    (root / "publisher.py").write_text("different source body")
    with pytest.raises(ValueError, match="Captured input changed"):
        inputs.verify()
    with pytest.raises(ValueError, match="input hash differs"):
        replay.recorded_operator_inputs(publisher, selected)


def test_native_predecessor_rejects_unregistered_historical_compiler(tmp_path):
    """Exercise the ordinary correction selector without obtaining or simulating a qualification vote."""
    api = publication.native()
    target, source = tmp_path / "target", tmp_path / "source"
    target.mkdir()
    (source / expanded_source_qualification.DIRECTORY).mkdir(parents=True)
    identity = {"root": str(source)}
    selected = {
        "identity": {"head": "0" * 40},
        "module_sha256": "0" * 64,
        "captured_original_files": {},
        "captured_original_runtime": {},
    }
    prep = api.encoded({"source_identity": identity, "qualification_producer": selected})
    manifest = {"path": expanded_source_qualification.MANIFEST, "sha256": api.sha(prep)}
    capability = expanded_source_qualification.CAPABILITY
    receipt = api.encoded(
        {"manifest": manifest, "state": "COMPLETE", "capability": capability, "root": str(source)}
    )
    (source / manifest["path"]).write_bytes(prep)
    (source / expanded_source_qualification.APPLICATION).write_bytes(receipt)
    _, current = qualified_correction.implementation()
    with pytest.raises(ValueError, match="unsupported historical qualification operator"):
        current.Predecessor(
            target,
            {
                "kind": capability,
                "identity": identity,
                "manifest": manifest,
                "receipt": {
                    "path": expanded_source_qualification.APPLICATION,
                    "sha256": api.sha(receipt),
                },
                "publication_beforeimages": {},
                "historical_reviews": [],
            },
        )
