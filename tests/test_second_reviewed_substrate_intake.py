"""Ensure held or mismatched chemical evidence cannot enter the native intake, 2026-12-08."""

import importlib
from pathlib import Path

import pytest


@pytest.fixture
def intake(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
    return importlib.import_module("intake_second_reviewed_cohort")


def test_reviewed_scope_refuses_missing_positions_and_positive_fields_on_holds(intake):
    rows = [
        {"ordinal": i, "chebi_id": f"CHEBI:{i}", "decision": "HOLD", "reason": "Unresolved form."}
        for i in range(1, 85)
    ]
    assert intake.decisions(rows, rows[:42], rows[42:]) == rows
    with pytest.raises(ValueError, match="halves"):
        intake.decisions(rows, rows[:41], rows[42:])
    with pytest.raises(ValueError, match="scope"):
        intake.decisions(rows, rows[:42], list(reversed(rows[42:])))
    rows[0]["source"] = {}
    with pytest.raises(ValueError, match="fields"):
        intake.decisions(rows, rows[:42], rows[42:])


def test_archive_identity_screen_checks_terms_and_structure_without_optional_crossrefs(intake):
    facts = {"oio:hasAlternativeId": {"CHEBI:2"}, "chemrof:inchi_key_string": {"STRUCTURE"}}
    assert intake.predecessor.strong_ids("CHEBI:1", facts) == {"CHEBI:1", "CHEBI:2", "STRUCTURE"}


def test_original_shape_requires_qualified_substrate_and_matching_secondary_id(intake):
    term = "CHEBI:15377"
    review = {
        "chebi_id": term,
        "source": {
            "kind": "bacdive_catalog",
            "position": 0,
            "label": "water",
            "role": "assimilation",
        },
    }
    source = {
        "name": "water",
        "chebi_id": ["15377"],
        "utilization_test_types": ["assimilation"],
        "utilization_count": [1],
        "pubchem_cid": ["962"],
    }
    inputs = (review, [source], [], {(term, "water")}, {"water"})
    assert intake.scoped_source(*inputs, {"pubchem:962"})[0] == "BacDive_assay_catalog"
    with pytest.raises(ValueError, match="PubChem"):
        intake.scoped_source(*inputs, set())
    review["source"]["role"] = "untyped"
    with pytest.raises(ValueError, match="role"):
        intake.scoped_source(*inputs, {"pubchem:962"})


def test_original_scalar_must_agree_on_material_and_literal_chemical_id(intake):
    review = {
        "chebi_id": "CHEBI:15377",
        "source": {
            "kind": "scalar",
            "line": 2,
            "table_sha256": intake.SCALARS,
            "producer": "bacdive",
            "role": "native_tested_utilization_substrate",
            "source_id": "material:water",
            "label": "water",
        },
    }
    row = {k: review["source"][k] for k in ("producer", "role", "source_id", "label")}
    row["target_id"] = "CHEBI:15377"
    assert (
        intake.scoped_source(review, [], [row], set(), {"water"}, set())[0]
        == "BacDive_material_vocabulary"
    )
    row["target_id"] = ""
    with pytest.raises(ValueError, match="native source material"):
        intake.scoped_source(review, [], [row], set(), {"water"}, set())
