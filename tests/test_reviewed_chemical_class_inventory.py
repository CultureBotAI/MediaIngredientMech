"""Exercise the real native class schema, class evidence and KGM projection without molecular claims."""

import importlib
from pathlib import Path

import pytest


def test_native_class_record_and_sssom(tmp_path, monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts/adhoc"))
    classes = importlib.import_module("register_reviewed_chemical_classes")
    row = {
        "source_id": "CHEBI:4986",
        "preferred_name": "fatty acid methyl ester",
        "source_evidence_sha256": "1" * 64,
        "authority_definition_sha256": "2" * 64,
        "identity_evidence_sha256": "3" * 64,
    }
    record = classes.class_record(row)
    classes.intake.append_category(record, row, "2026-12-08T00:00:00+00:00")
    record["mim_id"] = "MIM:0008819"
    raw = classes.native.serialized(record, classes.native.SCHEMA, "IngredientRecord")
    assert classes.native.document(raw) == record
    assert record["ingredient_type"] == "CHEMICAL_CLASS"
    assert not {"chemical_properties", "components", "occurrence_statistics"} & record.keys()
    orig = (root / classes.native.SSSOM).read_bytes()
    result = classes.intake.canonical_rows(orig, [record], "2026-12-08")
    assert (
        "Reviewed Rhea class identity and frozen ChEBI definition"
        in result.splitlines()[-1].decode()
    )
    assert b"structure" not in result.splitlines()[-1]
    wrong = {**record, "ingredient_type": "NO_SUCH_CLASS_TYPE"}
    with pytest.raises(Exception, match="validat"):
        classes.native.serialized(wrong, classes.native.SCHEMA, "IngredientRecord")
