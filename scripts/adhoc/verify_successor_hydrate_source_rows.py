"""Verify the original M5 hydrate occurrences for MIM #1245 and #873, 2026-12-09.

Inputs: the frozen CultureMech occurrence TSV and Git checkout. Output: counts and a
digest for each source cohort. Recipe contents and coordinates stay with the input.
"""

import argparse
import csv
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

import yaml

REVISION = "13c710defa9eddf17dab531f40b915e449f68663"
OCCURRENCES_SHA256 = "e04bc9c22ee753e8456cd6aa7a972b7e6d3c2f114427c87aad44c09e38be236a"
COHORTS = {
    "MgSO4 x 6H2O": ("CHEBI:32599", {"CHEBI:32599": 1}),
    "MgSO4·6H2O": ("CHEBI:32599", {"CHEBI:32599": 3}),
    "MgSO4 x 6 H2O": ("CHEBI:32599", {"CHEBI:32599": 20, "mediadive.compound:679": 12}),
    "Cr2(SO4)3 x n H2O": ("CHEBI:53471", {"CHEBI:53471": 2, "mediadive.compound:2024": 1}),
    "Fe2(SO4)3 x n H2O": ("CHEBI:53438", {"CHEBI:53438": 22, "mediadive.compound:1265": 17}),
}


def verify(occurrences: Path, culturemech: Path, labels: list[str], *, original_digest=False) -> dict:
    with occurrences.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != OCCURRENCES_SHA256:
            raise ValueError("Unexpected occurrence-table digest")
    counts = {label: Counter() for label in labels}
    row_hashes = {label: [] for label in labels}
    original_hashes = {label: [] for label in labels}
    coordinates = set()
    with occurrences.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            label = row["preferred_term"]
            if label not in counts:
                continue
            relative = Path("data/normalized_yaml") / row["source_path"]
            field = row["component_field"]
            index = int(row["component_index"])
            coordinate = (str(relative), field, index)
            if coordinate in coordinates:
                raise ValueError(f"Repeated occurrence coordinate for {label}")
            coordinates.add(coordinate)
            raw = subprocess.check_output(
                ["git", "-C", str(culturemech), "show", f"{REVISION}:{relative}"]
            )
            record = yaml.safe_load(raw)
            component = record[field][index]
            if record["id"] != row["recipe_id"] or component != json.loads(row["ingredient_json"]):
                raise ValueError(f"Occurrence row differs from its original recipe for {label}")
            if component["preferred_term"] != label or row["local_identifier"] != COHORTS[label][0]:
                raise ValueError(f"Unrecognized source name or local identifier for {label}")
            if original_digest:
                descriptor = [row["source_path"], record["id"], field, index, component]
                literal = json.dumps(descriptor, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False)
                original_hashes[label].append(hashlib.sha256(literal.encode()).hexdigest())
            counts[label][component["term"]["id"]] += 1
            serialized = json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
            row_hashes[label].append(hashlib.sha256(serialized.encode()).hexdigest())
    result = {}
    for label in labels:
        if counts[label] != COHORTS[label][1]:
            raise ValueError(f"Source term counts differ for {label}: {counts[label]}")
        joined = "".join(digest + "\n" for digest in sorted(row_hashes[label]))
        result[label] = {
            "source_rows": counts[label].total(),
            "raw_term_ids": dict(sorted(counts[label].items())),
            "source_row_hashes_sha256": hashlib.sha256(joined.encode()).hexdigest(),
        }
        if original_digest:
            joined = "".join(digest + "\n" for digest in sorted(original_hashes[label]))
            result[label]["original_components_sha256"] = hashlib.sha256(joined.encode()).hexdigest()
    return {
        "culturemech_revision": REVISION,
        "occurrences_sha256": OCCURRENCES_SHA256,
        "labels": result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("occurrences", type=Path)
    parser.add_argument("culturemech", type=Path)
    parser.add_argument("--label", choices=COHORTS)
    parser.add_argument("--original-digest", action="store_true")
    args = parser.parse_args()
    selected = [args.label] if args.label else list(COHORTS)
    print(
        json.dumps(
            verify(args.occurrences, args.culturemech, selected, original_digest=args.original_digest),
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
    )
