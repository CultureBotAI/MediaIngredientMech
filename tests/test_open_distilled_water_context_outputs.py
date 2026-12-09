"""Protect the five-position source review evidence from mistaken output path reuse."""

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
from review_open_distilled_water_contexts import save_new_documents  # noqa: E402


def test_output_alias_creates_neither_document(tmp_path):
    first = tmp_path / "result"
    alias = tmp_path / "dir" / ".." / "result"
    with pytest.raises(ValueError, match="distinct"):
        save_new_documents([(first, {"report": 1}), (alias, {"request": 1})])
    assert not first.exists()


def test_existing_input_survives_late_install_failure(tmp_path):
    report, original = tmp_path / "evidence", tmp_path / "original"
    original.write_bytes(b"enrolled source")
    with pytest.raises(FileExistsError):
        save_new_documents([(report, {"report": 1}), (original, {"request": 1})])
    assert not report.exists()
    assert original.read_bytes() == b"enrolled source"


def test_rollback_preserves_replacement_from_another_writer(tmp_path, monkeypatch):
    report, request = tmp_path / "evidence", tmp_path / "request"
    link = os.link

    def replace_between_links(stage, destination):
        if destination == request:
            report.unlink()
            report.write_bytes(b"another writer")
            raise OSError("second installation failed")
        link(stage, destination)

    monkeypatch.setattr(os, "link", replace_between_links)
    with pytest.raises(OSError, match="second installation failed"):
        save_new_documents([(report, {}), (request, {})])
    assert report.read_bytes() == b"another writer"
    assert not request.exists()


def test_new_pair_preserves_documents(tmp_path):
    report, request = tmp_path / "one", tmp_path / "two"
    save_new_documents([(report, {"report": 1}), (request, {"request": 2})])
    assert report.read_text() == '{\n  "report": 1\n}\n'
    assert request.read_text() == '{\n  "request": 2\n}\n'
