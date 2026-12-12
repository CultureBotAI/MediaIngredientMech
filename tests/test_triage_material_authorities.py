"""Keep material-review inputs pinned when a source is updated during use, #1692."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
from triage_substrate_owners import frozen_bytes, sha, verified_chemistry  # noqa: E402


def test_verified_buffers_are_independent_of_later_editions(tmp_path):
    doc = tmp_path / "roster.json"
    doc.write_bytes(b'{"edition":1}')
    digest = sha(doc.read_bytes())
    selected = frozen_bytes(doc, digest)
    doc.write_bytes(b'{"edition":2}')
    assert selected == b'{"edition":1}'
    with pytest.raises(ValueError, match="Changed input"):
        frozen_bytes(doc, digest)

    catalog = tmp_path / "materials.db"
    with closing(sqlite3.connect(catalog)) as db:
        db.execute("CREATE TABLE materials(label TEXT)")
        db.execute("INSERT INTO materials VALUES ('first edition')")
        db.commit()
    digest = sha(catalog.read_bytes())
    with verified_chemistry(catalog, digest) as snapshot:
        with closing(sqlite3.connect(catalog)) as updated:
            updated.execute("UPDATE materials SET label='second edition'")
            updated.commit()
        assert snapshot.execute("SELECT label FROM materials").fetchall() == [("first edition",)]
    with (
        pytest.raises(ValueError, match="Changed chemical authority"),
        verified_chemistry(catalog, digest),
    ):
        pass
