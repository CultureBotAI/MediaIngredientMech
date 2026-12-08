"""MIM #1638, 2026-12-07: independently verify the 42 retained input substances and declared test roles.

Stream only three original scalar fields; omit organism, outcome and observation identifiers.
The sole Madin check is whether its carbon-substrates column contains a stereospecific name.
"""

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

import ijson
from collect_other_kgm_material_vocabulary import digest

ap = argparse.ArgumentParser(description=__doc__)
for name in ("kgm", "roster", "vocabulary", "out"):
    ap.add_argument("--" + name, type=Path, required=True)
ap.add_argument("--only", type=int)
args = ap.parse_args()
digest(args.roster, "e9c9dc1933c9981c4e4810b9a3298715044aec686f697ddaf6c05b83ac163e76")
digest(args.vocabulary, "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969")
with args.roster.open() as stream:
    wanted = {
        r["chebi_id"]
        for r in csv.DictReader(stream, delimiter="\t")
        if 43 <= int(r["ordinal"]) <= 84 and (not args.only or int(r["ordinal"]) == args.only)
    }
names = defaultdict(set)
with args.vocabulary.open() as stream:
    for r in csv.DictReader(stream, delimiter="\t"):
        if r["target_id"] in wanted and r["role"].startswith("native_tested_"):
            names[r["target_id"]].add(r["label"])
src = args.kgm / "data/raw/bacdive_strains.json"
digest(src, "57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2")
base = "item.Physiology and metabolism.metabolite utilization"
blocks = {base, base + ".item"}
selected = {"metabolite", "Chebi-ID", "kind of utilization tested"}
nodes = {}
evidence = defaultdict(lambda: defaultdict(set))
with src.open("rb") as stream:
    for prefix, event, value in ijson.parse(stream):
        if prefix in blocks and event == "start_map":
            nodes[prefix] = {}
        elif prefix in nodes and event == "end_map":
            item = nodes.pop(prefix)
            cid = "CHEBI:" + str(item.get("Chebi-ID", "")).removeprefix("CHEBI:")
            name = item.get("metabolite")
            role = item.get("kind of utilization tested")
            if cid in wanted and name in names[cid] and isinstance(role, str):
                evidence[cid][name].add(role)
        elif nodes and event in {"string", "number"}:
            parent, _, key = prefix.rpartition(".")
            if parent in nodes and key in selected:
                nodes[parent][key] = value
madin = args.kgm / "data/raw/madin_etal.csv"
digest(madin, "6100fc11679cd9facae65cad37a2969978bc64c3e57984d896f8147f78db6440")
neutral_catalog = {
    "2-butanol",
    "butan-2-ol",
    "sec-butanol",
    "(s)-2-butanol",
    "(2s)-butan-2-ol",
    "(r)-2-butanol",
    "(2r)-butan-2-ol",
    "1-butanol",
    "butanol",
}
native_names = set()
with madin.open(newline="") as stream:
    reader = csv.reader(stream)
    col = next(reader).index("carbon_substrates")
    for row in reader:
        native_names.update(
            name
            for token in row[col].split(",")
            if (name := token.strip().casefold()) in neutral_catalog
        )
output = {
    "scope": "Positive original material-role categories only; no test response is used.",
    "native_roles": {
        cid: {n: sorted(rs) for n, rs in sorted(vals.items())}
        for cid, vals in sorted(evidence.items())
    },
    "madin_butanol_exact_vocabulary": sorted(native_names),
    "selected_stable_ids": len(wanted),
}
with args.out.open("x") as out:
    json.dump(output, out, indent=2, sort_keys=True)
    out.write("\n")
