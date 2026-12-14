"""Build an ingredient-identity-only administrative ChEBI review shortlist for MIM #1638, 2026-12-07.

Join the complete December source/owner intake to the exact frozen ChEBI and MIM
authorities. Produce per-source decisions, positive proposal rows and a checksum
receipt. Preserve scientific holds and distinguish reaction inputs from empirical
ingredient/substrate endpoints. Do not export structures or biological associations.
"""

import argparse
import csv
import hashlib
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from collect_other_kgm_material_vocabulary import CHEBI, CHEBI_ID, chemistry, digest

ROOT_PINS = {
    "coverage": "9c2b0324e1ddcfe683ab2cb74614c144a9570eb4bdf921bc83958527e8f692df",
    "intake": "8dbe5f0543931e527c36f0efa045e32fea956a1c8678ca37c82a1a8726329b10",
}
RESERVED = {
    "CHEBI:" + s
    for s in "30860 16133 16464 17378 32488 37656 63153 86903 32934 32936 32938 32940 32941 32943".split()
}
PROJECT = (
    "producer",
    "source_id",
    "supplied_chebi",
    "current_chebi",
    "status",
    "identity_basis",
    "scope",
    "evidence_sha256",
    "owner_intake_action",
    "existing_source_decision",
    "withheld_owner_count",
    "pending_owner_count",
)
PROPOSE = (
    "chebi_id",
    "preferred_name",
    "best_evidence",
    "source_producers",
    "roles",
    "qualified_source_pairs",
    "evidence_sha256",
)


def read_tsv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def sha_bytes(value):
    return hashlib.sha256(value).hexdigest()


def compact(data):
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def word(value):
    value = value.strip()
    return value if len(value) <= 3 else value.casefold()


def identity_key(value):
    return str(value).strip().casefold()


def ids_from(row):
    ids = set()
    if CHEBI_ID.fullmatch(row["source_id"]):
        ids.add(row["source_id"])
    if CHEBI_ID.fullmatch(row["target_id"]):
        ids.add(row["target_id"])
    return ids


def typed(producer, role):
    if role.startswith("candidate_only_") or role == "legacy_chemical_candidate":
        return "candidate_role_only"
    if role.startswith("original_"):
        return "original_lexeme_only"
    if role == "tested_substrate_negative" or role.endswith("_withheld"):
        return "negative_or_withheld_test_only"
    if role == "reaction_input":
        return "biochemical_reaction_input"
    if role == "medium_ingredient" and producer == "MediaDive":
        return "normalized_provider_ingredient"
    if producer == "bacdive":
        if role.startswith("native_tested_"):
            return "provider_reported_test_material"
        if role.startswith("catalog_tested_"):
            return "catalog_typed_test_material"
        if role == "ec_substrate":
            return "curated_enzyme_substrate"
    if role in {"carbon_source", "utilization_substrate"}:
        return "transformed_positive_material_endpoint"
    if role == "medium_material_reference":
        return "source_material_reference"
    raise ValueError("Unknown admitted source role: " + role)


RANK = {
    scope: i
    for i, scope in enumerate(
        (
            "provider_reported_test_material",
            "normalized_provider_ingredient",
            "transformed_positive_material_endpoint",
            "catalog_typed_test_material",
            "curated_enzyme_substrate",
            "biochemical_reaction_input",
            "source_material_reference",
        )
    )
}


