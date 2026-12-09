"""Rehearse the ordinary MIM aggregate and owner-export commands for #1766, 2026-12-09.

Read the composed candidate, the exact source proposal files and the verified
four-owner trial. Write only to a new staging directory outside those inputs.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from project_successor_rejected_aliases import checked_bytes, require
from trial_four_source_corrections import BASE, INVENTORY, native

COMPOSED = "f807ecdd97aa5528f2e61669f189ea12c495882c"
TRIAL = "3e5a4629d54bffba75ffab350f309ef4a0d5cd3245738258073ae9dbd62b19f0"
SOURCE_OPS = "0140152a2a8210f7544773012b50c8fa201cd16e193a41bb8efea47e465bf91e"


def run(root, stage, script, arguments):
    name = "scripts/" + script + ".py"
    data = (root / name).read_bytes()
    require(data == native.git(root, "show", f"{COMPOSED}:{name}"), "Dirty producer " + name)
    with (stage / (script + ".log")).open("xb") as log:
        subprocess.run(
            [sys.executable, str(root / name), *arguments],
            cwd=root,
            check=True,
            env={**os.environ, "PYTHONPATH": str(root / "src")},
            stdout=log,
            stderr=subprocess.STDOUT,
        )


def roundtrip(args):
    root, history, stage = (
        p.resolve() for p in (args.candidate, args.historical_owners, args.stage)
    )
    require(
        all(
            stage != inp and not stage.is_relative_to(inp) and not inp.is_relative_to(stage)
            for inp in (root, history)
        ),
        "Use a distinct staging directory",
    )
    require(
        native.git(root, "rev-parse", "HEAD").decode().strip() == COMPOSED,
        "Wrong composed candidate",
    )
    require(
        not native.git(root, "diff", "HEAD", "--", "src", "scripts", "schema", "uv.lock"),
        "Composed implementation differs from Git",
    )
    trial = json.loads(checked_bytes(args.trial, TRIAL))
    ledger = json.loads(checked_bytes(args.evidence, SOURCE_OPS))
    candidates = {p["mim_id"]: p for p in trial["proposals"]}
    selections = [
        r
        for r in ledger["rows"]
        if r["previously_applied_source_operation"]
        and (not args.only_owner or args.only_owner == r["mim_id"])
    ]
    require(
        len(selections) == (1 if args.only_owner else 4),
        "Unknown or incomplete correction selection",
    )
    files = native.inventory(root)
    pins = native.hashes(files)
    require(
        pins == native.baseline_inventory(root, BASE)
        and native.digest(pins) == INVENTORY
        and len(files) == 9980,
        "Different complete source inventory",
    )
    raw = {p: f.content for p, f in files.items()}
    for row in selections:
        mid, path = row["mim_id"], row["owner_path"]
        op = row["previously_applied_source_operation"]
        require(
            pins[path] == op["input_sha256"] == candidates[mid]["before_sha256"]
            and op["proposal_sha256"] == candidates[mid]["proposed_sha256"],
            "Unbound correction",
        )
        raw[path] = checked_bytes(history / op["proposal_path"], op["proposal_sha256"])
    stage.mkdir()
    working = stage / "working"
    aggregates = stage / "aggregated"
    aggregates.mkdir()
    for category in ("mapped", "unmapped"):
        (working / "data" / "ingredients" / category).mkdir(parents=True)
        name = category + "_ingredients.yaml"
        original = native.git(root, "show", f"{COMPOSED}:data/curated/{name}")
        require(
            original == (root / "data" / "curated" / name).read_bytes(), "Dirty prior aggregate"
        )
        (aggregates / name).write_bytes(original)
    for path, value in raw.items():
        (working / path).write_bytes(value)
    owners = working / "data" / "ingredients"
    run(
        root,
        stage,
        "aggregate_records",
        ["--ingredients-dir", str(owners), "--output-dir", str(aggregates), "--validate"],
    )
    # The native successor round trip uses the predecessor's filename and
    # authored-field preservation context before checking all returned records.
    for row in selections:
        path = row["owner_path"]
        (working / path).write_bytes(files[path].content)
    run(
        root,
        stage,
        "export_individual_records",
        ["--input-dir", str(aggregates), "--output-dir", str(owners)],
    )
    actual = native.inventory(working)
    require(actual.keys() == files.keys(), "Exporter lost, added or renamed an owner")
    for path, item in actual.items():
        expected = raw[path]
        require(
            item.content == expected
            or native.load_yaml(item.content) == native.load_yaml(expected),
            "Re-export changed owner fields: " + path,
        )
    physical, collections = {}, {}
    for category in ("mapped", "unmapped"):
        name = category + "_ingredients.yaml"
        generated = (aggregates / name).read_bytes()
        physical[name] = native.sha(generated)
        collection = native.load_yaml(generated)
        timestamp = collection.pop("generation_date")
        require(
            isinstance(timestamp, str)
            and timestamp
            and collection["total_count"]
            == len(collection["ingredients"])
            == sum(p.startswith(f"data/ingredients/{category}/") for p in raw),
            "Unexpected collection size",
        )
        collections[name] = {
            "owners": collection["total_count"],
            "content_sha256_excluding_generation_date": native.digest(collection),
        }
    projected = native.digest({path: native.sha(value) for path, value in raw.items()})
    if not args.only_owner:
        require(
            projected == trial["projected_owner_inventory_sha256"],
            "Projected source differs from verified trial",
        )
    result = {
        "candidate_commit": COMPOSED,
        "baseline_owner_inventory_sha256": INVENTORY,
        "projected_owner_inventory_sha256": projected,
        "proposals": [r["mim_id"] for r in selections],
        "returned_owner_paths_and_records": len(actual),
        "collections": collections,
        "source_applications": 0,
        "canonical_votes": 0,
    }
    # Native generation dates vary by run. Keep the literal file hashes beside
    # the actual products and a timestamp-independent result for cross-machine checks.
    (stage / "physical-aggregate-hashes.json").write_text(
        json.dumps(physical, sort_keys=True, indent=2) + "\n"
    )
    result_path = stage / "roundtrip.json"
    result_path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    require(json.loads(result_path.read_bytes()) == result, "Round-trip result was not persisted")
    print(native.sha(result_path.read_bytes()), len(actual))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "historical-owners", "stage", "trial", "evidence"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--only-owner")
    roundtrip(p.parse_args())
