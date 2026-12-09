"""Compare the seven historical CAS decisions with the December 8 successor.

For MIM issues #1381, #1383 and #1431, 2026-12-09. Read the original
authenticated claims and current canonical/owner inputs. Emit diagnostic TSV
to stdout. The comparison does not issue a new review or create dispositions.
"""

import argparse
import csv
import json
import sys
from pathlib import Path

from kg_microbe_utils import stable_mim
from project_successor_rejected_aliases import (
    REPORT,
    REVIEW_SHA,
    ROOT,
    SOURCE,
    SOURCE_SHA,
    checked_bytes,
    require,
)
from review_successor_new_rows import canonical

from mediaingredientmech.export.reviewed_sssom import row_sha256

CLAIMS_SHA = "fa167316cc8208e8b950d5108e172d46bbcfc725f2886c787ce7155c6793c14b"
CLAW_MODULE_SHA = "2e43b009231d8ec6b1b9047b89294f2b850e136ff413aa327e5d085bc221bdb3"
KEY = ("subject_id", "predicate_id", "object_id")


def identity(row):
    return tuple(row[field] for field in KEY)


def compare(claims_path, only):
    checked_bytes(Path(stable_mim.__file__), CLAW_MODULE_SHA)
    historical = json.loads(checked_bytes(claims_path, CLAIMS_SHA))
    reviews = json.loads(checked_bytes(REPORT / "mapping-review.json", REVIEW_SHA))
    _, rows, _ = canonical(checked_bytes(SOURCE, SOURCE_SHA))
    current = {}
    for position, row in enumerate(rows, 1):
        invalid = stable_mim._cas_invalid_tokens(row)
        if invalid:
            key = identity(row)
            require(key not in current, f"Duplicate CAS diagnostic row {key}")
            current[key] = position, row, invalid
    previous = historical["entries"]
    historical_keys = {identity(entry["row"]) for entry in previous}
    require(len(previous) == len(historical_keys) == 7, "Historical inventory differs")
    require(set(current) == historical_keys, "Successor invalid CAS inventory differs")
    if only:
        previous = [entry for entry in previous if entry["owner"]["mim_id"] == only]
        require(len(previous) == 1, "No unique historical entry for this owner")
    findings = []
    for entry in previous:
        position, row, invalid = current[identity(entry["row"])]
        decision = reviews["decisions"][position - 1]
        fingerprint = row_sha256(row)
        require(
            decision["source_position"] == position and decision["row_sha256"] == fingerprint,
            f"Current review does not bind row {position}",
        )
        path = decision["owner_record"]
        owner_sha = reviews["record_inputs"][path]
        record = stable_mim.load_owner_record(checked_bytes(ROOT / path, owner_sha))
        mid = record["mim_id"]
        require(mid == row["subject_id"] == entry["owner"]["mim_id"], "Owner identity differs")
        try:
            stable_mim._cas_selected(entry, row, mid, record)
            compatibility = "passes row/token/active-owner checks"
        except ValueError as error:
            compatibility = str(error)
        findings.append(
            {
                "mim_id": mid,
                "object_id": row["object_id"],
                "historical_action": entry["action"],
                "historical_position": entry["row_position"],
                "successor_position": position,
                "same_row": row == entry["row"],
                "same_owner_path": path == entry["owner"]["path"],
                "same_owner_bytes": owner_sha == entry["owner"]["sha256"],
                "same_tokens": invalid == entry["invalid_tokens"],
                "successor_disposition": decision["disposition"],
                "current_primary_id": record.get("identifier"),
                "current_ontology_id": (record.get("ontology_mapping") or {}).get("ontology_id"),
                "current_owner_sha256": owner_sha,
                "current_row_sha256": fingerprint,
                "historical_decision_compatibility": compatibility,
            }
        )
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("claims", type=Path)
    parser.add_argument("--only-owner")
    args = parser.parse_args()
    result = compare(args.claims, args.only_owner)
    out = csv.DictWriter(
        sys.stdout, fieldnames=list(result[0]), delimiter="\t", lineterminator="\n"
    )
    out.writeheader()
    out.writerows(result)


if __name__ == "__main__":
    main()
