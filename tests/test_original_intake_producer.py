"""Actual historical successor-capture and source-drift controls for #1873."""

import pytest

from mediaingredientmech.curate import stable_sssom_publication as publication
from tests.test_stable_id_adoption import commit, initialize

SCRIPT = "scripts/aggregate_records.py"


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


@pytest.mark.parametrize("changed", ["scripts/aggregate_records.py", "MAPPING_SEMANTICS.md"])
def test_refuse_changed_original_before_execution(original_source, changed):
    root, _, _ = original_source
    (root / changed).write_bytes(b"raise AssertionError('MUTATED ORIGINAL EXECUTED')\n")
    with pytest.raises(ValueError, match="recorded producer bytes differ"):
        publication._intake_implementation(root)
