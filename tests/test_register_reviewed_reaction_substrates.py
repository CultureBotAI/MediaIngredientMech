"""Check the material-only native category write and preservation of previous records, 2026-12-08."""

import importlib
from pathlib import Path

import pytest
import yaml


@pytest.fixture
def module(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
    return importlib.import_module("register_reviewed_reaction_substrates")


def test_existing_owner_retains_all_chemical_fields_and_other_categories(module):
    row = {
        "source_id": "CHEBI:15377",
        "source_evidence_sha256": "a" * 64,
        "identity_evidence_sha256": "b" * 64,
    }
    rec = {
        "mim_id": "MIM:0000082",
        "preferred_term": "water",
        "identifier": "CHEBI:15377",
        "mapping_status": "MAPPED",
    }
    module.append_category(rec, row, "2026-12-08T00:00:00+00:00")
    assert rec["mim_id"] == "MIM:0000082" and rec["identifier"] == "CHEBI:15377"
    assert rec["inventory_categories"] == ["BIOCHEMICAL_REACTION_SUBSTRATE"]
    proof = rec["curation_history"][-1]["inventory_category_evidence"]
    assert proof["source"] == "Rhea" and proof["source_material_id"] == "CHEBI:15377"
    assert proof["identity_evidence_sha256"] == row["identity_evidence_sha256"]
    assert "occurrence_statistics" not in rec
    with pytest.raises(ValueError, match="already"):
        module.append_category(rec, row, "2026-12-08T00:00:00+00:00")


def test_collection_updates_keep_previous_order_and_preserve_unselected_member_bytes(module):
    first = {
        "mim_id": "MIM:0000001",
        "preferred_term": "one",
        "mapping_status": "MAPPED",
        "identifier": "CHEBI:1",
    }
    second = {**first, "mim_id": "MIM:0000002", "preferred_term": "two", "identifier": "CHEBI:2"}
    third = {**first, "mim_id": "MIM:0000003", "preferred_term": "three", "identifier": "CHEBI:3"}
    baseline = {
        "generation_date": "2026-08-01",
        "total_count": 2,
        "mapped_count": 2,
        "unmapped_count": 0,
        "ingredients": [first, second],
    }
    old = yaml.safe_dump(baseline, sort_keys=False).encode()
    changed = {**second, "inventory_categories": [module.CATEGORY]}
    new = module.collection(old, {second["mim_id"]: changed}, [third], "2026-12-08")
    result = yaml.safe_load(new)
    assert result["ingredients"] == [first, changed, third]
    assert yaml.safe_dump([first], sort_keys=False).encode() in new
    assert result["total_count"] == result["mapped_count"] == 3
    with pytest.raises(ValueError, match="diverges"):
        module.collection(
            old, {second["mim_id"]: {**changed, "preferred_term": "incorrect"}}, [], "2026-12-08"
        )


def test_no_canonical_rows_for_category_only_updates(module):
    baseline = b"# untouched canonical table\nsubject_id\tobject_id\n"
    assert module.canonical_rows(baseline, [], "2026-12-08") == baseline


def test_long_multibyte_chemical_labels_have_portable_distinct_filenames(module):
    label = "β" * 400
    a = module.owner_filename(label, "CHEBI:10")
    b = module.owner_filename(label, "CHEBI:11")
    assert a != b and a.endswith("CHEBI_10") and b.endswith("CHEBI_11")
    assert len(("." + a + ".yaml.12345678.tmp").encode()) <= 255
    assert module.owner_filename("benzyl acetate", "CHEBI:52051") == "Benzyl_acetate"
