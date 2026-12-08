"""MIM Rhea substrate intake, 2026-12-07. Audit disclosed source material identifiers only.

Use the frozen scalar vocabulary, December source/owner intake, authoritative
chemical structures and native Git owner registry. Output one administrative
decision per selected ingredient. The reaction input role alone is sufficient;
no reactions, organism associations, source observations or structures are exported.
"""

import argparse
import csv
import json
import re
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from collect_other_kgm_material_vocabulary import CHEBI, CHEBI_ID, chemistry, digest, safe_name
from rdkit import Chem, RDLogger, rdBase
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
    sha,
)
from shortlist_defined_kgm_materials import (
    ROOT_PINS,
    annotations,
    compact,
    fixed_form,
    read_tsv,
    structural_collisions,
)

ROLE = "reaction_input"
COHORT = "biochemical_reaction_input"
OPAQUE = re.compile(r"KGMVOCABv1:[a-f0-9]{64}$")
PINS = {
    "source-inputs/other.tsv": "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e",
    "source-inputs/other-sources.json": "0effdd528aad9234a9cf27046848b810a23dc897d12f896a50045905636e474e",
    "structure-shortlist-qualified/summary.json": "fe291a58c30de32ebcd15bc809df2b4bb0f962584a1dd929b2bd325a82a6477f",
    "structure-shortlist-qualified/chebi-review-ids.tsv": "48ea73624726bf830006cd632691d131f93a874b95b9699c87acf6cc0597e381",
    "structure-shortlist-qualified/source-assessments.tsv": "b92f5a6595d25fdcbf9997066bc236ad8dc2b190bcd68f23f09450fcef67cf9f",
    "coverage/summary.json": ROOT_PINS["coverage"],
    "intake/summary.json": ROOT_PINS["intake"],
    "defined-substrate-canary/applied.json": "6b324cb4b3ae52da40e1c38d8bef6a46d803ef7115473b7df823fc1884a95c23",
    "defined-substrate-batch/applied.json": "69159b4e73a0bdf3334c70e8df71a940cc0c28c5b51c5d6aab256f5d9694f211",
    "second-cohort/native-canary-applied.json": "1b50132077abe61a1dac43e356d73d5b134a3eba6b1bef5d45393844f3bd6c65",
    "second-cohort/native-remaining-applied.json": "3dac24ce299cabdc19c7b70a6d6c0d8d132f51bc57f84ffedec77a89705bdf9c",
    "mediadive-32/final-dispositions.json": "e6c21bee56e6fc221db776d073f8fc08b09afa85f7978c243f32ecfb0ff35369",
    "mediadive-32/two-native-readback.json": "2e6a9fa408eb15ebe8c78a633484cc39960ac4a21f9fd5da1fdde6b17548b75d",
}
COLS = (
    "source_id",
    "chebi_id",
    "role",
    "shortlisted",
    "action",
    "reason",
    "preferred_name",
    "formula",
    "charge",
    "inchikey",
    "cas_ids",
    "owner_id",
    "owner_record_sha256",
    "possible_owner_ids",
    "source_evidence_sha256",
    "identity_evidence_sha256",
)
CHEM_CONTEXT = re.compile(
    r"\b(?:organism|strain|serotype|pathogen|fungal|bacterial|bacterium|virion|virus|spores?|enzyme from|produced by|biosynthesis|organism-specific|reaction of|formulation)\b",
    re.I,
)


def need(test, why):
    if not test:
        raise ValueError(why)


def obj(path):
    return json.loads(path.read_bytes())


def keyed(path, source):
    rows = [r for r in read_tsv(path) if r["producer"] == source]
    d = {r["source_id"]: r for r in rows}
    need(len(d) == len(rows) == 15555, "Incomplete or repeated original source key")
    return d


def norm_cas(value):
    if not re.fullmatch(r"\d{2,7}-\d{2}-\d", value):
        return False
    v = value.replace("-", "")
    return sum(i * int(c) for i, c in enumerate(v[-2::-1], 1)) % 10 == int(v[-1])


def numeric(key):
    return (0, int(key.split(":")[1])) if CHEBI_ID.fullmatch(key) else (1, key)


