"""Compare historical primary-target reviews with the b477 source gaps (MIM #2006).

Run from a MIM checkout with both Git commits available. Read the pinned ledger,
candidate index, canonical mappings and original owner YAML. Write a TSV to
stdout for one owner or the full cohort. 2026-12-10.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
from itertools import dropwhile

import yaml

CANDIDATE = "b477a726ad5a190290484da543be465c08a75387"
HISTORY = "1be78cb4b17194ba5c298697fda14286af79270a"
LEDGER = "reports/successor_sssom_20261208/primary-grounding-intake/owners.tsv"
FIELDS = (
    "mim_id",
    "owner_sha256",
    "primary_target",
    "ontology_target",
    "target_comparison",
    "mapping_quality",
    "historical_install_decision",
    "historical_applied_row_sha256",
    "archive_result",
)


def blob(commit, path):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", f"{commit}:{path}"]
    )


def read_tsv(raw):
    lines = io.StringIO(raw.decode("utf-8"), newline="")
    return csv.DictReader(dropwhile(lambda line: line.startswith("#"), lines), delimiter="\t")


def index_by(rows, key):
    result = {}
    for row in rows:
        value = row[key]
        if not value or value in result:
            raise ValueError(f"Missing or duplicate {key}: {value!r}")
        result[value] = row
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--owner", help="Inspect one permanent ID in the cohort before a full run")
    args = parser.parse_args()
    historical = index_by(
        (r for r in read_tsv(blob(HISTORY, LEDGER)) if r["december_rows"] == "0"), "mim_id"
    )
    records = index_by(
        json.loads(blob(CANDIDATE, "docs/data/ingredients.json"))["ingredients"], "record_id"
    )
    source = read_tsv(blob(CANDIDATE, "mappings/ingredient_mappings.sssom.tsv"))
    canonical_owners = {r["subject_id"] for r in source}
    gaps = {
        key
        for key, record in records.items()
        if record["mapping_status"] == "MAPPED"
        and record["ontology_id"]
        and key not in canonical_owners
    }
    if len(gaps) != 476 or gaps != historical.keys():
        raise ValueError(
            "Current mapped owners without canonical rows differ from the historical cohort"
        )
    if args.owner is not None and args.owner not in gaps:
        parser.error("the selected owner has no row in this 476-owner inventory")

    rows = []
    for key in sorted(gaps if args.owner is None else [args.owner]):
        record, history = records[key], historical[key]
        raw = blob(CANDIDATE, "data/ingredients/" + record["source_file"])
        digest = hashlib.sha256(raw).hexdigest()
        owner = yaml.safe_load(raw)
        mapping = owner["ontology_mapping"]
        if (
            digest != history["current_owner_sha256"]
            or owner["mim_id"] != key
            or owner["mapping_status"] != "MAPPED"
            or owner["identifier"] != history["primary_target"]
            or owner["identifier"] != record["id"]
            or mapping["ontology_id"] != record["ontology_id"]
        ):
            raise ValueError(f"Current owner does not match the index and historical intake: {key}")
        primary, ontology = owner["identifier"], mapping["ontology_id"]
        rows.append(
            (
                key,
                digest,
                primary,
                ontology,
                "same" if primary == ontology else "different",
                mapping["mapping_quality"],
                history["historical_install_decision"],
                history["historical_applied_row_sha256"],
                history["archive_result"],
            )
        )
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)


if __name__ == "__main__":
    main()
