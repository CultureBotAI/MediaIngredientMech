"""Actual historical successor, ancestor capture, and source-drift controls (#1873, #1894)."""

import pytest

from mediaingredientmech.curate import stable_sssom_publication as publication
from tests.test_stable_id_adoption import commit, initialize, write

SCRIPT = "scripts/aggregate_records.py"
LOADER = "src/mediaingredientmech/curate/curation_successor_producer.py"


def predecessor_fixture(tmp_path, successor):
    """Bind a second genuine native loader and a separate Claw source by native references."""
    api = successor.native()
    root, claw = tmp_path / "ancestor", tmp_path / "claw"
    initialize(root)
    initialize(claw)
    pins = {}
    for name, (raw, _) in successor._CAPTURE.files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        pins[name] = api.sha(raw)
    commit(root)
    helper = claw / "original.py"
    helper.write_bytes(b"# Synthetic Claw producer, deliberately distinct.\n")
    claw_spec = {
        "root": str(claw),
        "head": commit(claw),
        "files": {helper.name: api.sha(helper.read_bytes())},
    }

    def reference(name, value):
        path = root / name
        write(path, value)
        return {"path": name, "sha256": api.sha(path.read_bytes())}

    request = reference("request.json", {"predecessor": None})
    producer = {"files": pins}
    manifest = reference(
        "manifest.json", {"request": request, "producer": producer, "claw": claw_spec}
    )
    return {
        "kind": "adoption",
        "identity": successor._identity(root),
        "manifest": manifest,
        "receipt": reference("receipt.json", {"manifest": manifest}),
        "producer": producer,
        "publication_proof": None,
    }


@pytest.fixture
def original_source(tmp_path, monkeypatch):
    root = tmp_path / "source"
    initialize(root)
    successor = publication.successor_native()
    api = successor.native()
    pins = {}
    for name, (raw, _) in successor._CAPTURE.files.items():
        if name == SCRIPT:
            raw += b"\nORIGINAL_INTAKE_CONTROL = True\n"
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        pins[name] = api.sha(raw)
    commit(root)
    producer = publication._CAPTURE.load("mediaingredientmech.curate.intake_source_producer")
    manifest = api.encoded(
        {
            "source_acquisition": successor._identity(root),
            "source_producer": pins,
            "runtime": successor._CAPTURE.runtime,
            "predecessor": predecessor_fixture(tmp_path, successor),
        }
    )
    path = root / producer.MANIFEST
    path.parent.mkdir(parents=True)
    path.write_bytes(manifest)
    monkeypatch.setattr(producer, "MANIFEST_SHA256", api.sha(manifest))
    return root, pins, api


def test_original_helper_executes_and_remains_guarded(original_source):
    root, pins, api = original_source
    intake = publication._intake_implementation(root).source
    capture = intake.successor._CAPTURE
    assert {name: api.sha(raw) for name, (raw, _) in capture.files.items()} == pins
    assert capture.script(SCRIPT).ORIGINAL_INTAKE_CONTROL is True
    assert api.sha(publication._CAPTURE.files[SCRIPT][0]) != pins[SCRIPT]
    (root / SCRIPT).write_bytes(b"raise AssertionError('MUTATED ORIGINAL EXECUTED')\n")
    with pytest.raises(ValueError, match="changed|differ"):
        capture.verify()


def test_nested_original_compiler_only_accepts_recorded_ancestor(original_source):
    root, _, api = original_source
    original = publication._intake_implementation(root).source.successor
    metadata = api.document(
        (root / "reports/native_expanded_intake_20261209/prepared-guarded.json").read_bytes()
    )
    prior = metadata["predecessor"]
    current = original._producer_bytes(original._ancestry(root, prior))
    ancestor = root.parent / "ancestor"
    capture, native = current.load(ancestor, LOADER)
    assert native._CAPTURE is capture
    assert {name: api.sha(raw) for name, (raw, _) in capture.files.items()} == prior["producer"][
        "files"
    ]
    rogue = root.parent / "unrecorded.py"
    rogue.write_bytes(b"raise AssertionError('unrecorded')\n")
    with pytest.raises(ValueError, match="unrecorded producer compilation"):
        current.compile(rogue.read_bytes(), str(rogue), "exec")
    # Both the loaded scientific capture and the separate ancestor remain protected.
    (ancestor / SCRIPT).write_bytes(b"raise AssertionError('mutated ancestor')\n")
    with pytest.raises(ValueError, match="changed|differ"):
        original._CAPTURE.verify()


@pytest.mark.parametrize("changed", ["scripts/aggregate_records.py", "MAPPING_SEMANTICS.md"])
def test_refuse_changed_original_before_execution(original_source, changed):
    root, _, _ = original_source
    (root / changed).write_bytes(b"raise AssertionError('MUTATED ORIGINAL EXECUTED')\n")
    with pytest.raises(ValueError, match="recorded producer bytes differ"):
        publication._intake_implementation(root)
