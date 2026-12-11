import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import prepare_december_correction_request as request

from mediaingredientmech.stable_ids import build_record_index


def test_prospective_input_check_cannot_create_a_correction_request():
    with pytest.raises(ValueError, match="restricted to the input check"):
        request.run(SimpleNamespace(command="draft", prospective_validator=True))


def test_unsigned_operation_preserves_original_votes():
    old = {"mim_id": "MIM:0001521", "primary": {"old": 1}, "skeptic": {"old": 2}}
    assert request.unsigned_operations([old]) == [
        {"mim_id": "MIM:0001521", "primary": None, "skeptic": None}
    ]
    assert (old["primary"], old["skeptic"]) == ({"old": 1}, {"old": 2})


def test_projected_owner_uses_current_writer_output(tmp_path):
    target = Path(__file__).resolve().parents[1]
    raw = (
        b"# An original comment is not serialized into the owner.\n"
        b"identifier: UNMAPPED_1\npreferred_term: Sample\nmapping_status: UNMAPPED\n"
        b"mim_id: MIM:0000001\n"
    )
    (tmp_path / "proposal.yaml").write_bytes(raw)
    after = request.api.load_yaml(raw)
    mid, name = after["mim_id"], "data/ingredients/unmapped/Sample.yaml"
    delta = {"preferred_term": {}}
    correction = SimpleNamespace(
        native=lambda: request.api,
        build_record_index=build_record_index,
        _validate_change=lambda *args: delta,
        validate_records=lambda *args: None,
    )
    operation = {
        "before": {"path": name},
        "after_path": name,
        "evidence": [],
        "proposal": {"path": "proposal.yaml", "sha256": request.api.sha(raw)},
    }
    changes, hashes = request.check_proposals(
        correction,
        target,
        {name: dict(after, preferred_term="Before")},
        {mid: operation},
        [mid],
        request.api.Inputs(tmp_path),
        "2026-12-09T00:00:00Z",
        None,
    )
    expected = request.api.serialized(after, target / request.api.SCHEMA)
    assert expected != raw
    assert changes == {mid: ["preferred_term"]}
    assert hashes == {name: request.api.sha(expected)}


@pytest.mark.parametrize(
    "field,value", [("identifier", "claimed"), ("legacy_identifiers", ["claimed"])]
)
def test_replacement_checks_other_primaries_and_aliases(field, value):
    correction = SimpleNamespace(build_record_index=build_record_index)
    records = {
        "owner": {
            "mim_id": "MIM:0000001",
            "identifier": "before",
            "legacy_identifiers": ["claimed"],
        },
        "other": {"mim_id": "MIM:0000002", "identifier": "other"},
    }
    replacements = {"MIM:0000001": ("owner", "claimed")}
    request.check_identifier_ownership(correction, records, replacements)
    records["other"][field] = value
    with pytest.raises(ValueError, match="collides"):
        request.check_identifier_ownership(correction, records, replacements)


def test_completed_intake_does_not_qualify_as_four_owner_source(tmp_path):
    # Same COMPLETE state as a qualification, different native capability.
    path = tmp_path / request.profile.APPLICATION
    path.parent.mkdir(parents=True)
    raw = request.api.encoded({"state": "COMPLETE", "capability": "expanded-intake"})
    path.write_bytes(raw)
    with pytest.raises(ValueError, match="four-owner source qualification"):
        request.qualification(
            request.api.Inputs(tmp_path),
            request.api.sha(raw),
            None,
            None,
            {},
            datetime.now(timezone.utc),
        )
