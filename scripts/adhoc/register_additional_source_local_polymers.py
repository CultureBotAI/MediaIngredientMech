"""Register three reviewed original, externally unmapped Rhea polymers, December 2026.

Read independently checked original roles, names, polymerization indices, whole-class
evidence and an immutable owner donor. Validate the counts and exact prior files on readback.
"""

import argparse
import json
import sqlite3
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import register_unmapped_rhea_polymer as local
from verify_reviewed_substrate_additions import load, parse

native = local.native
intake = local.intake
check = native.require
REPORT = Path("reports/rhea_additional_source_local_materials_20261208")
SLICE = "f46c11f8c9bdecd97dbbf2385eeb64db3ed033c135cdfd09a40679f08b87ec69"
CANARY = "rheav:Compound_9828"
ACCESSIONS = {CANARY, "rheav:Compound_11986", "rheav:Compound_20578"}


def subset(args, profile):
    check(
        native.file_sha(args.review) == profile["review_sha256"]
        and native.file_sha(args.names) == local.NAMES
        and native.file_sha(args.indices) == SLICE
        and native.file_sha(args.materials) == intake.MATERIALS
        and native.file_sha(args.chebi) == intake.CHEBI,
        "unqualified original local material inputs",
    )
    docket = json.loads(args.review.read_bytes())
    check(
        docket["donor"] == profile["donor"]
        and docket["registry_sha256"] == profile["registry_sha256"]
        and docket["original_population"] == 2247
        and docket["no_exact_external_rows"],
        "unrelated source-local adjudication",
    )
    rows = {r["row"]["whole_material_id"]: r for r in docket["positive_materials"]}
    check(
        set(rows) == ACCESSIONS and len(rows) == len(docket["positive_materials"]),
        "unexpected positive scope",
    )
    keys = {e["row"]["source_id"] for e in rows.values()}
    names = {
        r["source_key"]: r
        for r in json.loads(args.names.read_bytes())["cases"]
        if r["source_key"] in keys
    }
    indices = {
        r["source_id"]: r
        for r in json.loads(args.indices.read_bytes())["cases"]
        if r["source_id"] in keys
    }
    original = defaultdict(list)
    for r in intake.previous.tsv(args.materials.read_bytes()):
        if r["producer"] == "Rhea" and r["source_id"] in keys:
            original[r["source_id"]].append((r["role"], r["source_id"], r["label"], r["target_id"]))
    chosen = {}
    with sqlite3.connect(args.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for acc, e in rows.items():
            if args.phase == "canary" and acc != CANARY:
                continue
            r = e["row"]
            key = r["source_id"]
            name = r["safe_material_label"]
            identity = e["row_sha256"]
            idx = indices[key]
            n = names[key]
            check(
                intake.digest_json(r) == identity
                and r["disposition"] == "PROPOSE_SOURCE_LOCAL_UNMAPPED"
                and key == "KGMVOCABv1:" + native.sha(("rhea_mappings\0endpoint\0" + acc).encode())
                and original[key] == [("reaction_input", key, "", "")]
                and intake.digest_json(original[key]) == r["original_role_sha256"]
                and r["role"] == "reaction_input",
                "unrecognized whole-source chemical role",
            )
            check(
                n["whole_source_id"] == idx["whole_material_id"] == acc
                and n["name_sha256"]
                == r["original_name_sha256"]
                == idx["source_name_sha256"]
                == native.sha(name.encode())
                and idx["original_namesake_count"] == r["original_namesake_count"] == 1
                and idx["index"] == r["polymer_index"] == "n"
                and idx["index_sha256"] == native.sha(b"n"),
                "original name or variable degree differs",
            )
            proof = r["source_local_class_proof"]
            check(
                not any(
                    r[f]
                    for f in (
                        "external_exact_mappings",
                        "existing_or_historical_owner_candidates",
                        "existing_or_pending_accessioned_source",
                        "explicit_prior_withhold_count",
                        "prior_reference_count",
                    )
                )
                and not any(
                    proof[f]
                    for f in (
                        "current_and_historical_owner_hits",
                        "explicit_prior_withhold",
                        "external_exact_mappings",
                        "fixed_chain_length",
                        "fixed_formula",
                    )
                )
                and r["active_explicit_definition"]
                and r["original_material_relationship_counts"] == {"rheav:underlyingChebi": 1},
                "review requires a hold",
            )
            for field, digest_key in (
                ("independent_whole_name_term", "whole_def_sha256"),
                ("typed_underlying_class", "underlying_def_sha256"),
            ):
                definitions = intake.base.authority(db, proof[field]).get("IAO:0000115", set())
                check(
                    len(definitions) == 1
                    and native.sha(next(iter(definitions)).encode()) == proof[digest_key],
                    "historical chemical scope changed",
                )
            chosen[key] = {
                "chebi_id": None,
                "source_material_id": acc,
                "label": name,
                "name_sha256": r["original_name_sha256"],
                "source_evidence_sha256": r["original_role_sha256"],
                "identity_evidence_sha256": identity,
            }
    return chosen


def verify(args, profile, rows):
    from mediaingredientmech.stable_ids import load_registry, validate_records
    from mediaingredientmech.validation.write_validated import validate_ingredient

    def before(path):
        return native.git("show", f"{profile['donor']}:{path}")

    phases = ["canary"] if args.phase == "canary" else ["canary", "full"]
    check(len(args.applied) == len(phases), "missing native admissions")
    selected = {}
    for phase, path in zip(phases, args.applied, strict=True):
        stage = json.loads(path.read_bytes())
        check(
            stage["phase"] == phase
            and stage["state"] == "dependent_native_draft"
            and stage["manifest_sha256"] == profile["review_sha256"]
            and stage["source_binding_edges"] == 0
            and not stage["writer_holds"]
            and not (set(selected) & stage["members"].keys()),
            "incorrect source-local stage",
        )
        selected.update(stage["members"])
    check(set(selected) == set(rows), "wrong native member set")
    allowners = native.read_owners()
    validate_records(load_registry(native.ROOT), allowners)
    registry = (native.ROOT / native.REGISTRY_PATH).read_bytes()
    old = before(native.REGISTRY_PATH)
    check(registry.startswith(old), "earlier allocation changed")
    added = parse(old.splitlines(keepends=True)[0] + registry[len(old) :])
    found = {r["mim_id"] for r in added}
    check(
        len(added) == len(found) == len(selected)
        and found == {r["mim_id"] for r in selected.values()}
        and len(allowners) == len(registry.splitlines()) - 1,
        "wrong native registry mutation",
    )
    result = {}
    extras = {}
    for key, m in selected.items():
        row = rows[key]
        path = m["owner_path"]
        rec = allowners[path]
        proof = rec["curation_history"][-1]["inventory_category_evidence"]
        check(
            rec["mim_id"] == m["mim_id"]
            and native.file_sha(native.ROOT / path) == m["owner_sha256"]
            and rec["ingredient_type"] == m["ingredient_type"] == "CHEMICAL_CLASS"
            and rec["mapping_status"] == m["record_mapping_status"] == "UNMAPPED"
            and m["new_owner"]
            and rec["preferred_term"] == row["label"]
            and not validate_ingredient(rec)
            and m["external_target"] is None
            and m["chebi_id"] is None
            and set(rec)
            == {
                "preferred_term",
                "identifier",
                "mapping_status",
                "ingredient_type",
                "mim_id",
                "curation_history",
                "inventory_categories",
                "notes",
            },
            "native whole-material owner differs",
        )
        check(
            proof
            == {
                "category": intake.CATEGORY,
                "source": "Rhea",
                "source_role": "reaction_input",
                "source_material_id": row["source_material_id"],
                "source_evidence_sha256": row["source_evidence_sha256"],
                "identity_evidence_sha256": row["identity_evidence_sha256"],
                "original_source_key": key,
                "source_name_sha256": row["name_sha256"],
                "polymer_index": "n",
            },
            "stored source proof differs",
        )
        result[rec["mim_id"]] = {
            **m,
            "source_id": key,
            "source_evidence_sha256": row["source_evidence_sha256"],
            "identity_evidence_sha256": row["identity_evidence_sha256"],
        }
        extras[rec["mim_id"]] = rec
    for path in (native.SSSOM, native.AGGREGATE, native.LIFECYCLE_PATH):
        check(
            (native.ROOT / path).read_bytes() == before(path),
            "previous mapped material, external table or lifecycle changed",
        )
    agg = native.AGGREGATE.with_name("unmapped_ingredients.yaml")
    orig, now = load(before(agg)), load((native.ROOT / agg).read_bytes())
    check(
        orig["ingredients"] == now["ingredients"][: len(orig["ingredients"])]
        and {r["mim_id"]: r for r in now["ingredients"][len(orig["ingredients"]) :]} == extras
        and len(now["ingredients"]) == len(orig["ingredients"]) + len(extras)
        and now["unmapped_count"] == orig["unmapped_count"] + len(extras),
        "unmapped aggregate changed outside approved rows",
    )
    changed = set(
        native.git("diff", "--name-only", profile["donor"], "--", "data", "mappings")
        .decode()
        .splitlines()
    )
    check(
        {str(agg), str(native.REGISTRY_PATH)}
        <= changed
        <= ({str(agg), str(native.REGISTRY_PATH)} | {m["owner_path"] for m in selected.values()}),
        "unselected native file changed",
    )
    return {
        "baseline": profile["donor"],
        "owners": result,
        "new_owners": len(result),
        "existing_owners": 0,
        "registry_count": len(allowners),
        "registry_sha256": native.sha(registry),
        "external_assertions_added": 0,
        "source_binding_edges_added": 0,
        "canonical_sssom_sha256": native.sha(before(native.SSSOM)),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("review", "names", "indices", "materials", "chebi", "claw", "receipt"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--phase", choices=("canary", "full"), required=True)
    p.add_argument("--accept-dry-run", type=Path)
    p.add_argument("--applied", type=Path, action="append")
    a = p.parse_args()
    check(not a.receipt.exists(), "fresh receipt required")
    profile = json.loads(native.git("show", f"HEAD:{REPORT / 'review-authorities.json'}"))[a.phase]
    rows = subset(a, profile)
    if a.applied:
        report = verify(a, profile, rows)
    else:
        head = native.git("rev-parse", "HEAD").decode().strip()
        intake.check_snapshot(head, profile["baseline"])
        canary = next(k for k, r in rows.items() if r["source_material_id"] == CANARY)
        skip = set()
        if a.phase == "full":
            previous = native.git("show", f"{profile['baseline']}:{REPORT / 'canary-applied.json'}")
            check(
                native.sha(previous) == profile["canary_applied_sha256"],
                "unqualified prior polymer canary",
            )
            proc = json.loads(previous)
            check(
                set(proc["members"]) == {canary}
                and proc["canary_row_sha256"] == intake.digest_json(rows[canary]),
                "original polymer canary differs",
            )
            for path, sha in proc["draft_sha256"].items():
                check(
                    native.sha(native.git("show", f"{head}:{path}")) == sha, "prior canary changed"
                )
            skip.add(canary)
        approved = json.loads(a.accept_dry_run.read_bytes()) if a.accept_dry_run else None
        when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
        owners = native.read_owners()
        prior = dict(owners)
        plans = {}
        for key, row in sorted(rows.items()):
            if key in skip:
                continue
            path, rec = local.new_unmapped_owner(
                prior,
                when,
                row["label"],
                row["source_material_id"],
                key,
                row["source_evidence_sha256"],
                row["identity_evidence_sha256"],
                row["name_sha256"],
                profile["donor"],
            )
            check(path not in plans, "two new native files collide")
            prior[str(path)] = rec
            plans[path] = (rec, True, key)
        a.manifest_sha256 = profile["review_sha256"]
        decisions = {k: {"action": "NEW_UNMAPPED_SOURCE_CLASS"} for k in rows}
        report = intake.persist_plans(
            a,
            rows,
            head,
            when,
            approved,
            owners,
            plans,
            decisions,
            case_count=len(rows),
            canary_id=canary,
            baseline=profile["donor"],
        )
    with a.receipt.open("x") as stream:
        json.dump(report, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(report.get("state", "verified"), report["new_owners"], report["registry_count"])


if __name__ == "__main__":
    main()
