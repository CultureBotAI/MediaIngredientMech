"""Validate the candidate owner-only and abstained groups across every output field."""

import csv
import json
import shutil
from pathlib import Path

import pytest

from scripts import check_unified_rejections as gate

ROOT = Path(__file__).resolve().parents[1]
DECISIONS = ROOT / "reports/successor_unified_20261208/unified_source_owner_decisions.json"
FIELDS = ["ingredient_name", "occurrence_count", *gate.IDENTITY_COLUMNS, "mapping_status", "synonyms"]


def fixture(root):
    ledger = root / "mappings/unified_mapping_rejections.tsv"
    ledger.parent.mkdir()
    shutil.copyfile(gate.LEDGER, ledger)
    shutil.copyfile(DECISIONS, ledger.with_name(DECISIONS.name))
    rows = []
    for item in json.loads(DECISIONS.read_text())["decisions"]:
        owner = root / item["owner_record"]
        owner.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / item["owner_record"], owner)
        row = dict.fromkeys(FIELDS, "")
        row.update(ingredient_name=item["source_label"], occurrence_count=str(item["source_rows"]))
        if item["decision"] == "PERMANENT_OWNER":
            row.update(mim_id=item["permanent_owner"], mapping_status="MIM_OWNER_ONLY")
        else:
            row.update(mapping_status="SOURCE_ABSTAIN")
        rows.append(row)
    return ledger, rows


def checked(root, rows, ledger):
    path = root / "output.tsv"
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, delimiter="\t", fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return gate.check(path, ledger)


def test_candidate_has_thirty_six_permanent_owner_occurrences_and_forty_two_abstentions(tmp_path):
    ledger, rows = fixture(tmp_path)
    assert sum(int(r["occurrence_count"]) for r in rows if r["mim_id"] == "MIM:0001680") == 36
    assert sum(int(r["occurrence_count"]) for r in rows if not r["mim_id"]) == 42
    assert not checked(tmp_path, rows, ledger)


@pytest.mark.parametrize("field", [*gate.IDENTITY_COLUMNS, "synonyms", "mapping_status", "occurrence_count"])
def test_scope_refuses_changed_identity_metadata_or_counts(tmp_path, field):
    ledger, rows = fixture(tmp_path)
    for row in rows:
        row[field] = "wrong"
    assert len(checked(tmp_path, rows, ledger)) >= len(rows)


def test_substituted_and_missing_groups_fail_even_with_same_total(tmp_path):
    ledger, rows = fixture(tmp_path)
    assert checked(tmp_path, [*rows[1:], rows[-1]], ledger)


@pytest.mark.parametrize("owner", ["cas:17830-18-1", "MIM:0001680", "kgmicrobe.compound:mgso4_x_6_h2o"])
def test_other_names_of_the_previous_and_current_owner_keep_the_original_veto(tmp_path, owner):
    ledger, rows = fixture(tmp_path)
    other = dict.fromkeys(FIELDS, "")
    other.update(ingredient_name="Alternate source", mim_id=owner, chebi_id="CHEBI:32599")
    assert any("republishes rejected" in s for s in checked(tmp_path, rows + [other], ledger))


@pytest.mark.parametrize("field,value", [("permanent_owner", "MIM:0009999"),
                                          ("scientific_id", "cas:wrong")])
def test_other_selector_for_the_same_hashed_owner_is_refused(tmp_path, field, value):
    ledger, rows = fixture(tmp_path)
    path = ledger.with_name(DECISIONS.name)
    doc = json.loads(path.read_text())
    doc["decisions"][0][field] = value
    path.write_text(json.dumps(doc))
    assert any("disagree with reviewed native owner" in s for s in checked(tmp_path, rows, ledger))


def test_conflicting_duplicate_decision_key_is_refused(tmp_path):
    ledger, rows = fixture(tmp_path)
    path = ledger.with_name(DECISIONS.name)
    path.write_text(path.read_text().replace('"decision": "ABSTAIN"',
                    '"decision": "PERMANENT_OWNER", "decision": "ABSTAIN"', 1))
    assert any("duplicate source decision" in s for s in checked(tmp_path, rows, ledger))
