"""Verify source keys and negative category calls in the draft material crosswalk (#1678, #1679)."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/adhoc/link_rhea_material_accessions.py"
SPEC = importlib.util.spec_from_file_location("rhea_material_lookup", SCRIPT)
lookup = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(lookup)


def test_source_local_key_and_original_row_digest_are_independent(tmp_path):
    key = "KGMVOCABv1:492db3bbd3f615b4b4aea78d30239129cf0c534df290b1f749de5fc384a4e7ea"
    raw = (
        f"producer\trole\tsource_id\tlabel\ttarget_id\nRhea\treaction_input\t{key}\t\t\n"
    ).encode()
    path = tmp_path / "vocabulary.tsv"
    path.write_bytes(raw)
    source = lookup.source_keys(path, lookup.sha(raw))
    event = {
        "source_material_id": "rheav:Compound_14707",
        "original_source_key": key,
        "source_evidence_sha256": source[key],
    }
    assert lookup.original_key(event, source) == key
    with pytest.raises(ValueError, match="original KGM key"):
        lookup.original_key({**event, "source_material_id": "rheav:Compound_14708"}, source)
    with pytest.raises(ValueError, match="frozen material row"):
        lookup.original_key({**event, "source_evidence_sha256": "a" * 64}, source)


def test_all_native_owners_keep_their_category_and_graph_id():
    record = {"mim_id": "MIM:0000001", "preferred_term": "polymer", "mapping_status": "UNMAPPED"}
    row = {**record, "kgm_id": "MIM.ingredient:0000001", "inventory_categories": ""}
    assert lookup.matches_native_category(row, record) is False
    positive = {**record, "inventory_categories": [lookup.CATEGORY]}
    with pytest.raises(ValueError, match="native reaction-input category"):
        lookup.matches_native_category(row, positive)
    with pytest.raises(ValueError, match="native reaction-input category"):
        lookup.matches_native_category({**row, "inventory_categories": lookup.CATEGORY}, record)
    with pytest.raises(ValueError, match="native owner disagree"):
        lookup.matches_native_category({**row, "kgm_id": "MIM.ingredient:0000002"}, record)
