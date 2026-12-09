"""Rejoin #1799 coordinates to the original M5 native CultureMech cases, 2026-12-09.

Read the official intake, its complete authenticated mentions, and the 5,007-row historical
owner queue. Return only coordinate, identity and digest evidence; include no recipe text.
The --on mode runs these exact source bytes remotely so the 198 MB input stays on M5.
"""

import argparse
import base64
import csv
import hashlib
import json
import shlex
import subprocess
from pathlib import Path

INTAKE = "6bcc92540daba081d8180346d135c2ae40471c9fb0a7005b46aa5c9902d684f7"
QUEUE = "d13433daddd156a34f55bcd2f12dd66f1de4cdb53c63159b92638e1a0c9773ce"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def compact(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def read(root, selected):
    manifest = (root / "intake.json").read_bytes()
    if sha(manifest) != INTAKE:
        raise ValueError("different native intake")
    native = json.loads(manifest)
    if native["counts"]["cases"] != 5007:
        raise ValueError("unexpected original case count")
    surface = {tuple(s[:3]): (s[3], s[4]) for s in selected}
    if len(surface) != len(selected):
        raise ValueError("source coordinates are not unique")
    out = []
    names = ["source-mentions.tsv", "source-held-mentions.tsv"]
    tables = {}
    old_limit = csv.field_size_limit(16 * 1024 * 1024)
    try:
        for name in names:
            digest = hashlib.sha256()
            count = 0
            with (root / name).open("rb") as stream:

                def lines():
                    for b in stream:
                        digest.update(b)
                        yield b.decode("utf-8")

                for count, row in enumerate(csv.DictReader(lines(), delimiter="\t"), 1):
                    if row["source_product"] != "ingredient_occurrences.tsv":
                        continue
                    coord = (
                        row["recipe_id"],
                        row["component_field"],
                        row["component_index"],
                    )
                    if coord not in surface:
                        continue
                    current_digest, source_id = surface[coord]
                    component = json.loads(row["ingredient_json"])
                    descriptor = [
                        row["source_path"],
                        row["recipe_id"],
                        row["component_field"],
                        int(row["component_index"]),
                        component,
                    ]
                    historical_digest = sha(compact(descriptor).encode())
                    out.append(
                        {
                            "source_id": source_id,
                            "coordinate": coord,
                            "historical_source_row": row["source_row"],
                            "historical_table": name,
                            "historical_component_sha256": historical_digest,
                            "same_component_bytes": historical_digest == current_digest,
                            "historical_source_label": row["preferred_term"],
                            "historical_term": row["local_identifier"],
                            "case_id": row["case_id"],
                            "historical_row_sha256": sha(compact(row).encode()),
                        }
                    )
            if digest.hexdigest() != native["files"][name]["sha256"]:
                raise ValueError("historical source mentions changed")
            tables[name] = {"sha256": digest.hexdigest(), "rows": count}
    finally:
        csv.field_size_limit(old_limit)
    return {
        "intake_sha256": INTAKE,
        "intake_counts": native["counts"],
        "tables": tables,
        "matches": out,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--on")
    parser.add_argument("--coordinate-input", type=Path)
    parser.add_argument("--queue", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--wire")
    args = parser.parse_args()
    if args.wire:
        print(compact(read(args.root, json.loads(base64.b64decode(args.wire)))))
        return
    current = json.loads(args.coordinate_input.read_bytes())
    coordinates = [
        [
            r["source_record_id"],
            r["component_field"],
            str(r["component_index"]),
            r["source_component_sha256"],
            sid,
        ]
        for sid, case in current["cases"].items()
        for r in case["originals"]
    ]
    if args.on:
        wire = base64.b64encode(compact(coordinates).encode()).decode()
        remote = shlex.join(["python3", "-", "--root", str(args.root), "--wire", wire])
        result = subprocess.run(
            ["ssh", "-o", "BatchMode=yes", args.on, remote],
            input=Path(__file__).read_bytes(),
            stdout=subprocess.PIPE,
            check=True,
        )
        evidence = json.loads(result.stdout)
    else:
        evidence = read(args.root, coordinates)
    if sha(args.queue.read_bytes()) != QUEUE:
        raise ValueError("wrong historical source-reference queue")
    with args.queue.open(newline="") as src:
        queue = {r["case_id"]: r for r in csv.DictReader(src, delimiter="\t")}
    if len(queue) != 5007:
        raise ValueError("wrong historical queue population")
    for r in evidence["matches"]:
        old = queue[r["case_id"]]
        r["historical_case_occurrences"] = int(old["occurrences"])
        r.update(
            {
                k: old[k]
                for k in (
                    "combined_source_id",
                    "combined_position",
                    "old_disposition",
                    "historical_owner",
                    "binding_decision_sha256",
                )
            }
        )
    evidence["queue_sha256"] = QUEUE
    evidence["selected_coordinates"] = len(coordinates)
    args.output.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
