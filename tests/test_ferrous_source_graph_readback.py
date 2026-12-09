"""Regression checks for the two-way source graph review in MIM #1836."""

import json

import pytest

from scripts.adhoc.verify_mediadive_ferrous_coordinates import count_source_edges


@pytest.mark.parametrize(("source_id", "target"), [(12, "CHEBI:75836"), (16, "FOODON:03315426")])
def test_source_record_and_locator_must_agree_in_both_directions(source_id, target):
    coordinate = "mediadive.solution:1#recipe/1"
    record = {"compound_id": source_id}
    edge = {
        "source_assertion_id": coordinate,
        "source_record": json.dumps(record),
        "subject": "mediadive.solution:1",
        "predicate": "biolink:has_part",
        "object": target,
    }
    originals = {coordinate: ({}, record)}

    def count(edges):
        return count_source_edges(edges, originals, compound_id=source_id, target=target)

    assert count([edge]) == 1
    with pytest.raises(ValueError, match="Different original"):
        count([{**edge, "object": "unverified:1"}])
    with pytest.raises(ValueError, match="membership differ"):
        count([edge, {**edge, "source_assertion_id": ""}])
    with pytest.raises(ValueError, match="membership differ"):
        count([{**edge, "source_record": json.dumps({"compound_id": 13})}])
    with pytest.raises(ValueError, match="omits original"):
        count([])
