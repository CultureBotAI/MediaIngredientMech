"""Distinct current ontology entries can share a full chemical structure even under different names."""

import csv
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
from shortlist_defined_kgm_materials import structural_collisions


def test_identical_active_structure_finds_unselected_counterpart_and_ignores_obsolete():
    """Reproduce the CHEBI:77939/747525 collision even when only one is in the selected run."""
    key = "LKOJGSWUMISDOF-UHFFFAOYSA-M"
    complete_inchi = "InChI=1S/full-structure-for-this-fixture"
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE statements(subject,predicate,value,object)")
        metadata = {}
        for sid in ("CHEBI:77939", "CHEBI:747525", "CHEBI:1", "CHEBI:2"):
            value = "InChI=1S/different-full-structure" if sid == "CHEBI:2" else complete_inchi
            db.executemany(
                "INSERT INTO statements VALUES (?,?,?,NULL)",
                [(sid, "chemrof:inchi_key_string", key), (sid, "chemrof:inchi_string", value)],
            )
            metadata[sid] = {"chemrof:inchi_string": {value}, "chemrof:inchi_key_string": {key}}
        db.execute("INSERT INTO statements VALUES ('CHEBI:1','owl:deprecated','true',NULL)")
        assert structural_collisions(db, metadata, {"CHEBI:77939"}) == {
            "CHEBI:77939": {"CHEBI:747525"}
        }
        assert structural_collisions(db, metadata, {"CHEBI:2"}) == {}


def test_published_review_list_matches_its_evidence_receipt():
    reports = Path(__file__).resolve().parents[1] / "reports/kgm_material_intake_20261207"
    receipt = json.loads((reports / "chebi-review-summary.json").read_bytes())
    projection = reports / "chebi-review-ids.tsv"
    assert hashlib.sha256(projection.read_bytes()).hexdigest() == receipt["files"][projection.name]
    with projection.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        assert reader.fieldnames == ["chebi_id", "evidence_class", "evidence_sha256"]
        rows = list(reader)
    ids = {row["chebi_id"] for row in rows}
    assert len(rows) == len(ids) == receipt["qualifying_distinct_chebi"]
    assert ids.isdisjoint(receipt["reserved_draft_ids"])
    assert ids.isdisjoint(receipt["identical_active_structure_alternatives"])
    assert Counter(row["evidence_class"] for row in rows) == receipt["best_role_by_endpoint"]
    assert sum(receipt["source_outcomes"].values()) == receipt["source_pairs"]
