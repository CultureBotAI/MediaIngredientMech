"""Register and verify the independently identified Rhea molecular forms, December 2026.

Read the original material roles, curated form evidence and ChEBI. Allocate on the
post-polymer native lineage using its ordinary allocator, schema and transaction.
The evidence retains missing stereochemical assignments and source-only CAS leads.
"""

import argparse
import json
import re
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import register_reviewed_reaction_substrates as intake
import verify_reviewed_reaction_inventory as readback

native = intake.native
DONOR = "9d1a9887f194741fc9301f118db70e8f5914fccb"
REGISTRY = "ab5553b8796f39601d03d62f349f86e070f514fbd357981aa1a41728a4ffb06c"
CANARY = "CHEBI:10015"
REPORT = Path("reports/rhea_declared_molecules_20261208")
ORIGINAL = Path("reports/reviewed_rhea_classes_20261208/full-review")
check = native.require


def reviewed_inputs(a, profile):
    """Rejoin the original source role to the reviewed chemical form at the exact donor."""
    raw = a.review.read_bytes()
    check(native.sha(raw) == profile["review_sha256"], "molecular review differs")
    check(
        native.file_sha(a.materials) == intake.MATERIALS
        and native.file_sha(a.chebi) == intake.CHEBI,
        "original roles or ChEBI differ",
    )
    packet = json.loads(raw)
    cases = {r["source_id"]: r for r in packet["cases"]}
    check(
        len(cases) == len(packet["cases"]) == packet["count"] == profile["case_count"]
        and packet["native_owners"] == 9437
        and packet["donor"] == DONOR
        and packet["registry_sha256"] == REGISTRY
        and packet["chebi_sha256"] == intake.CHEBI
        and intake.digest_json(packet["cases"]) == packet["source_sha256"],
        "unqualified material review",
    )
    before = native.git("show", f"{DONOR}:{ORIGINAL / 'residual.tsv'}")
    check(
        native.sha(before) == packet["source_manifest_sha256"],
        "original declared-identity review differs",
    )
    original_scope = {
        r["source_id"]: r
        for r in intake.previous.tsv(before)
        if r["identity_scope"] == "source_declared_material"
        and r["action"] in {"PROPOSE_AT_DECLARED_SCOPE", "EXISTING_AT_DECLARED_SCOPE"}
    }
    check(
        set(cases) == ({CANARY} if a.phase == "canary" else set(original_scope)),
        "partial or extra terms",
    )
    raw_proofs = native.git("show", f"{DONOR}:{ORIGINAL / 'positive-proofs.jsonl'}")
    proofs = {r["source_id"]: r["proof"] for r in map(json.loads, raw_proofs.splitlines())}
    source = defaultdict(list)
    for r in intake.previous.tsv(a.materials.read_bytes()):
        if r["producer"] == "Rhea" and r["source_id"] in cases:
            source[r["source_id"]].append((r["role"], r["source_id"], r["label"], r["target_id"]))
    rows = {}
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for cid, r in cases.items():
            old, proof = original_scope[cid], proofs[cid]
            check(
                re.fullmatch(r"CHEBI:[1-9][0-9]*", cid)
                and old["whole_material_id"] == cid
                and r["role"] == "reaction_input"
                and len(source[cid]) == 1
                and source[cid][0][0] == "reaction_input"
                and source[cid][0][3] == cid
                and intake.digest_json(source[cid])
                == old["source_evidence_sha256"]
                == r["role_sha256"]
                and old["original_name_sha256"] == r["observed_name_sha256"]
                and intake.digest_json(proof)
                == old["material_proof_sha256"]
                == r["evidence_sha256"]
                and proof["chemical_ancestor"]
                and proof["received_name_matches"]
                and proof["direct_name_terms"] == [cid],
                "original source or material proof differs: " + cid,
            )
            name = r["exact_authority_name"]
            facts = intake.base.authority(db, cid)
            check(
                facts.get("rdfs:label") == {name}
                and old["preferred_name"] == name
                and facts.get("chemrof:inchi_string") == {r["original_inchi"]}
                and facts.get("chemrof:inchi_key_string") == {r["original_inchikey"]}
                and facts.get("chemrof:generalized_empirical_formula") == {r["formula"]}
                and facts.get("chemrof:charge") == {r["charge"]}
                and r["current_chemistry_confirmed_from_inchi"]
                and r["unresolved_stereoelements"] >= 0
                and not r["mutate_existing_chemical_properties"]
                and not r["additional_external_mappings"]
                and not r["other_authority_name_cas_or_structure_hits"]
                and not r["explicit_prior_identifier_hold"],
                "unresolved material form: " + cid,
            )
            mid = r["owner_id"]
            check(
                mid == old["owner_id"]
                and r["owner_sha256"] == old["owner_record_sha256"]
                and r["verified_native_handles"] == ([mid] if mid else [])
                and r["disposition"]
                == ("EXISTING_ROLE_ONLY" if mid else "PROPOSE_DECLARED_MOLECULAR_MATERIAL")
                and (mid or r["prior_independent_mentions"] == 0),
                "insufficient owner evidence: " + cid,
            )
            rows[cid] = {
                "source_id": cid,
                "chebi_id": cid,
                "preferred_name": name,
                "formula": r["formula"],
                "charge": r["charge"],
                "inchikey": r["original_inchikey"],
                "cas_ids": "[]",
                "action": "EXISTING_OWNER" if mid else "NEW_DISTINCT",
                "owner_id": mid,
                "owner_record_sha256": r["owner_sha256"],
                "possible_owner_ids": json.dumps(r["verified_native_handles"]),
                "source_evidence_sha256": r["role_sha256"],
                "identity_evidence_sha256": intake.digest_json(r),
            }
    return rows, source