def owner_aliases(root, intake, decisions):
    from rdkit import Chem

    aliases, names, rejected, structure = (
        defaultdict(set),
        defaultdict(set),
        set(),
        defaultdict(set),
    )
    revision = intake["pending_revision"]
    n = 0
    for section in ("mapped", "unmapped"):
        rel = f"data/curated/{section}_ingredients.yaml"
        path = root / rel
        digest(path, intake["inputs_sha256"][f"{revision}:{rel}"])
        entries = yaml.load(path.read_bytes(), Loader=yaml.CSafeLoader)["ingredients"]
        for entry in entries:
            n += 1
            owner = entry["mim_id"]
            for value in [
                entry["preferred_term"],
                *(s["synonym_text"] for s in (entry.get("synonyms") or [])),
            ]:
                if value:
                    names[word(value)].add(owner)
            for value in [entry["identifier"], *(entry.get("legacy_identifiers") or [])]:
                if value:
                    aliases[identity_key(value)].add(owner)
            props = entry.get("chemical_properties") or {}
            if props.get("cas_rn"):
                aliases[identity_key("cas:" + str(props["cas_rn"]))].add(owner)
            if props.get("inchi"):
                inchi = str(props["inchi"]).strip()
                structure[inchi].add(owner)
                if inchi.startswith("InChI=1"):
                    native_key = Chem.InchiToInchiKey(inchi)
                    if native_key:
                        structure[native_key].add(owner)
    if n != 3368:
        raise ValueError("Incomplete pending native MIM aggregate")
    for rec in read_tsv(decisions):
        val = identity_key(rec["object_id"])
        if rec["disposition"] == "WITHHOLD":
            rejected.add(val)
        elif rec["disposition"] == "SUPPORTED" and rec["predicate_id"] == "skos:exactMatch":
            aliases[val].add(rec["subject_id"])
    return aliases, names, rejected, structure


def annotations(db, ids):
    """Only explicit alternative IDs, CAS links and exact names are identity leads."""
    out = defaultdict(lambda: defaultdict(set))
    ordered = sorted(ids)
    props = (
        "rdfs:label",
        "oio:hasExactSynonym",
        "oio:hasAlternativeId",
        "oio:hasDbXref",
        "chemrof:inchi_string",
        "chemrof:smiles_string",
        "chemrof:inchi_key_string",
    )
    for i in range(0, len(ordered), 300):
        group = ordered[i : i + 300]
        query = (
            "SELECT subject,predicate,value FROM statements WHERE subject IN ("
            + ",".join("?" for _ in group)
            + ") AND predicate IN ("
            + ",".join("?" for _ in props)
            + ") AND value IS NOT NULL"
        )
        for sid, p, v in db.execute(query, (*group, *props)):
            if p != "oio:hasDbXref" or re.fullmatch(r"cas:\d{2,7}-\d{2}-\d", v, re.I):
                out[sid][p].add(v)
    return out


def structural_collisions(db, meta, approved):
    """Find distinct active ChEBI IDs with identical full standard InChI and InChIKey, across the ontology."""
    selected = {next(iter(meta[cid]["chemrof:inchi_key_string"])) for cid in approved}
    members = defaultdict(set)
    for cid, key in db.execute(
        "SELECT subject,value FROM statements WHERE predicate='chemrof:inchi_key_string'"
    ):
        if key in selected and CHEBI_ID.fullmatch(cid):
            members[key].add(cid)
    suspect = sorted(set().union(*(ids for ids in members.values() if len(ids) > 1)))
    values = defaultdict(lambda: defaultdict(set))
    for i in range(0, len(suspect), 300):
        group = suspect[i : i + 300]
        query = (
            "SELECT subject,predicate,value,object FROM statements WHERE subject IN ("
            + ",".join("?" for _ in group)
            + ") AND predicate IN ('chemrof:inchi_string','owl:deprecated','IAO:0100001')"
        )
        for cid, pred, val, obj in db.execute(query, group):
            if val is not None or obj is not None:
                values[cid][pred].add(str(val if val is not None else obj))
    collisions = {}
    for cid in sorted(approved):
        k = next(iter(meta[cid]["chemrof:inchi_key_string"]))
        same = {
            other
            for other in members[k] - {cid}
            if not values[other]["IAO:0100001"]
            and not (values[other]["owl:deprecated"] - {"false", "0"})
            and values[other]["chemrof:inchi_string"] == meta[cid]["chemrof:inchi_string"]
        }
        if same:
            collisions[cid] = same
    return collisions


