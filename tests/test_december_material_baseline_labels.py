"""Regression for MIM #1640: only independent, whole-material vocabulary is emitted."""

import importlib.util
import sqlite3
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/adhoc/collect_december_material_baseline.py"
spec = importlib.util.spec_from_file_location("december_material_baseline", SCRIPT)
baseline = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baseline)


def test_requires_independent_whole_name_and_preserves_chemical_locants():
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE statements(subject,predicate,value,object)")
        for curie, label in (
            ("CHEBI:1", "1,2-propanediol"),
            ("CHEBI:2", "other compound"),
            ("CHEBI:3", "obsolete entry"),
        ):
            db.executemany(
                "INSERT INTO statements VALUES (?,?,?,NULL)",
                [
                    (curie, "rdfs:label", label),
                    (curie, "chemrof:inchi_string", "InChI=1S/example"),
                    (curie, "chemrof:inchi_key_string", "AAAAAAAAAAAAAA-BBBBBBBBBB-C"),
                    (curie, "oio:hasExactSynonym", "ambiguous name"),
                ],
            )
        db.execute("INSERT INTO statements VALUES ('CHEBI:3','owl:deprecated','true',NULL)")
        terms = {
            "1,2-propanediol",
            "Agar",
            "ambiguous name",
            "obsolete entry",
            "new label",
            "other compound stock",
        }
        names = baseline.positive_names(db, terms, {"agar", "new label", "other compound stock"})
    assert baseline.independent_label("1,2-propanediol", names) == (
        "1,2-propanediol",
        "independent_chebi_whole_name",
    )
    assert baseline.independent_label("Agar", names) == ("Agar", "named_generic_in_registry")
    for term in ("ambiguous name", "obsolete entry", "new label", "other compound stock"):
        assert baseline.independent_label(term, names)[0] == ""


@pytest.mark.parametrize(
    "label",
    [
        "Agar (2 mg)",
        "1 mL water",
        "water; prepare separately",
        "water at pH 6",
        "sample-associated material",
        "water from strain A",
        "material 2%",
        "Agar\tsterile",
    ],
)
def test_context_is_suppressed_even_if_independently_indexed(label):
    assert baseline.independent_label(
        label, {baseline.material_key(label): "independently indexed"}
    ) == ("", "context_quantity_or_empty")


def test_closed_chemical_nomenclature_does_not_admit_raw_qualifiers():
    assert baseline.CHEMICAL_SALT.fullmatch("Iron(II) sulfate heptahydrate")
    assert not baseline.CHEMICAL_SALT.fullmatch("Iron(II) sulfate for sample A")
    assert not baseline.CHEMICAL_SALT.fullmatch("Cell suspension")
