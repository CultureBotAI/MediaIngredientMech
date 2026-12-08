"""Check that a locally registered unmapped ingredient has no external mapping, December 2026."""

import importlib
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml


@pytest.fixture
def helper(monkeypatch):
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
    return importlib.import_module("intake_mediadive_source_owners")


def test_unmapped_collection_append_increments_only_its_own_counter(helper):
    old = {
        "generation_date": "2026-12-01",
        "total_count": 1,
        "mapped_count": 0,
        "unmapped_count": 1,
        "ingredients": [{"preferred_term": "earlier", "mapping_status": "UNMAPPED"}],
    }
    new = {"preferred_term": "new", "mapping_status": "UNMAPPED"}
    original = yaml.safe_dump(old, sort_keys=False).encode()
    output = helper.native.aggregate_with(original, [new], "2026-12-08", status="UNMAPPED")
    after = yaml.safe_load(output)
    assert [after["total_count"], after["mapped_count"], after["unmapped_count"]] == [2, 0, 2]
    assert after["ingredients"] == old["ingredients"] + [new]
    with pytest.raises(ValueError, match="status"):
        helper.native.aggregate_with(original, [new], "2026-12-08", status="MAPPED")


def test_salt_source_rejects_substituting_an_external_authority(helper):
    case = {
        "decision": "propose_new_source_local_unmapped",
        "external_id_suggestion": "CHEBI:29924",
        "legacy_role_rows": [],
    }
    with pytest.raises(ValueError, match="unmapped salt"):
        helper.check_form(SimpleNamespace(source=helper.SALT), case, {}, None)
