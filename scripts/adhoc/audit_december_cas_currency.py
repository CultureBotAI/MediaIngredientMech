"""Trace the three #1704 CAS currency checks across the December trials, 2026-12-09.

Inputs are the native canonical table and review ledger, with the complete #1729
and #1743 trial TSVs supplied as arguments. Writes diagnostic TSV to stdout.
"""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))

from scripts.adhoc.review_successor_new_rows import compact, digest  # noqa: E402
from tests import test_cas_synonym_currency as checks  # noqa: E402

CANONICAL_SHA = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
ALIAS_SHA = "00420542391df9048107ccc61598ba366896502b80a8be388f9f6a12cbeeff7b"
ONTOLOGY_SHA = "956121229645554215975ddd24956fe1401982fde42520017bfcf643335668e1"
DECISIONS_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
MAPPED_SHA = "8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863"
ANNOTATIONS_SHA = "320b8a77ceadceb2aec83b880be2bf6d8d86208337f4c4f8d8b0996c180f2509"
# MIM #1763 source positions. The current trial can diagnose these assertions.
INVALID_CAS = {953, 1266, 1548, 1841, 1868, 2173, 2487}
OLD_LOCAL = {1413, 1487, 2604}


def checked(path, expected_sha):
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != expected_sha:
            raise ValueError(f"Unexpected input SHA-256: {path}")
    return path


def table(path, expected_sha):
    with checked(path, expected_sha).open(encoding="utf-8", newline="") as stream:
        return list(
            csv.DictReader((line for line in stream if not line.startswith("#")), delimiter="\t")
        )


def flags(row, rec, routes):
    result = []
    symmetric = row["predicate_id"] in checks.SYMMETRIC
    if rec is None:
        return ["label_unmatched"] if symmetric else []
    cas = checks._cas_for(rec)
    tokens = checks._tokens(row)
    if (
        symmetric
        and cas
        and f"cas:{cas}".lower() not in tokens
        and not checks._has_verified_node_xref(row, cas, routes)
    ):
        result.append("missing_transport")
    if any(token.startswith("cas:") and token[4:] != (cas or "").lower() for token in tokens):
        result.append("stale_token")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("alias_trial", type=Path)
    parser.add_argument("ontology_trial", type=Path)
    parser.add_argument("--position", type=int, choices=range(1, 9621), metavar="1..9620")
    args = parser.parse_args()
    native = table(checks.SSSOM, CANONICAL_SHA)
    aliases = table(args.alias_trial, ALIAS_SHA)
    ontology = table(args.ontology_trial, ONTOLOGY_SHA)
    review = ROOT / "reports/successor_sssom_20261208/mapping-review.json"
    selection = json.loads(checked(review, DECISIONS_SHA).read_bytes())
    ledger = selection["decisions"]
    checked(checks.MAPPED, MAPPED_SHA)
    checked(checks.ANNOTATION_AUDIT, ANNOTATIONS_SHA)
    records = checks.records.__wrapped__()
    routes = checks.annotation_routes.__wrapped__()
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(
        (
            "source_position",
            "subject_id",
            "canonical_label",
            "object_id",
            "release_disposition",
            "owner_path",
            "native_owner_label",
            "native_owner_cas",
            "candidate_findings",
            "alias_trial_findings",
            "ontology_trial_findings",
            "generator_diagnostic",
            "candidate_permanent_owner_findings",
            "alias_permanent_owner_findings",
            "ontology_permanent_owner_findings",
            "original_row_sha256",
        )
    )
    for pos, (row, alias, trial, decision) in enumerate(
        zip(native, aliases, ontology, ledger, strict=True), 1
    ):
        if (
            decision["source_position"] != pos
            or digest(compact(row).encode()) != decision["row_sha256"]
        ):
            raise ValueError(f"Different native row and decision at {pos}")
        if args.position is not None and pos != args.position:
            continue
        versions = (row, alias, trial)
        findings = [",".join(flags(r, records.get(r["subject_label"]), routes)) for r in versions]
        if not any(findings):
            continue
        owner_path = decision["owner_record"]
        owner_file = checked(ROOT / owner_path, selection["record_inputs"][owner_path])
        owner = yaml.safe_load(owner_file.read_bytes())
        if owner.get("mim_id") != row["subject_id"]:
            raise ValueError(f"Owner MIM ID differs at {pos}")
        diagnostic = (
            "invalid_cas" if pos in INVALID_CAS else "obsolete_local" if pos in OLD_LOCAL else ""
        )
        owner_findings = [",".join(flags(r, owner, routes)) for r in versions]
        writer.writerow(
            (
                pos,
                row["subject_id"],
                row["subject_label"],
                row["object_id"],
                decision["disposition"],
                owner_path,
                owner["preferred_term"],
                checks._cas_for(owner),
                *findings,
                diagnostic,
                *owner_findings,
                decision["row_sha256"],
            )
        )


if __name__ == "__main__":
    main()