def fixed_form(rec):
    from rdkit import Chem

    smiles = next(iter(rec["chemrof:smiles_string"]))
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return "unreadable_structure"
    if any(x.specified == Chem.StereoSpecified.Unspecified for x in Chem.FindPotentialStereo(mol)):
        return "unspecified_stereochemistry"
    if "." in smiles:
        return "multicomponent_or_solvate_form_review"
    if Chem.MolToInchiKey(mol) != next(iter(rec["chemrof:inchi_key_string"])):
        return "independent_structure_key_disagreement"
    return ""


def native_authority(args):
    receipts = {}
    for name, expected in ROOT_PINS.items():
        receipt = args.run / name / "summary.json"
        digest(receipt, expected)
        receipts[name] = json.loads(receipt.read_bytes())
    coverage, intake = receipts["coverage"], receipts["intake"]
    loc = args.run / "coverage/material-coverage.tsv"
    digest(loc, coverage["material_coverage_sha256"])
    if coverage["material_coverage_sha256"] != intake["coverage_sha256"]:
        raise ValueError("Intake and coverage select different rosters")
    cov = {(r["producer"], r["source_id"]): r for r in read_tsv(loc)}
    loc = args.run / "intake/owner-intake.tsv"
    digest(loc, intake["intake_sha256"])
    actions = {(r["producer"], r["source_id"]): r for r in read_tsv(loc)}
    if (
        set(cov) != set(actions)
        or len(actions) != coverage["producer_source_pairs"]
        or len(actions) != intake["source_pairs"]
    ):
        raise ValueError("Incomplete keyed native intake")
    decisions = args.decisions
    digest(decisions, coverage["inputs_sha256"]["sssom_decisions"])
    digest(args.chebi_db, CHEBI)
    indexes = owner_aliases(args.pending, intake, decisions)
    source = defaultdict(list)
    for i, name in enumerate(("baseline.tsv", "bacdive.tsv", "other.tsv"), 1):
        path = args.run / "source-inputs" / name
        digest(path, coverage["inputs_sha256"][f"vocabulary_{i}_{name}"])
        for row in read_tsv(path):
            key = (row["producer"], row["source_id"])
            source[key].append(row)
    if set(source) != set(actions):
        raise ValueError("Original intake and typed vocabulary key sets differ")
    return source, cov, actions, indexes


