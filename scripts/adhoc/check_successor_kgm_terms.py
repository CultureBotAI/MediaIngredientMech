"""Check the successor's supported/withheld term compatibility for release #1697, 2026-12-08.

Inputs are canonical SSSOM, full row review, native invariant rejects, and KG-Microbe
ontology transforms. Write a JSON receipt with disposition counts and positions.
"""

import argparse
import csv
import io
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from review_successor_new_rows import canonical, compact, digest, require

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validate_sssom_invariants as validator  # noqa: E402

SOURCE_SHA256 = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
REVIEW_SHA256 = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
REJECT_SHA256 = "00ace5792b276786a124d376460336a671f1dc53e510089c7690c73b297b85d5"
RULE_COUNTS = {"B1": 1, "D": 2, "E": 75, "K": 3}
TRANSFORMS = {
    "BTO": (
        "ontologies_stubs/bto_nodes.tsv",
        "3fd4a0311b1fa62810afa9645d2a34e6135e929ea1f5854301f77b6add345d23",
    ),
    "CHEBI": (
        "ontologies/chebi_nodes.tsv",
        "c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152",
    ),
    "ENVO": (
        "ontologies/envo_nodes.tsv",
        "6b130674df9cf8f1533919c609355cba126ed8df950d945b072f9ee0bae9819f",
    ),
    "FOODON": (
        "ontologies/foodon_nodes.tsv",
        "8d2a8b11c3c2b499895acd4a319a42cbd587258237944c48caf954c73957bd2e",
    ),
    "MICRO": (
        "ontologies_stubs/micro_nodes.tsv",
        "cbd14a40214a7e6b885add7f149ed89fca98a33b36d9c5eeb495dd5271a82087",
    ),
    "NCIT": (
        "ontologies_stubs/ncit_nodes.tsv",
        "0e564143a3679453a29ca1d8aaf26f945ba7a1554903469d5bad6369661b9755",
    ),
    "UBERON": (
        "ontologies/uberon_nodes.tsv",
        "18aa8e920507438e1915e3945f272f3bfc6f1884e186c6e0a9fe496537570612",
    ),
    "mesh": (
        "ontologies_stubs/mesh_nodes.tsv",
        "a7994036447f31273677d9c95ce24e5d1c545762f9fe3ddbeb79d421dfa64b26",
    ),
}


def native_rejects(raw, source_hashes, expected_hash, expected_counts):
    """Bind every recorded finding to one complete canonical row and native output."""
    _, rejects, _ = canonical(raw)
    by_row = defaultdict(set)
    counts = Counter()
    for row in rejects:
        rule = re.search(r"Rule ([A-L][0-9]?):", row.pop("reject_reason"))
        require(rule and rule[1] in expected_counts, "unexpected native invariant rule")
        row_hash = digest(compact(row).encode())
        require(source_hashes.get(row_hash) == 1, "foreign or ambiguous native reject row")
        require(rule[1] not in by_row[row_hash], "duplicate native finding")
        by_row[row_hash].add(rule[1])
        counts[rule[1]] += 1
    require(counts == expected_counts, "incomplete or unexpected native findings")
    require(digest(raw) == expected_hash, "native reject receipt differs")
    return by_row


def ontology_labels(raw):
    """Read the KGX labels and synonyms from the exact bytes pinned in this receipt."""
    reader = csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t", strict=True)
    require({"id", "name", "synonym"} <= set(reader.fieldnames or ()), "invalid KGX node header")
    labels = {}
    for row in reader:
        term = row["id"].strip()
        require(term and term not in labels, "empty or duplicate KGX identifier")
        labels[term] = (
            row["name"].strip(),
            {s.strip() for s in row["synonym"].split("|") if s.strip()},
        )
    return labels


def transform_roots(directory):
    require(directory.is_dir(), "KG-Microbe transform directory does not exist: " + str(directory))
    root = directory.resolve()
    return {"ontologies": root, "ontologies_stubs": root.with_name("ontologies_stubs")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "review", "rejects", "transforms", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--only", type=int, help="Limit the check to one source position")
    args = parser.parse_args()
    raw = args.source.read_bytes()
    review_raw = args.review.read_bytes()
    reject_raw = args.rejects.read_bytes()
    require(
        digest(raw) == SOURCE_SHA256 and digest(review_raw) == REVIEW_SHA256,
        "unreviewed source or selection",
    )
    _, rows, _ = canonical(raw)
    review = json.loads(review_raw)
    require(review["source_sha256"] == digest(raw), "stale selection")
    selected = review["decisions"]
    require(len(selected) == len(rows), "incomplete selection")
    reject_by_row = native_rejects(
        reject_raw,
        Counter(digest(compact(row).encode()) for row in rows),
        REJECT_SHA256,
        RULE_COUNTS,
    )
    directories = transform_roots(args.transforms)
    counts = defaultdict(Counter)
    positions = defaultdict(lambda: defaultdict(list))
    sources = {}
    cohorts = defaultdict(list)
    for index, (decision, row) in enumerate(zip(selected, rows, strict=True), 1):
        row_hash = digest(compact(row).encode())
        require(
            decision["source_position"] == index and row_hash == decision["row_sha256"], "stale row"
        )
        if args.only is not None and args.only != index:
            continue
        disposition = decision["disposition"]
        counts[disposition]["total"] += 1
        for rule in reject_by_row[row_hash]:
            positions[disposition][f"native_rule_{rule}"].append(index)
        prefix = row["object_id"].split(":", 1)[0]
        if prefix not in validator.B4_PREFIXES and prefix not in {"NCIT", "mesh", "PO"}:
            counts[disposition][f"out_of_scope:{prefix}"] += 1
        else:
            cohorts[prefix].append((index, disposition, row))
    for prefix, chunk in sorted(cohorts.items()):
        relative, expected = TRANSFORMS[prefix]
        group, filename = relative.split("/")
        path = directories[group] / filename
        captured = path.read_bytes()
        actual = digest(captured)
        require(actual == expected, "KG-Microbe transform differs: " + relative)
        labels = ontology_labels(captured)
        sources[prefix] = {"path": f"{path.parent.name}/{path.name}", "sha256": actual}
        for index, disposition, row in chunk:
            term = row["object_id"]
            if term not in labels:
                result = "absent_term"
            elif not any(labels[term]):
                result = "term_without_label"
            elif (
                row["object_label"].strip() != labels[term][0]
                and row["object_label"].strip() not in labels[term][1]
            ):
                result = "label_mismatch"
            else:
                result = "confirmed_label"
            counts[disposition][result + ":" + prefix] += 1
            if result in {
                "absent_term",
                "term_without_label",
                "label_mismatch",
            }:
                positions[disposition][result + ":" + prefix].append(index)
    require(
        sum(group["total"] for group in counts.values()) == (1 if args.only else len(rows)),
        "incomplete check",
    )
    receipt = {
        "source_sha256": digest(raw),
        "review_sha256": digest(review_raw),
        "native_rejects_sha256": digest(reject_raw),
        "native_findings_by_rule": RULE_COUNTS,
        "transform_sha256": sources,
        "counts": counts,
        "positions": positions,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
