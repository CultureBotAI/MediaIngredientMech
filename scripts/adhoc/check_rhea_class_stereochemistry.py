"""2026-12-08 chemical-scope follow-up: reconcile reproducible structure keys with four ChEBI class definitions."""

import argparse
import hashlib
import json
import sqlite3
from pathlib import Path

from check_rhea_declared_materials import CHEBI, file_hash, require, rows
from rdkit import Chem

SCOPES = {
    "CHEBI:136184": (
        "any diastereomer of jasmonic acid",
        "The authority admits any jasmonic acid diastereomer; the representation leaves tetrahedral stereochemistry unspecified.",
    ),
    "CHEBI:138842": (
        "any 3α-hydroxy bile acid",
        "The authority admits any 3α-hydroxy bile-acid acyl group at the stated thioester charge. A depicted core and specified cofactor centers do not specify a single member.",
    ),
    "CHEBI:138843": (
        "any 3-oxo bile acid",
        "The authority admits any 3-oxo bile-acid acyl group at the stated thioester charge. A depicted core and specified cofactor centers do not specify a single member.",
    ),
    "CHEBI:62432": (
        "any member of the class of abscisic acids",
        "The source class includes anions derived from any member of the abscisic-acid class. Its representation does not resolve all stereochemistry.",
    ),
}


def run(a):
    receipt = json.loads((a.source / "declared-final-check.json").read_bytes())
    term_ids = set(receipt["chemical_classes_with_consistent_fixed_structure"])
    require(set(SCOPES) == term_ids, "The flagged material population changed")
    source = a.source / "declared-final/residual.tsv"
    require(
        file_hash(source) == receipt["manifest_sha256"] and file_hash(a.chebi) == CHEBI,
        "Authority inputs changed",
    )
    scope = {r["source_id"]: r for r in rows(source) if r["source_id"] in term_ids}
    checked = []
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for cid, (phrase, interpretation) in SCOPES.items():
            r = scope[cid]
            values = dict(
                db.execute(
                    "SELECT predicate,value FROM statements WHERE subject=? AND predicate IN ('IAO:0000115','chemrof:inchi_string','chemrof:inchi_key_string','chemrof:smiles_string')",
                    (cid,),
                )
            )
            definition = values["IAO:0000115"]
            hash_definition = hashlib.sha256(definition.encode()).hexdigest()
            require(
                hash_definition == r["authority_definition_sha256"]
                and phrase in definition
                and r["identity_scope"] == "chemical_class",
                "Meaning of the accession changed",
            )
            raw = Chem.MolFromInchi(values["chemrof:inchi_string"])
            shown = Chem.MolFromSmiles(values["chemrof:smiles_string"])
            require(
                raw is not None
                and shown is not None
                and Chem.MolToInchiKey(raw) == values["chemrof:inchi_key_string"],
                "Structure serialization no longer reproduces authority key",
            )
            stereo = Chem.FindPotentialStereo(shown)
            missing = [s for s in stereo if s.specified == Chem.StereoSpecified.Unspecified]
            descendants = db.execute(
                "SELECT count(DISTINCT subject) FROM statements WHERE predicate='rdfs:subClassOf' AND object=? AND subject LIKE 'CHEBI:%'",
                (cid,),
            ).fetchone()[0]
            require(
                len(missing) > 0 and descendants > 0,
                "A separate closed-individual review is required",
            )
            checked.append(
                {
                    "chebi_id": cid,
                    "scope": "chemical_class_only",
                    "authority_definition_sha256": hash_definition,
                    "authority_class_phrase": phrase,
                    "interpretation": interpretation,
                    "known_direct_children": descendants,
                    "stereoelements_unspecified": len(missing),
                    "stereoelements_specified": sum(
                        s.specified == Chem.StereoSpecified.Specified for s in stereo
                    ),
                    "inchi_reproduces_registered_key": True,
                    "copy_individual_chemistry": False,
                    "source_evidence_sha256": r["source_evidence_sha256"],
                }
            )
    result = {
        "source_manifest_sha256": receipt["manifest_sha256"],
        "independent_check_sha256": file_hash(a.source / "declared-final-check.json"),
        "frozen_ontology_sha256": CHEBI,
        "conclusion": "A deterministic molecular encoding can represent a scaffold or unresolved stereochemistry. The definition and its subclasses determine material scope.",
        "cases": checked,
    }
    with a.out.open("x") as dest:
        json.dump(result, dest, ensure_ascii=False, sort_keys=True, indent=2)
        dest.write("\n")
    require(json.loads(a.out.read_bytes()) == result, "Dated class decisions did not persist")
    print(file_hash(a.out))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "chebi", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    run(p.parse_args())