def existing_holds(profile, rows):
    """Bind all incumbent dispositions to the independently checked original native fields."""
    if "incumbent_field_review_sha256" not in profile:
        check(not any(r["owner_id"] for r in rows.values()), "missing incumbent chemistry check")
        return {}
    raw = native.git("show", f"HEAD:{REPORT / 'existing-chemistry.json'}")
    check(native.sha(raw) == profile["incumbent_field_review_sha256"], "incumbent review differs")
    review = json.loads(raw)
    check(
        review["native_commit"] == DONOR
        and review["molecular_package_sha256"] == profile["review_sha256"]
        and review["frozen_ontology_sha256"] == intake.CHEBI,
        "unrelated incumbent review",
    )
    checked = {r["source_id"]: r for r in review["cases"]}
    check(
        len(checked) == len(review["cases"])
        and set(checked) == {s for s, r in rows.items() if r["owner_id"]},
        "incomplete incumbent review",
    )
    holds = {}
    for cid, case in checked.items():
        row = rows[cid]
        check(
            case["mim_id"] == row["owner_id"]
            and case["native_record_sha256"] == row["owner_record_sha256"],
            "changed incumbent",
        )
        if case["disposition"] == "HOLD_EXISTING_UPDATE":
            check(case["conflicts_or_unconfirmed_fields"], "unspecified incumbent field conflict")
            holds[cid] = {
                "owner_sha256": case["native_record_sha256"],
                "owner_id": case["mim_id"],
                "fields": case["conflicts_or_unconfirmed_fields"],
            }
        else:
            check(
                case["disposition"] == "EXISTING_CATEGORY_ONLY"
                and not case["conflicts_or_unconfirmed_fields"],
                "unqualified incumbent",
            )
    return holds


