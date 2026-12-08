"""Independent readback of retained, held, opaque and pending material owner rows (#1644)."""

import csv
import hashlib
import importlib.util
import json
from argparse import Namespace
from collections import Counter, defaultdict
from pathlib import Path

import pytest
import yaml

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/adhoc/verify_material_inventory_coverage.py"
SPEC = importlib.util.spec_from_file_location("material_intake_readback", SCRIPT)
reader = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(reader)

HOLD = "sample:held"
ACCEPTED = "sample:accepted"
PENDING = "sample:pending"
OPAQUE = "KGMVOCABv1:" + "c" * 64


def table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)


def array(values):
    return json.dumps(sorted(values), separators=(",", ":"))


def receipt(args, entries, source):
    table(args.intake / "owner-intake.tsv", entries)
    by_scope = defaultdict(Counter)
    for row in entries:
        by_scope[row["source_scope"]][row["intake_action"]] += 1
    obj = {
        **source,
        "source_pairs": len(entries),
        "actions": Counter(r["intake_action"] for r in entries),
        "actions_by_scope": by_scope,
        "intake_sha256": reader.digest(args.intake / "owner-intake.tsv"),
        "coverage_sha256": reader.digest(args.coverage / "material-coverage.tsv"),
    }
    (args.intake / "summary.json").write_text(json.dumps(obj))


@pytest.fixture
def sample(tmp_path, monkeypatch):
    args = Namespace(
        repo=tmp_path,
        vocab=[tmp_path / "vocab.tsv"],
        coverage=tmp_path / "coverage",
        intake=tmp_path / "intake",
        verified=tmp_path / "verified.tsv",
        prior=tmp_path / "prior.tsv",
    )
    args.intake.mkdir()
    args.coverage.mkdir()
    public, pending = "1" * 40, "2" * 40
    inputs = {
        f"{public}:data/ids/mim_id_registry.tsv": b"mim_id\nMIM:0000001\n",
        f"{pending}:data/curated/mapped_ingredients.yaml": yaml.safe_dump(
            {
                "ingredients": [
                    {
                        "mim_id": "MIM:0000002",
                        "identifier": "CHEBI:22",
                        "preferred_term": "Material B",
                        "synonyms": [{"synonym_text": "Alias B"}],
                    }
                ]
            }
        ).encode(),
        f"{pending}:data/curated/unmapped_ingredients.yaml": b"ingredients: []\n",
    }
    monkeypatch.setattr(reader.subprocess, "check_output", lambda call: inputs[call[-1]])
    source = {
        "published_revision": public,
        "pending_revision": pending,
        "unpublished_additional_owners": 1,
        "inputs_sha256": {k: hashlib.sha256(v).hexdigest() for k, v in inputs.items()},
    }
    data = [
        (
            ACCEPTED,
            "verified",
            "verified_source_link",
            ["MIM:0000001"],
            [],
            "retain_reviewed_source_link",
        ),
        (HOLD, "withheld", "source_withheld", [], [], "retain_explicit_hold"),
        (
            PENDING,
            "open",
            "no_indexed_candidate",
            [],
            ["MIM:0000002"],
            "reconcile_with_unpublished_owner",
        ),
        (OPAQUE, "open", "no_indexed_candidate", [], [], "recover_source_material_identity"),
    ]
    vocab, coverage_rows, intake = [], [], []
    for sid, status, evidence, candidates, leads, action in data:
        labels = ["Alias B"] if sid == PENDING else []
        vocab.append(
            {
                "producer": "source",
                "role": "utilization_substrate",
                "source_id": sid,
                "label": labels[0] if labels else "",
                "target_id": "",
            }
        )
        row = {
            "producer": "source",
            "source_id": sid,
            "roles": array(["utilization_substrate"]),
            "source_labels": array(labels),
            "source_target_ids": "[]",
            "source_scope": "source_typed_substrate",
            "source_decision": status,
            "verified_mim_id": candidates[0] if status == "verified" else "",
            "owner_evidence": evidence,
            "candidate_mim_ids": array(candidates),
            "prior_reconciliation_required": "false",
        }
        coverage_rows.append(row)
        intake.append(
            {
                "producer": "source",
                "source_id": sid,
                **{k: row[v] for k, v in reader.FIELDS.items()},
                "pending_owner_leads": array(leads),
                "intake_action": action,
            }
        )
    table(args.vocab[0], vocab)
    table(args.verified, [{"lane": "source", "source_id": ACCEPTED, "owner": "MIM:0000001"}])
    table(args.prior, [{"lane": "source", "source_id": HOLD, "priority": "HOLD"}])
    table(args.coverage / "material-coverage.tsv", coverage_rows)
    (args.coverage / "summary.json").write_text(
        json.dumps(
            {
                "source_decisions": {"verified": 1, "withheld": 1, "open": 2},
                "material_coverage_sha256": reader.digest(args.coverage / "material-coverage.tsv"),
                "producer_source_pairs": 4,
            }
        )
    )
    receipt(args, intake, source)
    return args, intake, source


def test_valid_rows_prove_each_source_decision_and_pending_native_owner(sample):
    args, _, _ = sample
    assert reader.audit(args)["source_pairs"] == 4


def test_swapped_actual_actions_fail_even_when_identical_counts_and_sha_match(sample):
    args, rows, source = sample
    rows[0]["intake_action"], rows[1]["intake_action"] = (
        rows[1]["intake_action"],
        rows[0]["intake_action"],
    )
    receipt(args, rows, source)
    with pytest.raises(ValueError, match="Wrong intake action"):
        reader.audit(args)


@pytest.mark.parametrize(
    "column,change",
    [
        ("roles", array(["reaction_input"])),
        ("source_labels", array(["Different label"])),
        ("source_target_ids", array(["CHEBI:99"])),
        ("published_candidates", array(["MIM:0000001"])),
        ("source_scope", "medium_ingredient"),
        ("published_owner_evidence", "source_identifier_in_mim"),
    ],
)
def test_one_changed_intake_field_fails_after_redigest(sample, column, change):
    args, rows, source = sample
    rows[2][column] = change
    receipt(args, rows, source)
    with pytest.raises(ValueError, match="Intake field"):
        reader.audit(args)


def test_reassigned_or_erased_pending_owners_cannot_be_hidden_behind_new_action(sample):
    args, rows, source = sample
    rows[2].update(pending_owner_leads="[]", intake_action="assess_material_for_new_owner")
    receipt(args, rows, source)
    with pytest.raises(ValueError, match="Unpublished owner leads"):
        reader.audit(args)


def test_opaque_source_requires_identity_recovery(sample):
    args, rows, source = sample
    rows[3]["intake_action"] = "assess_material_for_new_owner"
    receipt(args, rows, source)
    with pytest.raises(ValueError, match="recover_source_material_identity"):
        reader.audit(args)


def test_owner_lookup_source_must_match_its_pinned_bytes(sample):
    args, rows, source = sample
    source["inputs_sha256"][next(iter(source["inputs_sha256"]))] = "0" * 64
    receipt(args, rows, source)
    with pytest.raises(ValueError, match="Unverified MIM owner lookup source"):
        reader.audit(args)
