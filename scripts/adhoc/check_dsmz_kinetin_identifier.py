"""MIM #1638, 2026-12-07: compare authentic DSMZ, PubChem and ChEBI identity fields.

Input is a retained PUG compound property response for CID 3830, the original
ingredient-only catalogue and frozen ontology. Produce a private source
registration sidecar and a scalar verification receipt with no structure export.
"""

import argparse
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from adjudicate_32_dsmz_materials import CATALOG
from collect_other_kgm_material_vocabulary import CHEBI, digest
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

PUBCHEM = "e900490fb60855e890208f99cd60fd0407b0413f7be0690a88051a8d63fdf316"
REQUEST = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/3830/property/MolecularFormula,InChI,InChIKey,Charge/JSON"


def verify(pubchem, catalogue, chebi, destination):
    digest(pubchem, PUBCHEM)
    digest(catalogue, CATALOG)
    digest(chebi, CHEBI)
    (record,) = json.loads(pubchem.read_bytes())["PropertyTable"]["Properties"]
    if (
        set(record) != {"CID", "MolecularFormula", "Charge", "InChIKey", "InChI"}
        or record["CID"] != 3830
    ):
        raise ValueError("Unexpected PubChem identity payload")
    (src,) = [r for r in json.loads(catalogue.read_bytes())["data"] if r["id"] == 2437]
    with sqlite3.connect(chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        rows = db.execute(
            "SELECT predicate,value FROM statements WHERE subject='CHEBI:27407' AND value IS NOT NULL"
        )
        values = {}
        for predicate, value in rows:
            values.setdefault(predicate, set()).add(value)
    cases = {
        "dsmz_pubchem_link": src["PubChem"] == record["CID"],
        "dsmz_name_matches_chebi_label": {src["name"].casefold()} == values["rdfs:label"],
        "dsmz_cas_in_chebi": "cas:" + src["CAS-RN"] in values["oio:hasDbXref"],
        "dsmz_and_both_authorities_formula": {record["MolecularFormula"]}
        == values["chemrof:generalized_empirical_formula"]
        == {src["formula"]},
        "full_standard_inchi_exact": record["InChI"].startswith("InChI=1S/")
        and {record["InChI"]} == values["chemrof:inchi_string"],
        "full_inchi_key_exact": {record["InChIKey"]} == values["chemrof:inchi_key_string"],
        "charge_matches": {str(record["Charge"])} == values["chemrof:charge"] == {"0"},
    }
    mol = Chem.MolFromInchi(record["InChI"])
    cases["independent_inchi_reconstruction"] = (
        mol is not None
        and Chem.MolToInchiKey(mol) == record["InChIKey"]
        and rdMolDescriptors.CalcMolFormula(mol) == record["MolecularFormula"]
        and Chem.GetFormalCharge(mol) == record["Charge"]
    )
    if not all(cases.values()):
        raise ValueError(
            "Identity authorities differ: " + ", ".join(k for k, v in cases.items() if not v)
        )
    report = {
        "source_id": "mediadive.ingredient:2437",
        "dsmz_catalogue_sha256": CATALOG,
        "pubchem_cid": 3830,
        "pubchem_response_sha256": PUBCHEM,
        "chebi_id": "CHEBI:27407",
        "chebi_db_sha256": CHEBI,
        "full_structure_key": record["InChIKey"],
        "verified": cases,
        "limitations": [
            "The frozen ChEBI SMILES did not sanitize. PubChem and ChEBI independently supply the byte-identical complete standard InChI.",
            "This review adds no source edge, external mapping or new owner.",
        ],
    }
    source = {
        "provider": "NCBI PubChem",
        "dataset": "PUG REST compound property service",
        "dataset_version": "",
        "retrieved_at": datetime.fromtimestamp(pubchem.stat().st_mtime, timezone.utc).strftime(
            "%Y-%m-%dT%H:%M:%SZ"
        ),
        "source_modified_at": None,
        "request": {
            "method": "GET",
            "parameters": {"id": "3830", "format": "JSON"},
            "body_sha256": None,
            "summary": "Public compound identity fields for CID 3830.",
        },
    }
    for suffix, obj in (("evidence", report), ("provenance", source)):
        path = destination / ("pubchem-cid3830-" + suffix + ".json")
        with path.open("x", encoding="utf-8") as file:
            json.dump(obj, file, indent=2, sort_keys=True)
            file.write("\n")
        if json.loads(path.read_bytes()) != obj:
            raise ValueError("Readback mismatch")
        print(path.name, hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("pubchem", "catalogue", "chebi", "destination"):
        p.add_argument("--" + key, type=Path, required=True)
    a = p.parse_args()
    verify(a.pubchem, a.catalogue, a.chebi, a.destination)
