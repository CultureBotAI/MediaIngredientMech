"""Prioritize December held assertions by observed MediaDive ingredient use.

Issue KG-Microbe #1985, 2026-12-09. Inputs are the frozen M5 MIM release,
ordinary KG source census and original MediaDive solutions. Outputs one TSV
row per emitted external source/target and a JSON summary. All joins are
descriptive target overlaps. Source-to-owner evidence remains separate.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

PINS = {
    "release": "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9",
    "census": "20e9b5a3c6e325f204519b76e5e300cd7d6e2f3c8086d7863f3e582557b3a1ca",
    "solutions": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
}


def capture(path, role):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PINS[role]:
        raise ValueError(f"Different {role} acquisition")
    return raw


def mapping_rows(archive, member):
    content = archive.extractfile(member).read().decode()
    return list(csv.DictReader((r for r in io.StringIO(content) if not r.startswith("#")), delimiter="\t"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for role in PINS:
        parser.add_argument("--" + role, type=Path, required=True)
    parser.add_argument("--source-id", help="Inspect exactly one emitted source before processing the full table")
    parser.add_argument("--summary", action="store_true", help="Print aggregate JSON instead of the ranked TSV")
    args = parser.parse_args()
    solutions = json.loads(capture(args.solutions, "solutions"))
    observed, names = Counter(), defaultdict(set)
    for solution in solutions.values():
        for occurrence in solution.get("recipe", []):
            if occurrence.get("compound_id") is None:
                continue
            source = f"mediadive.ingredient:{occurrence['compound_id']}"
            observed[source] += 1
            names[source].add(occurrence["compound"])
    census = json.loads(capture(args.census, "census"))
    counts = Counter()
    for row in census["curation_rows"]:
        counts[row["source_id"]] += row["occurrences"]
    if observed != counts or sum(counts.values()) != census["mediadive"]["occurrences"]:
        raise ValueError("Original positions differ from the complete source census")
    with tarfile.open(fileobj=io.BytesIO(capture(args.release, "release")), mode="r:gz") as archive:
        supported = mapping_rows(archive, "ingredient_mappings.sssom.tsv")
        withheld = mapping_rows(archive, "withheld_mappings.sssom.tsv")
        decisions = mapping_rows(archive, "mapping-dispositions.tsv")
    if (len(supported), len(withheld), len(decisions)) != (8312, 1308, 9620):
        raise ValueError("Release partition sizes differ")
    claims = defaultdict(lambda: {"supported_exact": set(), "nonexact": set(), "held": set(), "positions": []})
    for row in supported:
        group = "supported_exact" if row["predicate_id"] == "skos:exactMatch" else "nonexact"
        claims[row["object_id"]][group].add(row["subject_id"])
    for row in withheld:
        claims[row["object_id"]]["held"].add(row["subject_id"])
    for row in decisions:
        if row["disposition"] == "WITHHOLD":
            claims[row["object_id"]]["positions"].append(int(row["source_position"]))
    results = []
    for c in census["curation_rows"]:
        if c["emitted_kind"] != "external" or (args.source_id and c["source_id"] != args.source_id):
            continue
        target = claims[c["endpoint"]]
        eligible = target["supported_exact"] - target["nonexact"] - target["held"]
        if eligible:
            status = "has_eligible_exact_owner"
        elif target["held"] and not (target["supported_exact"] or target["nonexact"]):
            status = "withheld_only"
        elif target["supported_exact"] or target["nonexact"]:
            status = "has_supported_rows_without_eligible_exact_owner"
        else:
            status = "absent_from_both_partitions"
        results.append({
            "source_id": c["source_id"], "source_labels": " | ".join(sorted(names[c["source_id"]])),
            "emitted_target": c["endpoint"], "original_positions": c["occurrences"],
            "target_status": status, "eligible_exact_owners": "|".join(sorted(eligible)),
            "held_owners": "|".join(sorted(target["held"])),
            "held_release_positions": "|".join(map(str, sorted(target["positions"]))),
            "source_identity_status": c["identity_evidence"],
        })
    if not results:
        raise ValueError("No selected external source in the frozen census")
    results.sort(key=lambda r: (-r["original_positions"], r["source_id"], r["emitted_target"]))
    if args.summary:
        groups = {}
        for status in sorted({r["target_status"] for r in results}):
            rows = [r for r in results if r["target_status"] == status]
            groups[status] = {
                "source_ids": len({r["source_id"] for r in rows}),
                "targets": len({r["emitted_target"] for r in rows}),
                "original_positions": sum(r["original_positions"] for r in rows),
            }
        print(json.dumps({"inputs": PINS, "selection": args.source_id or "all emitted external source endpoints",
                          "groups": groups, "source_decisions_added": 0}, indent=2))
    else:
        writer = csv.DictWriter(sys.stdout, fieldnames=results[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)


if __name__ == "__main__":
    main()
