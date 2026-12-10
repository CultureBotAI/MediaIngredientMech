"""Read back historical ontology assertions for MIM #2006, 2026-12-10.

Inputs are the pinned b477 rowless-owner table and completed November native
publication. Output is JSON with historical decisions and assertion digests.
Use --owner MIM:0002967 to replay the held broader assertion on its own.
"""

import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

from project_successor_rejected_aliases import REPORT, checked_bytes, require, row_sha256, sha
from project_three_native_ontology_rows import APPLICATION, load_publication

from mediaingredientmech.sssom_grading import predicate_for

SOURCE_REVISION = "b477a726ad5a190290484da543be465c08a75387"
TARGETS = REPORT / "primary-grounding-intake/b477-rowless-owner-targets.tsv"
TARGETS_SHA256 = "b067544e49fb27549a7203a01b147657c83c4dffc0360a757631029fa7d277a8"


def assertion_key(row):
    return row["subject_id"], row["predicate_id"], row["object_id"]


def audit(evidence_dir, only_owner):
    targets = csv.DictReader(
        io.StringIO(checked_bytes(TARGETS, TARGETS_SHA256).decode()), delimiter="\t"
    )
    different = {
        row["mim_id"]: row for row in targets if row["primary_target"] != row["ontology_target"]
    }
    require(len(different) == 46, "Unexpected different-target cohort")
    if only_owner is not None:
        require(only_owner in different, f"Owner outside the different-target cohort: {only_owner}")
        different = {only_owner: different[only_owner]}

    manifest, selections, generated, applied, literals = load_publication(evidence_dir)
    decisions = defaultdict(list)
    for entry in selections:
        if entry["candidate_position"] is not None:
            decisions[assertion_key(entry["proposed_row"])].append(entry)
    installations = defaultdict(list)
    for position, row in enumerate(applied, 1):
        installations[assertion_key(row)].append(position)

    results = []
    for owner, target in sorted(different.items()):
        key = (owner, predicate_for(target["mapping_quality"]), target["ontology_target"])
        require(
            len(decisions[key]) == len(installations[key]) == 1,
            f"Expected one distinct assessed and installed assertion for {key}",
        )
        decision = decisions[key][0]
        require(
            target["owner_sha256"]
            == decision["owner_sha256"]
            == manifest["owners"][decision["owner"]],
            f"Historical selection and b477 owner differ for {owner}",
        )
        source_position = decision["candidate_position"]
        require(1 <= source_position <= len(generated), f"Invalid source position for {owner}")
        source_row = generated[source_position - 1]
        require(
            assertion_key(source_row) == key and source_row == decision["candidate_row"],
            f"Historical generated row differs for {owner}",
        )
        applied_position = installations[key][0]
        applied_row = applied[applied_position - 1]
        require(
            len(applied_row) == 13 and applied_row == decision["proposed_row"],
            f"Historical installation differs from assessed complete row for {owner}",
        )
        disposition = decision["disposition"]
        require(
            disposition in {"INSTALL_SUPPORTED", "INSTALL_WITHHOLD"},
            f"Unknown decision for {owner}",
        )
        results.append(
            {
                "mim_id": owner,
                "owner_sha256": target["owner_sha256"],
                "predicate_id": key[1],
                "object_id": key[2],
                "historical_ontology_install_decision": disposition,
                "historical_source_position": source_position,
                "historical_generated_row_sha256": row_sha256(source_row),
                "historical_applied_position": applied_position,
                "historical_applied_row_sha256": row_sha256(applied_row),
                "historical_applied_literal_sha256": sha(literals[applied_position - 1].encode()),
                "historical_selection_entry_sha256": row_sha256(decision),
            }
        )
    return {
        "source_revision": SOURCE_REVISION,
        "rowless_owner_targets_sha256": TARGETS_SHA256,
        "historical_application_sha256": APPLICATION,
        "historical_applied_sssom_sha256": manifest["outputs"][
            "mappings/ingredient_mappings.sssom.tsv"
        ],
        "current_release_approvals_added": 0,
        "historical_ontology_install_counts": dict(
            Counter(r["historical_ontology_install_decision"] for r in results)
        ),
        "owners": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--owner", help="Limit the readback to one differing-target owner")
    args = parser.parse_args()
    print(json.dumps(audit(args.evidence_dir, args.owner), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
