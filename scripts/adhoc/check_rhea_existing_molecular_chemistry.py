"""2026-12-08 MIM: independently read back historical chemistry for 18 existing Rhea molecular owners."""

import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter
from pathlib import Path

import yaml
from check_rhea_declared_materials import CHEBI, file_hash, require
from rdkit import Chem, RDLogger
from rhea_chemical_authority import contents, members
from shortlist_defined_kgm_materials import compact

REV = "9d1a9887f194741fc9301f118db70e8f5914fccb"
PACK = "90ba1ce48d88a4d005ddcadb8000438ba999b1ea80f4eb1b0270d4beb739012b"


def elements(formula):
    groups = re.findall(r"([A-Z][a-z]?)([0-9]*)", formula)
    if "".join(a + n for a, n in groups) != formula:
        return None
    accumulator = Counter()
    for a, n in groups:
        accumulator[a] += int(n or "1")
    return dict(accumulator)


def formula_equal(native, official, charge):
    charge_suffix = re.search(r"([+-])([0-9]*)$", native)
    if charge_suffix:
        n = int(charge_suffix[2] or "1") * (1 if charge_suffix[1] == "+" else -1)
        if n != int(charge):
            return False
        native = native[: charge_suffix.start()]
    x, y = elements(native), elements(official)
    return x is not None and x == y


def run(a):
    RDLogger.DisableLog("rdApp.*")
    require(
        file_hash(a.package) == PACK and file_hash(a.chebi) == CHEBI,
        "Original support data mismatch",
    )
    pack = json.loads(a.package.read_bytes())
    require(pack["donor"] == REV, "Wrong MIM generation")
    target = {r["owner_sha256"]: r for r in pack["cases"] if r["owner_id"]}
    require(len(target) == 18, "Existing-owner subject set changed")
    native_files = members(a.repo, REV, "data/ingredients")
    parsed = {}
    all_oids = [v for p, v in native_files.items() if p.endswith(".yaml")]
    for _, raw in contents(a.repo, all_oids):
        digest = hashlib.sha256(raw).hexdigest()
        if digest in target:
            parsed[digest] = yaml.safe_load(raw)
    require(set(parsed) == set(target), "Physical source owner missing")
    results = []
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for d, r in target.items():
            record = parsed[d]
            p = record.get("chemical_properties") or {}
            cid = r["source_id"]
            require(
                record["mim_id"] == r["owner_id"]
                and record["ontology_mapping"]["ontology_id"] == cid
                and r["current_chemistry_confirmed_from_inchi"],
                "Prior owner is not exact",
            )
            auth = dict(
                db.execute(
                    "SELECT predicate,value FROM statements WHERE subject=? AND predicate IN ('chemrof:mass','chemrof:inchi_key_string','chemrof:generalized_empirical_formula','chemrof:charge') AND value IS NOT NULL",
                    (cid,),
                )
            )
            expected = r["original_inchikey"]
            require(
                expected == auth["chemrof:inchi_key_string"]
                and r["formula"] == auth["chemrof:generalized_empirical_formula"]
                and r["charge"] == auth["chemrof:charge"],
                "Molecular packet differs from actual authority",
            )
            fields = {}
            for k, v in p.items():
                txt = str(v)
                literal_hash = hashlib.sha256(txt.encode()).hexdigest()
                if k in {"data_source", "retrieval_date"}:
                    result = "PROVENANCE_METADATA"
                elif k == "molecular_formula":
                    result = (
                        "AGREES"
                        if formula_equal(txt, r["formula"], r["charge"])
                        else "DIFFERENT_FORMULA_OR_CHARGE"
                    )
                elif k == "smiles":
                    mol = Chem.MolFromSmiles(txt)
                    result = (
                        "UNREADABLE_NATIVE_SMILES"
                        if mol is None
                        else "AGREES"
                        if Chem.MolToInchiKey(mol) == expected
                        else "DIFFERENT_NATIVE_SMILES_KEY"
                    )
                elif k == "inchi":
                    mol = Chem.MolFromInchi(txt)
                    result = (
                        "UNREADABLE_NATIVE_INCHI"
                        if mol is None
                        else "AGREES"
                        if Chem.MolToInchiKey(mol) == expected
                        else "DIFFERENT_NATIVE_INCHI_KEY"
                    )
                elif k in {"inchikey", "inchi_key"}:
                    result = "AGREES" if txt == expected else "DIFFERENT_NATIVE_INCHIKEY"
                elif k == "cas_rn":
                    result = (
                        "AGREES"
                        if txt in r["cas_for_collision_screen_only"]
                        else "NATIVE_CAS_NOT_CONFIRMED_BY_FROZEN_AUTHORITY"
                    )
                elif k == "molecular_weight":
                    ref = auth.get("chemrof:mass")
                    result = (
                        "AGREES"
                        if ref
                        and abs(float(ref) - float(v))
                        <= max(0.000001, 0.5 * 10 ** (-len(txt.partition(".")[2])))
                        else "NATIVE_MASS_NEEDS_RECONCILIATION"
                    )
                else:
                    result = "NATIVE_FIELD_REQUIRES_REVIEW"
                fields[k] = {"sha256": literal_hash, "result": result}
            bad = {
                k: f["result"]
                for k, f in fields.items()
                if f["result"] not in {"AGREES", "PROVENANCE_METADATA"}
            }
            status = "HOLD_EXISTING_UPDATE" if bad else "EXISTING_CATEGORY_ONLY"
            results.append(
                {
                    "mim_id": r["owner_id"],
                    "source_id": cid,
                    "native_record_sha256": d,
                    "chemistry_checks": fields,
                    "disposition": status,
                    "conflicts_or_unconfirmed_fields": bad,
                }
            )
    receipt = {
        "native_commit": REV,
        "molecular_package_sha256": PACK,
        "frozen_ontology_sha256": CHEBI,
        "assessor": "independent chemical identity review",
        "scope": "18 original record readbacks. A missing native field adds no new chemistry.",
        "decisions": dict(Counter(r["disposition"] for r in results)),
        "cases": results,
    }
    receipt["assessment_sha256"] = hashlib.sha256(compact(receipt).encode()).hexdigest()
    with a.out.open("x") as f:
        json.dump(receipt, f, indent=2, sort_keys=True)
        f.write("\n")
    require(
        json.loads(a.out.read_bytes()) == receipt,
        "Molecular owner verification receipt did not persist",
    )
    print(compact({"status": receipt["decisions"], "receipt": file_hash(a.out)}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("package", "chebi", "out", "repo"):
        p.add_argument("--" + k, type=Path, required=True)
    run(p.parse_args())
