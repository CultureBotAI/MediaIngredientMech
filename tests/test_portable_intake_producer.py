"""Original source producer members must survive the portable December handoff (#1877)."""

import os
import subprocess
from pathlib import Path

import pytest

from mediaingredientmech.validation import qualified_intake_history as history
from mediaingredientmech.validation.semantic_transition import _QualifiedReaders
from tests.test_stable_id_adoption import commit, initialize

ROOT = Path(__file__).resolve().parents[1]
AGGREGATOR = "scripts/aggregate_records.py"


@pytest.fixture
def packet(tmp_path, monkeypatch):
    origin = tmp_path / "original"
    initialize(origin)
    members = {AGGREGATOR: b"original aggregator"}
    members.update({f"script-{i}.py": str(i).encode() for i in range(28)})
    for name, raw in members.items():
        path = origin / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    commit(origin)
    api = history.intake.api
    head = api.git(origin, "rev-parse", "HEAD").decode().strip()
    monkeypatch.setattr(history.intake.scope, "HEAD", head)
    identity = {"root": "/original-acquisition", "head": head}
    pins = {name: api.sha(raw) for name, raw in members.items()}
    prepared = {"source_acquisition": identity, "source_producer": pins, "runtime": {"v": "1"}}
    field = {
        "acquisition": dict(identity),
        "producer": {"native_files": dict(pins), "runtime": {"v": "1"}},
    }

    def read(root, ref):
        assert root == identity["root"]
        return members[ref["path"]]

    return origin, history.OriginalInputs(identity["root"], read), prepared, field, members


def test_portable_reader_consumes_every_original_member(packet):
    root, inputs, prepared, field, _ = packet
    history.original_producer(root, inputs, prepared, field)
    assert inputs.pins == prepared["source_producer"]


@pytest.mark.parametrize("defect", ["missing", "substituted", "both-rehashed", "field-only"])
def test_original_file_is_required_even_when_the_current_operator_is_available(packet, defect):
    root, inputs, prepared, field, members = packet
    if defect == "missing":
        del members[AGGREGATOR]
        with pytest.raises(KeyError, match=AGGREGATOR):
            history.original_producer(root, inputs, prepared, field)
        return
    members[AGGREGATOR] = b"replacement aggregator"
    replacement = history.intake.api.sha(members[AGGREGATOR])
    reason = "portable input digest differs"
    if defect in {"both-rehashed", "field-only"}:
        field["producer"]["native_files"][AGGREGATOR] = replacement
        reason = "producer identities differ"
    if defect == "both-rehashed":
        prepared["source_producer"][AGGREGATOR] = replacement
        reason = "differs from its Git revision"
    with pytest.raises(ValueError, match=reason):
        history.original_producer(root, inputs, prepared, field)


def test_signed_december_preparations_share_the_original_29_files():
    """Set MIM_PORTABLE_INTAKE_CAPTURE to a physical copy of the original signed inputs."""
    readers = _QualifiedReaders(ROOT)
    portable = readers.steps.history
    api = portable.intake.api
    revision = portable.intake.scope.HEAD
    if subprocess.run(
        ["git", "cat-file", "-e", revision + "^{commit}"], cwd=ROOT, capture_output=True
    ).returncode:
        pytest.skip("requires the original December Git revision")
    captured = os.environ.get("MIM_PORTABLE_INTAKE_CAPTURE")

    def read(origin, ref):
        if captured:
            return (Path(captured) / ref["path"]).read_bytes()
        selected = "HEAD" if ref["path"].startswith("reports/") else revision
        return api.git(ROOT, "cat-file", "blob", selected + ":" + ref["path"])

    ref = {
        "path": portable.intake.MANIFEST,
        "sha256": portable.qualification.EXPANSION_MANIFEST_SHA,
    }
    prepared = api.document(read(None, ref))
    inputs = portable.OriginalInputs(prepared["source_acquisition"]["root"], read)
    assert inputs.ref(ref) == prepared
    component = inputs.ref(prepared["component_application"])
    field = inputs.ref(component["manifest"])
    portable.original_producer(ROOT, inputs, prepared, field)
    readers.check()
    assert inputs.pins == {
        ref["path"]: ref["sha256"],
        portable.intake.scope.APPLICATION: prepared["component_application"]["sha256"],
        portable.intake.scope.MANIFEST: component["manifest"]["sha256"],
        **prepared["source_producer"],
    }
    assert inputs.pins[AGGREGATOR] == (
        "b872e41782224a169cce9e9cef00401428bbe9ca9ca1592ebb1cdeb93dbc19f8"
    )
