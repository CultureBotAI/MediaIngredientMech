"""Prepare the MediaDive 1855 identity review from frozen M5 JSON (MIM #1698, 2026-12-08).

Read the actual compound dictionary and both complete occurrence views. Write
identity-only source tables and whole-row digests for native inspection. Raw
provider records can be replayed privately from the cited, hash-pinned inputs.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPORT = Path("reports/mediadive_1855_source_identity_20261208")
OWNER = "data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml"
EXTERNAL = "reports/successor_sssom_20261208/mapping-review.json"
SOURCE_ID = "mediadive.ingredient:1855"
PINS = {
    "compounds.json": "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729",
    "solutions.json": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "media_detailed.json": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
}


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def row_digest(row):
    literal = json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(literal.encode()).hexdigest()


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


def save_tsv(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def source_rows(solution):
    for position, item in enumerate(solution.get("recipe", []), 1):
        if item.get("compound_id") == 1855:
            yield (solution["id"], position), item


def prepare(raw, request_path):
    for name, expected in PINS.items():
        if digest(raw / name) != expected:
            raise ValueError(f"Wrong frozen provider input: {name}")
    compounds = json.loads((raw / "compounds.json").read_bytes())
    solutions = json.loads((raw / "solutions.json").read_bytes())
    media = json.loads((raw / "media_detailed.json").read_bytes())
    compound = compounds["1855"]
    if compound["compound_id"] != 1855:
        raise ValueError("Dictionary key and compound identifier differ")
    original_label = compound["compound"]
    raw_occurrences = dict(pair for solution in solutions.values() for pair in source_rows(solution))
    seen = set()
    rows = []
    for medium in media.values():
        metadata = medium["medium"]
        for solution in medium.get("solutions", []):
            for coordinate, item in source_rows(solution):
                if (coordinate in seen or item != raw_occurrences[coordinate]
                        or item["compound"] != original_label or metadata["source"] != "JCM"):
                    raise ValueError(f"Different occurrence, collection or pointer: {coordinate}")
                seen.add(coordinate)
                solution_id, position = coordinate
                rows.append({
                    "source_id": SOURCE_ID,
                    "source_collection": metadata["source"],
                    "medium_id": metadata["id"],
                    "provider_medium_url": metadata["link"],
                    "solution_id": f"mediadive.solution:{solution_id}",
                    "recipe_position": position,
                    "raw_source_label": item["compound"],
                    "complete_source_row_sha256": row_digest(item),
                })
    if len(rows) != 11 or seen != set(raw_occurrences):
        raise ValueError("Incomplete whole-source occurrence reconciliation")
    rows.sort(key=lambda row: int(row["solution_id"].split(":")[1]))
    defining = media["J403"]
    same_named = [item for item in defining["solutions"] if item["name"] == "Vitamin solution"]
    if (defining["medium"]["source"] != "JCM" or len(same_named) != 1
            or same_named[0]["id"] != 4132 or same_named[0] != solutions["4132"]):
        raise ValueError("Referenced medium does not uniquely supply the reviewed stock")
    destination = ROOT / REPORT
    destination.mkdir(parents=True, exist_ok=True)
    nodes = REPORT / "source.tsv"
    occurs = REPORT / "occurrences.tsv"
    evidence = REPORT / "provider-evidence.json"
    save_tsv(ROOT / nodes, [{
        "source_id": SOURCE_ID,
        "raw_source_label": original_label,
        "provider_record": "https://mediadive.dsmz.de/ingredients/1855",
        "complete_dictionary_row_sha256": row_digest(compound),
    }])
    save_tsv(ROOT / occurs, rows)
    save_json(ROOT / evidence, {
        "upstream_file_sha256": PINS,
        "original_compound_id": compound["compound_id"],
        "original_compound_label": original_label,
        "referenced_collection": defining["medium"]["source"],
        "referenced_medium": defining["medium"]["id"],
        "referenced_medium_url": defining["medium"]["link"],
        "defining_solution": {"id": 4132, "name": same_named[0]["name"],
                              "complete_source_object_sha256": row_digest(same_named[0])},
        "separately_named_stocks": [
            {"id": item["id"], "name": item["name"]} for item in defining["solutions"]
            if item["id"] in (4133, 4134)
        ],
        "occurrences_in_solution_records": len(raw_occurrences),
        "occurrences_in_medium_records": len(rows),
        "complete_occurrence_hash_encoding": "UTF-8 JSON, sorted keys, compact separators, literal Unicode",
    })
    records = sorted(path for state in ("mapped", "unmapped")
                     for path in (ROOT / "data/ingredients" / state).glob("*.yaml"))
    request = {
        "schema_version": 1, "capability": "reviewed-source-bindings-v1",
        "record_inputs": {path.relative_to(ROOT).as_posix(): digest(path) for path in records},
        "ledger_inputs": {name: digest(ROOT / name) for name in (
            "data/ids/mim_id_registry.tsv", "data/ids/mim_id_lifecycle.tsv")},
        "inputs": {str(evidence): digest(ROOT / evidence)},
        "external_review": {"path": EXTERNAL, "sha256": digest(ROOT / EXTERNAL)},
        "source": {"nodes": str(nodes), "nodes_sha256": digest(ROOT / nodes),
                   "occurrences": str(occurs), "occurrences_sha256": digest(ROOT / occurs),
                   "id_column": "source_id", "label_column": "raw_source_label",
                   "occurrence_id_column": "source_id",
                   "curie_map": {"mediadive.ingredient": "https://mediadive.dsmz.de/ingredient/"}},
        "cases": [{"source_position": 1, "owner_record": OWNER, "holds": [],
                   "primary": None, "skeptic": None}],
    }
    save_json(request_path, request)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_directory", type=Path)
    parser.add_argument("inspection_request", type=Path)
    arguments = parser.parse_args()
    prepare(arguments.raw_directory, arguments.inspection_request)
