"""Regression for reading the validated coverage snapshot, MIM issue 1840."""

from pathlib import Path

import pytest

from scripts.adhoc import read_mediadive_coordinate_claims as readback


def test_candidate_digest_is_checked_before_accepting_its_coverage(tmp_path, monkeypatch):
    request = Path("review.json")
    (tmp_path / request).write_text('{"capability": "test"}')
    candidate = tmp_path / "candidate"
    candidate.mkdir()
    member = "source-coordinate-coverage.json"
    (candidate / member).write_text("{}")
    monkeypatch.setattr(
        readback.source_bindings,
        "validate_candidate",
        lambda *args: {"files": {member: "0" * 64}},
    )
    with pytest.raises(ValueError, match="Readback bytes differ"):
        readback.read_claims(tmp_path, request, Path("candidate"))
