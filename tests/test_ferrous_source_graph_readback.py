"""Regression checks for the two-way source graph review in MIM #1836."""

import json

import pytest

from scripts.adhoc.verify_mediadive_ferrous_coordinates import count_source_edges


def test_source_record_and_locator_must_agree_in_both_directions():
    coordinate = "mediadive.solution:1#recipe/1"
    record = {"compound_id": 12}
    edge = {
        "source_assertion_id": coordinate,
        "source_record": json.dumps(record),
        "subject": "mediadive.solution:1",
        "predicate": "biolink:has_part",
        "object": "CHEBI:75836",
    }
    originals = {coordinate: ({}, record)}
    assert count_source_edges([edge], originals) == 1
    with pytest.raises(ValueError, match="membership differ"):
        count_source_edges([edge, {**edge, "source_assertion_id": ""}], originals)
    with pytest.raises(ValueError, match="membership differ"):
        count_source_edges([{**edge, "source_record": json.dumps({"compound_id": 13})}], originals)
    with pytest.raises(ValueError, match="omits original"):
        count_source_edges([], originals)
