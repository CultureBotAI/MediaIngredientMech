"""Receipt-path regression for the observed #1978 relative-output failure."""

from pathlib import Path

import pytest

from scripts.adhoc.verify_registry_roles_phase_1972 import output_path


def test_relative_and_absolute_outputs_have_the_same_portable_locator(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    relative = Path("reports/phase/successor.json")
    absolute = tmp_path / relative
    assert output_path(relative, tmp_path) == output_path(absolute, tmp_path) == absolute
    log = output_path(relative, tmp_path).with_name("successor-native-refusal.log")
    assert log.relative_to(tmp_path).as_posix() == "reports/phase/successor-native-refusal.log"


def test_outside_output_refused_before_any_artifact_write(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="inside this repository"):
        output_path(Path("../outside-phase.json"), tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_output_symlink_cannot_escape_repository(tmp_path):
    root = tmp_path / "repo"
    outside = tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (root / "reports").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match="inside this repository"):
        output_path(root / "reports/phase.json", root)
    assert list(outside.iterdir()) == []
