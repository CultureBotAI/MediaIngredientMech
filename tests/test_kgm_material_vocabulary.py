"""Source vocabulary intake must preserve holds and namespace its verification."""

import csv
import importlib.util
import json
from argparse import Namespace
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/adhoc/reconcile_kgm_material_vocabulary.py"
spec = importlib.util.spec_from_file_location("reconcile_kgm_material_vocabulary", SCRIPT)
intake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(intake)


def table(path, rows, separator="\t"):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as stream:
        csv.writer(stream, delimiter=separator).writerows(rows)
    return path


@pytest.fixture
def intake_inputs(tmp_path):
    owner = "MIM:0000001"
    owner_path = "data/ingredients/mapped/Salt_A.yaml"
    record = tmp_path / owner_path
    record.parent.mkdir(parents=True)
    record.write_text("mim_id: MIM:0000001\n")
    owner_hash = intake.sha(record)
    browser = tmp_path / "docs/data/ingredients.json"
    browser.parent.mkdir(parents=True)
    browser.write_text(
        json.dumps(
            {
                "ingredients": [
                    {
                        "record_id": owner,
                        "source_file": "mapped/Salt_A.yaml",
                        "id": "CHEBI:1",
                        "legacy_identifiers": ["legacy:old"],
                    }
                ]
            }
        )
    )
    table(
        tmp_path / "mappings/unified_mapping_rejections.tsv",
        [["ingredient_name", "rejected_id", "mim_id"], ["Salt A", "CHEBI:9", "CHEBI:1"]],
    )
    table(tmp_path / "data/ids/mim_id_registry.tsv", [["mim_id"], [owner]])
    table(tmp_path / "data/ids/mim_id_lifecycle.tsv", [["mim_id"]])
    table(
        tmp_path / "data/curated/all_ingredients_index.csv",
        [
            ["mim_id", "identifier", "preferred_term", "mapping_status"],
            [owner, "CHEBI:1", "Salt A", "MAPPED"],
        ],
        ",",
    )
    table(
        tmp_path / "docs/data/label_index.csv",
        [
            ["mim_id", "label"],
            [owner, "Salt A"],
        ],
        ",",
    )
    decisions = table(
        tmp_path / "decisions.tsv",
        [
            [
                "predicate_id",
                "subject_id",
                "object_id",
                "disposition",
                "owner_record",
                "owner_record_sha256",
            ],
            ["skos:exactMatch", owner, "CHEBI:2", "WITHHOLD", owner_path, owner_hash],
            ["skos:broadMatch", owner, "CHEBI:3", "SUPPORTED", owner_path, owner_hash],
        ],
    )
    verified = table(
        tmp_path / "verified.tsv", [["lane", "source_id", "owner"], ["A", "x:1", owner]]
    )
    prior = table(tmp_path / "prior.tsv", [["lane", "source_id", "priority"], ["A", "x:2", "HOLD"]])
    vocab = table(
        tmp_path / "vocab.tsv",
        [
            intake.VOCAB,
            ["A", "substrate", "x:1", "Salt A", ""],
            ["B", "substrate", "x:1", "Salt A", ""],
            ["B", "medium_ingredient", "x:1", "Salt A", ""],
            ["A", "substrate", "x:2", "Salt A", "CHEBI:1"],
            ["A", "substrate", "CHEBI:1", "Salt A", "CHEBI:1"],
            ["A", "substrate", "x:3", "", "CHEBI:2"],
            ["A", "substrate", "x:4", "", "CHEBI:3"],
            ["A", "substrate", "legacy:old", "", ""],
            ["A", "substrate", "x:5", "Salt A", "CHEBI:9"],
        ],
    )
    return Namespace(
        repo=tmp_path,
        decisions=decisions,
        open_queue=prior,
        verified=verified,
        vocab=[vocab],
        only_id=None,
        receipt_dir=None,
        out=tmp_path / "output",
    )


