"""MIM Rhea residual curation, 2026-12-07. Classify opaque material keys against original node identifiers.

Recreate producer SHA keys from original node IDs. Capture only scalar identifier,
label availability and a safe authority prefix; reaction subjects are never read.
Inspect material-only underlying-ChEBI or reactive-part links for these keys only.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from collect_other_kgm_material_vocabulary import digest, fields, key_for


def prefix(identifier):
    if identifier.startswith(("http://", "https://")):
        terminal = identifier.rsplit("/", 1)[-1]
        if re.fullmatch(r"[A-Za-z]+_?[0-9]+", terminal):
            return re.sub(r"[0-9]+$", "", terminal) or "numeric_iri"
        return "other_iri"
    part = identifier.partition(":")[0]
    return part if re.fullmatch(r"[A-Za-z][A-Za-z._-]{0,40}", part) else "other_identifier"


def inspect(args):
    roots = args.run / "source-inputs"
    digest(roots / "other.tsv", "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e")
    receipt = roots / "other-sources.json"
    digest(receipt, "0effdd528aad9234a9cf27046848b810a23dc897d12f896a50045905636e474e")
    pins = json.loads(receipt.read_bytes())["inputs"]
    name = "data/transformed/rhea_mappings/"
    for path in ("edges.tsv", "nodes.tsv"):
        digest(args.kgm / name / path, pins[name + path])
    with (roots / "other.tsv").open(encoding="utf-8", newline="") as f:
        opaque = {
            r["source_id"]
            for r in csv.DictReader(f, delimiter="\t")
            if r["producer"] == "Rhea" and r["source_id"].startswith("KGMVOCABv1:")
        }
    if len(opaque) != 2247:
        raise ValueError("Unexpected count of original opaque source identities")
    if args.one:
        opaque = {sorted(opaque)[0]}
    nodes = {}
    original = {}
    for sid, label in fields(args.kgm / name / "nodes.tsv", ("id", "name")):
        key = key_for("endpoint", "rhea_mappings", sid)
        if key in opaque:
            if sid in nodes:
                raise ValueError("Non-unique original node identity")
            nodes[sid] = label
            original[key] = sid
    links = defaultdict(lambda: defaultdict(set))
    # Never parse reaction-subject columns; only explicit compound identity/part predicates are considered.
    with (args.kgm / name / "edges.tsv").open("rb") as stream:
        columns = stream.readline().decode().rstrip("\r\n").split("\t")
        col = {c: columns.index(c) for c in ("subject", "predicate", "object")}
        for row in stream:
            values = row.rstrip(b"\r\n").split(b"\t", max(col.values()) + 1)
            pred = values[col["predicate"]]
            if pred not in {b"rheav:chebi", b"rheav:underlyingChebi", b"rheav:reactivePart"}:
                continue
            source = values[col["subject"]].decode()
            if source not in nodes:
                continue
            target = values[col["object"]].decode()
            if re.fullmatch(r"CHEBI:\d+", target):
                links[source][pred.decode()].add(target)
    out = []
    for key in sorted(opaque):
        sid = original.get(key)
        if sid is None:
            out.append(
                {
                    "source_key": key,
                    "prefix": "no_original_node",
                    "material_label_present": False,
                    "relationships": {},
                }
            )
            continue
        targets = links[sid]
        out.append(
            {
                "source_key": key,
                "prefix": prefix(sid),
                "material_label_present": bool(nodes[sid] and nodes[sid] != sid),
                "material_label_sha256": hashlib.sha256(nodes[sid].encode()).hexdigest()
                if nodes[sid]
                else "",
                "relationships": {k: sorted(v) for k, v in sorted(targets.items())},
            }
        )
    report = {
        "scope": "Opaque Rhea material nodes only; no reaction identifiers or participant associations.",
        "original_opaque_key_count": 2247,
        "checked": len(out),
        "matched_nodes": len(original),
        "prefixes": dict(Counter(r["prefix"] for r in out)),
        "with_independent_display_name": sum(r["material_label_present"] for r in out),
        "by_material_predicate": dict(Counter(p for r in out for p in r["relationships"])),
        "source_nodes_sha256": pins[name + "nodes.tsv"],
        "source_edges_sha256": pins[name + "edges.tsv"],
        "cases": out,
    }
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(report, f, sort_keys=True, indent=2)
        f.write("\n")
    if report != json.loads(args.out.read_bytes()):
        raise ValueError("Residual readback failed")
    print(json.dumps({k: v for k, v in report.items() if k != "cases"}, sort_keys=True))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for opt in ("run", "kgm", "out"):
        ap.add_argument("--" + opt, type=Path, required=True)
    ap.add_argument("--one", action="store_true")
    inspect(ap.parse_args())
