"""Read back the KGM material-vocabulary handoff for MIM issue 1638 (December 2026).

Independently reconstruct the vocabulary projection with SQLite's DISTINCT and
EXCEPT. Verify the nine historical positive decisions and explicit holds from
the supplied prior ledgers, scoped by producer, and the separate owner intake.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import sqlite3
import subprocess
import unicodedata
from collections import Counter, defaultdict
from contextlib import closing
from pathlib import Path

import yaml

FIELDS = {
    "roles": "roles",
    "source_scope": "source_scope",
    "source_labels": "source_labels",
    "source_target_ids": "source_target_ids",
    "published_owner_evidence": "owner_evidence",
    "published_candidates": "candidate_mim_ids",
}


def scalars(cell):
    values = json.loads(cell)
    check(
        isinstance(values, list) and all(isinstance(v, str) and v for v in values),
        "Invalid scalar list",
    )
    check(values == sorted(set(values)), "Unordered or repeated scalar in list")
    return values


def pending_owner_index(repo, summary):
    """Recreate the unpublished lookup from its recorded Git objects, independently of the intake table."""

    def source(revision, path):
        key = f"{revision}:{path}"
        raw = subprocess.check_output(["git", "-C", str(repo), "show", key])
        check(
            hashlib.sha256(raw).hexdigest() == summary["inputs_sha256"][key],
            "Unverified MIM owner lookup source",
        )
        return raw

    public, pending = summary["published_revision"], summary["pending_revision"]
    minted = source(public, "data/ids/mim_id_registry.tsv")
    existing = {
        row["mim_id"] for row in csv.DictReader(io.StringIO(minted.decode()), delimiter="\t")
    }
    ids, names = defaultdict(set), defaultdict(set)
    additional = set()
    for group in ("mapped", "unmapped"):
        raw = source(pending, f"data/curated/{group}_ingredients.yaml")
        for record in yaml.load(raw, Loader=yaml.CSafeLoader)["ingredients"]:
            owner = record["mim_id"]
            if owner in existing:
                continue
            check(owner not in additional, "Duplicate pending owner")
            additional.add(owner)
            for identifier in (
                owner,
                record["identifier"],
                *(record.get("legacy_identifiers") or ()),
            ):
                ids[identifier].add(owner)
            labels = [
                record["preferred_term"],
                *(v["synonym_text"] for v in record.get("synonyms") or ()),
            ]
            for label in labels:
                names[unicodedata.normalize("NFC", label.strip())].add(owner)
    check(
        len(additional) == summary["unpublished_additional_owners"],
        "Additional owner count differs",
    )
    return ids, names


def expected_scope(roles):
    substantive = {
        r for r in roles if not r.startswith("candidate_only_") and r != "legacy_chemical_candidate"
    }
    if not substantive:
        return "candidate_role_only"
    if all(r.startswith("original_") for r in substantive):
        return "original_source_spelling"
    for role in ("medium_ingredient", "medium_material_reference", "reaction_input"):
        if role in substantive:
            return role
    return "source_typed_substrate"


def check_intake_row(row, coverage, lookup):
    key = (row["producer"], row["source_id"])
    for column, source in FIELDS.items():
        check(row[column] == coverage[source], f"Intake field {column} differs for {key}")
    roles = scalars(row["roles"])
    labels, targets = scalars(row["source_labels"]), scalars(row["source_target_ids"])
    leads = set(scalars(row["pending_owner_leads"]))
    check(expected_scope(roles) == row["source_scope"], f"Incorrect scope for {key}")
    status, scope, evidence = (
        coverage["source_decision"],
        row["source_scope"],
        coverage["owner_evidence"],
    )
    candidates = scalars(coverage["candidate_mim_ids"])
    if status == "verified":
        check(
            candidates == [coverage["verified_mim_id"]] and evidence == "verified_source_link",
            "Missing verified owner",
        )
        check(not leads, "Accepted source has pending owner suggestions")
        return "retain_reviewed_source_link"
    if status == "withheld":
        check(
            not candidates
            and not coverage["verified_mim_id"]
            and not leads
            and evidence == "source_withheld",
            "Withheld source acquired an owner",
        )
        return "retain_explicit_hold"
    check(status == "open" and not coverage["verified_mim_id"], "Unrecognized source disposition")
    by_id, by_name = lookup
    actual = set()
    for term in [key[1], *targets]:
        actual.update(by_id.get(term, ()))
    for label in labels:
        actual.update(by_name.get(unicodedata.normalize("NFC", label.strip()), ()))
    check(leads == actual, f"Unpublished owner leads differ for {key}")
    if scope == "candidate_role_only":
        return "establish_ingredient_or_substrate_role"
    if (
        coverage["prior_reconciliation_required"] == "true"
        or evidence == "conflicting_or_multiple_leads"
    ):
        return "resolve_identity_or_prior_disagreement"
    if leads:
        return "reconcile_with_unpublished_owner"
    if evidence != "no_indexed_candidate":
        return "verify_existing_owner"
    digest_suffix = key[1].rsplit(":", 1)[-1]
    if not labels and not targets and re.fullmatch(r"[0-9a-f]{64}", digest_suffix):
        return "recover_source_material_identity"
    if scope == "original_source_spelling":
        return "reconcile_spelling_with_transformed_endpoint"
    return "assess_material_for_new_owner"


def tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check(flag, label):
    if not flag:
        raise ValueError(label)


def audit(args):
    with closing(sqlite3.connect(":memory:")) as db:
        return audit_rows(args, db)


def audit_rows(args, db):
    db.execute("CREATE TABLE vocab(producer TEXT, id TEXT, role TEXT, label TEXT, target TEXT)")
    for path in args.vocab:
        db.executemany(
            "INSERT INTO vocab VALUES (?,?,?,?,?)",
            (
                (r["producer"], r["source_id"], r["role"], r["label"], r["target_id"])
                for r in tsv(path)
            ),
        )
    db.execute("CREATE INDEX grouped ON vocab(producer,id)")
    admitted = {(r["lane"], r["source_id"]): r["owner"] for r in tsv(args.verified)}
    held = {(r["lane"], r["source_id"]) for r in tsv(args.prior) if r["priority"] == "HOLD"}
    summary = json.loads((args.coverage / "summary.json").read_bytes())
    ledger = args.coverage / "material-coverage.tsv"
    check(digest(ledger) == summary["material_coverage_sha256"], "Wrong coverage digest")
    db.execute("CREATE TABLE checked(producer TEXT,id TEXT,PRIMARY KEY(producer,id))")
    actual_admitted, actual_held, decisions = {}, set(), Counter()
    coverage_by_key = {}
    for row in tsv(ledger):
        key = (row["producer"], row["source_id"])
        coverage_by_key[key] = row
        db.execute("INSERT INTO checked VALUES (?,?)", key)
        raw = db.execute(
            "SELECT DISTINCT role,label,target FROM vocab WHERE producer=? AND id=?", key
        ).fetchall()
        check(bool(raw), "Fabricated source identity")
        for i, column in enumerate(("roles", "source_labels", "source_target_ids")):
            values = {record[i] for record in raw if record[i]}
            check(values == set(scalars(row[column])), "Source identities or roles changed")
        decisions[row["source_decision"]] += 1
        if row["verified_mim_id"]:
            check(row["source_decision"] == "verified", "An open case acquired an owner assertion")
            actual_admitted[key] = row["verified_mim_id"]
        if row["source_decision"] == "withheld":
            check(
                row["candidate_mim_ids"] == "[]" and not row["verified_mim_id"],
                "Hold leaked a candidate",
            )
            actual_held.add(key)
    check(admitted == actual_admitted and held == actual_held, "Admitted or withheld cases changed")
    missing = db.execute(
        "SELECT producer,id FROM vocab EXCEPT SELECT producer,id FROM checked"
    ).fetchone()
    check(missing is None, "Source lost during intake")
    check(decisions == summary["source_decisions"], "Disposition mismatch")
    intake = args.intake / "owner-intake.tsv"
    intake_summary = json.loads((args.intake / "summary.json").read_bytes())
    check(digest(intake) == intake_summary["intake_sha256"], "Wrong owner-intake digest")
    check(
        digest(ledger) == intake_summary["coverage_sha256"], "Intake belongs to a different census"
    )
    db.execute("CREATE TABLE intake(producer TEXT,id TEXT,PRIMARY KEY(producer,id))")
    actions = Counter()
    by_scope = defaultdict(Counter)
    lookup = pending_owner_index(args.repo, intake_summary)
    for row in tsv(intake):
        key = row["producer"], row["source_id"]
        db.execute("INSERT INTO intake VALUES (?,?)", key)
        check(key in coverage_by_key, "Unexpected intake source")
        expected = check_intake_row(row, coverage_by_key[key], lookup)
        check(
            row["intake_action"] == expected, f"Wrong intake action for {key}. Expected {expected}"
        )
        actions[row["intake_action"]] += 1
        by_scope[row["source_scope"]][expected] += 1
    for left, right in (("checked", "intake"), ("intake", "checked")):
        check(
            db.execute(f"SELECT * FROM {left} EXCEPT SELECT * FROM {right}").fetchone() is None,
            "Owner intake differs",
        )
    check(
        actions == intake_summary["actions"]
        and by_scope == intake_summary["actions_by_scope"]
        and sum(actions.values()) == intake_summary["source_pairs"]
        and sum(actions.values()) == summary["producer_source_pairs"],
        "Owner-intake counts differ",
    )
    return {
        "source_pairs": sum(actions.values()),
        "distinct_source_id_strings": db.execute(
            "SELECT count(DISTINCT id) FROM checked"
        ).fetchone()[0],
        "decisions": decisions,
        "intake_actions": actions,
        "coverage_sha256": digest(ledger),
        "intake_sha256": digest(intake),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--repo",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="MIM Git object store for independent pending-owner verification",
    )
    ap.add_argument("--vocab", nargs="+", type=Path, required=True)
    for name in ("coverage", "intake", "verified", "prior", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    args = ap.parse_args()
    report = audit(args)
    with args.out.open("x") as out:
        json.dump(report, out, sort_keys=True, indent=2)
        out.write("\n")