def test_evidence_does_not_authorize_a_source_link(intake_inputs):
    args = intake_inputs
    intake.reconcile(args)
    rows = {
        (r["producer"], r["source_id"]): r
        for r in intake.records(args.out / "material-coverage.tsv")
    }
    assert len(rows) == 8
    assert rows["A", "x:1"]["verified_mim_id"] == "MIM:0000001"
    assert rows["B", "x:1"]["source_decision"] == "open"
    assert json.loads(rows["B", "x:1"]["roles"]) == ["medium_ingredient", "substrate"]
    assert rows["A", "CHEBI:1"]["owner_evidence"] == "source_identifier_in_mim"
    assert rows["A", "CHEBI:1"]["verified_mim_id"] == ""
    assert rows["A", "x:2"]["source_decision"] == "withheld"
    assert json.loads(rows["A", "x:2"]["candidate_mim_ids"]) == []
    assert json.loads(rows["A", "x:3"]["withheld_mim_ids"]) == ["MIM:0000001"]
    assert rows["A", "x:4"]["owner_evidence"] == "no_indexed_candidate"
    assert rows["A", "legacy:old"]["owner_evidence"] == "legacy_identifier_lead"
    assert rows["A", "x:5"]["owner_evidence"] == "conflicting_or_multiple_leads"


def test_previous_sources_must_survive_and_receipts_cannot_be_overwritten(intake_inputs):
    args = intake_inputs
    with args.open_queue.open("a") as stream:
        stream.write("new\tx:missing\tP1\n")
    with pytest.raises(ValueError, match="cohort was lost"):
        intake.reconcile(args)
    assert not args.out.exists()
    args.only_id = "x:1"
    intake.reconcile(args)
    with pytest.raises(FileExistsError):
        intake.reconcile(args)


@pytest.mark.parametrize("surface", ["decisions", "verified", "open_queue"])
def test_full_december_rejects_substituted_ledgers(intake_inputs, surface, monkeypatch):
    args = intake_inputs
    monkeypatch.setattr(
        intake,
        "DECEMBER_LEDGER_PINS",
        {k: intake.sha(getattr(args, k)) for k in ("decisions", "verified", "open_queue")},
    )
    args.receipt_dir = args.repo
    with getattr(args, surface).open("a") as stream:
        stream.write("\n")
    with pytest.raises(ValueError, match="trusted December ledger: " + surface):
        intake.reconcile(args)


def load_pending(monkeypatch):
    monkeypatch.syspath_prepend(str(SCRIPT.parent))
    pending_spec = importlib.util.spec_from_file_location(
        "check_pending_material_owners", SCRIPT.with_name("check_pending_material_owners.py")
    )
    pending = importlib.util.module_from_spec(pending_spec)
    pending_spec.loader.exec_module(pending)
    return pending


def test_opaque_terms_require_a_material_identity(monkeypatch):
    pending = load_pending(monkeypatch)
    row = {
        "source_id": "KGMVOCABv1:" + "a" * 64,
        "source_scope": "reaction_input",
        "owner_evidence": "no_indexed_candidate",
        "prior_reconciliation_required": "false",
    }
    assert pending.open_action(row, set(), [], []) == "recover_source_material_identity"
    assert pending.open_action(row, set(), [], ["CHEBI:1"]) == "assess_material_for_new_owner"
    row["prior_reconciliation_required"] = "true"
    assert pending.open_action(row, set(), [], []) == "resolve_identity_or_prior_disagreement"


def test_pending_comparison_checks_base_and_release_inputs(intake_inputs, monkeypatch):
    args = intake_inputs
    intake.reconcile(args)
    pending = load_pending(monkeypatch)
    settings = Namespace(
        coverage=args.out, repo=args.repo, published_revision="a" * 40, pending_revision="a" * 40
    )
    with pytest.raises(ValueError, match="Distinct immutable"):
        pending.pending(settings)
    settings.pending_revision = "b" * 40
    monkeypatch.setattr(pending, "committed", lambda *unused: b"different registry")
    with pytest.raises(ValueError, match="Published Git revision differs"):
        pending.pending(settings)
