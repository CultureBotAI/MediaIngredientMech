"""Reconstruct the proposed putrescine salt assertion for release review #1849.

Read the #1743 trial, original ChEBI build graph and PubChem CID 9532 response.
Write a single-row evidence report and a complete trial in a fresh directory.
The original candidate and its decisions are inputs. 2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

import ijson
import yaml

from review_successor_new_rows import canonical, compact, digest, require


ROOT = Path(__file__).resolve().parents[2]
REPORTS = ROOT / "reports/successor_sssom_20261208"
OWNER = "data/ingredients/mapped/Putrescine_Dihydrochloride.yaml"
PARENT_TRIAL = "956121229645554215975ddd24956fe1401982fde42520017bfcf643335668e1"
CHEBI_GRAPH = "31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71"
PUBCHEM = "a21742254276f4754f19c05097dc5f42412d43666e7f8fb9681383e79b668cff"
SELECTION = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
OWNER_HASH = "698efcb6ac9b0acab8390394b09a5f7d668ef85f575356561d104270a038c5b4"
PROPOSED_HASH = "5e9f5fe4efe6b798f021fbba9e9aae502805d592888f9f13f7cd85917237368f"
POSITION = 2394


def pinned(path, expected):
    raw = path.read_bytes()
    require(digest(raw) == expected, f"source bytes differ for {path.name}")
    return raw


def read_terms(path):
    prefix = "http://purl.obolibrary.org/obo/CHEBI_"
    wanted = {prefix + "201718", prefix + "17148"}
    with path.open("rb") as stream:
        require(hashlib.file_digest(stream, "sha256").hexdigest() == CHEBI_GRAPH, "unselected ChEBI build")
        stream.seek(0)
        terms = [node for node in ijson.items(stream, "graphs.item.nodes.item") if node.get("id") in wanted]
    require(len(terms) == 2 and {node["id"] for node in terms} == wanted, "incomplete or duplicate authority nodes")
    return {node["id"].removeprefix(prefix): node for node in terms}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("parent_trial", "chebi_graph", "pubchem", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    owner = yaml.safe_load(pinned(ROOT / OWNER, OWNER_HASH))
    released = json.loads(pinned(REPORTS / "mapping-review.json", SELECTION))["decisions"]
    original = pinned(ROOT / "mappings/ingredient_mappings.sssom.tsv",
                      "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e")
    header, rows, literals = canonical(pinned(args.parent_trial, PARENT_TRIAL))
    _, original_rows, original_literals = canonical(original)
    historical = rows[POSITION - 1]
    require(digest(compact(historical).encode()) == PROPOSED_HASH, "wrong historical replacement")
    for pos in (2394, 2395, 2396):
        row, decision = original_rows[pos - 1], released[pos - 1]
        require(decision["source_position"] == pos and decision["disposition"] == "WITHHOLD" and
                decision["row_sha256"] == digest(compact(row).encode()) and
                decision["owner_record"] == OWNER and row["subject_id"] == owner["mim_id"],
                f"unrelated owner or decision at {pos}")
    require(literals[2394:2396] == original_literals[2394:2396], "adjacent held records changed")
    compound, = json.loads(pinned(args.pubchem, PUBCHEM))["PropertyTable"]["Properties"]
    properties = owner["chemical_properties"]
    require((compound["CID"], compound["InChI"], compound["MolecularFormula"]) ==
            (properties["pubchem_cid"], properties["inchi"], properties["molecular_formula"]),
            "owner and PubChem disagree on chemical structure")
    terms = read_terms(args.chebi_graph)
    salt, base = terms["201718"], terms["17148"]
    require(salt["lbl"] == historical["object_label"] and base["lbl"].lower() == "putrescine",
            "incorrect salt or free-base ChEBI node")
    def chemrof(node):
        return {entry["pred"].rsplit("/", 1)[-1]: entry["val"]
                for entry in node["meta"]["basicPropertyValues"]
                if entry["pred"].startswith("https://w3id.org/chemrof/")}

    salt_structure, base_structure = chemrof(salt), chemrof(base)
    require(salt_structure["inchi_string"] == compound["InChI"] and
            salt_structure["inchi_key_string"] == compound["InChIKey"] and
            salt_structure["generalized_empirical_formula"] == "C4H12N2.2HCl" and
            base_structure["inchi_key_string"] != compound["InChIKey"],
            "ChEBI structures do not distinguish the verified salt from its free base")
    exact_names = {item["val"] for item in salt["meta"].get("synonyms", [])
                   if item["pred"].endswith("hasExactSynonym")}
    aliases = historical["other"].split("|")
    require(aliases == ["Putrescine 2 HCl", compound["IUPACName"], "CAS:" + properties["cas_rn"]],
            "unexpected published name or procurement token")
    require(compound["IUPACName"] in exact_names, "systematic name lacks an exact ChEBI synonym")
    names = {entry["synonym_text"]: entry["synonym_type"] for entry in owner["synonyms"]}
    require(all(names[name] == "EXACT_SYNONYM" for name in aliases[:2]) and
            names["Putrescine"] == "REJECTED_LABEL", "owner synonym scope changed")
    require(historical["mapping_justification"] == "semapv:ManualMappingCuration" and
            historical["confidence"] == "0.99" and historical["predicate_id"] == "skos:exactMatch",
            "unexpected generated method or predicate")
    corrected = dict(historical, mapping_justification="semapv:CompositeMatching", confidence="")
    output = io.StringIO(newline="")
    csv.DictWriter(output, fieldnames=list(historical), delimiter="\t", lineterminator="\n").writerow(corrected)
    literals[POSITION - 1] = output.getvalue()
    trial = (header + "".join(literals)).encode()
    _, after, _ = canonical(trial)
    require(after[POSITION - 1] == corrected and sum(a != b for a, b in zip(rows, after, strict=True)) == 1,
            "proposal changed multiple assertions")
    report = {
        "position": POSITION, "subject_id": owner["mim_id"], "owner_sha256": OWNER_HASH,
        "historical_replacement_sha256": PROPOSED_HASH, "original_review_sha256": SELECTION,
        "parent_trial_sha256": PARENT_TRIAL, "revised_trial_sha256": digest(trial),
        "proposed_row_sha256": digest(compact(corrected).encode()), "proposed_row": corrected,
        "pubchem_properties_sha256": PUBCHEM, "pubchem_properties": compound, "chebi_raw_sha256": CHEBI_GRAPH,
        "salt_object": salt["id"], "salt_label": salt["lbl"], "free_base": base["id"],
        "chebi_salt_formula": salt_structure["generalized_empirical_formula"],
        "chebi_salt_inchi_key": salt_structure["inchi_key_string"],
        "chebi_free_base_inchi_key": base_structure["inchi_key_string"],
        "confirmed_exact_synonym": compound["IUPACName"], "procurement_name": aliases[2],
        "adjacent_original_holds": [2395, 2396], "release_decisions_added": 0,
    }
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "trial.sssom.tsv").write_bytes(trial)
    (args.output / "review-input.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
