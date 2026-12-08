"""MIM #1638: identity-only adjudication of 32 source-only candidate material cases, 2026-12-07.

Read the DSMZ ingredient identity catalogue, frozen source keys and native MIM
identifier indexes. No medium, recipe, test result, organism or other provider
resource is consulted. Keep disputed owner/identifier leads separate.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
import unicodedata
from collections import defaultdict
from pathlib import Path

import yaml
from collect_december_material_baseline import CHEBI_PIN, material_key
from collect_other_kgm_material_vocabulary import digest

CATALOG = "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb"
MISSING = {"", "null", "none", "na", "n/a", "nan", "-"}
CTX = re.compile(
    r"[%°;\n\t]|\b(?:organism|strain|isolate|organisms|sp|subsp|media|medium|culture|grow\w*|animal|microbial|bacter\w*|cell\w*|tissue|supernatant|incubat\w*|sterili\w*|inocul\w*|autoclav\w*|prepare\w*|adjust\w*|dissolv\w*|from|mg|ml|g/l|pH|DNA)\b",
    re.I,
)
SAFE_CHEM = re.compile(
    r"\b(?:sodium|potassium|calcium|iron|ferric|ferrous|magnesium|phosphate|chloride|"
    r"ammonium|manganese|zinc|nickel|cobalt|copper|acetate|acid|sulfate|sulphate|tartrate|molybdate|"
    r"benzoate|glutamate|lactate|carbonate|glucose|agar|peptone|tryptone|peptidase|ascorbate|"
    r"dextrose|chitosan|silica|alumina|borate|bentonite|calcofluor|resin|gellan|citrate|"
    r"methanol|ethanol|Tween|span|casein|cellulose|gelatin|lecithin|starch|agarose|yeast extract)\b",
    re.I,
)


def norm(value):
    return " ".join(
        unicodedata.normalize("NFKC", str(value))
        .strip()
        .casefold()
        .replace("α", "alpha")
        .replace("β", "beta")
        .split()
    )


def csvrows(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def public_ids(entry):
    out = {}
    for key, ns in (("CAS-RN", "cas:"), ("ChEBI", "CHEBI:"), ("PubChem", "PubChem.Compound:")):
        v = entry.get(key)
        if v is not None and norm(v) not in MISSING:
            out[key] = ns + str(v).strip().removeprefix(ns)
    return out


def extract(a):
    digest(a.catalog, CATALOG)
    digest(a.chebi, CHEBI_PIN)
    receipt = json.loads((a.run / "intake/summary.json").read_bytes())
    material = a.run / "intake/owner-intake.tsv"
    digest(material, receipt["intake_sha256"])
    lr = json.loads((a.run / "coverage/summary.json").read_bytes())
    cov = a.run / "coverage/material-coverage.tsv"
    digest(cov, lr["material_coverage_sha256"])
    intakes = {
        r["source_id"]: r
        for r in csvrows(material)
        if r["producer"] == "MediaDive" and r["intake_action"] == "assess_material_for_new_owner"
    }
    if len(intakes) != 32:
        raise ValueError("Wrong closed original DSMZ cohort")
    prov = json.loads(a.catalog.read_bytes())
    items = {str(r["id"]): r for r in prov["data"]}
    if len(items) != prov["count"] or len(items) != 1244:
        raise ValueError("Wrong independent ingredient catalogue")
    owner_ids, owner_names, owner_norm = defaultdict(set), defaultdict(set), defaultdict(set)
    all_by_id = {}
    for group in ("mapped", "unmapped"):
        file = f"data/curated/{group}_ingredients.yaml"
        p = a.pending / file
        digest(p, receipt["inputs_sha256"][receipt["pending_revision"] + ":" + file])
        for e in yaml.load(p.read_bytes(), Loader=yaml.CSafeLoader)["ingredients"]:
            m = e["mim_id"]
            all_by_id[m] = e
            for name in (
                e["preferred_term"],
                *(v["synonym_text"] for v in e.get("synonyms") or []),
            ):
                owner_names[material_key(name)].add(m)
                owner_norm[norm(name)].add(m)
            props = e.get("chemical_properties") or {}
            ontology = e.get("ontology_mapping") or {}
            for term in (
                e["identifier"],
                *(e.get("legacy_identifiers") or []),
                ontology.get("term_id", ""),
                ontology.get("ontology_id", ""),
            ):
                if term:
                    owner_ids[norm(term)].add(m)
            for key, ns in (("cas_rn", "cas:"), ("pubchem_cid", "pubchem.compound:")):
                if props.get(key):
                    owner_ids[norm(ns + str(props[key]))].add(m)
    if len(all_by_id) != 3368:
        raise ValueError("Pending owner catalog incomplete")
    dfirst = a.run / "defined-substrate-canary/applied.json"
    digest(dfirst, "6b324cb4b3ae52da40e1c38d8bef6a46d803ef7115473b7df823fc1884a95c23")
    da = a.run / "defined-substrate-batch/applied.json"
    digest(da, "69159b4e73a0bdf3334c70e8df71a940cc0c28c5b51c5d6aab256f5d9694f211")
    dmap = json.loads(da.read_bytes())["new_owners"] | {"MIM:0003369": "CHEBI:30860"}
    for owner, term in dmap.items():
        owner_ids[norm(term)].add(owner)
    negatives = defaultdict(set)
    digest(a.decisions, lr["inputs_sha256"]["sssom_decisions"])
    for r in csvrows(a.decisions):
        if r["disposition"] == "WITHHOLD":
            negatives[norm(r["object_id"])].add(r["subject_id"])
        elif r["disposition"] == "SUPPORTED" and r["predicate_id"] == "skos:exactMatch":
            owner_ids[norm(r["object_id"])].add(r["subject_id"])
    chosen = [
        (sid, items[sid.split(":")[1]])
        for sid in sorted(intakes, key=lambda s: int(s.split(":")[1]))
        if not a.only or sid == a.only
    ]
    wanted = {norm(e["name"]) for _, e in chosen}
    labels = defaultdict(set)
    related = defaultdict(set)
    identity = defaultdict(lambda: defaultdict(set))
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?immutable=1&mode=ro", uri=True) as db:
        for sid, pred, val in db.execute(
            "SELECT subject,predicate,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym','oio:hasRelatedSynonym') AND value IS NOT NULL"
        ):
            if norm(val) in wanted:
                (related if pred == "oio:hasRelatedSynonym" else labels)[norm(val)].add(sid)
        ids = set().union(
            *labels.values(), *related.values(), *(set(public_ids(e).values()) for _, e in chosen)
        )
        for term in ids:
            if not term.startswith("CHEBI:"):
                continue
            for p, val, obj in db.execute(
                "SELECT predicate,value,object FROM statements WHERE subject=?", (term,)
            ):
                if p in {
                    "oio:hasAlternativeId",
                    "oio:hasDbXref",
                    "rdfs:label",
                    "chemrof:inchi_key_string",
                    "chemrof:generalized_empirical_formula",
                    "owl:deprecated",
                    "IAO:0100001",
                } and (val or obj):
                    identity[term][p].add(str(val or obj))
        for owner, term in dmap.items():
            for pred, val in db.execute(
                "SELECT predicate,value FROM statements WHERE subject=? AND predicate IN ('rdfs:label','oio:hasExactSynonym','oio:hasDbXref','oio:hasAlternativeId')",
                (term,),
            ):
                if val and pred in {"rdfs:label", "oio:hasExactSynonym"}:
                    owner_norm[norm(val)].add(owner)
                elif val:
                    owner_ids[norm(val)].add(owner)
    out = []
    for sid, e in chosen:
        name = e["name"]
        ids = public_ids(e)
        exact = labels[norm(name)]
        raw_h = hashlib.sha256(name.encode()).hexdigest()
        vias = {
            key: sorted(owner_ids[norm(val)]) for key, val in ids.items() if owner_ids[norm(val)]
        }
        unique_terms = {
            t
            for t in exact
            if not identity[t]["IAO:0100001"]
            and not (identity[t]["owl:deprecated"] - {"false", "0"})
        }
        linked = set(ids.values()) | unique_terms
        for term in list(linked):
            if term.startswith("CHEBI:"):
                for x in identity[term]["oio:hasDbXref"] | identity[term]["oio:hasAlternativeId"]:
                    if x.lower().startswith(("cas:", "chebi:")):
                        linked.add(x)
        inferred = {x: sorted(owner_ids[norm(x)]) for x in linked if owner_ids[norm(x)]}
        printed = (
            not CTX.search(name)
            and (bool(exact) or bool(SAFE_CHEM.search(name)))
            and len(name) <= 110
        )
        out.append(
            {
                "source_id": sid,
                "provider_name": name if printed else "",
                "provider_name_sha256": raw_h,
                "provider_ids": ids,
                "literal_owner": sorted(owner_names[material_key(name)]),
                "normalized_name_owner": sorted(owner_norm[norm(name)]),
                "provider_id_owner": vias,
                "chemical_leads_owner": inferred,
                "withheld": {x: sorted(negatives[norm(x)]) for x in linked if negatives[norm(x)]},
                "formulated_provider_formula": e.get("formula")
                if e.get("formula") and re.fullmatch(r"[A-Za-z0-9+-]+", str(e.get("formula")))
                else "",
                "unique_chemical_name_terms": sorted(unique_terms),
                "related_only_count": len(related[norm(name)]),
                "raw_name_independent_full_match": bool(exact),
                "safely_displayable": printed,
            }
        )
    with a.out.open("x") as dst:
        json.dump(out, dst, sort_keys=True, indent=2, ensure_ascii=False)
        dst.write("\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "catalog", "chebi", "pending", "decisions", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--only")
    extract(ap.parse_args())
