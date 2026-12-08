"""Check the material-only native category write and preservation of previous records, 2026-12-08."""

import hashlib
import importlib
import json
import subprocess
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


def test_full_intake_checks_genuine_independent_canary(module, tmp_path, monkeypatch):
    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "user.name=fixture", "-c", "user.email=fixture@invalid.example", *args],
            cwd=tmp_path,
        )

    git("init", "-q")
    git("commit", "-qm", "fixture base", "--allow-empty")
    baseline = git("rev-parse", "HEAD").decode().strip()
    member = "data/owner.yaml"
    for name in (member, "mappings/table.tsv"):
        path = tmp_path / name
        path.parent.mkdir()
        path.write_text("fixture\n")
    git("add", "data", "mappings")
    git("commit", "-qm", "original one-record fixture")
    tip = git("rev-parse", "HEAD").decode().strip()
    monkeypatch.setattr(module.native, "git", git)
    monkeypatch.setattr(module, "CANARY_COMMIT", tip)
    row = {"source_id": module.CANARY}
    sha = module.native.file_sha(tmp_path / member)
    receipt = tmp_path / "applied.json"
    receipt.write_text(
        json.dumps(
            {
                "members": {
                    module.CANARY: {
                        "mim_id": "MIM:0003444",
                        "owner_sha256": sha,
                        "owner_path": member,
                    }
                },
                "draft_sha256": {member: sha},
                "canary_row_sha256": module.digest_json(row),
            }
        )
    )
    monkeypatch.setattr(module, "CANARY_RECEIPT", module.native.file_sha(receipt))
    assert (
        module.check_prior(receipt, module.CANARY_COMMIT, row)["members"][module.CANARY]["mim_id"]
        == "MIM:0003444"
    )
    partial = tmp_path / "canary.json"
    partial.write_text('{"phase":"canary","draft_sha256":{}}')
    with pytest.raises(ValueError, match="original canary receipt"):
        module.check_prior(partial, module.CANARY_COMMIT, row)
    with pytest.raises(ValueError, match="not an ancestor"):
        module.check_prior(receipt, baseline, row)


def test_unselected_physical_owner_must_match_original_git_object(module, tmp_path):
    audit = importlib.import_module("verify_reviewed_reaction_inventory")
    member = tmp_path / "old.yaml"
    raw = b"mim_id: MIM:0000001\n"
    member.write_bytes(raw)
    oid = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    audit.verify_owner_files({"old.yaml": oid}, {"old.yaml": member}, set(), set(), "sha1")
    member.write_bytes(raw + b"preferred_term: changed\n")
    with pytest.raises(ValueError, match="unselected owner bytes changed"):
        audit.verify_owner_files({"old.yaml": oid}, {"old.yaml": member}, set(), set(), "sha1")
