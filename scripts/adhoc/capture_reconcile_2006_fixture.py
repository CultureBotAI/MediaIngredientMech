#!/usr/bin/env python3
"""Capture material-only #2006 regression fields from b477, 2026-12-10.

Inputs: exact Git owners and canonical SSSOM. Output: exclusive compact fixture
with complete selected mapping rows and explicitly projected owner fields.
Run --one and verify its persisted output before the six-owner capture.
"""
import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

import yaml

REVISION = "b477a726ad5a190290484da543be465c08a75387"
IDS = ["MIM:0000998", "MIM:0000749", "MIM:0000347", "MIM:0001438", "MIM:0001416", "MIM:0002957"]
SOURCE = "mappings/ingredient_mappings.sssom.tsv"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--one", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError("output already exists")

    def git(*parts):
        return subprocess.check_output(["git", "--no-replace-objects", "-c", "core.quotePath=false", "-C", str(args.root), *parts])

    def blob(path):
        return git("cat-file", "blob", f"{REVISION}:{path}")

    selected = IDS[:1] if args.one else IDS
    owners = []
    for identity in selected:
        paths = git("grep", "-l", "--full-name", "-e", f"^mim_id: {identity}$", REVISION, "--", "data/ingredients").decode().splitlines()
        if len(paths) != 1:
            raise ValueError("expected one exact owner")
        path = paths[0].split(":", 1)[1]
        raw = blob(path)
        record = yaml.safe_load(raw)
        fields = {key: record[key] for key in ("mim_id", "identifier", "preferred_term", "mapping_status") if key in record}
        if record.get("ontology_mapping"):
            fields["ontology_mapping"] = {key: value for key, value in record["ontology_mapping"].items()
                                          if key in {"ontology_id", "ontology_label", "ontology_source", "mapping_quality"}}
        owners.append({"path": path, "source_sha256": hashlib.sha256(raw).hexdigest(), "selected_fields": fields})
    raw = blob(SOURCE)
    lines = raw.decode().splitlines(keepends=True)
    start = next(i for i, line in enumerate(lines) if not line.startswith("#"))
    rows = csv.DictReader(io.StringIO("".join(lines[start:]), newline=""), delimiter="\t", strict=True)
    chosen = [{"source_position": position, "row": row} for position, row in enumerate(rows, 1)
              if row["subject_id"] in selected]
    result = {"source_revision": REVISION, "canonical_sha256": hashlib.sha256(raw).hexdigest(),
              "scope": "projected owner identity/mapping fields and complete original SSSOM rows; no new assessment",
              "owners": owners, "rows": chosen}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, indent=2, ensure_ascii=False, sort_keys=True)
        stream.write("\n")
    print(f"owners={len(owners)} rows={len(chosen)} sha256={hashlib.sha256(args.output.read_bytes()).hexdigest()}")


if __name__ == "__main__":
    main()
