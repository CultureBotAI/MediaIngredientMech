"""Rhea residual MIM inventory, 2026-12-07. Review material identity at declared class or form.

Independently join the original M5 whole-material name fingerprints to active
ChEBI definitions and the native MIM owner lineage. Never promote underlying
or reactive-part links to whole-material identities. Return chemical identifiers,
safe labels, class/definition evidence digests and case-specific dispositions.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from audit_rhea_material_inputs import CHEM_CONTEXT
from collect_other_kgm_material_vocabulary import CHEBI, CHEBI_ID, digest, safe_name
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
from shortlist_defined_kgm_materials import annotations, compact, read_tsv

FINAL = "2d542a71e0fd34309c1345ac48e134a20f0b177e"
CURRENT = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
FIRST = "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be"
ORIGINAL = "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1"
OPAQUE = "e9bc69c4bd20da3de5317a6235151185c584f49e295d50295a16b516499b8fa0"
EXPLICIT_FORM = re.compile(
    r"\b(?:racemat(?:e|es|ic)|unspecified stereochemistr\w*|stereochemistry (?:is )?unspecified|any stereoisomer|configuration (?:is )?(?:unknown|unspecified)|mixture of stereoisomers)\b",
    re.I,
)
CONTEXT = re.compile(
    r"\b(?:organisms?|strains?|serotypes?|viruses?|hosts?|pathogens?|pathovar|from|proteins? (?:of|from)|in (?:yeast|bacteria)|assay|isolated|cultivation)\b",
    re.I,
)
HARD = {
    "documented_prior_identifier_or_source_hold",
    "competing_existing_owner_evidence",
    "duplicate_structure_name_or_secondary_authority",
    "other_typed_source_has_owner_or_hold",
    "historical_owner_lacks_current_exact_ontology_mapping",
    "multiple_or_invalid_cas_requires_review",
    "prior_identifier_occurs_in_native_history",
    "source_name_shared_by_other_chebi_forms",
    "independent_structure_key_disagreement",
    "authority_structure_formula_or_charge_disagreement",
}
FIELDS = (
    "source_id",
    "whole_material_id",
    "action",
    "reason",
    "identity_scope",
    "preferred_name",
    "owner_id",
    "owner_record_sha256",
    "source_evidence_sha256",
    "original_name_sha256",
    "authority_definition_sha256",
    "material_proof_sha256",
)


def hashed(value):
    return hashlib.sha256(value.encode()).hexdigest()


def lineage(node, parents):
    todo = [node]
    seen = set()
    while todo:
        cid = todo.pop()
        if cid in seen:
            continue
        seen.add(cid)
        todo.extend(parents[cid] - seen)
    return seen


def run(args):
    RDLogger.DisableLog("rdApp.*")
    root = args.run / "rhea-reaction-only"
    digest(root / "final/manifest.tsv", FIRST)
    digest(root / "material-name-hashes.json", ORIGINAL)
    digest(root / "opaque-full.json", OPAQUE)
    digest(args.chebi, CHEBI)
    prev = {r["source_id"]: r for r in read_tsv(root / "final/manifest.tsv")}
    orig = {
        r["source_key"]: r
        for r in json.loads((root / "material-name-hashes.json").read_bytes())["cases"]
    }
    if set(prev) != set(orig) or len(prev) != 15555:
        raise ValueError("Source population changed")
    assigned = {"NEW_DISTINCT", "EXISTING_OWNER", "ALREADY_CLASSED"}
    residual = {s for s, r in prev.items() if r["action"] not in assigned}
    if len(residual) != 10026:
        raise ValueError("First native tranche has changed")
    positives = {s for s in prev if prev[s]["action"] in assigned}
    first_path = CURRENT + ":reports/rhea_chemical_inventory_20261208/reviewed-materials.tsv"
    if hashlib.sha256(git(args.repo, "show", first_path)).hexdigest() != FIRST:
        raise ValueError("Prior native archive does not contain the same curated manifest")
    first_blob = git(args.repo, "rev-parse", first_path).decode().strip()
    chosen = {args.only} if args.only else residual
    if not chosen <= residual:
        raise ValueError("Case is outside residual scope")
    finite = {s for s in chosen if CHEBI_ID.fullmatch(s)}
    all_terms = {s for s in prev if CHEBI_ID.fullmatch(s)}
    owners, native, _, ledger_sha = native_index(args.repo, CURRENT, 8818)
    if (
        sum("BIOCHEMICAL_REACTION_SUBSTRATE" in r["inventory_categories"] for r in owners.values())
        != 5529
    ):
        raise ValueError("Prior typed native owners do not match the donor")
    marks_by_key = defaultdict(set)
    chemical_aliases = defaultdict(set)
    parents = defaultdict(set)
    children = Counter()
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        material = annotations(db, all_terms)
        extra = defaultdict(lambda: defaultdict(set))
        ordered = sorted(finite)
        for i in range(0, len(ordered), 350):
            part = ordered[i : i + 350]
            for sid, p, v in db.execute(
                "SELECT subject,predicate,coalesce(value,object) FROM statements WHERE subject IN ("
                + ",".join("?" for _ in part)
                + ") AND predicate IN ('IAO:0000115','owl:deprecated','IAO:0100001','chemrof:charge','chemrof:generalized_empirical_formula')",
                part,
            ):
                if v is not None:
                    extra[sid][p].add(v)
        for s, o in db.execute(
            "SELECT subject,object FROM statements WHERE predicate='rdfs:subClassOf'"
        ):
            if CHEBI_ID.fullmatch(s) and o and CHEBI_ID.fullmatch(o):
                parents[s].add(o)
                children[o] += 1
        # Compare source whole-name hashes with all ChEBI preferred labels/exact synonyms; no product text is required.
        wanted = {orig[s]["normalized_name_sha256"] for s in chosen}
        wanted_aliases = {
            norm(v)
            for c in finite
            for v in material[c]["rdfs:label"] | material[c]["oio:hasExactSynonym"]
        }
        alt = defaultdict(set)
        cas_global = defaultdict(set)
        keys = defaultdict(set)
        for s, p, v in db.execute(
            "SELECT subject,predicate,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym','oio:hasAlternativeId','oio:hasDbXref','chemrof:inchi_key_string') AND value IS NOT NULL"
        ):
            if not CHEBI_ID.fullmatch(s):
                continue
            if p in {"rdfs:label", "oio:hasExactSynonym"}:
                name = hashed(norm(v))
                if name in wanted:
                    marks_by_key[name].add(s)
                if norm(v) in wanted_aliases:
                    chemical_aliases[norm(v)].add(s)
            elif p == "oio:hasAlternativeId":
                alt[v].add(s)
            elif p == "chemrof:inchi_key_string":
                keys[v].add(s)
            elif v.lower().startswith("cas:"):
                cas_global[ref(v)].add(s)
    terms = {
        ref(v)
        for c in finite
        for v in (
            {c}
            | material[c]["oio:hasAlternativeId"]
            | material[c]["oio:hasDbXref"]
            | material[c]["chemrof:inchi_key_string"]
        )
    }
    wanted_names = {
        norm(v)
        for c in finite
        for v in material[c]["rdfs:label"] | material[c]["oio:hasExactSynonym"]
    }
    archive, rejects, old_names, archive_scope = historical_tokens(
        args.repo, (PUBLIC, PENDING, REGISTERED_73, FINAL, CURRENT), terms, wanted_names
    )
    results = []
    positive_proofs = []
    for sid in sorted(chosen):
        r = prev[sid]
        original = orig[sid]
        material_id = original["whole_source_id"]
        row = dict.fromkeys(FIELDS, "")
        row.update(
            source_id=sid,
            whole_material_id=material_id,
            action="HOLD",
            reason=r["reason"],
            source_evidence_sha256=r["source_evidence_sha256"],
            original_name_sha256=original["name_sha256"],
        )
        attained = marks_by_key[original["normalized_name_sha256"]]
        info = {
            "first_manifest": FIRST,
            "native_source_name": original["normalized_name_sha256"],
            "direct_name_terms": sorted(attained),
        }
        if sid not in finite:
            row["identity_scope"] = "provider_defined_compound"
            # A generic compound's part or underlying class cannot establish its whole identity.
            if original["links"].get("rheav:reactivePart"):
                row["reason"] = "source_whole_material_has_only_reactive_part_reference"
            elif original["links"].get("rheav:underlyingChebi"):
                row["reason"] = "source_whole_material_has_only_underlying_class_reference"
            if attained:
                row["reason"] = (
                    "whole_source_name_has_independent_authority_candidate_requires_scope_review"
                )
            info["original_links"] = original["links"]
        else:
            m = material[sid]
            x = extra[sid]
            label = next(iter(m["rdfs:label"])) if len(m["rdfs:label"]) == 1 else ""
            definitions = x["IAO:0000115"]
            definition = next(iter(definitions)) if len(definitions) == 1 else ""
            safe = bool(
                label
                and safe_name(label)
                and not CHEM_CONTEXT.search(label)
                and not CONTEXT.search(label)
            )
            if safe:
                row["preferred_name"] = label
            if definition:
                row["authority_definition_sha256"] = hashed(definition)
            exact = m["rdfs:label"] | m["oio:hasExactSynonym"]
            handles = {ref(v) for v in ({sid} | m["oio:hasDbXref"] | m["oio:hasAlternativeId"])}
            names = {norm(v) for v in exact}
            structures = m["chemrof:inchi_key_string"] | m["chemrof:inchi_string"]
            owner_hits = set().union(
                *(native["ref", v] for v in handles),
                *(native["name", n] for n in names),
                *(old_names[n] for n in names),
                *(native["structure", v] for v in structures),
                json.loads(r["possible_owner_ids"]),
            )
            pinned_owner = next(iter(owner_hits)) if len(owner_hits) == 1 else None
            exact_owner = (
                pinned_owner
                and owners.get(pinned_owner, {}).get("current_exact_ontology_id") == sid
            )
            occupied = {s for n in names for s in chemical_aliases[n] if s in positives}
            alias_overlap = {s for n in names for s in chemical_aliases[n] if s != sid}
            shared_structure = {
                s for key in m["chemrof:inchi_key_string"] for s in keys[key] if s != sid
            }
            conflicts = {s for v in handles for s in cas_global[v] if s != sid}
            previous_blobs = set().union(
                *(
                    archive.get(h, ())
                    for h in handles | {ref(v) for v in m["chemrof:inchi_key_string"]}
                )
            )
            # The exact prior census is evaluated row by row above; its duplicate
            # archival copy adds no separate curation or evidence of a native owner.
            previous_blobs.discard(first_blob)
            formula = (
                next(iter(x["chemrof:generalized_empirical_formula"]))
                if len(x["chemrof:generalized_empirical_formula"]) == 1
                else ""
            )
            smiles = (
                next(iter(m["chemrof:smiles_string"]))
                if len(m["chemrof:smiles_string"]) == 1
                else ""
            )
            default_structure = bool(
                "*" in smiles
                or re.search(r"(?:^|[^a-z])[RX](?:\d|\b)|\(.*\)n", formula)
                or re.search(
                    r"\bany (?:[\w-]+ ){0,4}(?:acid|group|compound|substituent|moiety|ester|member)\b",
                    definition,
                    re.I,
                )
            )
            chem_class = children[sid] > 0 and default_structure
            stereo = bool(EXPLICIT_FORM.search(label + " " + definition))
            anchored = "CHEBI:24431" in lineage(sid, parents)
            row["identity_scope"] = (
                "chemical_class"
                if chem_class
                else (
                    "source_declared_stereochemical_scope" if stereo else "source_declared_material"
                )
            )
            consistent_inchi = False
            if (
                len(m["chemrof:inchi_key_string"]) == len(m["chemrof:inchi_string"]) == 1
                and formula
                and len(x["chemrof:charge"]) == 1
            ):
                mol = Chem.MolFromInchi(next(iter(m["chemrof:inchi_string"])))
                if mol is not None:
                    consistent_inchi = (
                        Chem.MolToInchiKey(mol) in m["chemrof:inchi_key_string"]
                        and str(Chem.GetFormalCharge(mol)) in x["chemrof:charge"]
                        and re.sub(r"[+-]\d*$", "", rdMolDescriptors.CalcMolFormula(mol)) == formula
                    )
            info.update(
                chemical_ancestor=anchored,
                known_children=children[sid],
                received_name_matches=(attained == {sid}),
                native_owners=sorted(owner_hits),
                old_reference_count=len(previous_blobs),
                physical_exact_owner=exact_owner or False,
                first_tranche_shared_alias_count=len(occupied),
                shared_authority_aliases=len(alias_overlap),
                other_structure_count=len(shared_structure),
                shared_cas_count=len(conflicts),
                fixed_inchi_readback=consistent_inchi,
                definition_sha256=row["authority_definition_sha256"],
            )
            if r["reason"] in HARD or any(rejects[h] for h in handles):
                row["reason"] = "prior_chemical_or_source_hold_requires_separate_disposition"
            elif (
                not safe
                or not anchored
                or not definition
                or x["IAO:0100001"]
                or any(v.lower() not in ("false", "0") for v in x["owl:deprecated"])
                or alt[sid]
            ):
                row["reason"] = "current_defined_chemical_identity_incomplete"
            elif original["name_is_accession"] or attained != {sid}:
                row["reason"] = "original_whole_material_name_is_unconfirmed_or_ambiguous"
            elif occupied or alias_overlap or shared_structure or conflicts:
                row["reason"] = "related_first_tranche_or_other_authority_identity_requires_review"
            elif len(owner_hits) > 1 or (owner_hits and not exact_owner):
                row["reason"] = "possible_existing_owner_needs_scope_reconciliation"
            elif exact_owner:
                row.update(
                    action="EXISTING_AT_DECLARED_SCOPE",
                    reason="current_exact_owner_with_genuine_original_material_name",
                    owner_id=pinned_owner,
                    owner_record_sha256=owners[pinned_owner]["record_sha256"],
                )
            elif previous_blobs:
                row["reason"] = "existing_archived_identifier_requires_curator_readback"
            elif (
                chem_class or stereo or (consistent_inchi and r["reason"] == "unreadable_structure")
            ):
                row.update(
                    action="PROPOSE_AT_DECLARED_SCOPE",
                    reason="original_whole_name_and_current_defined_chemical_scope_agree",
                )
            else:
                row["reason"] = "no_positive_evidence_for_a_separate_material_at_the_retained_form"
        row["material_proof_sha256"] = hashed(compact(info))
        results.append(row)
        if row["action"] != "HOLD":
            positive_proofs.append({"source_id": sid, "proof": info})
    args.out.mkdir(parents=True, exist_ok=False)
    fp = args.out / "residual.tsv"
    with fp.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)
    if list(read_tsv(fp)) != results:
        raise ValueError("Residual output differs on disk")
    proof_file = args.out / "positive-proofs.jsonl"
    with proof_file.open("x", encoding="utf-8") as sink:
        for proof in positive_proofs:
            sink.write(compact(proof) + "\n")
    found = {
        p["source_id"]: hashed(compact(p["proof"]))
        for p in map(json.loads, proof_file.read_text().splitlines())
    }
    if found != {
        r["source_id"]: r["material_proof_sha256"] for r in results if r["action"] != "HOLD"
    }:
        raise ValueError("Physical positive proofs differ")
    if args.canary:
        witness = list(read_tsv(args.canary / "residual.tsv"))
        if len(witness) != 1 or witness[0] not in results:
            raise ValueError("Canary not preserved")
    receipt = {
        "scope": "Second-tranche material identity proposals, without registrations or source binding.",
        "label_provenance": "ChEBI-keyed native display labels use KGM's ontology lookup; source-local Compound labels come from Rhea.",
        "native_donor": CURRENT,
        "selected_count": len(results),
        "remaining_after_first": len(residual),
        "first_tranche_admitted": len(positives),
        "actions": dict(Counter(r["action"] for r in results)),
        "cases_by_reason": dict(Counter(r["reason"] for r in results)),
        "passing_material_scope": dict(
            Counter(r["identity_scope"] for r in results if r["action"] != "HOLD")
        ),
        "original_name_registry_sha256": ORIGINAL,
        "opaque_receipt_sha256": OPAQUE,
        "first_manifest_sha256": FIRST,
        "chebi_sha256": CHEBI,
        "native_registry_sha256": ledger_sha,
        "positive_proofs_sha256": hashlib.sha256(proof_file.read_bytes()).hexdigest(),
        "source_ids_sha256": hashed(compact(sorted(chosen))),
        "manifest_sha256": hashlib.sha256(fp.read_bytes()).hexdigest(),
        "history": archive_scope,
    }
    (args.out / "summary.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")
    print(
        compact(
            {
                k: receipt[k]
                for k in ("selected_count", "actions", "passing_material_scope", "manifest_sha256")
            }
        )
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for key in ("run", "repo", "chebi", "out"):
        ap.add_argument("--" + key, type=Path, required=True)
    ap.add_argument("--only")
    ap.add_argument("--canary", type=Path)
    run(ap.parse_args())
