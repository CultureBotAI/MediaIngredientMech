"""Compare pre/post MIM flat export directories by permanent owner for issue #1817.

Inputs are two producer output directories. Emit JSON describing every changed
owner and field. Refuse changes outside occurrence statistics. 2026-12-09.
"""

import argparse
import csv
import json
from collections import Counter
from pathlib import Path


OCCURRENCE_FIELDS = {"total_occurrences", "media_count", "occurrence_statistics_state"}


def read_records(path):
    if path.suffix == ".csv":
        with path.open(newline="") as stream:
            return list(csv.DictReader(stream)), {}
    data = json.loads(path.read_bytes())
    if path.name == "ingredients.json":
        metadata = data["metadata"].copy()
        del metadata["generated"]
        return data["ingredients"], metadata
    return data, {}


def compare(before, after, name):
    old_rows, old_meta = read_records(before / name)
    new_rows, new_meta = read_records(after / name)
    key = "record_id" if name == "ingredients.json" else "mim_id"
    ids = [row[key] for row in old_rows]
    if len(set(ids)) != len(ids) or ids != [row[key] for row in new_rows]:
        raise ValueError(f"{name}: changed owner inventory, multiplicity or order")
    changes = {}
    fields = Counter()
    for owner, old, new in zip(ids, old_rows, new_rows, strict=True):
        if old.keys() != new.keys():
            raise ValueError(f"{name}: changed columns for {owner}")
        changed = {k: [old[k], new[k]] for k in old if old[k] != new[k]}
        if changed.keys() - OCCURRENCE_FIELDS:
            raise ValueError(f"{name}: unexpected data change for {owner}: {sorted(changed)}")
        if changed:
            changes[owner] = changed
            fields.update(changed.keys())
    if old_meta.keys() != new_meta.keys():
        raise ValueError(f"{name}: changed metadata structure")
    metadata = {k: [old_meta[k], new_meta[k]] for k in old_meta if old_meta[k] != new_meta[k]}
    if metadata.keys() - {"occurrence_count_coverage"}:
        raise ValueError(f"{name}: changed unrelated browser metadata")
    return {
        "owners": len(ids),
        "changed_owners": len(changes),
        "field_counts": dict(fields),
        "changed_metadata": metadata,
        "changes": changes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    args = parser.parse_args()
    names = [
        f"{status}_ingredients.{ext}"
        for status in ("all", "mapped", "unmapped")
        for ext in ("csv", "json")
    ]
    results = {n: compare(args.before, args.after, n) for n in [*names, "ingredients.json"]}
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
