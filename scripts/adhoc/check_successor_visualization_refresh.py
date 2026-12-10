"""Verify the successor visualization metadata repair for #1996, 2026-12-09.

Compare each refreshed JSON with its original Git blob. Report the changed
occurrence fields and digests after checking every node, in original order.
"""

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "20f81431b15cf2671c1e1092b572900bcb6c4920"
ARTIFACTS = ("ingredient_umap.json", "ingredient_graph.json")
OCCURRENCE_FIELDS = {
    "media_count",
    "total_occurrences",
    "occurrence_statistics_state",
    "occurrence_statistics_reason",
    "occurrence_statistics_provenance",
}


def compare(directory, name):
    before = subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "blob", f"{BASE}:docs/data/{name}"],
        cwd=ROOT,
    )
    after = (directory / name).read_bytes()
    original = json.loads(before)
    refreshed = json.loads(after)
    changed_fields = Counter()
    changed_ids = set()
    if not isinstance(original, list) or not isinstance(refreshed, list):
        raise ValueError(f"{name}: expected a node array")
    for left, right in zip(original, refreshed, strict=True):
        identifier = left["id"]
        if left.keys() != right.keys() or right["id"] != identifier:
            raise ValueError(f"{name}: different fields, identity or ordering at {identifier}")
        fields = {
            key
            for key in left
            if json.dumps(left[key], sort_keys=True, allow_nan=False)
            != json.dumps(right[key], sort_keys=True, allow_nan=False)
        }
        if fields - OCCURRENCE_FIELDS:
            raise ValueError(f"{name}: unexpected changes at {identifier}: {sorted(fields)}")
        if fields:
            changed_ids.add(identifier)
            changed_fields.update(fields)
    if len(original) != 8798 or len(changed_ids) != 42:
        raise ValueError(f"{name}: unexpected successor inventory or correction count")
    return changed_ids, {
        "nodes": len(original),
        "changed_nodes": len(changed_ids),
        "changed_fields": dict(changed_fields),
        "original_sha256": hashlib.sha256(before).hexdigest(),
        "refreshed_sha256": hashlib.sha256(after).hexdigest(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--artifact", choices=ARTIFACTS)
    args = parser.parse_args()
    verified_ids = None
    products = {}
    for name in (args.artifact,) if args.artifact else ARTIFACTS:
        identifiers, products[name] = compare(args.directory, name)
        if verified_ids is not None and identifiers != verified_ids:
            raise ValueError("The two products changed different ingredient records")
        verified_ids = identifiers
    print(json.dumps({"baseline_revision": BASE, "products": products}, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
