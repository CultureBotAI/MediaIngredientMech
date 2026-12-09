"""Compare the reviewed release to the frozen KG-Microbe build inputs for #1697, 2026-12-08.

Reads a checksummed MIM release archive and the original KG-Microbe build ZIP.
Writes a JSON receipt of permanent-owner, node and mapping-disposition checks.
Pass --position for a one-row canary.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
import zipfile
from collections import Counter
from pathlib import Path

BUILD_SHA = "7e7e1541205915f3065d3ce71e4488c1086a862a917fd485a87b03a4d3a6110e"
SOURCE_SHA = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
REVIEW_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
SELECTION_SHA = "2cb3c7e0531b25cec43715a7c694ee2dc8ef0772e500e39632ace54aa4fcdb2f"
EXPECTED_COUNTS = {"source": 9620, "supported": 8312, "withhold": 1308}
EXPECTED_TABLES = {
    "ingredient_mappings.sssom.tsv": "7700a8fca989c00997ee1de7923953a0ed6c795b2ac3e4dc13af29b89d0ff429",
    "withheld_mappings.sssom.tsv": "7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e",
    "mapping-dispositions.tsv": "0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61",
}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode(), newline=""), delimiter="\t", strict=True))


def by_key(records, field):
    result = {row[field]: row for row in records}
    check(len(result) == len(records), f"Duplicate {field}")
    return result


def checked_decisions(package, previous):
    names = package.getnames()
    check(len(set(names)) == len(names), "Duplicate package member")

    def read(name):
        member = package.getmember(name)
        check(member.isfile(), f"Expected regular package member: {name}")
        return package.extractfile(member).read()

    manifest = json.loads(read("manifest.json"))
    selection = manifest.get("successor_selection", {})
    check(
        manifest.get("counts") == EXPECTED_COUNTS
        and manifest.get("source_sha256") == SOURCE_SHA
        and manifest.get("review_sha256") == REVIEW_SHA
        and selection.get("selection_sha256") == SELECTION_SHA
        and manifest.get("files") == EXPECTED_TABLES,
        "Package differs from the complete reviewed successor",
    )
    tables = {name: read(name) for name in EXPECTED_TABLES}
    for name, raw in tables.items():
        check(sha(raw) == EXPECTED_TABLES[name], f"Reviewed package bytes differ: {name}")
    records = by_key(rows(tables["mapping-dispositions.tsv"]), "source_position")
    check(set(records) == {str(i) for i in range(1, EXPECTED_COUNTS["source"] + 1)}, "Position gap")
    check(previous.keys() <= records.keys(), "Missing a December decision")
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", type=Path, required=True)
    parser.add_argument("--release", type=Path, required=True)
    parser.add_argument("--release-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--position", type=int)
    args = parser.parse_args()
    build = args.build.read_bytes()
    release = args.release.read_bytes()
    check(sha(build) == BUILD_SHA, "Unexpected KG-Microbe build inputs")
    check(sha(release) == args.release_sha256, "Release archive checksum mismatch")
    with zipfile.ZipFile(io.BytesIO(build)) as archive:
        owner = by_key(rows(archive.read("candidate/registered-materials.tsv")), "mim_id")
        nodes = by_key(rows(archive.read("candidate/nodes.tsv")), "id")
        source = json.loads(archive.read("candidate/native-input-manifest.json"))
        previous = by_key(rows(archive.read("release/mapping-dispositions.tsv")), "source_position")
    with tarfile.open(fileobj=io.BytesIO(release), mode="r:gz") as package:
        records = checked_decisions(package, previous)
    selected = [records[str(args.position)]] if args.position is not None else records.values()
    counts = Counter()
    subjects = set()
    for row in selected:
        sid = row["subject_id"]
        registered = owner[sid]
        node = nodes[registered["kgm_id"]]
        check(
            source["native_owner_sha256"][sid]
            == registered["native_record_sha256"]
            == row["owner_record_sha256"],
            f"Owner bytes differ for {sid}",
        )
        check(node["name"] == registered["preferred_term"], f"Node label differs for {sid}")
        check(
            registered["kgm_id"] == sid.replace("MIM:", "MIM.ingredient:", 1),
            f"Node ID differs for {sid}",
        )
        check(row["disposition"] in {"SUPPORTED", "WITHHOLD"}, "Unknown disposition")
        if row["disposition"] == "SUPPORTED":
            check(
                registered["mapping_status"] == "MAPPED",
                f"Supported owner lacks mapped status: {sid}",
            )
        earlier = previous.get(row["source_position"])
        if earlier:
            check(earlier["row_sha256"] == row["row_sha256"], "December assertion changed")
            if earlier["disposition"] == "WITHHOLD":
                check(row["disposition"] == "WITHHOLD", "December hold promoted")
        subjects.add(sid)
        counts[row["disposition"]] += 1
    if args.position is None:
        check(
            counts
            == {
                "SUPPORTED": EXPECTED_COUNTS["supported"],
                "WITHHOLD": EXPECTED_COUNTS["withhold"],
            },
            "Decision counts differ",
        )
    receipt = {
        "scope": "Candidate mapping subjects, owner bytes and graph node identifiers in the frozen build inputs",
        "build_sha256": BUILD_SHA,
        "release_sha256": args.release_sha256,
        "kgm_commit": source["kgm_commit"],
        "mim_registry_commit": source["mim_commit"],
        "position": args.position,
        "rows": counts,
        "distinct_subjects": len(subjects),
        "registered_materials": len(owner),
        "status": "PASS",
    }
    with args.output.open("x") as out:
        json.dump(receipt, out, sort_keys=True, indent=2)
        out.write("\n")
    check(json.loads(args.output.read_bytes()) == receipt, "Receipt readback differs")


if __name__ == "__main__":
    main()