def verify(a, rows, authorities):
    """Read every individual and collection, old mapping, registry entry and frozen ChEBI endpoint."""
    phases = ["canary"] if a.phase == "canary" else ["canary", "full"]
    check(len(a.applied) == len(phases), "incomplete native readback stages")
    admitted, held = {}, {}
    for phase, path in zip(phases, a.applied, strict=True):
        proc = json.loads(path.read_bytes())
        check(
            proc["phase"] == phase
            and proc["state"] == "dependent_native_draft"
            and proc["source_binding_edges"] == 0
            and proc["manifest_sha256"] == authorities[phase]["review_sha256"]
            and not (admitted.keys() & proc["members"].keys()),
            "unrelated native stage",
        )
        admitted.update(proc["members"])
        held.update(proc["writer_holds"])
    check(
        set(admitted) == set(rows) - set(held)
        and held
        == {
            s: {"action": "WRITER_HOLD", **r}
            for s, r in existing_holds(authorities[a.phase], rows).items()
        },
        "native scope differs",
    )
    args = SimpleNamespace(repo=native.ROOT, receipt=a.applied)
    results = readback.inspect_members(args, rows, admitted, held, DONOR)
    terms = readback.validate_terms(a.ontologies, rows)
    check(not terms["absent"] and not terms["label_mismatch"], "KGM ChEBI identity differs")
    for value in results["owners"].values():
        sid = value["source_id"]
        record = native.document((native.ROOT / value["owner_path"]).read_bytes())
        value["ingredient_type"] = record.get("ingredient_type")
        value["source_evidence_sha256"] = rows[sid]["source_evidence_sha256"]
        value["identity_evidence_sha256"] = rows[sid]["identity_evidence_sha256"]
        if value["new_owner"]:
            check(
                record["ingredient_type"] == "SINGLE_INGREDIENT"
                and record["chemical_properties"] == {"molecular_formula": rows[sid]["formula"]},
                "unexpected new molecular properties",
            )
    return {"baseline": DONOR, "kgm_terms": terms, **results}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("review", "materials", "chebi", "claw", "receipt", "ontologies"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--phase", choices=("canary", "full"), required=True)
    p.add_argument("--accept-dry-run", type=Path)
    p.add_argument("--applied", type=Path, action="append")
    a = p.parse_args()
    check(not a.receipt.exists(), "fresh receipt required")
    authorities = json.loads(native.git("show", f"HEAD:{REPORT / 'review-authorities.json'}"))
    profile = authorities[a.phase]
    rows, source = reviewed_inputs(a, profile)
    if a.applied:
        result = verify(a, rows, authorities)
    else:
        head = native.git("rev-parse", "HEAD").decode().strip()
        intake.check_snapshot(head, profile["baseline"])
        skip = set()
        if a.phase == "full":
            raw = native.git("show", f"{profile['baseline']}:{REPORT / 'canary-applied.json'}")
            check(native.sha(raw) == profile["canary_applied_sha256"], "unqualified first unit")
            prior = json.loads(raw)
            check(
                set(prior["members"]) == {CANARY}
                and prior["canary_row_sha256"] == intake.digest_json(rows[CANARY])
                and prior["new_owners"] == 1,
                "original canary differs",
            )
            for path, sha in prior["draft_sha256"].items():
                check(
                    native.sha(native.git("show", f"{head}:{path}")) == sha, "saved canary changed"
                )
            skip.add(CANARY)
        approved = json.loads(a.accept_dry_run.read_bytes()) if a.accept_dry_run else None
        when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
        owners = native.read_owners()
        holds = existing_holds(profile, rows)
        plans, decisions = intake.chemistry_plan(a, rows, source, owners, when, skip | holds.keys())
        for cid, evidence in holds.items():
            check(
                cid in rows and rows[cid]["owner_record_sha256"] == evidence["owner_sha256"],
                "unqualified molecular hold",
            )
            decisions[cid] = {"action": "WRITER_HOLD", **evidence}
        check(
            {cid for cid, r in decisions.items() if r["action"] == "WRITER_HOLD"} == set(holds),
            "new owner conflicts require review",
        )
        a.manifest_sha256 = profile["review_sha256"]
        result = intake.persist_plans(
            a,
            rows,
            head,
            when,
            approved,
            owners,
            plans,
            decisions,
            case_count=len(rows),
            canary_id=CANARY,
            baseline=DONOR,
        )
    with a.receipt.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(result.get("state", "verified"), result["new_owners"], result["registry_count"])


if __name__ == "__main__":
    main()
