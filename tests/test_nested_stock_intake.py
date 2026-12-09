"""Check scientific scope and native source/row binding for the #2074 stock intake."""

import sys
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
