"""Record reviewed Rhea material classes at the scope of the complete ChEBI term, December 2026.

Inputs are the scoped review, its proof preimages, original material identities and frozen
ChEBI. The native transaction creates a permanent class record or reuses a reviewed owner.
"""

import argparse
import json
import re
import sqlite3
from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

import register_reviewed_reaction_substrates as intake

native = intake.native
DONOR = "2d52e0336ca3e81df4ce0976e78980439a8f85a7"
REGISTRY = "316f2e19d4c33ada56b268f3f4e5f573260fe07a031884b039ed6786fbb069c8"
NAMES = "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1"
CANARY = "CHEBI:4986"
ROOT = native.ROOT
REPORT = Path("reports/reviewed_rhea_classes_20261208")
ACTIONS = {"PROPOSE_AT_DECLARED_SCOPE", "EXISTING_AT_DECLARED_SCOPE"}


def load_review(args):
    """Require the separately qualified review and original source evidence at the actual donor."""
    profile = json.loads(native.git("show", f"HEAD:{REPORT / 'review-authorities.json'}"))[
        args.phase
    ]
    root = args.review
    for name, sha in profile["files"].items():
        native.require(native.file_sha(root / name) == sha, "review member changed: " + name)
    summary = json.loads((root / "summary.json").read_bytes())
    native.require(
        summary["native_donor"] == DONOR
        and summary["native_registry_sha256"] == REGISTRY
        and summary["manifest_sha256"] == profile["files"]["residual.tsv"]
        and summary["original_name_registry_sha256"] == NAMES
        and summary["first_manifest_sha256"] == intake.REVIEWED_MANIFESTS["full"],
        "unqualified class proposal donor",
    )
    native.require(
        native.file_sha(args.names) == NAMES
        and native.file_sha(args.materials) == intake.MATERIALS
        and native.file_sha(args.chebi) == intake.CHEBI,
        "original identity authority changed",
    )
    names = {r["source_key"]: r for r in json.loads(args.names.read_bytes())["cases"]}
    old = {
        r["source_id"]: r
        for r in intake.previous.tsv(
            native.git(
                "show", f"{DONOR}:reports/rhea_chemical_inventory_20261208/reviewed-materials.tsv"
            )
        )
    }
    original = defaultdict(list)
    for r in intake.previous.tsv(args.materials.read_bytes()):
        if r["producer"] == "Rhea" and r["role"] == "reaction_input":
            original[r["source_id"]].append((r["role"], r["source_id"], r["label"], r["target_id"]))
    all_rows = intake.previous.tsv((root / "residual.tsv").read_bytes())
    native.require(
        len({r["source_id"] for r in all_rows}) == len(all_rows), "duplicate class review source"
    )
    selected = {
        r["source_id"]: r
        for r in all_rows
        if r["action"] in ACTIONS and r["identity_scope"] == "chemical_class"
    }
    proof_name = profile["proof_file"]
    items = [json.loads(line) for line in (root / proof_name).read_bytes().splitlines()]
    proofs = {v["source_id"]: v["proof"] for v in items}
    native.require(
        len(proofs) == len(items) and set(selected) <= set(proofs), "incomplete class proof"
    )
    native.require(
        len(selected) == profile["class_count"]
        and CANARY in selected
        and (args.phase != "canary" or set(selected) == {CANARY}),
        "class subset differs",
    )
    for sid, r in selected.items():
        orig = names[sid]
        proof = proofs[sid]
        native.require(
            old[sid]["action"] in {"HOLD", "UNRESOLVED"}
            and re.fullmatch(r"CHEBI:[1-9][0-9]*", sid)
            and r["whole_material_id"] == orig["whole_source_id"] == sid
            and not orig["name_is_accession"],
            "incorrect original material",
        )
        native.require(
            intake.digest_json(sorted(original[sid]))
            == old[sid]["source_evidence_sha256"]
            == r["source_evidence_sha256"]
            and r["original_name_sha256"] == orig["name_sha256"]
            and proof["native_source_name"] == orig["normalized_name_sha256"],
            "original material or role changed",
        )
        native.require(
            intake.digest_json(proof) == r["material_proof_sha256"]
            and proof["chemical_ancestor"]
            and proof["known_children"] > 0
            and proof["direct_name_terms"] == [sid]
            and proof["received_name_matches"]
            and proof["definition_sha256"] == r["authority_definition_sha256"],
            "class identity proof differs",
        )
        native.require(
            not any(
                proof[k]
                for k in (
                    "first_tranche_shared_alias_count",
                    "shared_authority_aliases",
                    "other_structure_count",
                    "shared_cas_count",
                )
            ),
            "unreconciled class conflict",
        )
        r["chebi_id"] = sid
        r["identity_evidence_sha256"] = r["material_proof_sha256"]
    return profile, selected, proofs


def class_record(row):
    """An exact class-class assertion uses the authority definition and no individual compound fields."""
    source = row["source_id"]
    record = {
        "identifier": source,
        "preferred_term": row["preferred_name"],
        "ingredient_type": "CHEMICAL_CLASS",
        "mapping_status": "MAPPED",
        "ontology_mapping": {
            "ontology_id": source,
            "ontology_label": row["preferred_name"],
            "ontology_source": "CHEBI",
            "mapping_quality": "EXACT_MATCH",
            "evidence": [
                {
                    "evidence_type": "DATABASE_MATCH",
                    "evidence_source": "DATABASE",
                    "source": "Rhea chemical input identifier and ChEBI class definition",
                    "notes": "The original input denotes the complete named chemical class. ChEBI definition SHA-256 "
                    + row["authority_definition_sha256"]
                    + ".",
                }
            ],
        },
    }
    return record


