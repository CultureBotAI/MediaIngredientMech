"""2026-12-08 M5 Rhea compound scope: classify original material labels and index without exporting context."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path

from collect_other_kgm_material_vocabulary import digest, fields, key_for
from project_rhea_named_polymers import FAMILY, PLAIN, SAFE, h

SOURCE = "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1"
NODES = "379b7f3da74a3f060d669d02f42ce5a7559d2c18c6a06447b10779dbbd415007"
COMP = re.compile(r"rheav:Compound_[1-9][0-9]*")
CONTEXT = re.compile(
    r"\b(?:from|bound to|linked to|organism|bacteria\w*|strain|virus\w*|yeast|pathogen\w*|species|serotype|bacteriophage|cell.wall|lipopolysaccharide|lipid A|antigen|host|peptidoglycan)\b",
    re.I,
)
ATTACH = re.compile(
    r"\b(?:proteins?|peptides?|(?:poly)?peptidyl|DNA|RNA|tRNA|rRNA|ribosom\w*|histone|enzymes?|carriers?|residue[s]?|maturase|polypeptides?|glycoprotein|glycopeptide|seryl|cysteinyl|lysyl|selenocysteinyl)\b|(?:synthase|synthetase|reductase|oxidase|kinase|transferase|ligase|hydrolase|dehydrogenase|isomerase)\b",
    re.I,
)
OFFSET = re.compile(r"\b(?:n|m)\s*[+−-]\s*[1-9]", re.I)
SUGAR = re.compile(
    r"(?:(?:deoxy|anhydro|amino|acetyl|methyl|thio|phospho|sulfo|carboxy|urono|hydroxy|di|tri|tetra|penta|hexa|hepta|octa|non|poly|oligo)*(?:gluco|galacto|manno|xylo|arabino|fructo|rhamno|fuco|ribo|gluc|galact|mann|arab|fuc|xyl|rhamn|fruct|malt|cellobi)(?:pyrano|furano|uron|ulos|os|an|ito|amino|acetyl|glucosamin|amin|uronos|uronopyrano|ano|opyrano|opyranos|osamin|opyranosamin)*(?:syl|yl|side|sides|ose|oses|ate|an|ans|ide|ides|ic|onic|ose|ol|itol|amine|um|nate))"
)
EXTRA = set(
    "acid lactone acetylamino ether ribose gluconic hexose hexosamine pyrophosphate pyruvate sulfite chondroitin hyaluronan heparin keratan dermatan arabinogalactan polysialic silicate glucuronic amino methoxy amphiphile tetraose carbon backbone unit units bis tris linkage uronic amide ribofuranose alanyl phosphoryl carbonyl hydroxyl oxy malto glucosamine hexosaminyl lysine undecaprenyl dolichyl".split()
)


def scope(label, index):
    normalized = " ".join(label.casefold().split())
    tokens = set(re.findall(r"[^\W\d_]+", normalized))
    relative = bool(OFFSET.search(label) or OFFSET.search(index))
    if CONTEXT.search(label):
        return "context_specific_material", False
    if ATTACH.search(label):
        return "whole_carrier_or_residue_requires_identity", False
    if relative:
        return "relative_polymer_length_or_variable_offset", False
    safe = bool(
        SAFE.fullmatch(label)
        and len(label) <= 180
        and tokens
        and all(w in PLAIN | EXTRA or SUGAR.fullmatch(w) for w in tokens)
    )
    if safe and FAMILY.search(label):
        return "standalone_polymer_lexicon", True
    if safe and (SUGAR.search(normalized) or len(tokens & EXTRA) > 1):
        return "standalone_chemical_lexicon", True
    if "[" in label or "]" in label:
        return "composite_or_bracketed_material_needs_definition", False
    if index:
        return "other_indexed_material_needs_definition", False
    return "whole_material_needs_independent_scope", False


def run(a):
    digest(a.names, SOURCE)
    node = a.kgm / "data/transformed/rhea_mappings/nodes.tsv"
    digest(node, NODES)
    roster = {
        r["whole_source_id"]: r
        for r in json.loads(a.names.read_bytes())["cases"]
        if r["local_family"] == "Compound"
    }
    if len(roster) != 2247:
        raise ValueError("Compound population changed")
    if a.one:
        roster = {a.one: roster[a.one]}
    result = []
    all_names = Counter()
    for sid, name, category, index in fields(
        node, ("id", "name", "category", "rhea_polymerization_index")
    ):
        if not COMP.fullmatch(sid):
            continue
        normalized = " ".join(name.casefold().split())
        all_names[h(normalized)] += 1
        if sid not in roster:
            continue
        old = roster[sid]
        if (
            h(name) != old["name_sha256"]
            or old["source_key"] != key_for("endpoint", "rhea_mappings", sid)
            or category != "biolink:ChemicalEntity"
        ):
            raise ValueError("Physical material scope mismatch")
        reason, exposable = scope(name, index)
        scalar_index = index if re.fullmatch(r"[nmp0-9()+\s−-]{0,20}", index) else "other"
        result.append(
            {
                "source_id": old["source_key"],
                "whole_material_id": sid,
                "source_name_sha256": h(name),
                "normalized_name_sha256": old["normalized_name_sha256"],
                "index": scalar_index,
                "index_sha256": h(index),
                "material_scope": reason,
                "safe_source_name": name if exposable else "",
            }
        )
    for r in result:
        r["original_namesake_count"] = all_names[r["normalized_name_sha256"]]
    result.sort(key=lambda r: r["source_id"])
    if {r["whole_material_id"] for r in result} != set(roster) or len(result) != len(roster):
        raise ValueError("Loss of original material identifiers")
    output = {
        "source_nodes_sha256": NODES,
        "original_name_index_sha256": SOURCE,
        "count": len(result),
        "scope_counts": dict(Counter(r["material_scope"] for r in result)),
        "cases": result,
    }
    with a.out.open("x") as f:
        json.dump(output, f, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    if json.loads(a.out.read_bytes()) != output:
        raise ValueError("Source-scope census failed readback")
    print(json.dumps(output["scope_counts"], sort_keys=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("names", "kgm", "out"):
        p.add_argument("--" + field, type=Path, required=True)
    p.add_argument("--one")
    run(p.parse_args())
