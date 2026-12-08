"""MIM Rhea source-local audit, 2026-12-07. Retain only independently scoped whole-polymer names.

Inputs: frozen M5 chemical nodes and previously authenticated Rhea compound
lookup. Output: private chemical identity/chain-form rows with only an explicit
conservative chemical lexicon. No reaction, organism or experimental data.
"""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from collect_other_kgm_material_vocabulary import digest, fields

PLAIN = set(
    """a an at both linear branched alpha beta glycan glucan glucomannan glucose galactan galactose galacturonan
mannan mannose xylan xylose arabinan arabinose fructan fructose cellulose hemicellulose amylose amylopectin
dextran dextrin maltodextrin starch glycogen inulin levan chitin chitosan alginate alginic acid carrageenan
pectin pectate pectic pectinic galacturonate galacturonosyl glucuronate glucuronosyl polygalacturonate
polyphosphate inorganic polyphosphates polyphosphoric polyisoprene isoprene natural rubber
polyhydroxybutyrate hydroxybutyrate polyamide polyester polycaprolactone polyacrylate polyethylene glycol
polypropylene polysaccharide oligosaccharide oligosaccharides oligo polymer polysulfide disulfide polyribitol
ribitol alditol rhamnan rhamnose rhamnosyl fucan fucose fucosyl glucose glucosyl gluco galacto glucopyranose
mannosyl galactosyl xylosyl fructosyl chitobiose cellobiose maltose cellulose oligomer oligomers residues residue
chain chains end ends reducing nonreducing terminal internal acetyl acetylated deacetylated acetylglucosamine
deacetylglucosamine acetylglucosaminyl sulfated sulfate phosphate diphosphate triphosphate
n m p r d l o s h c cis trans b poly phospho phosphorylated methyl ester esterified alternating of
α β γ delta gamma κ ι λ kappa iota lambda""".split()
)
FAMILY = re.compile(
    r"cellulos|amylo|glucan|mannan|xylan|galactan|arabinan|fructan|starch|glycogen|inulin|levan|chitin|chitosan|algin|carrageenan|pectin|pectat|polygalacturon|polyphosph|polyisoprene|polyhydroxy|polycaprolactone|oligosaccharide|polysaccharide|maltodextrin|dextran|polysulfide",
    re.I,
)
SAFE = re.compile(r"^[a-zA-Zαβγδιικλ\d\s()+.,:;/=→↔\[\]-]+$")


def h(raw):
    return hashlib.sha256(raw.encode()).hexdigest()


def main(a):
    digest(a.names, "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1")
    native = {
        r["whole_source_id"]: r
        for r in json.loads(a.names.read_bytes())["cases"]
        if r["local_family"] == "Compound"
    }
    if len(native) != 2247:
        raise ValueError("Source-local scope differs")
    f = a.kgm / "data/transformed/rhea_mappings/nodes.tsv"
    digest(f, "379b7f3da74a3f060d669d02f42ce5a7559d2c18c6a06447b10779dbbd415007")
    selected = {}
    all_names = Counter()
    for sid, label, index in fields(f, ("id", "name", "rhea_polymerization_index")):
        if re.fullmatch(r"rheav:Compound_[1-9]\d*", sid):
            all_names[h(" ".join(label.casefold().split()))] += 1
        if sid not in native:
            continue
        r = native[sid]
        if h(label) != r["name_sha256"]:
            raise ValueError("Original whole-material label changed")
        if not FAMILY.search(label) or not SAFE.fullmatch(label) or len(label) > 130:
            continue
        words = set(re.findall(r"[^\W\d_]+", label.casefold()))
        if words - PLAIN:
            continue
        selected[sid] = {
            "original_source_key": r["source_key"],
            "source_material_id": sid,
            "whole_provider_label": label,
            "whole_name_sha256": r["name_sha256"],
            "link_kinds": sorted(r["links"]),
            "polymerization_index": index
            if re.fullmatch(r"[nm0-9()+ -]{0,20}", index)
            else "other",
            "polymerization_index_sha256": h(index),
        }
    for item in selected.values():
        item["compounds_with_same_name"] = all_names[
            h(" ".join(item["whole_provider_label"].casefold().split()))
        ]
    if a.one:
        if not selected:
            raise ValueError("No safe concrete polymer")
        selected = {a.one: selected[a.one]}
    result = {
        "selection": "standalone material names from the original Rhea whole-compound metadata",
        "original_compounds": 2247,
        "eligible_names": len(selected),
        "cases": list(selected.values()),
    }
    with a.out.open("x") as dst:
        json.dump(result, dst, sort_keys=True, indent=2, ensure_ascii=False)
        dst.write("\n")
    if result != json.loads(a.out.read_bytes()):
        raise ValueError("Persistent polymer projection differs")
    print(
        json.dumps(
            {
                "eligible": len(selected),
                "link_kinds": dict(Counter(k for r in selected.values() for k in r["link_kinds"])),
            }
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for n in ("kgm", "names", "out"):
        p.add_argument("--" + n, type=Path, required=True)
    p.add_argument("--one")
    main(p.parse_args())
