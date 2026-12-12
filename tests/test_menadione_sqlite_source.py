"""Check descriptor-bound SQLite selection in the historical menadione audit (#1891)."""

import hashlib
import os
import sqlite3
from contextlib import closing
from types import SimpleNamespace
from urllib.parse import unquote, urlsplit

import pytest

from scripts.adhoc import recheck_menadione_1822 as audit


def database(path, label):
    with closing(sqlite3.connect(path)) as db:
        db.execute("CREATE TABLE statements(subject, predicate, value)")
        db.execute(
            "INSERT INTO statements VALUES (?, 'rdfs:label', ?)", (audit.TARGET, label)
        )
        db.commit()


@pytest.mark.parametrize("force_stream_copy", [False, True])
def test_temporary_source_selection_change_never_reaches_sqlite(
    tmp_path, monkeypatch, force_stream_copy
):
    original = tmp_path / "selected.db"
    other = tmp_path / "other.db"
    locator = tmp_path / "input.db"
    database(original, "reviewed")
    database(other, "other edition")
    locator.symlink_to(original)
    monkeypatch.setattr(
        audit, "DB_SHA", hashlib.sha256(original.read_bytes()).hexdigest()
    )
    if force_stream_copy:
        monkeypatch.setattr(audit, "_clone_from_open_file", lambda *_: False)
    original_digest = hashlib.file_digest
    original_connect = sqlite3.connect
    queried = []

    def switch_after_hash(stream, digest):
        result = original_digest(stream, digest)
        locator.unlink()
        locator.symlink_to(other)
        return result

    def reopen_then_restore(database_uri, **kwargs):
        db = original_connect(database_uri, **kwargs)
        locator.unlink()
        locator.symlink_to(original)
        selected = audit.Path(unquote(urlsplit(database_uri).path))
        queried.append(selected)
        assert urlsplit(database_uri).query == "mode=ro&immutable=1"
        assert not os.path.samefile(selected, original)
        assert selected.stat().st_mode & 0o222 == 0
        return db

    monkeypatch.setattr(audit.hashlib, "file_digest", switch_after_hash)
    monkeypatch.setattr(audit.sqlite3, "connect", reopen_then_restore)
    assert audit.chemical_statements(locator) == {("rdfs:label", "reviewed")}
    assert len(queried) == 1 and not queried[0].exists()
    assert locator.resolve() == original


def test_no_clone_and_insufficient_space_refuses_before_copy(tmp_path, monkeypatch):
    original = tmp_path / "original.db"
    database(original, "reviewed")
    monkeypatch.setattr(audit, "_clone_from_open_file", lambda *_: False)
    monkeypatch.setattr(audit.shutil, "disk_usage", lambda _: SimpleNamespace(free=0))
    monkeypatch.setattr(
        audit.shutil, "copyfileobj", lambda *_: pytest.fail("unexpected copy")
    )
    with pytest.raises(ValueError, match="Insufficient space"):
        audit.chemical_statements(original)
