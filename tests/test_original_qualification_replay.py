"""Check pre-execution authentication of historical four-owner qualification code."""

from copy import deepcopy
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import expanded_source_qualification, qualified_correction
from mediaingredientmech.curate import qualified_correction_producer as replay
from mediaingredientmech.curate import stable_sssom_publication as publication
from tests.test_stable_id_adoption import command, commit, initialize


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
    monkeypatch.setattr(expanded_source_qualification, "QUALIFICATION_MODULE", qualifier)
    monkeypatch.setattr(
        expanded_source_qualification, "ORIGINAL_CORRECTION_FILES", {qualifier: qualifier_sha}
    )
    monkeypatch.setattr(expanded_source_qualification, "ORIGINAL_REVISION", head)
    monkeypatch.setattr(expanded_source_qualification, "ORIGINAL_PUBLISHER_FILES", api.digest(pins))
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
        replay.recorded_operator_inputs(publisher, selected, expanded_source_qualification)


def test_checks_the_physical_historical_files_and_rejects_later_edits(operator):
    publisher, selected, root = operator
    inputs = replay.recorded_operator_inputs(publisher, selected, expanded_source_qualification)
    assert set(inputs.files) == {"original.py", "publisher.py"}
    (root / "publisher.py").write_text("different source body")
    with pytest.raises(ValueError, match="Captured input changed"):
        inputs.verify()
    with pytest.raises(ValueError, match="input hash differs"):
        replay.recorded_operator_inputs(publisher, selected, expanded_source_qualification)


def test_replacement_only_ancestry_cannot_authorize_the_operator(operator):
    publisher, selected, root = operator
    api = publisher.native()
    original = selected["identity"]["head"]
    tree = command(root, "rev-parse", original + "^{tree}").decode().strip()
    orphan = command(root, "commit-tree", tree, "-m", "independent test revision").decode().strip()
    command(root, "switch", "--detach", orphan)
    command(root, "replace", "--graft", orphan, original)
    assert command(root, "merge-base", "--is-ancestor", original, "HEAD") == b""
    with pytest.raises(ValueError, match="Git command failed"):
        expanded_source_qualification.verify_operator_members(
            api, root, original, api.Inputs(root), {}
        )


def test_portable_route_requires_each_additional_original_compiler_file(operator, monkeypatch):
    from mediaingredientmech.validation import qualified_source_steps as steps

    publisher, selected, root = operator
    monkeypatch.setattr(steps.history.publication._CAPTURE, "runtime", publisher._CAPTURE.runtime)
    monkeypatch.setattr(steps.qualification, "QUALIFICATION_MODULE", "original.py")

    def read(path, ref):
        assert path == str(root)
        return (root / ref["path"]).read_bytes()

    verified = steps.original_operator(root, read, selected)
    assert set(verified.pins) == {"original.py", "publisher.py"}
    (root / "original.py").write_bytes(b"different archived compiler")
    with pytest.raises(ValueError, match="portable input digest differs"):
        steps.original_operator(root, read, selected)


def test_same_program_portable_mode_preserves_original_source_file_mode(operator, monkeypatch):
    from mediaingredientmech.validation import qualified_source_steps as steps

    publisher, selected, root = operator
    original = root / "original.py"
    native = root / "publisher.py"
    monkeypatch.setattr(steps.qualification, "__file__", str(original))
    capture = steps.history.publication._CAPTURE
    monkeypatch.setattr(capture, "runtime", publisher._CAPTURE.runtime)
    monkeypatch.setattr(capture, "files", {"publisher.py": (native.read_bytes(), None)})

    def read(path, ref):
        assert path == str(root)
        return (root / ref["path"]).read_bytes()

    assert len(steps.original_operator(root, read, selected).pins) == 2
    original.chmod(0o755)
    selected["identity"]["head"] = commit(root)
    with pytest.raises(ValueError, match="nonregular or absent Git input"):
        steps.original_operator(root, read, selected)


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
