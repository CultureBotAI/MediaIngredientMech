"""Check scientific scope and native source/row binding for the #2074 stock intake."""

import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
import prepare_nested_stock_intake_2074 as intake

SOURCE_COORDINATE = "mediadive.solution:123#recipe/1"


def entry_for(row):
    raw = intake.encoded(row)
    return {
        "source_assertion_id": SOURCE_COORDINATE,
        "source_record": raw.decode(),
        "source_record_sha256": intake.sha(raw),
        "retained_identifier": intake.KEY,
        "source_input_sha256": intake.PINS["solutions"],
        "disposition": "native_reference_retained",
        "child_status": "present",
    }


def test_bound_position_contains_only_commitments():
    row = {"solution_id": 5980, "compound_id": None, "solution": "example"}
    entry = entry_for(row)
    result = intake.bind_coordinate(SOURCE_COORDINATE, intake.encoded(row), entry, "example")
    assert result == {
        "coordinate_sha256": intake.sha(SOURCE_COORDINATE.encode()),
        "source_record_sha256": intake.sha(intake.encoded(row)),
        "native_audit_row_sha256": intake.sha(intake.encoded(entry)),
    }


@pytest.mark.parametrize(
    "changed_source, changed_audit",
    [
        ({"compound_id": 5980}, {}),
        ({"solution_id": 5980.0}, {}),
        ({"solution_id": 123}, {}),
        ({"solution": "distinct stock"}, {}),
        ({}, {"source_assertion_id": "mediadive.solution:123#recipe/2"}),
        ({}, {"retained_identifier": "mediadive.ingredient:5980"}),
        ({}, {"source_record_sha256": "0" * 64}),
        ({}, {"child_status": "missing"}),
        ({}, {"disposition": "same_material"}),
    ],
)
def test_changed_role_location_or_native_row_is_refused(changed_source, changed_audit):
    row = {"solution_id": 5980, "compound_id": None, "solution": "example", **changed_source}
    with pytest.raises(ValueError, match="Original nested material role"):
        intake.bind_coordinate(
            SOURCE_COORDINATE, intake.encoded(row), entry_for(row) | changed_audit, "example"
        )


def test_same_name_under_another_source_id_does_not_receive_stock_777():
    stock = intake.SELENITE_TUNGSTATE
    row = {"solution_id": 777, "compound_id": None, "solution": "same stock name"}
    entry = entry_for(row) | {"retained_identifier": stock.source_id}
    assert intake.bind_coordinate(
        SOURCE_COORDINATE, intake.encoded(row), entry, row["solution"], stock
    )
    other = row | {"solution_id": 1725}
    other_entry = entry_for(other) | {"retained_identifier": "mediadive.solution:1725"}
    with pytest.raises(ValueError, match="Original nested material role"):
        intake.bind_coordinate(
            SOURCE_COORDINATE, intake.encoded(other), other_entry, row["solution"], stock
        )


def test_two_embedded_copies_are_one_coordinate_and_the_full_homonym_set_is_bound(
    monkeypatch, tmp_path
):
    stock = replace(
        intake.SELENITE_TUNGSTATE, positions=1, definition_copies=2, embedded_references=2
    )
    solutions = {str(n): {"id": n, "name": "identical", "recipe": []} for n in stock.homonyms}
    row = {"solution_id": 777, "compound_id": None, "solution": "identical"}
    solutions["1"] = {"id": 1, "name": "parent", "recipe": [row]}
    inputs = {
        "solutions": solutions,
        "media_detailed": {
            str(n): {"solutions": [solutions["1"], solutions["777"]]} for n in (1, 2)
        },
        "catalogue": {"data": [{"id": 1}, {"id": 2}]},
    }
    monkeypatch.setattr(intake, "capture", lambda path, *_: intake.encoded(inputs[path.stem]))
    definition, positions = intake.original_positions(tmp_path, stock)
    assert definition["id"] == 777
    assert positions == {"mediadive.solution:1#recipe/1": intake.encoded(row)}
    with pytest.raises(ValueError, match="Different embedded reference count"):
        intake.original_positions(tmp_path, replace(stock, embedded_references=1))
    del solutions["1725"]
    with pytest.raises(ValueError, match="Different same-name stock definitions"):
        intake.original_positions(tmp_path, stock)
