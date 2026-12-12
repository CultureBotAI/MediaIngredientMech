"""2026-12-08 follow-up chemical identity check. Diagnose unchanged historical native SMILES using two independent readers."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import yaml
from check_rhea_declared_materials import file_hash, require
from check_rhea_existing_molecular_chemistry import PACK, REV
from rdkit import Chem, RDLogger
from rhea_chemical_authority import contents, members

REPORT = "d4d9b23b0e1a6e786f5728266d822198ba99339ce9da93845de940593d2c3a73"


def run(a):
    RDLogger.DisableLog("rdApp.*")
    require(
        file_hash(a.original) == REPORT and file_hash(a.package) == PACK,
        "The two prior immutable reviews have changed",
    )
    fields = json.loads(a.original.read_bytes())["cases"]
    cases = {
        r["native_record_sha256"]: r
        for r in fields
        if set(r["conflicts_or_unconfirmed_fields"]) == {"smiles"}
        and (not a.only or r["mim_id"] == a.only)
    }
    require(len(cases) == (1 if a.only else 10), "Wrong historical subset")
    forms = {r["owner_id"]: r for r in json.loads(a.package.read_bytes())["cases"] if r["owner_id"]}
    result = []
    for _, raw in contents(
        a.repo,
        [v for p, v in members(a.repo, REV, "data/ingredients").items() if p.endswith(".yaml")],
    ):
        d = hashlib.sha256(raw).hexdigest()
        if d not in cases:
            continue
        r = cases[d]
        props = yaml.safe_load(raw)["chemical_properties"]
        s = props["smiles"]
        form = forms[r["mim_id"]]
        expected = form["original_inchikey"]
        require(
            hashlib.sha256(s.encode()).hexdigest() == r["chemistry_checks"]["smiles"]["sha256"],
            "Historical SMILES changed",
        )
        raw_mol = Chem.MolFromSmiles(s, sanitize=False)
        error = (
            str(Chem.SanitizeMol(raw_mol, catchErrors=True))
            if raw_mol is not None
            else "SMILES_SYNTAX"
        )
        strict = Chem.MolFromSmiles(s)
        key = Chem.MolToInchiKey(strict) if strict is not None else ""
        reader = subprocess.run(
            [str(a.obabel), "-ismi", "-oinchi"],
            input=s + "\n",
            capture_output=True,
            text=True,
            timeout=40,
        )
        lines = [line.strip() for line in reader.stdout.splitlines() if line.strip()]
        inchi = lines[0] if len(lines) == 1 and lines[0].startswith("InChI=1S/") else ""
        standard_inchi = Chem.MolFromInchi(inchi) if inchi else None
        secondary_key = Chem.MolToInchiKey(standard_inchi) if standard_inchi is not None else ""
        clean = (
            reader.returncode == 0
            and reader.stderr.strip() == "1 molecule converted"
            and bool(inchi)
        )
        safe_messages = {
            "Proton(s) added/removed": "standard_proton_normalization",
            "Cannot kekulize": "cannot_kekulize",
            "Failed to kekulize": "cannot_kekulize",
            "Omitted undefined stereo": "unspecified_stereochemistry",
            "Ambiguous stereo": "ambiguous_stereochemistry",
            "Unusual valence": "unusual_valence",
        }
        warnings = sorted(
            {
                kind
                for text, kind in safe_messages.items()
                if text.casefold() in reader.stderr.casefold()
            }
        )
        intermediate = subprocess.run(
            [str(a.obabel), "-ismi", "-omol"],
            input=s + "\n",
            capture_output=True,
            text=True,
            timeout=40,
        )
        parsed = Chem.MolFromMolBlock(intermediate.stdout, strictParsing=True)
        literal = Chem.MolFromSmiles(s, sanitize=False)
        literal.UpdatePropertyCache(strict=False)
        reference = Chem.MolFromInchi(form["original_inchi"])

        def n_hydrogens(molecule):
            return (
                sum(a.GetAtomicNum() == 1 for a in Chem.AddHs(molecule).GetAtoms())
                if molecule is not None
                else None
            )

        formal_charge = Chem.GetFormalCharge(parsed) if parsed is not None else None
        result.append(
            {
                "mim_id": r["mim_id"],
                "chebi_id": form["source_id"],
                "original_owner_sha256": d,
                "native_smiles_sha256": r["chemistry_checks"]["smiles"]["sha256"],
                "rdkit_structural_parse": error,
                "rdkit_connectivity_matches": bool(key) and key[:14] == expected[:14],
                "rdkit_full_standard_key_matches": key == expected,
                "second_reader_clean": clean,
                "only_standard_proton_notice": reader.returncode == 0
                and [line.strip() for line in reader.stderr.splitlines() if line.strip()]
                == [
                    "==============================",
                    "*** Open Babel Warning  in InChI code",
                    "#1 :Proton(s) added/removed",
                    "1 molecule converted",
                ],
                "second_reader_message_classes": warnings,
                "original_literal_hydrogens": n_hydrogens(literal),
                "secondary_molfile_hydrogens": n_hydrogens(parsed),
                "frozen_standard_inchi_hydrogens": n_hydrogens(reference),
                "original_literal_charge": Chem.GetFormalCharge(literal),
                "secondary_molfile_read_by_rdkit": parsed is not None,
                "secondary_molfile_formal_charge_matches": formal_charge is not None
                and str(formal_charge) == form["charge"],
                "secondary_molfile_full_key_matches": parsed is not None
                and Chem.MolToInchiKey(parsed) == expected,
                "second_reader_stderr_sha256": hashlib.sha256(reader.stderr.encode()).hexdigest(),
                "second_reader_inchi_equals_frozen": inchi == form["original_inchi"],
                "second_reader_key_matches": secondary_key == expected,
                "second_reader_connectivity_matches": bool(secondary_key)
                and secondary_key[:14] == expected[:14],
                "keep_scientific_hold": True,
            }
        )
    if a.canary:
        witness = json.loads(a.canary.read_bytes())["cases"]
        require(len(witness) == 1 and witness[0] in result, "Canary changed")
    receipt = {
        "donor": REV,
        "original_report_sha256": REPORT,
        "obabel_sha256": file_hash(a.obabel),
        "obabel_version": subprocess.check_output([str(a.obabel), "-V"], text=True).strip(),
        "cases": result,
    }
    with a.out.open("x") as stream:
        json.dump(receipt, stream, sort_keys=True, indent=2)
        stream.write("\n")
    require(
        json.loads(a.out.read_bytes()) == receipt and len(result) == len(cases),
        "Second-reader check did not persist",
    )
    print(file_hash(a.out))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("package", "original", "out", "repo", "obabel"):
        p.add_argument("--" + k, type=Path, required=True)
    p.add_argument("--only")
    p.add_argument("--canary", type=Path)
    run(p.parse_args())
