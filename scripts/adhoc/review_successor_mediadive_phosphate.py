"""Audit the changed source scope for MediaDive 11 and MIM:0001400, 2026-12-09.

For KG-Microbe #1987. Inputs are the frozen provider JSONs, actual ordinary
graph, December provider archive and successor owner. Emit aggregate review
evidence to stdout; do not emit recipes, coordinates or a new identity decision.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
OWNER = "data/ingredients/mapped/Kh2po4.yaml"
OWNER_SHA = "804d64539be9764569357cfd05f006ece11a13bc838ee0d965c030f1616865ef"
RAW = {
    "compounds.json": "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729",
    "solutions.json": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "media_detailed.json": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
}
ARCHIVE = "4367471a8e69ef0a182725738c8f1183647f518c5bcbc4eb57d501d0cb1638d3"
EDGES = "1f25f30e48eb47f1dc724f2ab90c8b79f89cbadd89bcd76bcf7f16db2a19cf58"
SOURCE = "mediadive.ingredient:11"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def checked(path, expected):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected, f"Wrong snapshot for {path.name}")
    return raw


def from_archive(path):
    with zipfile.ZipFile(io.BytesIO(checked(path, ARCHIVE))) as bundle:
        decisions = []
        for entry in bundle.namelist():
            if not entry.endswith("/decisions.tsv"):
                continue
            with bundle.open(entry) as stream:
                rows = csv.DictReader(io.TextIOWrapper(stream, newline=""), delimiter="\t")
                decisions.extend(row for row in rows if row["source"] == SOURCE)
        require(len(decisions) == 1, "Historical provider is missing or repeated")
        decision = decisions[0]
        require(
            decision["disposition"] == "SUPPORTED"
            and decision["owner"] == "MIM.ingredient:0001400",
            "Historical owner changed",
        )
        return decision["decision_sha256"]


def recipe_rows(solution):
    for position, row in enumerate(solution.get("recipe", []), 1):
        yield f"mediadive.solution:{solution['id']}#recipe/{position}", row


def classify(attribute):
    text = (attribute or "").strip().casefold()
    if not text:
        return "no_attribute"
    if text == "anhydrous":
        return "anhydrous"
    if "stock" in text or "solution" in text:
        return "explicit_stock_or_solution_wording"
    if re.fullmatch(r"\d[\d.]*\s*(?:%\s*(?:w/v)?|m|mm|g/l)", text):
        return "concentration_only"
    return "other_nonempty_attribute"


def reconcile(solutions, media, edges, one=False):
    original = {}
    for solution_id, solution in solutions.items():
        require(str(solution["id"]) == solution_id, "Outer and inner solution identifiers differ")
        for key, row in recipe_rows(solution):
            if row.get("compound_id") != 11:
                continue
            require(key not in original, "Repeated original solution position")
            original[key] = row
    require(original, "Missing original phosphate occurrences")
    selected = {min(original): original[min(original)]} if one else original
    copies = Counter()
    for medium in media.values():
        for solution in medium.get("solutions", []):
            for key, row in recipe_rows(solution):
                if key not in original and row.get("compound_id") != 11:
                    continue
                require(key in original, "Unexpected phosphate position in medium detail")
                require(row == original[key], "Conflicting repeated medium-detail position")
                if key in selected:
                    copies[key] += 1
    require(set(copies) == set(selected), "Missing original medium-detail occurrence")
    seen = set()
    for edge in edges:
        key = edge["source_assertion_id"]
        direct = (
            edge["subject"].startswith("mediadive.solution:")
            and edge["predicate"] == "biolink:has_part"
        )
        recipe_position = key.startswith("mediadive.solution:") and "#recipe/" in key
        if not direct and not recipe_position and edge["object"] != SOURCE:
            continue
        raw = json.loads(edge["source_record"]) if edge["source_record"] else {}
        if key not in original and edge["object"] != SOURCE and raw.get("compound_id") != 11:
            continue
        require(key in original, "Unexpected phosphate position in ordinary graph")
        require(direct and edge["subject"] == key.split("#")[0], "Wrong ordinary assertion")
        require(
            edge["object"] == SOURCE and raw == original[key],
            "Changed emitted endpoint or original row",
        )
        require(key not in seen, "Repeated ordinary phosphate position")
        seen.add(key)
    require(selected.keys() <= seen, "Ordinary occurrence missing")
    return selected, copies, len(original)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw", type=Path)
    parser.add_argument("edges", type=Path)
    parser.add_argument("old_archive", type=Path)
    parser.add_argument("--one", action="store_true", help="Review the first source occurrence")
    args = parser.parse_args()
    previous = from_archive(args.old_archive)
    owner = yaml.safe_load(checked(ROOT / OWNER, OWNER_SHA))
    require(
        (owner["mim_id"], owner["preferred_term"], owner["identifier"])
        == ("MIM:0001400", "KH2PO4", "CHEBI:63036"),
        "Owner changed",
    )
    rejected = {
        x["synonym_text"] for x in owner["synonyms"] if x["synonym_type"] == "REJECTED_LABEL"
    }
    require(
        {"KH PO", "Potassium Phosphate", "(dibasic)", "KH2PO4 (0.4 g/l)", "KH2PO4 (7% w/v)"}
        <= rejected,
        "Owner exclusions changed",
    )
    compound, solutions, media = [
        json.loads(checked(args.raw / name, digest)) for name, digest in RAW.items()
    ]
    require(compound["11"]["compound"] == owner["preferred_term"], "Dictionary/owner name differs")
    edges = io.TextIOWrapper(io.BytesIO(checked(args.edges, EDGES)), newline="")
    selected, duplicated, total = reconcile(
        solutions, media, csv.DictReader(edges, delimiter="\t", quoting=csv.QUOTE_NONE), args.one
    )
    require(total == 1311, "Incomplete original position census")
    require(
        all(row["compound"] == owner["preferred_term"] for row in selected.values()),
        "Literal material label differs",
    )
    counts = Counter(classify(row.get("attribute")) for row in selected.values())
    report = {
        "source_id": SOURCE,
        "permanent_owner": owner["mim_id"],
        "historical_decision_sha256": previous,
        "current_owner_sha256": OWNER_SHA,
        "ordinary_edges_sha256": EDGES,
        "occurrences": len(selected),
        "repeated_medium_detail_rows": sum(duplicated.values()),
        "attribute_categories": dict(sorted(counts.items())),
        "selection": "one_occurrence" if args.one else "all_source_occurrences",
        "successor_binding_decision": "OPEN",
    }
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
