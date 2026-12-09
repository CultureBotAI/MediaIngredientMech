"""Reopen stock 4178's exact mapping partitions and prior intake refusal (2026-12-09).

Inputs: the pinned December companion and SSSOM archives, immutable d68027a7e
producer. Output: material identifiers, row/file hashes and the actual refusal.
No source occurrence, external mapping or release approval is added.
"""

import argparse
import io
import json
import subprocess
import sys
import tarfile
import types
from dataclasses import replace
from pathlib import Path

import prepare_nested_stock_intake_2074 as current

BASE = "d68027a7ed551c1a5a7731e536f6f5ff31429977"
OWNER = "MIM:0002523"
OWNER_SHA = "f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62"
EXPECTED = [
    {
        "source_position": 2826,
        "row_sha256": "017b1b545de5f9520de357d2d0a51138395a95d2bf874b41c58fc4744c136a42",
        "predicate_id": "skos:closeMatch",
        "object_id": "NCIT:C896",
        "disposition": "WITHHOLD",
    },
    {
        "source_position": 2827,
        "row_sha256": "472f18436b319321c8d0e73ccf4a294e7610d86725e19cf8f5d41b3566784fac",
        "predicate_id": "skos:exactMatch",
        "object_id": "kgmicrobe.ingredient:trace_element_solution_sl-10",
        "disposition": "SUPPORTED",
    },
]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--companion", type=Path, required=True)
    parser.add_argument("--sssom", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    companion = current.capture(args.companion, "companion", current.PINS)
    path = "scripts/adhoc/prepare_nested_stock_intake_2074.py"
    original = subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(current.ROOT), "show", BASE + ":" + path]
    )
    module = types.ModuleType("_stock4178_original_intake")
    module.__file__ = str(current.ROOT / path)
    sys.modules[module.__name__] = module
    exec(compile(original, module.__file__, "exec"), module.__dict__)
    stock = replace(module.WOLIN, number=4178, owner=OWNER, owner_sha=OWNER_SHA)
    try:
        module.stock_owner(args.companion, args.sssom, stock, "Trace element solution SL-10")
    except ValueError as exc:
        refusal = str(exc)
        current.require(
            refusal == "New external assertion", "Unexpected old intake refusal: " + refusal
        )
    else:
        raise ValueError("Prior zero-mapping intake unexpectedly accepted 4178")
    current.require(
        args.companion.read_bytes() == companion, "Companion changed during baseline probe"
    )
    raw = current.capture(args.sssom, "sssom", current.PINS)
    partitions = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        ledger = [
            row
            for row in current.mapping_rows(archive, "mapping-dispositions.tsv")
            if row["subject_id"] == OWNER
        ]
        commitments = [
            {
                **{key: row[key] for key in EXPECTED[0] if key != "source_position"},
                "source_position": int(row["source_position"]),
            }
            for row in ledger
        ]
        current.require(commitments == EXPECTED, "Historical ledger commitments differ")
        for name, disposition in (
            ("ingredient_mappings.sssom.tsv", "SUPPORTED"),
            ("withheld_mappings.sssom.tsv", "WITHHOLD"),
        ):
            member = archive.extractfile(name).read()
            rows = [
                row for row in current.mapping_rows(archive, name) if row["subject_id"] == OWNER
            ]
            expected = [row for row in EXPECTED if row["disposition"] == disposition]
            current.require(len(rows) == len(expected) == 1, "Physical partition count differs")
            row = rows[0]
            current.require(
                current.sha(current.encoded(row)) == expected[0]["row_sha256"]
                and row["predicate_id"] == expected[0]["predicate_id"]
                and row["object_id"] == expected[0]["object_id"],
                "Physical full-row commitment differs",
            )
            partitions[name] = {
                "file_sha256": current.sha(member),
                "owner_row_count": 1,
                "owner_full_row_sha256": expected[0]["row_sha256"],
            }
    result = {
        "baseline_commit": BASE,
        "baseline_script_sha256": current.sha(original),
        "native_owner_refusal": refusal,
        "owner": OWNER,
        "owner_sha256": OWNER_SHA,
        "sssom_sha256": current.sha(raw),
        "companion_sha256": current.sha(companion),
        "external_mapping_commitments": commitments,
        "physical_partitions": partitions,
        "new_external_assertions": 0,
        "graph_positions_admitted": 0,
    }
    payload = json.dumps(result, indent=2, sort_keys=True).encode() + b"\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("xb") as stream:
        stream.write(payload)
    current.require(args.out.read_bytes() == payload, "Persisted probe differs")
    print(current.sha(payload))


if __name__ == "__main__":
    main()
