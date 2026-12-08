"""Reconcile selected DSMZ flat files with immutable original owner and table bytes, 2026-12-08."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from collections import Counter
from pathlib import Path

import yaml


def require(test, description):
    if not test:
        raise ValueError(description)


def load_rows(name, raw):
    if name.endswith(".csv"):
        return list(csv.DictReader(io.StringIO(raw.decode(), newline="")))
    data = json.loads(raw)
    return data["ingredients"] if name == "ingredients.json" else data


def verify(args):
    def source(revision, path):
        return subprocess.check_output(["git", "-C", str(args.repo), "show", f"{revision}:{path}"])

    incoming = args.readback.read_bytes()
    require(
        incoming
        == source(args.revision, "reports/mediadive_owner_intake_20261208/native-readback.json"),
        "Readback differs from the selected native revision",
    )
    receipt = json.loads(incoming)
    owners = {}
    for r in receipt["owners"].values():
        owner = r["mim_id"]
        require(owner not in owners, "Repeated permanent owner")
        raw = source(args.revision, r["owner_path"])
        rec = yaml.safe_load(raw)
        require(
            hashlib.sha256(raw).hexdigest() == r["owner_sha256"]
            and rec["mim_id"] == owner
            and rec["identifier"] == r["native_identifier"]
            and rec["mapping_status"] == r["record_mapping_status"]
            and (rec.get("ontology_mapping") or {}).get("ontology_id") == r["external_target"]
            and r["source_binding_decision"] is None,
            "Native record differs from its readback",
        )
        owners[owner] = rec
    if args.only:
        owners = {args.only: owners[args.only]}
    statuses = {r["mapping_status"].lower() for r in owners.values()}
    names = {s + "_ingredients." + f for s in statuses | {"all"} for f in ("csv", "json", "md")}
    names.update({"label_index.csv", "ingredients.json"})
    require({f.name for f in args.tables.iterdir()} == names, "Unexpected staging membership")
    entries = {}
    for name in sorted(names):
        before = source(args.flat_base, "docs/data/" + name)
        after = (args.tables / name).read_bytes()
        selected = {
            owner: r
            for owner, r in owners.items()
            if not name.startswith(("mapped_", "unmapped_"))
            or name.startswith(r["mapping_status"].lower() + "_")
        }
        if name.endswith(".md"):
            prior = before.decode().splitlines()[7:]
            new = after.decode().splitlines()[7:]
            ids = {r["identifier"]: r for r in selected.values()}
            extra = [line for line in new if line.split(" | ", 1)[0][2:] in ids]
            require(
                [line for line in new if line not in extra] == prior,
                name + " previous rows changed",
            )
            require(
                len(extra) == len(selected) and len(set(extra)) == len(extra),
                name + " new rows differ",
            )
            for line in extra:
                fields = line.removeprefix("| ").removesuffix(" |").split(" | ")
                rec = ids[fields[0]]
                require(
                    fields[1:4]
                    == [
                        (rec.get("ontology_mapping") or {}).get("ontology_id", ""),
                        rec["preferred_term"],
                        rec["mapping_status"],
                    ]
                    and fields[-1] == "Unknown (MISSING)",
                    name + " native status or scope differs",
                )
            require(
                after.decode().splitlines()[3] == f"Total: {len(new)} ingredients",
                name + " incorrect total",
            )
        else:
            prior, new = load_rows(name, before), load_rows(name, after)
            key = "record_id" if name == "ingredients.json" else "mim_id"
            extra = [r for r in new if r[key] in selected]
            require(
                [r for r in new if r[key] not in selected] == prior, name + " previous rows changed"
            )
            require(
                len(extra) == len(selected) and {r[key] for r in extra} == selected.keys(),
                name + " new owner membership differs",
            )
            for row in extra:
                rec = selected[row[key]]
                require(
                    row["preferred_term"] == rec["preferred_term"]
                    and row["mapping_status"] == rec["mapping_status"]
                    and row["ontology_id"]
                    == (rec.get("ontology_mapping") or {}).get("ontology_id", ""),
                    name + " wrong identity",
                )
                if name == "label_index.csv":
                    require(
                        row["match_type"] == "preferred_term" and row["ambiguity"] == "unique",
                        "New owner has label competition",
                    )
                elif name.endswith(".json"):
                    require(
                        row["occurrence_statistics_state"] == "MISSING"
                        and row["total_occurrences"] is None
                        and row["media_count"] is None,
                        name + " unauthorized native counts",
                    )
                else:
                    require(
                        row["total_occurrences"] == row["media_count"] == "",
                        name + " unexpected counts",
                    )
            if name == "ingredients.json":
                m = json.loads(after)["metadata"]
                c = Counter(r["mapping_status"] for r in new)
                require(
                    m["total_ingredients"] == len(new)
                    and m["status_counts"] == c
                    and m["unmapped_count"] == c["UNMAPPED"]
                    and m["mapped_count"] == c["MAPPED"],
                    "Browser totals differ",
                )
        entries[name] = {
            "previous": len(prior),
            "after": len(new),
            "added": len(extra),
            "sha256": hashlib.sha256(after).hexdigest(),
        }
    return {
        "native_revision": args.revision,
        "flat_base": args.flat_base,
        "native_readback_sha256": hashlib.sha256(incoming).hexdigest(),
        "owner_ids": sorted(owners),
        "products": entries,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("repo", "tables", "readback", "output"):
        parser.add_argument("--" + field, required=True, type=Path)
    for field in ("revision", "flat-base"):
        parser.add_argument("--" + field, required=True)
    parser.add_argument("--only")
    args = parser.parse_args()
    result = verify(args)
    with args.output.open("x") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    require(json.loads(args.output.read_bytes()) == result, "Receipt failed readback")
    print(hashlib.sha256(args.output.read_bytes()).hexdigest())