def authority(run):
    for field, pin in PINS.items():
        digest(run / field, pin)
    key = "source-inputs/other.tsv"
    sources = keyed(run / key, "Rhea")
    roles = obj(run / "source-inputs/other-sources.json")["producers"]["rhea_mappings"]
    need(
        roles["explicit_predicate_counts"] == {"biolink:has_input": 92281}
        and roles["censused_distinct_role_endpoints"] == 15555,
        "Typed source extent differs",
    )
    prior = keyed(run / "structure-shortlist-qualified/source-assessments.tsv", "Rhea")
    shortlist = {
        r["chebi_id"]: r["evidence_sha256"]
        for r in read_tsv(run / "structure-shortlist-qualified/chebi-review-ids.tsv")
        if r["evidence_class"] == COHORT
    }
    need(len(shortlist) == 5685 and set(shortlist) <= sources.keys(), "Shortlist not complete")
    scopes = {}
    extra = {}
    for prefix, member, gate in (
        ("coverage", "material-coverage.tsv", "material_coverage_sha256"),
        ("intake", "owner-intake.tsv", "intake_sha256"),
    ):
        summary = obj(run / prefix / "summary.json")
        extra[prefix + "/" + member] = digest(run / prefix / member, summary[gate])
        scopes[prefix] = keyed(run / prefix / member, "Rhea")
    need(all(set(sources) == set(t) for t in (prior, *scopes.values())), "Key equality failed")
    for s, row in sources.items():
        need(row["role"] == ROLE, "Unexpected role")
        raw = compact([(ROLE, s, row["label"], row["target_id"])])
        need(sha(raw.encode()) == prior[s]["evidence_sha256"], "Original Rhea source proof differs")
        if CHEBI_ID.fullmatch(s):
            need(s == row["target_id"], "Non-identical chemical target")
        else:
            need(
                OPAQUE.fullmatch(s) and not (row["label"] or row["target_id"]),
                "Non-administrative unknown material key",
            )
    return sources, prior, shortlist, scopes, extra


