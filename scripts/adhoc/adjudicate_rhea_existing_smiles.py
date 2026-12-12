"""Reconcile ten historical chemical strings with their original literal graphs, 2026-12-08."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import yaml
from check_rhea_declared_materials import file_hash, require
from check_rhea_existing_molecular_chemistry import PACK
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from rhea_chemical_authority import contents, members
from shortlist_defined_kgm_materials import compact

REV = "0e846179c5cb9d8e02388300ab6f68e13e2cffbc"
AGREED = {"MIM:0001271", "MIM:0002504", "MIM:0002587"}
ION = "MIM:0001334"
DIGESTS = {
    "original": "d4d9b23b0e1a6e786f5728266d822198ba99339ce9da93845de940593d2c3a73",
    "second": "f116f9ca381b7a649c29b1118b014101554f078750f0f7a610f1bf1be86916aa",
    "final": "060c9f2f5f76224a1f5d8ed3809905022c472142fb8a434fb457ec74ec775e6d",
}


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def structure(mol):
    stereo = Chem.FindPotentialStereo(mol)
    form = rdMolDescriptors.CalcMolFormula(mol)
    # Count atoms and hydrogen after materializing implicit and bracketed hydrogens.
    expanded = Chem.AddHs(mol)
    return {
        "molecular_formula": form,
        "formal_charge": Chem.GetFormalCharge(mol),
        "hydrogen_count": sum(a.GetAtomicNum() == 1 for a in expanded.GetAtoms()),
        "molecular_components": len(Chem.GetMolFrags(mol)),
        "stereoelements": len(stereo),
        "unresolved_stereoelements": sum(
            s.specified == Chem.StereoSpecified.Unspecified for s in stereo
        ),
        "carboxylate_anion_sites": len(
            mol.GetSubstructMatches(Chem.MolFromSmarts("[CX3](=[OX1])[O-]"))
        ),
    }


def run(a):
    for key, value in DIGESTS.items():
        require(file_hash(getattr(a, key)) == value, "Wrong " + key + " evidence")
    require(file_hash(a.package) == PACK, "Molecular census changed")
    forms = {r["owner_id"]: r for r in json.loads(a.package.read_bytes())["cases"] if r["owner_id"]}
    initial = {
        r["mim_id"]: r
        for r in json.loads(a.original.read_bytes())["cases"]
        if r["disposition"] == "HOLD_EXISTING_UPDATE"
    }
    r2 = {r["mim_id"]: r for r in json.loads(a.second.read_bytes())["cases"]}
    last = json.loads(a.final.read_bytes())
    r3 = {r["mim_id"]: r for r in last["cases"]}
    require(
        len(initial) == 10
        and set(r2) == set(r3) == set(initial)
        and file_hash(a.obabel) == last["obabel_sha256"],
        "Scientific case set or independent executable changed",
    )
    want = {r["native_record_sha256"]: k for k, r in initial.items()}
    actual = {}
    for _, raw in contents(
        a.repo,
        [v for p, v in members(a.repo, REV, "data/ingredients").items() if p.endswith(".yaml")],
    ):
        h = hashlib.sha256(raw).hexdigest()
        if h in want:
            actual[want[h]] = yaml.safe_load(raw)
    require(set(actual) == set(initial), "Incumbent owner changed after its scientific check")
    cases = []
    for oid in sorted(initial):
        orig = initial[oid]
        d = r3[oid]
        early = r2[oid]
        form = forms[oid]
        s = actual[oid]["chemical_properties"]["smiles"]
        require(
            sha(s) == d["native_smiles_sha256"] == early["native_smiles_sha256"]
            and d["original_owner_sha256"] == orig["native_record_sha256"]
            and early["keep_scientific_hold"]
            and d["keep_scientific_hold"],
            "Original field or diagnostic history changed",
        )
        clean = (
            d["second_reader_clean"]
            and d["second_reader_inchi_equals_frozen"]
            and d["second_reader_key_matches"]
            and d["secondary_molfile_full_key_matches"]
            and d["secondary_molfile_formal_charge_matches"]
        )
        require(clean == (oid in AGREED), "Unexpected result outside three warning-free cases")
        decision = "ALLOW_CATEGORY_ONLY" if clean else "HOLD"
        reason = (
            "Unchanged native SMILES reproduces the complete frozen Standard InChI without warnings and independently reproduces its full key and formal charge after explicit molfile conversion."
            if clean
            else "Retained scientific hold. The frozen full identity was not reproduced under the warning-free criterion."
        )
        case = {
            "mim_id": oid,
            "chebi_id": orig["source_id"],
            "owner_sha256": orig["native_record_sha256"],
            "native_smiles_sha256": d["native_smiles_sha256"],
            "source_role_sha256": form["role_sha256"],
            "native_properties_unchanged": True,
            "decision": decision,
            "reason": reason,
        }
        if oid == ION:
            require(
                d["only_standard_proton_notice"]
                and d["second_reader_inchi_equals_frozen"]
                and d["secondary_molfile_full_key_matches"],
                "Unexpected charged-case warning",
            )
            rd = subprocess.run(
                [str(a.obabel), "-ismi", "-omol"],
                input=s + "\n",
                text=True,
                capture_output=True,
                timeout=40,
                check=True,
            )
            m1 = Chem.MolFromMolBlock(rd.stdout, strictParsing=True)
            m2 = Chem.MolFromInchi(form["original_inchi"])
            raw = Chem.MolFromSmiles(s, sanitize=False)
            raw.UpdatePropertyCache(strict=False)
            expanded = Chem.AddHs(raw)
            original_h = sum(atom.GetAtomicNum() == 1 for atom in expanded.GetAtoms())
            original_q = sum(atom.GetFormalCharge() for atom in raw.GetAtoms())
            require(
                m1 is not None and m2 is not None and structure(m1) == structure(m2),
                "Independent proton/structure comparison failed",
            )
            facts = structure(m1)
            require(
                facts["formal_charge"] == original_q == int(form["charge"]) == -1
                and facts["hydrogen_count"] == 8
                and facts["molecular_formula"] == "C10H8NO2-"
                and facts["stereoelements"] == 0
                and facts["carboxylate_anion_sites"] == 1
                and facts["molecular_components"] == 1,
                "Independent molecular representation differs: " + compact(facts),
            )
            original_concordance = facts["hydrogen_count"] == original_h
            case["reason"] = (
                "Current freeze retains the warning-producing case. The only warning reports Standard InChI proton normalization. The independent molfile and frozen anion agree on total hydrogens, charge, exact formula, carboxylate, components and stereochemistry; the unsanitized literal has a separately recorded hydrogen count."
            )
            case["separate_protonation_assessment"] = {
                "observed": facts,
                "source_smiles_raw_atom_charge": original_q,
                "source_smiles_raw_total_hydrogens": original_h,
                "literal_hydrogen_count_concordant": original_concordance,
                "explicit_molfile_standard_inchi_equals_frozen": Chem.MolToInchi(m1)
                == form["original_inchi"],
                # The second MOL header line includes the conversion time.
                # The remaining CTAB preserves every atom, bond and property.
                "molfile_ctab_sha256": sha("\n".join(rd.stdout.splitlines()[3:]) + "\n"),
                "warning_class": "standard_proton_normalization",
                "eligible_for_separate_scientific_decision": original_concordance,
            }
            require(
                case["separate_protonation_assessment"][
                    "explicit_molfile_standard_inchi_equals_frozen"
                ],
                "Standard InChI differs",
            )
        cases.append(case)
    result = {
        "native_commit": REV,
        "native_record_population": 9976,
        "molecular_census_sha256": PACK,
        "prior_report_pins": DIGESTS,
        "assessor": "independent chemical identity review",
        "decisions": {"ALLOW_CATEGORY_ONLY": 3, "HOLD": 7},
        "cases": cases,
    }
    require(
        a.strict_literal and a.superseded,
        "The final scientific decision requires both literal correction receipts",
    )
    if a.strict_literal:
        strict_pin = "2695b5214c1255fbd10e485edf002fd98467f6f6bdac677acb06a7cc9d7d14f4"
        require(
            file_hash(a.strict_literal) == strict_pin
            and file_hash(a.superseded)
            == "5bd965bb9811432d6af8b5f437dbec3b6d8a41ff54096f7419e50f4ee9fbf5d1",
            "Historical literal comparison or earlier decisions changed",
        )
        details = {r["mim_id"]: r for r in json.loads(a.strict_literal.read_bytes())["cases"]}
        for case in cases:
            source = details[case["mim_id"]]
            require(
                source["original_owner_sha256"] == case["owner_sha256"]
                and source["native_smiles_sha256"] == case["native_smiles_sha256"],
                "Original material scope differs",
            )
            case["literal_hydrogens"] = source["original_literal_hydrogens"]
            case["frozen_hydrogens"] = source["frozen_standard_inchi_hydrogens"]
            if case["decision"] == "ALLOW_CATEGORY_ONLY":
                require(
                    case["literal_hydrogens"] != case["frozen_hydrogens"],
                    "The supplemental selection requires individual review",
                )
                case.update(
                    decision="HOLD",
                    reason="The alternate parser silently adds hydrogens relative to the literal aromatic graph. Its corrected Standard InChI is insufficient to establish the original graph's identity.",
                )
        result.update(
            decisions={"ALLOW_CATEGORY_ONLY": 0, "HOLD": 10},
            strict_original_hydrogen_comparison_sha256=strict_pin,
            supersedes_sha256=file_hash(a.superseded),
        )
    result["assessment_sha256"] = sha(compact(result))
    with a.out.open("x") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    require(json.loads(a.out.read_bytes()) == result, "Decision receipt did not persist")
    print(file_hash(a.out))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("repo", "package", "original", "second", "final", "obabel", "out"):
        p.add_argument("--" + k, type=Path, required=True)
    p.add_argument("--strict-literal", type=Path, required=True)
    p.add_argument("--superseded", type=Path, required=True)
    run(p.parse_args())
