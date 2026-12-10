"""Index every withheld successor assertion by its recorded reason and next review.

Inputs: the released-candidate archive and frozen December decisions. Output: TSV
on stdout, with one row per withheld assertion. MIM #1697 and #1698, 2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import sys
import tarfile
from pathlib import Path

ARCHIVE_SHA = "4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d"
DECISIONS_SHA = "0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61"
DECEMBER_SHA = "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c"
DECEMBER = Path("reports/successor_sssom_20261208/december-dispositions.tsv")
CHANGED = {
    "rejected_synonym": (1082, 1122, 1196, 1822, 2108),
    "mixture_and_target_label": (2936,),
    "grounding_label_or_method": (429, 1118, 1571, 2719, 2961),
    "material_form_or_scope": (440, 482, 1078, 1959, 2161),
    "separate_source_observation": (2459,),
}
HISTORICAL = (
    ("individual_material", ("Current row requires resolution of this record-specific",)),
    ("nonexact_relation", ("The prior record review does not settle this non-exact relation",)),
    (
        "synonym_evidence",
        ("The available report does not individually document every current other token",),
    ),
    ("competing_materials", ("Cross-record baseline", "Different-substance chemistry conflict")),
    (
        "changed_mapping_receipt",
        ("Row added by mapping-change receipt", "Mapping corrected by receipt"),
    ),
    ("preparation_or_instruction", ("Preparation/concentration/instruction tokens",)),
    ("weak_exact_evidence", ("The source grounding grade is ",)),
)
FIELDS = (
    "source_position",
    "subject_id",
    "predicate_id",
    "object_id",
    "row_sha256",
    "owner_record_sha256",
    "disposition",
    "review_queue",
    "review_evidence",
    "evidence_key",
)


def verify(raw, expected, label):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Unexpected {label} digest")
    return raw


def rows(raw):
    return csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t")


def queue(position, december, changed):
    if december["disposition"] == "SUPPORTED":
        return changed[position]
    if december["disposition"] != "WITHHOLD":
        raise ValueError(f"Unknown historical disposition at {position}")
    if december["review_evidence"].startswith("reports/sssom_release_20261203/"):
        return "formal_withdrawal"
    for name, prefixes in HISTORICAL:
        if december["review_reason"].startswith(prefixes):
            return name
    return "other_individual_reason"


def index(archive, december_path):
    raw = verify(archive.read_bytes(), ARCHIVE_SHA, "candidate archive")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as package:
        ledger = package.extractfile("mapping-dispositions.tsv").read()
    decisions = rows(verify(ledger, DECISIONS_SHA, "mapping decisions"))
    december = list(rows(verify(december_path.read_bytes(), DECEMBER_SHA, "December decisions")))
    changed = {pos: name for name, positions in CHANGED.items() for pos in positions}
    held = []
    for row in decisions:
        if row["disposition"] != "WITHHOLD":
            continue
        position = int(row["source_position"])
        previous = december[position - 1]
        if any(
            row[key] != previous[key]
            for key in ("source_position", "subject_id", "predicate_id", "object_id", "row_sha256")
        ):
            raise ValueError(f"December assertion differs at {position}")
        row["review_queue"] = queue(position, previous, changed)
        held.append(row)
    if len(held) != 1308 or len({row["source_position"] for row in held}) != len(held):
        raise ValueError("Incomplete withheld assertion inventory")
    return held


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--december", type=Path, default=DECEMBER)
    parser.add_argument("--only-position", type=int)
    args = parser.parse_args()
    held = index(args.archive, args.december)
    if args.only_position is not None:
        held = [row for row in held if int(row["source_position"]) == args.only_position]
        if len(held) != 1:
            parser.error("the selected position must identify a withheld assertion")
    writer = csv.DictWriter(
        sys.stdout, FIELDS, delimiter="\t", lineterminator="\n", extrasaction="ignore"
    )
    writer.writeheader()
    writer.writerows(held)


if __name__ == "__main__":
    main()