def build(a):
    RDLogger.DisableLog("rdApp.*")
    all_sources, prior, shortlist, scopes, extra = authority(a.run)
    digest(a.chebi, CHEBI)
    decisions_digest = obj(a.run / "coverage/summary.json")["inputs_sha256"]["sssom_decisions"]
    digest(a.decisions, decisions_digest)
    need(re.fullmatch("[0-9a-f]{40}", a.revision), "Revision must be immutable")
    need(
        git(a.repo, "rev-parse", a.revision + "^{commit}").decode().strip() == a.revision,
        "Missing native revision",
    )
    import subprocess

    need(
        subprocess.run(
            ["git", "-C", str(a.repo), "merge-base", "--is-ancestor", REGISTERED_73, a.revision]
        ).returncode
        == 0,
        "Native selected revision omits 73-owner integration",
    )
    owners, index, direct, registry_hash = native_index(a.repo, a.revision, a.registry_count)
    recent = {}
    for rel in (
        "defined-substrate-batch/applied.json",
        "second-cohort/native-canary-applied.json",
        "second-cohort/native-remaining-applied.json",
    ):
        recent.update(obj(a.run / rel)["new_owners"])
    recent["MIM:0003369"] = "CHEBI:30860"
    need(
        len(recent) == 73
        and all(i in owners and owners[i]["native_id"] == t for i, t in recent.items()),
        "Real 73 owner assignments differ",
    )
    # The two separately reviewed DSMZ records are already permanent on this successor.
    dsmz_readback = obj(a.run / "mediadive-32/two-native-readback.json")
    need(
        a.revision == "2d542a71e0fd34309c1345ac48e134a20f0b177e"
        and a.registry_count == 3443
        and registry_hash == dsmz_readback["registry_sha256"],
        "Final DSMZ owner lineage differs",
    )
    need(
        all(
            owners[r["mim_id"]]["record_sha256"] == r["owner_sha256"]
            and owners[r["mim_id"]]["native_id"] == r["native_identifier"]
            for r in dsmz_readback["owners"].values()
        ),
        "DSMZ owner readback differs",
    )
    dsmz = obj(a.run / "mediadive-32/final-dispositions.json")["cases"]
    pending_terms = {r["external_id_suggestion"] for r in dsmz if r["external_id_suggestion"]}
    pending_names = {
        norm(r["source_label"]) for r in dsmz if r["decision"].startswith("propose_new")
    }
    need(pending_terms == {"CHEBI:27407"} and len(pending_names) == 2, "DSMZ reservations differ")
    approved_exact = defaultdict(set)
    current_rejects = defaultdict(set)
    for r in read_tsv(a.decisions):
        if r["disposition"] == "WITHHOLD":
            current_rejects[ref(r["object_id"])].add(r["subject_id"])
        elif r["disposition"] == "SUPPORTED" and r["predicate_id"] == "skos:exactMatch":
            approved_exact[ref(r["object_id"])].add(r["subject_id"])
    ids = {s for s in all_sources if CHEBI_ID.fullmatch(s)}
    selected = set(all_sources) if not a.one else {a.one}
    need(selected <= all_sources.keys(), "Canary not a genuine Rhea source")
    current = ids & selected
    # Cohort-wide reference comparison is required even for a single original-position canary.
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?immutable=1&mode=ro", uri=True) as db:
        meta = annotations(db, ids)
        accepted, _ = chemistry(db, current)
        collisions = structural_collisions(db, meta, accepted) if accepted else {}
        labels = defaultdict(set)
        group_refs = defaultdict(set)
        for cid in ids:
            r = meta[cid]
            for n in r["rdfs:label"] | r["oio:hasExactSynonym"]:
                labels[norm(n)].add(cid)
            for rr in r["oio:hasAlternativeId"] | r["oio:hasDbXref"]:
                group_refs[ref(rr)].add(cid)
        selected_cas = {v for v in group_refs if norm_cas(v)}
        for ontology_id, handle in db.execute(
            "SELECT subject,value FROM statements WHERE predicate='oio:hasDbXref' AND value LIKE 'cas:%'"
        ):
            if ref(handle) in selected_cas:
                group_refs[ref(handle)].add(ontology_id)
        props = defaultdict(lambda: defaultdict(set))
        pick = sorted(current)
        for start in range(0, len(pick), 350):
            group = pick[start : start + 350]
            q = (
                "SELECT subject,predicate,value FROM statements WHERE subject IN ("
                + ",".join("?" for _ in group)
                + ") AND predicate IN ('chemrof:generalized_empirical_formula','chemrof:charge') AND value IS NOT NULL"
            )
            for term, p, val in db.execute(q, group):
                props[term][p].add(val)
    relevant = {
        ref(v)
        for c in current
        for v in (
            {c}
            | meta[c]["oio:hasAlternativeId"]
            | meta[c]["oio:hasDbXref"]
            | meta[c]["chemrof:inchi_key_string"]
        )
    }
    prior_names = {
        norm(v)
        for cid in current
        for v in meta[cid]["rdfs:label"] | meta[cid]["oio:hasExactSynonym"]
    }
    marks, old_rejects, historic_names, archive = historical_tokens(
        a.repo, (PUBLIC, PENDING, REGISTERED_73, a.revision), relevant, prior_names
    )
    rows = []
    for sid in sorted(selected, key=numeric):
        scalar = all_sources[sid]
        originally = prior[sid]
        state = originally["status"]
        coverage = scopes["coverage"][sid]
        intake = scopes["intake"][sid]
        row = dict.fromkeys(COLS, "")
        row.update(
            source_id=sid,
            role=ROLE,
            shortlisted="true" if sid in shortlist else "false",
            cas_ids="[]",
            possible_owner_ids="[]",
            source_evidence_sha256=originally["evidence_sha256"],
        )
        row.update(action="UNRESOLVED", reason=state)
        evidence = {
            "source_sha256": originally["evidence_sha256"],
            "shortlist_sha256": shortlist.get(sid),
            "previous": state,
        }
        if sid in ids:
            r = meta[sid]
            row["chebi_id"] = sid
            label = next(iter(r["rdfs:label"])) if len(r["rdfs:label"]) == 1 else ""
            label_ok = bool(label and safe_name(label) and not CHEM_CONTEXT.search(label))
            cs = {
                v.lower().removeprefix("cas:")
                for v in r["oio:hasDbXref"]
                if v.lower().startswith("cas:")
            }
            handles = {ref(v) for v in ({sid} | r["oio:hasAlternativeId"] | r["oio:hasDbXref"])}
            words = {norm(v) for v in (r["rdfs:label"] | r["oio:hasExactSynonym"])}
            structures = r["chemrof:inchi_key_string"] | r["chemrof:inchi_string"]
            existing = set().union(
                *(index["ref", v] for v in handles),
                *(index["name", v] for v in words),
                *(historic_names[v] for v in words),
                *(index["structure", v] for v in structures),
                *(approved_exact[v] for v in handles),
                json.loads(intake["published_candidates"]),
                json.loads(intake["pending_owner_leads"]),
            )
            definite = direct[sid] | approved_exact[ref(sid)]
            withheld = set().union(
                *(current_rejects[h] for h in handles), json.loads(coverage["withheld_mim_ids"])
            )
            neg = any(old_rejects[h] for h in handles)
            original_heard = {
                h for h in (handles | {ref(k) for k in r["chemrof:inchi_key_string"]}) if marks[h]
            }
            blobs = sorted(set().union(*(marks[k] for k in original_heard)))
            possible = sorted(existing)
            row["possible_owner_ids"] = compact(possible)
            evidence.update(
                related_ids=possible,
                withheld_ids=sorted(withheld),
                historical_matches_sha256=sha(compact(blobs).encode()),
                historical_count=len(blobs),
            )
            conflict = {v for h in handles for v in group_refs[h] - {sid}}
            primary_shared = labels[norm(label)] - {sid} if label else set()
            same = set(collisions.get(sid, ()))
            reason = ""
            if label_ok:
                row["preferred_name"] = label
            if sid not in accepted or not label_ok:
                reason = "missing_or_unsafe_defined_identity"
            else:
                formulas = props[sid]["chemrof:generalized_empirical_formula"]
                charges = props[sid]["chemrof:charge"]
                if len(formulas) != 1 or len(charges) != 1:
                    reason = "missing_unique_formula_or_charge"
                else:
                    formula = next(iter(formulas))
                    charge = next(iter(charges))
                    key = next(iter(r["chemrof:inchi_key_string"]))
                    row.update(
                        formula=formula, charge=charge, inchikey=key, cas_ids=compact(sorted(cs))
                    )
                    reason = fixed_form(r)
                    if not reason:
                        mol = Chem.MolFromInchi(next(iter(r["chemrof:inchi_string"])))
                        if (
                            mol is None
                            or Chem.MolToInchiKey(mol) != key
                            or str(Chem.GetFormalCharge(mol)) != charge
                            or re.sub(r"[+-]\d*$", "", rdMolDescriptors.CalcMolFormula(mol))
                            != formula
                        ):
                            reason = "authority_structure_formula_or_charge_disagreement"
                        elif any(
                            atom.GetNumRadicalElectrons() or not atom.GetAtomicNum()
                            for atom in mol.GetAtoms()
                        ):
                            reason = "open_shell_or_placeholder_requires_review"
                    if not reason and (len(cs) > 1 or any(not norm_cas(v) for v in cs)):
                        reason = "multiple_or_invalid_cas_requires_review"
            digest_fields = (
                sid,
                row["preferred_name"],
                row["formula"],
                row["charge"],
                row["inchikey"],
                row["cas_ids"],
            )
            evidence.update(
                identity_digest=sha(compact(digest_fields).encode()),
                foreign_ref_count=len(conflict),
                shared_preferred_name_count=len(primary_shared),
                identical_structure_count=len(same),
            )
            if withheld or neg or coverage["source_decision"] == "withheld":
                row.update(action="HOLD", reason="documented_prior_identifier_or_source_hold")
            elif len(existing) > 1 or len(definite) > 1:
                row.update(action="HOLD", reason="competing_existing_owner_evidence")
            elif (sid in pending_terms or words & pending_names) and definite != existing:
                row.update(action="HOLD", reason="source_specific_dsmz_owner_reconciliation")
            elif same or conflict or primary_shared:
                row.update(action="HOLD", reason="duplicate_structure_name_or_secondary_authority")
            elif scalar["label"] != row["preferred_name"]:
                row.update(
                    action="HOLD",
                    reason="source_and_current_authority_names_require_reconciliation",
                )
            elif reason:
                row.update(action="HOLD", reason=reason)
            elif definite and definite == existing and next(iter(definite)) in owners:
                owner = next(iter(definite))
                if owners[owner]["current_exact_ontology_id"] != sid:
                    row.update(
                        action="HOLD",
                        reason="historical_owner_lacks_current_exact_ontology_mapping",
                    )
                else:
                    row.update(
                        action="ALREADY_CLASSED"
                        if "BIOCHEMICAL_REACTION_SUBSTRATE" in owners[owner]["inventory_categories"]
                        else "EXISTING_OWNER",
                        reason="unique_exact_native_owner",
                        owner_id=owner,
                        owner_record_sha256=owners[owner]["record_sha256"],
                    )
            elif existing:
                row.update(action="HOLD", reason="existing_owner_requires_identity_reconciliation")
            elif sid not in shortlist:
                row.update(action="HOLD", reason=state)
            elif blobs:
                row.update(action="HOLD", reason="prior_identifier_occurs_in_native_history")
            else:
                row.update(
                    action="NEW_DISTINCT",
                    reason="typed_source_and_distinct_current_chemical_identity",
                )
            if row["action"] in {"NEW_DISTINCT", "EXISTING_OWNER", "ALREADY_CLASSED"}:
                need(
                    row["preferred_name"] == scalar["label"] and row["inchikey"] and row["formula"],
                    "Positive native material lost original identity",
                )
        row["identity_evidence_sha256"] = sha(compact(evidence).encode())
        rows.append(row)
    a.out.mkdir(parents=True, exist_ok=False)
    out = a.out / "manifest.tsv"
    with out.open("x", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLS, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    need(list(read_tsv(out)) == rows, "Manifest readback failed")
    if a.canary:
        witness = list(read_tsv(a.canary / "manifest.tsv"))
        need(len(witness) == 1 and witness[0] in rows, "Exact canary row not reproduced")
    profile = {
        "scope": "Rhea biochemical reaction-input substrate vocabulary; no culture/medium-use claims, reactions, observations or structures.",
        "version": 1,
        "selected_native_revision": a.revision,
        "active_owners": len(owners),
        "native_registry_sha256": registry_hash,
        "earlier_public_revision": PUBLIC,
        "earlier_pending_revision": PENDING,
        "new_73_revision": REGISTERED_73,
        "checked_new_73": len(recent),
        "checked_additional_dsmz_owners": 2,
        "original_input_keys": len(all_sources),
        "original_chebi_keys": len(ids),
        "original_opaque_keys": len(all_sources) - len(ids),
        "frozen_reaction_only_shortlist": len(shortlist),
        "outrows": len(rows),
        "actions": dict(Counter(r["action"] for r in rows)),
        "shortlisted_actions": dict(
            Counter(r["action"] for r in rows if r["shortlisted"] == "true")
        ),
        "reasons": dict(Counter(r["reason"] for r in rows)),
        "manifest_sha256": sha(out.read_bytes()),
        "input_sha256": {
            **PINS,
            **extra,
            "current_chemical_ontology": CHEBI,
            "december_external_dispositions": decisions_digest,
        },
        "history": archive,
        "rdkit": rdBase.rdkitVersion,
    }
    (a.out / "summary.json").write_text(json.dumps(profile, sort_keys=True, indent=2) + "\n")
    print(
        compact(
            {
                k: profile[k]
                for k in ("outrows", "actions", "shortlisted_actions", "manifest_sha256")
            }
        )
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("run", "repo", "decisions", "chebi", "out"):
        p.add_argument("--" + field, type=Path, required=True)
    p.add_argument("--revision", required=True)
    p.add_argument("--registry-count", type=int, required=True)
    p.add_argument("--one")
    p.add_argument("--canary", type=Path)
    build(p.parse_args())
