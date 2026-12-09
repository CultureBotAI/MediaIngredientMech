"""Independently audit PR 1933 material coordinates; 2026-12-09.

Inputs: e242e99c proposal and hash-pinned original MediaDive files.
Outputs: private canary/cohort receipts and one native YAML/Markdown review.
No source mutation, identity enrollment, external vote or graph publication.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from mediaingredientmech.export import source_bindings
from scripts import record_review

ROOT = Path(__file__).resolve().parents[2]
BASE = "e242e99cbb4697285269e4960db30cc2224527ef"
PROPOSAL = Path("reports/nacl_open_source_cohort_20261209")
OUT = Path(".temp/nacl-successor-skeptic")
SELF = "scripts/adhoc/review_nacl_successor_skeptic_1933.py"
CATALOG = ".temp/mediadive-release-inputs/mediadive-catalog-download.json"
CATALOG_SHA = "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb"
EXPECTED = "12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9"
CONTROL = "mediadive.solution:171#recipe/3"
CANARY = "mediadive.solution:1004#recipe/8"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                          allow_nan=False).encode())


def pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def read(path, expected=None):
    path = ROOT / path
    require(not path.is_symlink(), "symlink input")
    raw = path.read_bytes()
    require(expected is None or sha(raw) == expected, f"changed bytes: {path}")
    return json.loads(raw, object_pairs_hook=pairs)


def write(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()
    destination = ROOT / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(raw)
    require(destination.read_bytes() == raw, "output readback mismatch")
    return sha(raw)


def audit(mode):
    started = now()
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    require(head == BASE, "audit must start at exact proposal commit")
    if mode == "cohort":
        canary = read(OUT / "canary-audit.json")
        require(canary["selected_count"] == 1 and canary["selected"] == [CANARY]
                and canary["status"] == "passed", "verified canary required")
        require(sha((ROOT / OUT / "canary-native.json").read_bytes()) == canary["native_sha256"],
                "canary persisted bytes changed")
    prefix = "canary" if mode == "canary" else "successor"
    request_path = PROPOSAL / f"{prefix}-request.json"
    request = read(request_path)
    require(request["primary"] is None and request["skeptic"] is None, "inherited votes")
    native = source_bindings.inspect_candidates(ROOT, request_path)
    require(native == read(PROPOSAL / f"{prefix}-inspection.json"), "native target changed")
    native_sha = write(OUT / f"{mode}-native.json", native)
    inputs = list(native["inputs"]) + [CATALOG, SELF, "MAPPING_SEMANTICS.md",
        "schema/record_review.yaml", "scripts/record_review.py", "conf/record_review.yaml",
        "docs/record-review-profile.md", "docs/record-reviews.md",
        "src/mediaingredientmech/export/source_coordinates.py",
        "src/mediaingredientmech/export/source_bindings.py",
        "src/mediaingredientmech/schema/mediaingredientmech.yaml",
        "scripts/adhoc/prepare_nacl_open_source_cohort.py"]
    inputs += [str(PROPOSAL / name) for name in (
        "successor-request.json", "successor-inspection.json", "successor-summary.json",
        "canary-request.json", "canary-inspection.json", "canary-summary.json",
        "plan-summary.json", "stage-summary.json", "README.md")]
    targets_path = OUT / f"{mode}-targets.json"
    write(targets_path, {"targets": native["targets"]})
    capture = record_review.inspect_source(ROOT, native["targets"], inputs)
    write(OUT / f"{mode}-capture.json", capture)
    # All judgments below follow native input capture. No primary review is read.
    originals = {key: read(ref["path"], ref["sha256"])
                 for key, ref in request["sources"].items()
                 if key in {"compounds", "solutions", "media_detailed"}}
    catalog = read(CATALOG, CATALOG_SHA)
    candidates = [item for item in catalog["data"] if item["id"] == 43]
    require(len(candidates) == 1, "catalog identity ambiguous")
    catalog_row = candidates[0]
    require((catalog_row["name"], catalog_row["ChEBI"], catalog_row["CAS-RN"])
            == ("NaCl", 26710, "7647-14-5"), "catalog identity disagrees")
    compound = originals["compounds"]["43"]
    require(compound["compound_id"] == 43 and compound["compound"] == "NaCl",
            "original compound identity disagrees")
    solutions = originals["solutions"]
    rows, parent_hashes = {}, {}
    for parent, solution in solutions.items():
        require(str(solution["id"]) == parent, "parent ID mismatch")
        for index, row in enumerate(solution.get("recipe", []), 1):
            if row.get("compound_id") == 43:
                key = f"mediadive.solution:{parent}#recipe/{index}"
                rows[key] = row
                parent_hashes[key] = canonical(solution)
    copies = defaultdict(list)
    parents_equal = defaultdict(lambda: True)
    for medium_key, medium in originals["media_detailed"].items():
        for index, embedded in enumerate(medium.get("solutions", [])):
            for position, row in enumerate(embedded.get("recipe", []), 1):
                key = f"mediadive.solution:{embedded['id']}#recipe/{position}"
                if row.get("compound_id") != 43 and key not in rows:
                    continue
                require(key in rows and row == rows[key], "source copy differs")
                copies[key].append([medium_key, index, canonical(medium)])
                parents_equal[key] &= canonical(embedded) == parent_hashes[key]
    require(set(copies) == set(rows), "unaccounted original coordinate")
    expected_inventory = []
    for key in sorted(rows):
        expected_inventory.append({"coordinate": key, "source_row_sha256": canonical(rows[key]),
            "source_context_sha256": canonical({"original_solution_sha256": parent_hashes[key],
                                                 "medium_copies": sorted(copies[key])}),
            "medium_detail_copies": len(copies[key]),
            "scope": "SELECTED" if key in request["selected_coordinates"] else "OPEN"})
    require(expected_inventory == native["payloads"][0]["coverage"], "inventory differs")
    allowed_fields = {"amount", "compound", "compound_id", "g_l", "mmol_l", "optional",
                      "recipe_order", "unit", "attribute", "condition"}
    def qualified(key):
        row = rows[key]
        return (row.get("compound") == "NaCl" and type(row.get("compound_id")) is int
                and row["compound_id"] == 43 and row.get("unit") == "g"
                and row.get("optional") == 0 and not row.get("attribute")
                and not row.get("condition") and set(row) <= allowed_fields
                and parents_equal[key])
    selected = request["selected_coordinates"]
    require(all(qualified(key) for key in selected), "selected material qualifier")
    if mode == "cohort":
        require(selected == sorted(key for key in rows if qualified(key)), "selection differs")
        require(len(selected) == 1582 and len(rows) == 1654 and CONTROL in selected,
                "different cohort")
        require(native["targets"][0]["semantic_digest"]["sha256"] == EXPECTED,
                "different target digest")
    else:
        require(selected == [CANARY], "wrong canary")
    holds = native["payloads"][0]["final_mapping"]["owner_assertions"]
    require(holds == [{"disposition": "WITHHOLD", "object": "CHEBI:26710", "position": 2048,
        "predicate": "skos:exactMatch",
        "sha256": "0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1"}],
        "external hold changed")
    summary = {"status": "passed", "started_at": started, "finished_at": now(),
        "source_commit": head, "native_sha256": native_sha,
        "target_digest": native["targets"][0]["semantic_digest"]["sha256"],
        "selected": selected, "selected_count": len(selected), "population": len(rows),
        "open_remainder": len(rows) - len(selected), "external_holds": holds,
        "catalogue_identity": {k: catalog_row[k] for k in ("id", "name", "ChEBI", "CAS-RN")},
        "compound_identity": {k: compound[k] for k in ("compound_id", "compound")},
        "selected_name_counts": dict(Counter(rows[key]["compound"] for key in selected)),
        "all_selected_parent_copies_identical": all(parents_equal[key] for key in selected),
        "selected_embedded_copy_count": sum(len(copies[key]) for key in selected),
        "selected_row_field_sets": sorted({tuple(sorted(rows[key])) for key in selected}),
        "excluded_coordinate_count": sum(not qualified(key) for key in rows)}
    receipt_sha = write(OUT / f"{mode}-audit.json", summary)
    print(json.dumps({key: summary[key] for key in (
        "status", "selected_count", "population", "open_remainder", "target_digest",
        "catalogue_identity", "selected_name_counts", "selected_embedded_copy_count",
        "selected_row_field_sets", "excluded_coordinate_count")}, indent=2))
    print("receipt_sha256=" + receipt_sha)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("canary", "cohort"))
    args = parser.parse_args()
    audit(args.mode)


if __name__ == "__main__":
    main()
