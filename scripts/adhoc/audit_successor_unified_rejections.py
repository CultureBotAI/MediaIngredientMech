#!/usr/bin/env python3
"""Audit #1431's unified rebuild against every original rejection, 2026-12-08.

Use the Claw builder and environment selected for the real rebuild. Print JSON
with its complete-ledger result and every independently refused row. All probe
ledgers are temporary. No source, rejection or export is modified.
"""

import argparse
import csv
import hashlib
import importlib.util
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_ledger_structure(root, ledger, scratch):
    # A header-only comparison exercises MIM's full ledger validation without
    # conflating a future TSV's identities with the rejection rule syntax.
    gate = load_module("mim_rejection_checker", root / "scripts/check_unified_rejections.py")
    header = scratch / "header.tsv"
    header.write_text("\t".join(("ingredient_name", *gate.IDENTITY_COLUMNS)) + "\n")
    problems = gate.check(header, ledger)
    if problems:
        raise ValueError("Invalid original rejection ledger: " + "; ".join(problems))


def check_first_refusal(whole_ledger_error, refused):
    first_error = None
    if refused:
        first_error = f"{refused[0]['ledger_line']}: {refused[0]['reason']}"
    if whole_ledger_error != first_error:
        raise ValueError("Complete rejection check disagrees with first isolated line or reason")


def rejection_error(builder, root, names, labels, live):
    try:
        builder.load_mapping_rejections(root, names, label_index=labels, live=live)
    except ValueError as error:
        return str(error).removeprefix(str(root / builder.REJECTIONS_PATH) + ":")
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--claw", type=Path, required=True, help="Pinned Claw checkout or archive")
    parser.add_argument("--mim", type=Path, default=Path.cwd())
    parser.add_argument(
        "--culturemech", type=Path, help="Scan the frozen recipe inputs for each refused label"
    )
    args = parser.parse_args()
    root = args.mim.resolve()
    producer = args.claw.resolve() / "scripts/build_unified_ingredient_mapping.py"
    builder = load_module("unified_builder", producer)
    with redirect_stdout(sys.stderr):
        names, chebi, ontology = builder.load_mim_index(root)
    labels = builder.load_mim_label_index(root)
    live = builder.live_records(names, chebi, ontology)
    ledger = root / builder.REJECTIONS_PATH
    with ledger.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream, delimiter="\t")
        fields = reader.fieldnames
        rows = list(reader)

    # A tombstone may point at its surviving owner's in-memory record. Only
    # active physical owners can identify that selected record here.
    owners = {}
    for data, selected in names.source_records:
        if data["mapping_status"] != "REJECTED":
            owners[id(selected)] = data["mim_id"]
    whole_ledger_error = rejection_error(builder, root, names, labels, live)
    refused = []
    admitted = []
    with tempfile.TemporaryDirectory() as scratch:
        probe = Path(scratch)
        check_ledger_structure(root, ledger, probe)
        probe_ledger = probe / builder.REJECTIONS_PATH
        probe_ledger.parent.mkdir(parents=True)
        for line, row in enumerate(rows, 2):
            # Keep every earlier accepted rule. This exercises Claw's original
            # duplicate and cross-row checks as well as each source anchor.
            with probe_ledger.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, delimiter="\t", fieldnames=fields)
                writer.writeheader()
                writer.writerows(admitted)
                writer.writerow(row)
            error = rejection_error(builder, probe, names, labels, live)
            if error is None:
                admitted.append(row)
                continue
            anchor = builder._anchor_record(row["ingredient_name"], names, labels, live)
            refused.append(
                {
                    "ledger_line": line,
                    "ingredient_name": row["ingredient_name"],
                    "rejected_id": row["rejected_id"],
                    "required_identifier": row["mim_id"],
                    "resolved_identifier": anchor["mim_id"] if anchor else None,
                    "resolved_owner": owners.get(id(anchor)),
                    "reason": error.partition(": ")[2] or error,
                }
            )
    check_first_refusal(whole_ledger_error, refused)
    if args.culturemech:
        # The ordinary build stops at rejection checking. Run only its source
        # scanner here to count affected occurrences independently of the join.
        with redirect_stdout(sys.stderr):
            occurrences = builder.scan_culturemech(args.culturemech.resolve())
        for row in refused:
            row["source_occurrences"] = occurrences.get(row["ingredient_name"])
    print(
        json.dumps(
            {
                "builder_sha256": sha(producer),
                "label_index_sha256": sha(root / "docs/data/label_index.csv"),
                "ledger_sha256": sha(ledger),
                "ledger_rows": len(rows),
                "accepted_rows": len(admitted),
                "whole_ledger_error": whole_ledger_error,
                "refused_rows": refused,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