def shortlist(args):
    from rdkit import RDLogger, rdBase

    RDLogger.DisableLog("rdApp.*")
    source, cov, actions, indexes = native_authority(args)
    reserved_receipts = {
        "defined-substrate-canary/applied.json": "6b324cb4b3ae52da40e1c38d8bef6a46d803ef7115473b7df823fc1884a95c23",
        "defined-substrate-batch/full-duplicate-screen-dry-run.json": "c0af72c82e4084367aa8271a14df11258fd659565b85dd106d0499e202be8ae2",
    }
    for path, pin in reserved_receipts.items():
        digest(args.run / path, pin)
    draft = json.loads(
        (args.run / "defined-substrate-batch/full-duplicate-screen-dry-run.json").read_bytes()
    )
    first = json.loads((args.run / "defined-substrate-canary/applied.json").read_bytes())
    if set(draft["new_owners"].values()) | {first["chebi"]} != RESERVED:
        raise ValueError("Proposed owner reservation differs from the native receipts")
    aliases, owner_names, rejected, structure = indexes
    if args.only_chebi:
        source = {k: v for k, v in source.items() if any(args.only_chebi in ids_from(r) for r in v)}
        if not source:
            raise ValueError("Canary CHEBI target absent")
    all_ids = {sid for group in source.values() for row in group for sid in ids_from(row)}
    with sqlite3.connect(args.chebi_db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        approved, _ = chemistry(db, all_ids)
        meta = annotations(db, all_ids)
        collisions = structural_collisions(db, meta, approved)
        wanted = {
            word(r["label"]) for rows in source.values() for r in rows if ids_from(r) and r["label"]
        }
        literal_owners = defaultdict(set)
        for current, val in db.execute(
            "SELECT subject,value FROM statements WHERE predicate IN ('rdfs:label','oio:hasExactSynonym') AND value IS NOT NULL"
        ):
            if CHEBI_ID.fullmatch(current) and word(val) in wanted:
                literal_owners[word(val)].add(current)
        alternates = defaultdict(set)
        for current, alt in db.execute(
            "SELECT subject,value FROM statements WHERE predicate='oio:hasAlternativeId'"
        ):
            if alt in all_ids:
                alternates[alt].add(current)
    chem_state = {}
    for cid in all_ids:
        if cid not in approved:
            chem_state[cid] = (
                "secondary_requires_current_form_review"
                if alternates.get(cid)
                else "missing_active_defined_structure"
            )
            continue
        rec = meta[cid]
        refs = {identity_key(s) for s in {cid} | rec["oio:hasAlternativeId"] | rec["oio:hasDbXref"]}
        names = {word(s) for s in rec["rdfs:label"] | rec["oio:hasExactSynonym"]}
        owners = set().union(
            *(aliases.get(ref, ()) for ref in refs),
            *(owner_names.get(n, ()) for n in names),
            *(
                structure.get(v, ())
                for v in rec["chemrof:inchi_string"] | rec["chemrof:inchi_key_string"]
            ),
        )
        if cid in RESERVED:
            chem_state[cid] = "in_existing_draft_or_reserved_review"
        elif cid in collisions:
            chem_state[cid] = "other_active_chebi_id_has_identical_full_structure"
        elif refs & rejected:
            chem_state[cid] = "identifier_or_secondary_has_withheld_evidence"
        elif owners:
            chem_state[cid] = "owner_found_by_identifier_name_or_structure"
        else:
            chem_state[cid] = fixed_form(rec)
    blocks = defaultdict(set)
    for key, rows in source.items():
        native = actions[key]
        if native["intake_action"] != "assess_material_for_new_owner" and (
            json.loads(native["published_candidates"])
            or json.loads(native["pending_owner_leads"])
            or json.loads(cov[key]["withheld_mim_ids"])
            or cov[key]["source_decision"] in {"verified", "withheld"}
        ):
            for row in rows:
                if typed(key[0], row["role"]) in RANK:
                    for cid in ids_from(row):
                        blocks[cid].add(key)
    out = []
    accepted = defaultdict(list)
    for key, rows in sorted(source.items()):
        intake, prior = actions[key], cov[key]
        qualified = [r for r in rows if typed(key[0], r["role"]) in RANK]
        ids = {c for r in qualified for c in ids_from(r)}
        supplied = "|".join(sorted({c for r in rows for c in ids_from(r)}))
        eligible = [r for r in qualified if ids_from(r)]
        possible_types = {typed(key[0], r["role"]) for r in rows}
        scope = min((typed(key[0], r["role"]) for r in eligible), key=RANK.get, default="")
        cid = next(iter(ids)) if len(ids) == 1 else ""
        evidence = sha_bytes(
            compact(
                sorted((r["role"], r["source_id"], r["label"], r["target_id"]) for r in rows)
            ).encode()
        )
        basis = ""
        if prior["source_decision"] in {"verified", "withheld"}:
            state = intake["intake_action"]
        elif not qualified:
            state = (
                "negative_or_withheld_test_only"
                if "negative_or_withheld_test_only" in possible_types
                else (
                    "original_lexeme_only"
                    if "original_lexeme_only" in possible_types
                    else "ontology_reagent_or_unestablished_role"
                )
            )
        elif len(ids) > 1 or len(json.loads(intake["source_target_ids"])) > 1:
            state = "conflicting_or_multiple_material_targets"
        elif not ids:
            state = "typed_material_without_supplied_chebi"
        elif not any(row["label"] for row in eligible):
            state = "opaque_or_missing_material_name"
        elif intake["intake_action"] != "assess_material_for_new_owner":
            state = intake["intake_action"]
        elif (
            json.loads(prior["withheld_mim_ids"])
            or json.loads(intake["pending_owner_leads"])
            or json.loads(intake["published_candidates"])
        ):
            state = "prior_owner_evidence_or_hold"
        elif chem_state[cid]:
            state = chem_state[cid]
        elif blocks[cid] - {key}:
            state = "other_typed_source_has_owner_or_hold"
        else:
            proofnames = {
                word(v) for v in meta[cid]["rdfs:label"] | meta[cid]["oio:hasExactSynonym"]
            }
            labels = {word(row["label"]) for row in eligible if row["label"]}
            if not labels or not labels <= proofnames:
                state = "source_name_not_exact_for_declared_form"
            elif any(literal_owners[w] != {cid} for w in labels):
                state = "source_name_shared_by_other_chebi_forms"
            else:
                state = "qualified_for_independent_owner_review"
                basis = (
                    "original_provider_supplied_chebi"
                    if scope == "provider_reported_test_material"
                    else "typed_reference_catalog_chebi"
                    if scope in {"catalog_typed_test_material", "curated_enzyme_substrate"}
                    else "pinned_source_graph_chebi_endpoint"
                )
                accepted[cid].append((key, scope, evidence))
        out.append(
            (
                *key,
                supplied,
                cid if cid in approved else "",
                state,
                basis,
                scope,
                evidence,
                intake["intake_action"],
                prior["source_decision"],
                len(json.loads(prior["withheld_mim_ids"])),
                len(json.loads(intake["pending_owner_leads"])),
            )
        )
    proposals = []
    for cid, items in sorted(accepted.items()):
        sources = sorted({k[0] for k, _, _ in items})
        scopes = sorted({s for _, s, _ in items}, key=RANK.get)
        proposals.append(
            (
                cid,
                approved[cid],
                scopes[0],
                compact(sources),
                compact(scopes),
                len(items),
                sha_bytes(compact(sorted(h for _, _, h in items)).encode()),
            )
        )
    args.out.mkdir(parents=True, exist_ok=False)
    files = {}
    for name, columns, data in (
        ("source-assessments.tsv", PROJECT, out),
        ("administrative-shortlist.tsv", PROPOSE, proposals),
        (
            "chebi-review-ids.tsv",
            ("chebi_id", "evidence_class", "evidence_sha256"),
            [(row[0], row[2], row[6]) for row in proposals],
        ),
    ):
        with (args.out / name).open("x", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
            writer.writerow(columns)
            writer.writerows(data)
        files[name] = sha_bytes((args.out / name).read_bytes())
    summary = {
        "files": files,
        "root_receipt_sha256": ROOT_PINS,
        "frozen_chebi_sha256": CHEBI,
        "rdkit": rdBase.rdkitVersion,
        "source_pairs": len(out),
        "distinct_supplied_chebi": len(all_ids),
        "qualifying_distinct_chebi": len(proposals),
        "source_outcomes": dict(Counter(row[4] for row in out)),
        "best_role_by_endpoint": dict(Counter(row[2] for row in proposals)),
        "reserved_draft_ids": sorted(RESERVED),
        "reserved_draft_receipts": reserved_receipts,
        "identical_active_structure_alternatives": {
            cid: sorted(ids) for cid, ids in sorted(collisions.items())
        },
        "canary": args.only_chebi,
        "limits": "A review shortlist only. Source-normalized KGM endpoints, biochemical reaction inputs and tested materials retain separate roles. No organism associations, structures, experimental procedures or mapping release is exported. Undefined stereo and multicomponent forms are deferred, including salts requiring an independent form check. Name-only leads cannot supply a CHEBI identifier.",
    }
    (args.out / "summary.json").write_text(json.dumps(summary, sort_keys=True, indent=2) + "\n")
    print(compact({"source_pairs": len(out), "proposed_concepts": len(proposals), "files": files}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for n in ("run", "out", "pending", "chebi-db", "decisions"):
        ap.add_argument("--" + n, required=True, type=Path)
    ap.add_argument("--only-chebi")
    shortlist(ap.parse_args())
