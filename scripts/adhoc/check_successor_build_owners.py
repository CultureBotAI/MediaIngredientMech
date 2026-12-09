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
        decisions = package.extractfile("mapping-dispositions.tsv").read()
        manifest = json.load(package.extractfile("manifest.json"))
    check(sha(decisions) == manifest["files"]["mapping-dispositions.tsv"], "Stale decision table")
    records = by_key(rows(decisions), "source_position")
    check(
        set(records) == {str(i) for i in range(1, manifest["counts"]["source"] + 1)}, "Position gap"
    )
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
                "SUPPORTED": manifest["counts"]["supported"],
                "WITHHOLD": manifest["counts"]["withhold"],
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
