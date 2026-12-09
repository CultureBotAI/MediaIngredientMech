"""Check external targets among the 513 recovered rows for MIM #1724 (2026-12-09).

Reads the hashed M5 intake, gap ledger, current native owners and frozen KGM
ontology tables. Emits identifier and label checks without changing a review.
"""

import argparse
import csv
import io
import json
from collections import Counter
from pathlib import Path

import yaml
from check_successor_kgm_terms import TRANSFORMS, ontology_labels
from project_successor_rejected_aliases import ROOT, canonical, checked_bytes, require
from recover_successor_primary_grounding_rows import GAPS_SHA

from mediaingredientmech.ingredient_bundle_contract import valid_cas

INTAKE_SHA = "046db5c7161707033fe62c9ad52ee47c6df0a757f3374c5a526dca6e882a1b78"
LEDGER_SHA = "eeeef3175c9f913c6f58ba31193dcf4682bf06bb352e22c307617b4176471e06"
LEDGER = ROOT / "reports/successor_sssom_20261208/primary-grounding-intake/owners.tsv"
M5_FINALIZATIONS = {
    "ontologies": "5ea2eb7148841865bf07f29f1aa64bd3ae4bd73adf56fc00f4529763b512224a",
    "ontologies_stubs": "61afcb972fe7c822ac41ba416ab7e7722e8bf46c1cfe04e67c03f33e30d702d2",
}


def records(raw):
    return csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t")


def check(args):
    owners = {row["mim_id"]: row for row in records(checked_bytes(args.requirements, GAPS_SHA))}
    ledger = {row["mim_id"]: row for row in records(checked_bytes(LEDGER, LEDGER_SHA))}
    rows = canonical(checked_bytes(args.intake, INTAKE_SHA))[1]
    external = [
        r
        for r in rows
        if r["object_id"].partition(":")[0] not in {"kgmicrobe.ingredient", "kgmicrobe.compound"}
    ]
    require(
        len(external) == len({r["subject_id"] for r in external}) == 76,
        "Unexpected external intake",
    )
    selected = [r for r in external if not args.only_owner or r["subject_id"] == args.only_owner]
    require(selected, "No such external owner")
    labels = {}
    results = []
    transforms = {}
    finalized = {}
    if args.m5_finalized:
        for group, digest in M5_FINALIZATIONS.items():
            path = args.transforms / group / "source_finalization.json"
            receipt = json.loads(checked_bytes(path, digest))
            require(receipt["source"] == group, "Finalization belongs to another source")
            finalized[group] = receipt["members"]
    for row in selected:
        subject, target, name = row["subject_id"], row["object_id"], row["object_label"]
        prefix, _, accession = target.partition(":")
        owner_info = owners[subject]
        owner = yaml.safe_load(
            checked_bytes(ROOT / owner_info["owner_path"], owner_info["owner_sha256"])
        )
        require(
            owner["mim_id"] == subject and owner["identifier"] == target, "Current owner differs"
        )
        if prefix == "cas":
            stated = str((owner.get("chemical_properties") or {}).get("cas_rn") or "")
            status = "valid_check_digit" if valid_cas(target) else "invalid_check_digit"
            status += (
                "_and_matching_owner_property"
                if stated == accession
                else "_without_matching_owner_property"
            )
        else:
            if prefix not in labels:
                rel, digest = TRANSFORMS[prefix]
                if args.m5_finalized:
                    group, name_in_group = rel.split("/")
                    digest = finalized[group][name_in_group]["sha256"]
                labels[prefix] = ontology_labels(checked_bytes(args.transforms / rel, digest))
                transforms[rel] = digest
            term = labels[prefix].get(target)
            if term is None:
                status = "absent_from_frozen_transform"
            elif name and name == term[0]:
                status = "preferred_label_matches"
            elif name and name in term[1]:
                status = "listed_synonym_matches"
            else:
                status = "label_differs"
        results.append(
            {
                "mim_id": subject,
                "historical_target": target,
                "historical_install_decision": ledger[subject]["historical_install_decision"],
                "check": status,
            }
        )
    evidence = {
        "scope": "Frozen external-target checks. Current release and source binding decisions require separate review.",
        "intake_sha256": INTAKE_SHA,
        "requirements_sha256": GAPS_SHA,
        "ledger_sha256": LEDGER_SHA,
        "transform_sha256": transforms,
        "counts": dict(sorted(Counter(r["check"] for r in results).items())),
        "rows": results,
    }
    if args.m5_finalized:
        evidence["m5_source_finalization_sha256"] = M5_FINALIZATIONS
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--intake", required=True, type=Path)
    parser.add_argument("--requirements", required=True, type=Path)
    parser.add_argument("--transforms", required=True, type=Path)
    parser.add_argument("--only-owner")
    parser.add_argument(
        "--m5-finalized",
        action="store_true",
        help="Use the separate M5 finalized ontology snapshots",
    )
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    evidence = check(args)
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(json.dumps(evidence, indent=2) + "\n")
    print(evidence["counts"])
