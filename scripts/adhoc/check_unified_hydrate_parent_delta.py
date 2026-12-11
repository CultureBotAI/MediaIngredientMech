"""Verify #2029 against the ordinary before/after unified exports (2026-12-11).

Read two TSVs, check the three affected input spellings and every other row,
and print a JSON receipt. Use --canary for a restricted set of recipe files.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path


HYDRATES = {
    "Na2SO3 x 5 H2O": ("kgmicrobe.compound:sodium_sulfite_pentahydrate", "CHEBI:86477"),
    "Trisodium citrate x 3 H2O": ("kgmicrobe.compound:trisodium_citrate_trihydrate", "CHEBI:53258"),
    "Trisodium citrate・3H2O": ("kgmicrobe.compound:trisodium_citrate_trihydrate", "CHEBI:53258"),
}
BASELINE = "d09b801e0765db54c67246caeadab620ed2c4df92ef8d2decb9de095b2ac8857"


def load(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        return reader.fieldnames, list(reader)


def verify(before, after, canary=False):
    old_sha = hashlib.sha256(before.read_bytes()).hexdigest()
    old_fields, old_rows = load(before)
    new_fields, new_rows = load(after)
    if not canary and (old_sha != BASELINE or len(old_rows) != 4170):
        raise ValueError("Expected the full December integration table")
    if old_fields != new_fields or len(old_rows) != len(new_rows):
        raise ValueError("Headers or row counts changed")
    observed = {}
    for original, revised in zip(old_rows, new_rows, strict=True):
        name = original["ingredient_name"]
        expected = original.copy()
        if name in HYDRATES:
            owner, parent = HYDRATES[name]
            if (name in observed or original["mim_id"] != owner or original["mapping_status"] != "MAPPED"
                    or original["chebi_id"] != parent or original["culturemech_term_id"] != parent
                    or original["occurrence_count"] != "2"):
                raise ValueError(f"Unexpected baseline hydrate row: {name}")
            expected.update(chebi_id="", culturemech_term_id="")
            observed[name] = {"owner": owner, "withheld_parent": parent, "source_occurrences": 2}
        if revised != expected:
            raise ValueError(f"Unexpected published change at {name!r}")
    if observed.keys() != HYDRATES.keys():
        raise ValueError("Not all three hydrate labels were exercised")
    if not canary:
        controls = {"Sodium sulfite": "CHEBI:86477", "Trisodium citrate": "CHEBI:53258"}
        actual = {row["ingredient_name"]: row["chebi_id"] for row in new_rows
                  if row["ingredient_name"] in controls and row["mim_id"] == row["chebi_id"]}
        if actual != controls:
            raise ValueError("An unqualified parent failed to retain its own ChEBI identity")
    return {
        "before_sha256": old_sha,
        "after_sha256": hashlib.sha256(after.read_bytes()).hexdigest(),
        "rows": len(new_rows),
        "unchanged_rows": len(new_rows) - len(observed),
        "corrected_labels": observed,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--canary", action="store_true")
    args = parser.parse_args()
    print(json.dumps(verify(args.before, args.after, args.canary), indent=2, ensure_ascii=False))
