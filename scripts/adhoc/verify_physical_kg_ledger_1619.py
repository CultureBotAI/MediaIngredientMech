"""Check the physical KG row ledger against its independently pinned JSON (#1619, 2026-12-05).

Inputs are the two original file paths and SHA-256 digests. Output is an aggregate
verification receipt. The native conservation reader and codec come from this checkout.
"""

import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path


def pinned(path, digest):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError("Pinned input digest differs")
    return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json_ledger", type=Path)
    parser.add_argument("json_sha256")
    parser.add_argument("tsv_ledger", type=Path)
    parser.add_argument("tsv_sha256")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(root / "src"))
    from mediaingredientmech.export import source_bindings

    capture = source_bindings._require_capture()
    native = capture.load("mediaingredientmech.export.source_conservation")
    before = csv.field_size_limit()
    ledger = source_bindings._combined_document(pinned(args.json_ledger, args.json_sha256))
    fields, rows = native._read_table(
        pinned(args.tsv_ledger, args.tsv_sha256), full_row_ledger=ledger
    )
    maximum = 0
    wide = 0
    reviewed_hashes = 0
    for row, entry in zip(rows, ledger, strict=True):
        text = row["full_row_json"]
        if native._canonical(native._json(text)) != native._canonical(entry):
            raise ValueError("Physical KG row differs from independent JSON")
        for column, field in (
            ("kg_occurrence_row_sha256", "occurrence"),
            ("combined_row_sha256", "combined_row"),
            ("graph_row_sha256", "graph_full_row"),
        ):
            raw = native._kg_physical_row_json(entry[field]).encode("utf-8")
            if not hashlib.sha256(raw).hexdigest() == row[column] == entry[column]:
                raise ValueError("Historical KG row digest differs")
            reviewed_hashes += 1
        maximum = max(maximum, len(text))
        wide += len(text) > before
    if csv.field_size_limit() != before:
        raise ValueError("Process-wide CSV limit changed")
    capture.verify()
    print(
        json.dumps(
            {
                "producer": capture.git,
                "tsv_sha256": args.tsv_sha256,
                "json_sha256": args.json_sha256,
                "rows": len(rows),
                "columns": len(fields),
                "ordinary_cell_limit": before,
                "maximum_evidence_chars": maximum,
                "wide_exact_evidence_cells": wide,
                "historical_row_hashes": reviewed_hashes,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