def plans_for(args, selected, proofs, owners, when, holds):
    existing_keys = defaultdict(set)
    by_mid = {}
    for loc, rec in owners.items():
        mid = rec["mim_id"]
        by_mid[mid] = (Path(loc), rec)
        for term in intake.names(rec):
            existing_keys["name", term].add(mid)
        for term in (rec["identifier"], (rec.get("ontology_mapping") or {}).get("ontology_id")):
            if term:
                existing_keys["id", term].add(mid)
    plans = {}
    decisions = {}
    skip = {CANARY} if args.phase == "full" else set()
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for sid, row in selected.items():
            proof = proofs[sid]
            action = row["action"]
            decisions[sid] = {"action": action}
            if sid in skip:
                continue
            facts = intake.base.authority(db, sid)
            definitions = facts.get("IAO:0000115", set())
            native.require(
                facts.get("rdfs:label") == {row["preferred_name"]}
                and len(definitions) == 1
                and native.sha(next(iter(definitions)).encode())
                == row["authority_definition_sha256"],
                "definition/label changed: " + sid,
            )
            names = {
                intake.base.normalized(x)
                for x in {row["preferred_name"], *facts.get("oio:hasExactSynonym", set())}
            }
            ids = {sid, *facts.get("oio:hasAlternativeId", set())}
            competing = set().union(
                *(existing_keys["name", v] for v in names), *(existing_keys["id", v] for v in ids)
            )
            if action == "PROPOSE_AT_DECLARED_SCOPE":
                native.require(
                    not competing
                    and not proof["native_owners"]
                    and not proof["old_reference_count"]
                    and not row["owner_id"],
                    "existing chemical owner or archived ambiguity for " + sid,
                )
                rec = class_record(row)
                cap = intake.owner_filename(row["preferred_name"], sid)
                dest = Path("data/ingredients/mapped") / (cap + ".yaml")
                native.require(
                    not (ROOT / dest).exists() and dest not in plans,
                    "native class filename already present",
                )
                new = True
            else:
                mid = row["owner_id"]
                dest, previous = by_mid[mid]
                native.require(
                    competing == {mid}
                    and proof["native_owners"] == [mid]
                    and proof["physical_exact_owner"]
                    and native.file_sha(ROOT / dest) == row["owner_record_sha256"]
                    and previous.get("ontology_mapping", {}).get("ontology_id") == sid,
                    "prior native class owner differs",
                )
                if sid in holds:
                    evidence = holds[sid]
                    native.require(
                        evidence["owner_id"] == mid
                        and evidence["owner_record_sha256"] == row["owner_record_sha256"]
                        and previous.get("chemical_properties"),
                        "held prior record changed",
                    )
                    decisions[sid] = {"action": "WRITER_HOLD", **evidence}
                    continue
                native.require(
                    not previous.get("chemical_properties")
                    and not previous.get("components")
                    and previous.get("ingredient_type")
                    in {None, "CHEMICAL_CLASS", "SINGLE_INGREDIENT"},
                    "existing owner needs a separate granularity review",
                )
                rec = deepcopy(previous)
                rec["ingredient_type"] = "CHEMICAL_CLASS"
                new = False
            intake.append_category(rec, row, when)
            rec["curation_history"][-1]["changes"] += (
                " The source identifies the complete ChEBI class. Definition SHA-256 "
                + row["authority_definition_sha256"]
                + "."
            )
            plans[dest] = (rec, new, sid)
    return plans, decisions


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("materials", "names", "review", "chebi", "claw", "receipt"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--phase", choices=("canary", "full"), required=True)
    p.add_argument("--accept-dry-run", type=Path)
    a = p.parse_args()
    native.require(not a.receipt.exists(), "Fresh receipt required")
    profile, rows, proofs = load_review(a)
    head = native.git("rev-parse", "HEAD").decode().strip()
    # Each stage authorizes precisely the previously checked native tree and original canary.
    intake.check_snapshot(head, profile["baseline"])
    if a.phase == "full":
        raw = native.git("show", f"{profile['baseline']}:{REPORT / 'canary-applied.json'}")
        native.require(
            native.sha(raw) == profile["canary_applied_sha256"], "class canary receipt changed"
        )
        prior = json.loads(raw)
        native.require(
            prior["canary_row_sha256"] == intake.digest_json(rows[CANARY])
            and set(prior["members"]) == {CANARY},
            "class canary differs in full review",
        )
        for path, sha in prior["draft_sha256"].items():
            native.require(
                native.sha(native.git("show", f"{head}:{path}")) == sha,
                "original class canary output changed",
            )
    a.manifest_sha256 = profile["files"]["residual.tsv"]
    approved = json.loads(a.accept_dry_run.read_bytes()) if a.accept_dry_run else None
    when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
    owners = native.read_owners()
    hold_bounds = profile.get("existing_holds", {})
    native.require(set(hold_bounds) <= set(rows), "unrecognized held class")
    plans, decisions = plans_for(a, rows, proofs, owners, when, hold_bounds)
    native.require(
        {s for s, v in decisions.items() if v["action"] == "WRITER_HOLD"} == set(hold_bounds),
        "held class coverage differs",
    )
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
    print(result["state"], result["new_owners"], result["registry_count"])


if __name__ == "__main__":
    main()
