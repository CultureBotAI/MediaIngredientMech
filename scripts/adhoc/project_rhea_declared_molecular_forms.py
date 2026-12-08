"""2026-12-08 Rhea molecular intake. Recheck declared forms, duplicate handles and native ownership before registration."""

import argparse
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from check_rhea_declared_materials import CHEBI, file_hash, require, rows
from check_rhea_named_class_cases import CLASS_DONOR, DONOR, DSMZ
from rdkit import Chem, RDLogger
from rdkit.Chem import rdMolDescriptors
from rhea_chemical_authority import (
    PENDING,
    PUBLIC,
    REGISTERED_73,
    git,
    historical_tokens,
    native_index,
    norm,
    ref,
)
from shortlist_defined_kgm_materials import annotations, compact

BASE = "fd01ad2a5c71fcbda326a4f0c3757df73424e4dfb5e4788debb92c2d5fc2bff6"


def run(a):
    RDLogger.DisableLog("rdApp.*")
    baseline = a.folder / "declared-final/residual.tsv"
    require(file_hash(baseline) == BASE and file_hash(a.chebi) == CHEBI, "Authority inputs changed")
    selected = {
        r["source_id"]: r
        for r in rows(baseline)
        if r["identity_scope"] == "source_declared_material" and r["action"] != "HOLD"
    }
    require(
        Counter(r["action"] for r in selected.values())
        == {"EXISTING_AT_DECLARED_SCOPE": 18, "PROPOSE_AT_DECLARED_SCOPE": 539},
        "Physical subset changed",
    )
    if a.only:
        selected = {a.only: selected[a.only]}
    require(
        git(a.repo, "merge-base", "--is-ancestor", CLASS_DONOR, a.revision) == b"",
        "Post-class writer requires the qualifying native lineage",
    )
    owners, native, _, registry = native_index(a.repo, a.revision, a.owner_count)
    scope = []
    terms = set(selected)
    globnames = defaultdict(set)
    globkeys = defaultdict(set)
    cas = defaultdict(set)
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        chemistry = annotations(db, terms)
        for cid in selected:
            for key, val in db.execute(
                "SELECT predicate,value FROM statements WHERE subject=? AND predicate IN ('chemrof:generalized_empirical_formula','chemrof:charge','IAO:0000115','IAO:0100001','owl:deprecated') AND value IS NOT NULL",
                (cid,),
            ):
                chemistry[cid][key].add(val)
        labels = {
            norm(n) for m in chemistry.values() for n in m["rdfs:label"] | m["oio:hasExactSynonym"]
        }
        keys = {n for m in chemistry.values() for n in m["chemrof:inchi_key_string"]}
        identifiers = {
            ref(v)
            for m in chemistry.values()
            for v in m["oio:hasDbXref"]
            if v.lower().startswith("cas:")
        }
        for cid, p, v in db.execute(
            "SELECT subject,predicate,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym','chemrof:inchi_key_string','oio:hasDbXref') AND value IS NOT NULL"
        ):
            if not re.fullmatch(r"CHEBI:[0-9]+", cid):
                continue
            if p == "chemrof:inchi_key_string" and v in keys:
                globkeys[v].add(cid)
            elif p in {"rdfs:label", "oio:hasExactSynonym"} and norm(v) in labels:
                globnames[norm(v)].add(cid)
            elif p == "oio:hasDbXref" and v.lower().startswith("cas:") and ref(v) in identifiers:
                cas[ref(v)].add(cid)
    handles = {
        ref(v)
        for cid, m in chemistry.items()
        for v in {cid}
        | m["oio:hasDbXref"]
        | m["oio:hasAlternativeId"]
        | m["chemrof:inchi_key_string"]
    }
    archive, rejected, old_names, details = historical_tokens(
        a.repo,
        (PUBLIC, PENDING, REGISTERED_73, DSMZ, DONOR, CLASS_DONOR, a.revision),
        handles,
        labels,
    )
    original_census = frozenset(
        [
            git(
                a.repo,
                "rev-parse",
                DONOR + ":reports/rhea_chemical_inventory_20261208/reviewed-materials.tsv",
            )
            .decode()
            .strip()
        ]
    )
    # Retained class proposal ledger is a redundant copy of the same row-specific receipt.
    class_reports = git(a.repo, "ls-tree", "-rz", CLASS_DONOR, "--", "reports").split(b"\0")
    for record in class_reports:
        if record.endswith((b"/residual.tsv", b"/positive-proofs.jsonl")):
            name = record.split(b"\t", 1)[1].decode()
            raw = git(a.repo, "show", CLASS_DONOR + ":" + name)
            if hashlib.sha256(raw).hexdigest() in {
                BASE,
                "65e28241e8f3ff08e3e83668b542d9595f5d0dd9e132a696083fb5c401e6efc5",
            }:
                original_census = original_census | {record.split(b"\t")[0].split()[-1].decode()}
    for cid, old in sorted(selected.items()):
        m = chemistry[cid]

        def one(key, properties=m):
            return next(iter(properties[key])) if len(properties[key]) == 1 else ""

        name = one("rdfs:label")
        require(
            name == old["preferred_name"]
            and hashlib.sha256(one("IAO:0000115").encode()).hexdigest()
            == old["authority_definition_sha256"],
            "Authority name or definition changed",
        )
        synonyms = m["oio:hasExactSynonym"]
        all_names = {norm(v) for v in {name} | synonyms}
        keys = m["chemrof:inchi_key_string"]
        inchi = one("chemrof:inchi_string")
        key = one("chemrof:inchi_key_string")
        formula = one("chemrof:generalized_empirical_formula")
        charge = one("chemrof:charge")
        mol = Chem.MolFromInchi(inchi) if inchi else None
        good = bool(
            mol is not None
            and key
            and formula
            and charge
            and Chem.MolToInchiKey(mol) == key
            and str(Chem.GetFormalCharge(mol)) == charge
            and re.sub(r"[+-]\d*$", "", rdMolDescriptors.CalcMolFormula(mol)) == formula
        )
        cids = sorted({ref(v) for v in m["oio:hasDbXref"] if v.lower().startswith("cas:")})
        registry_handles = {
            ref(v) for v in {cid} | m["oio:hasAlternativeId"] | m["oio:hasDbXref"] | keys
        }
        inc = set().union(
            *(native["ref", h] for h in registry_handles),
            *(native["name", n] | old_names[n] for n in all_names),
            *(native["structure", k] for k in keys | m["chemrof:inchi_string"]),
        )
        ext = set().union(
            *(globnames[n] for n in all_names),
            *(globkeys[k] for k in keys),
            *(cas[c] for c in cids),
        ) - {cid}
        historic = set().union(*(archive.get(h, set()) for h in registry_handles)) - original_census
        explicit = any(rejected[h] for h in registry_handles)
        existing = old["owner_id"]
        if existing:
            required = {existing}
            good_owner = (
                inc == required
                and owners[existing]["current_exact_ontology_id"] == cid
                and owners[existing]["record_sha256"] == old["owner_record_sha256"]
            )
        else:
            good_owner = not inc and not historic
        if explicit or ext or not good_owner:
            action = "HOLD_OWNER_OR_HISTORICAL_CONFLICT"
        elif not good and not existing:
            action = "HOLD_INDEPENDENT_STRUCTURE_REQUIRED"
        else:
            action = "EXISTING_ROLE_ONLY" if existing else "PROPOSE_DECLARED_MOLECULAR_MATERIAL"
        stereo = Chem.FindPotentialStereo(mol) if good else ()
        missing = sum(s.specified == Chem.StereoSpecified.Unspecified for s in stereo)
        scope.append(
            {
                "source_id": cid,
                "scope": old["identity_scope"],
                "role": "reaction_input",
                "disposition": action,
                "owner_id": existing,
                "owner_sha256": old["owner_record_sha256"],
                "role_sha256": old["source_evidence_sha256"],
                "observed_name_sha256": old["original_name_sha256"],
                "exact_authority_name": name,
                "authority_synonyms_sha256": hashlib.sha256(
                    compact(sorted(synonyms)).encode()
                ).hexdigest(),
                "definition_sha256": old["authority_definition_sha256"],
                "evidence_sha256": old["material_proof_sha256"],
                "verified_native_handles": sorted(inc),
                "other_authority_name_cas_or_structure_hits": sorted(ext),
                "prior_independent_mentions": len(historic),
                "explicit_prior_identifier_hold": explicit,
                "original_inchi": inchi if good else "",
                "original_inchikey": key if good else "",
                "formula": formula if good else "",
                "charge": charge if good else "",
                "unresolved_stereoelements": missing if good else None,
                "source_form": "stereochemistry_as_declared_in_the_authority",
                "current_chemistry_confirmed_from_inchi": good,
                "cas_for_collision_screen_only": cids,
                "additional_external_mappings": [],
                "omitted": [
                    "SMILES from earlier failed validation",
                    "independently unconfirmed registration numbers",
                    "stereochemistry beyond the supplied material",
                ],
                "mutate_existing_chemical_properties": False,
            }
        )
    bundle = {
        "donor": a.revision,
        "native_owners": len(owners),
        "registry_sha256": registry,
        "source_manifest_sha256": BASE,
        "chebi_sha256": CHEBI,
        "count": len(scope),
        "actions": dict(Counter(r["disposition"] for r in scope)),
        "source_sha256": hashlib.sha256(compact(scope).encode()).hexdigest(),
        "cases": scope,
    }
    if a.canary:
        before = json.loads(a.canary.read_bytes())
        require(
            before["donor"] == a.revision
            and len(before["cases"]) == 1
            and before["cases"][0] in scope,
            "Molecular donor canary differs",
        )
    with a.out.open("x") as f:
        json.dump(bundle, f, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    require(json.loads(a.out.read_bytes()) == bundle, "Molecular handoff changed after writing")
    print(compact({k: bundle[k] for k in ("donor", "actions", "count")}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("folder", "repo", "chebi", "out"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--only")
    p.add_argument("--canary", type=Path)
    p.add_argument("--revision", required=True)
    p.add_argument("--owner-count", type=int, required=True)
    run(p.parse_args())
