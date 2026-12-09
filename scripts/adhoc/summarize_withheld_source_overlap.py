"""Count source keys that refer to owners of withheld December 8 MIM assertions.

Inputs: the review queue and all-source M5 inventory. Output: aggregate TSV with
no provider records. MIM #1697 and KG-Microbe #1985, 2026-12-09.
"""

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

from successor_withheld_priorities import rows, verify

QUEUE = Path("reports/successor_sssom_20261208/withheld-priorities.tsv")
QUEUE_SHA = "2182bd8d890864686b255e2fa169f513f45e31b6f2587f246070b7987c6dc7e2"
SOURCE_SHA = "762a3c63e0ae63340265da0c0736b14caf10ef8750a1f73c9b9bb2345ede30f4"
OWNER_COLUMNS = (
    ("admitted_source_binding", "build_source_mim_id"),
    ("proposed_source_binding", "proposal_mim_id"),
    ("proposed_source_name", "name_review_proposed_mim_id"),
    ("registered_empirical_material", "empirical_registered_mim_id"),
    ("registered_source_defined_material", "source_defined_draft_mim_id"),
    ("registered_reaction_material", "rhea_registered_mim_id"),
    ("historical_material_continuity", "cm_historical_owner_mim_id"),
)


def summarize(inventory, queue, only_source):
    held = {row["subject_id"] for row in rows(verify(queue.read_bytes(), QUEUE_SHA, "queue"))}
    source = rows(verify(inventory.read_bytes(), SOURCE_SHA, "source inventory"))
    groups = defaultdict(list)
    seen = set()
    for row in source:
        key = row["producer"], row["source_id"]
        if key in seen:
            raise ValueError(f"Duplicate original source key: {key}")
        seen.add(key)
        if only_source and key != tuple(only_source):
            continue
        for lane, column in OWNER_COLUMNS:
            owner = row[column]
            if not owner:
                continue
            if lane == "admitted_source_binding" and row["build_source_decision"] != "verified":
                continue
            if (
                lane == "historical_material_continuity"
                and row["cm_material_review"]
                != "historical_material_and_current_exact_mapping_agree"
            ):
                continue
            if (
                lane == "proposed_source_name"
                and row["name_review_disposition"] != "PROPOSE_SOURCE_NAME_TO_EXISTING_OWNER"
            ):
                continue
            groups[key[0], lane].append(owner)
    if only_source and tuple(only_source) not in seen:
        raise ValueError("Canary source key is absent from input")
    for (producer, lane), owners in sorted(groups.items()):
        overlap = [owner for owner in owners if owner in held]
        yield producer, lane, len(owners), len(overlap), len(set(overlap))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("--queue", type=Path, default=QUEUE)
    parser.add_argument("--only-source", nargs=2, metavar=("PRODUCER", "ID"))
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(
        (
            "producer",
            "type_of_owner_evidence",
            "source_keys_with_evidence",
            "source_keys_naming_owner_with_a_withheld_row",
            "distinct_such_owners",
        )
    )
    writer.writerows(summarize(args.inventory, args.queue, args.only_source))


if __name__ == "__main__":
    main()
