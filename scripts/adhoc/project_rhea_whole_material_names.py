"""MIM Rhea source-local audit, 2026-12-07: export only whole-material ID and label fingerprints.

Look up the chemical vocabulary on the exact original nodes, excluding all
reaction IDs and all nonmaterial nodes. Distinguish explicit material components
and generic polymers. Never expose organism or reaction context.
"""

import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from collect_other_kgm_material_vocabulary import digest, fields, key_for


def code(s):
    return hashlib.sha256(s.encode()).hexdigest()


def run(a):
    vocabulary = a.run / "source-inputs/other.tsv"
    digest(vocabulary, "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e")
    with vocabulary.open(encoding="utf-8", newline="") as f:
        selected = {
            r["source_id"]
            for r in csv.DictReader(f, delimiter="\t")
            if r["producer"] == "Rhea" and r["role"] == "reaction_input"
        }
    if len(selected) != 15555:
        raise ValueError("Unexpected original source population")
    if a.only:
        selected = {a.only} if a.only in selected else set()
        if len(selected) != 1:
            raise ValueError("Unknown selected source")
    folder = a.kgm / "data/transformed/rhea_mappings"
    node_pin = "379b7f3da74a3f060d669d02f42ce5a7559d2c18c6a06447b10779dbbd415007"
    edge_pin = "3ff2390bccb01bef6dec08be209dfd869a168f731971d5b40418b5b44a399490"
    digest(folder / "nodes.tsv", node_pin)
    digest(folder / "edges.tsv", edge_pin)
    rows = {}
    local = {}
    for original, label, category in fields(folder / "nodes.tsv", ("id", "name", "category")):
        sid = original if original in selected else key_for("endpoint", "rhea_mappings", original)
        if sid not in selected:
            continue
        match = re.fullmatch(r"rheav:([A-Za-z]+)_([1-9][0-9]*)", original)
        family = (
            match[1]
            if match
            and match[1]
            in {
                "Compound",
                "Polymer",
                "GenericCompound",
                "SmallMolecule",
                "GenericPolypeptide",
                "GenericPolynucleotide",
                "Reactant",
                "ReactivePart",
            }
            else ""
        )
        if original.startswith("rheav:"):
            local[original] = sid
        raw = " ".join(label.split())
        folded = raw if len(raw) <= 3 else raw.casefold()
        scalar_safe = bool(
            re.fullmatch(r"(?:[A-Za-z0-9αβγδ′’()+,.' /\[\]-]){2,150}", raw)
            and not re.search(
                r"\b(?:from|using|strain|organism|virus|bacter\w*|human|species|sp|subsp|enzyme|protein-bound|gene|stereo-specific reaction|associated with)\b",
                raw,
                re.I,
            )
        )
        # Keep only chemical names validated later through an independent authority. No free label leaves this step.
        row = {
            "source_key": sid,
            "whole_source_id": original if original.startswith("CHEBI:") or family else "",
            "local_family": family if original.startswith("rheav:") else "CHEBI",
            "category": category if re.fullmatch(r"biolink:[A-Za-z]+", category) else "",
            "name_sha256": code(label),
            "normalized_name_sha256": code(folded),
            "nonempty_name": bool(raw),
            "standalone_candidate": scalar_safe,
            "name_is_accession": raw in {sid, original},
            "links": {},
        }
        if sid in rows:
            raise ValueError("Duplicate node")
        rows[sid] = row
    with (folder / "edges.tsv").open("rb") as stream:
        header = stream.readline().decode().rstrip("\r\n").split("\t")
        predcol, subjcol = header.index("predicate"), header.index("subject")
        for record in stream:
            values = record.rstrip(b"\r\n").split(b"\t", max(subjcol, predcol) + 1)
            pred = values[predcol]
            if pred not in {b"rheav:chebi", b"rheav:underlyingChebi", b"rheav:reactivePart"}:
                continue
            subj = values[subjcol].decode()
            if subj in local:
                d = rows[local[subj]]["links"]
                d[pred.decode()] = d.get(pred.decode(), 0) + 1
    missing = selected - rows.keys()
    out = {
        "requested": len(selected),
        "node_rows": len(rows),
        "missing_node_ids": sorted(missing),
        "nodes_sha256": node_pin,
        "edges_sha256": edge_pin,
        "families": dict(Counter(r["local_family"] for r in rows.values())),
        "original_keys_with_labels": sum(r["nonempty_name"] for r in rows.values()),
        "cases": [rows[k] for k in sorted(rows)],
    }
    with a.out.open("x", encoding="utf-8") as f:
        json.dump(out, f, sort_keys=True, separators=(",", ":"))
        f.write("\n")
    if json.loads(a.out.read_bytes()) != out:
        raise ValueError("Original-name receipt did not persist")
    print(json.dumps({k: v for k, v in out.items() if k not in {"cases", "missing_node_ids"}}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("run", "kgm", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--only")
    run(p.parse_args())
