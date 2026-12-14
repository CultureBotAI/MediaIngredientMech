"""Project source-to-existing-MIM proposals from their checked intake receipts, #1638, 2026-12-07.

The public TSV retains a digest of the native source key for private build joins.
Standalone source spellings and evidentiary source records stay in the M5 intake.
"""

import argparse
import csv
import hashlib
import json
import re
from pathlib import Path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def document(directory, name):
    return json.loads((directory / name).read_bytes())


def read_proposals(directory, producer):
    if producer == "BacDive":
        summary = document(directory, "summary.json")
        filename = "proposed-bindings.tsv"
        expected = summary["written_sha256"][filename]
        count = summary["outcomes"]["propose_original_bacdive_material_link"]
        owner, chemical = "mim_id", "chebi_id"
        if summary["source_keys"] != 1118 or summary["prior_source_links_changed"]:
            raise ValueError("Expected complete BacDive review")
    else:
        filename = "proposed-source-to-mim.tsv"
        checked = document(directory, "independent-readback.json")
        if (
            digest((directory / "summary.json").read_bytes()) != checked["summary_sha256"]
            or checked["source_count"] != 1214
        ):
            raise ValueError("Expected complete DSMZ review")
        owner, chemical = "proposed_mim_id", "reviewed_chebi_id"
        count, expected = checked["proposal_count"], checked["proposals_tsv_sha256"]
    path = directory / filename
    if digest(path.read_bytes()) != expected:
        raise ValueError("Native source proposal table changed")
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    if len(rows) != count or len({r["source_id"] for r in rows}) != count:
        raise ValueError("Incomplete or duplicate source proposals")
    for row in rows:
        if not re.fullmatch(r"MIM:[0-9]{7}", row[owner]) or not re.fullmatch(
            r"CHEBI:[1-9][0-9]*", row[chemical]
        ):
            raise ValueError("Invalid proposed material identifiers")
        source = row["source_id"]
        if producer == "BacDive":
            if not source.startswith("bacdive.material-label:"):
                raise ValueError("Expected a BacDive material key")
        elif (
            not re.fullmatch(r"mediadive\.ingredient:[1-9][0-9]*", source)
            or row["source_review_status"] != "PROPOSAL_FOR_INDEPENDENT_REVIEW"
        ):
            raise ValueError("Expected a proposed DSMZ ingredient binding")
        body = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
        yield (
            producer,
            digest(source.encode()),
            row[owner],
            row[chemical],
            "PROPOSED",
            digest(body),
        )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("bacdive", "mediadive", "out"):
        ap.add_argument("--" + name, required=True, type=Path)
    args = ap.parse_args()
    projected = sorted(
        [*read_proposals(args.bacdive, "BacDive"), *read_proposals(args.mediadive, "MediaDive")]
    )
    with args.out.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            (
                "producer",
                "source_key_sha256",
                "proposed_mim_id",
                "chebi_id",
                "status",
                "source_proposal_sha256",
            )
        )
        writer.writerows(projected)
