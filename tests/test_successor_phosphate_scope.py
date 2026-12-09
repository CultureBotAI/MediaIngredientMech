"""Regression cases for the source-position conservation finding in MIM #1739."""

import json

import pytest

from scripts.adhoc.review_successor_mediadive_phosphate import SOURCE, reconcile


def test_reverse_conservation():
    row = {"compound_id": 11, "compound": "KH2PO4"}
    solution = {"id": 1, "recipe": [row]}
    solutions = {"1": solution}
    media = {"m": {"solutions": [solution, solution]}}
    edge = {
        "source_assertion_id": "mediadive.solution:1#recipe/1",
        "subject": "mediadive.solution:1",
        "predicate": "biolink:has_part",
        "object": SOURCE,
        "source_record": json.dumps(row),
    }
    selected, repeated, count = reconcile(solutions, media, [edge])
    assert count == len(selected) == 1
    assert repeated[edge["source_assertion_id"]] == 2
    with pytest.raises(ValueError, match="Outer and inner solution identifiers"):
        reconcile({"1": solution, "2": solution}, media, [edge])
    extra = {"id": 2, "recipe": [row]}
    with pytest.raises(ValueError, match="Unexpected phosphate position in medium detail"):
        reconcile(solutions, {"m": {"solutions": [solution, extra]}}, [edge])
    wrong_copy = {"id": 1, "recipe": [{"compound_id": 17}]}
    with pytest.raises(ValueError, match="Conflicting repeated medium-detail position"):
        reconcile(solutions, {"m": {"solutions": [solution, wrong_copy]}}, [edge])
    with pytest.raises(ValueError, match="Unexpected phosphate position in ordinary graph"):
        reconcile(
            solutions,
            media,
            [edge, {**edge, "object": "MIM:other", "source_assertion_id": "unexpected"}],
        )
    with pytest.raises(ValueError, match="Repeated ordinary phosphate position"):
        reconcile(solutions, media, [edge, edge])
