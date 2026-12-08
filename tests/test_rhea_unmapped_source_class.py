"""Verify the real closed native transaction's distinct unmapped collection path, December 2026."""

import importlib
from pathlib import Path

import yaml


def test_unmapped_only_counts_and_canonical_edges(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
    mod = importlib.import_module("register_reviewed_reaction_substrates")
    base = {
        "total_count": 1,
        "generation_date": "2026-01-01",
        "mapped_count": 0,
        "unmapped_count": 1,
        "ingredients": [
            {
                "mim_id": "MIM:0000001",
                "mapping_status": "UNMAPPED",
                "preferred_term": "first",
                "identifier": "UNMAPPED_0001",
            }
        ],
    }
    second = {
        **base["ingredients"][0],
        "mim_id": "MIM:0000002",
        "identifier": "UNMAPPED_0002",
        "preferred_term": "second",
    }
    updated = yaml.safe_load(
        mod.collection(
            yaml.safe_dump(base, sort_keys=False).encode(),
            {},
            [second],
            "2026-12-08T00:00:00Z",
            group="unmapped",
        )
    )
    assert updated["total_count"] == updated["unmapped_count"] == 2 and updated["mapped_count"] == 0
    assert updated["ingredients"] == base["ingredients"] + [second]
    old = b"# existing canonical table\n"
    assert mod.canonical_rows(old, [], "2026-12-08") == old
