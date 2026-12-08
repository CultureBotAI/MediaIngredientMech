"""Verify physically registered chemical classes against their original review and native donor, December 2026."""

import argparse
import csv
import json
import subprocess
from pathlib import Path

import register_reviewed_chemical_classes as register
import verify_reviewed_reaction_inventory as checkfiles
from verify_reviewed_substrate_additions import check, digest, load, parse

native = register.native


def readback(repo, review, receipts, phase, transforms):
    from mediaingredientmech.stable_ids import load_registry, validate_records
    from mediaingredientmech.validation.write_validated import validate_ingredient

    def original(path):
        return subprocess.check_output(["git", "show", f"{register.DONOR}:{path}"], cwd=repo)

    profile = json.loads((repo / register.REPORT / "review-authorities.json").read_bytes())[phase]
    for name, pin in profile["files"].items():
        check(digest((review / name).read_bytes()) == pin, "review checksum differs")
    with (review / "residual.tsv").open(newline="") as stream:
        rows = {
            r["source_id"]: r
            for r in csv.DictReader(stream, delimiter="\t")
            if r["identity_scope"] == "chemical_class" and r["action"] in register.ACTIONS
        }
    check(len(rows) == profile["class_count"], "wrong number of chemical classes")
    selected = {}
    actual_holds = {}
    summaries = []
    for path in receipts:
        data = json.loads(path.read_bytes())
        check(
            data["state"] == "dependent_native_draft"
            and data["source_binding_edges"] == 0
            and not (selected.keys() & data["members"].keys()),
            "inadmissible or duplicate stage",
        )
        expected = json.loads((repo / register.REPORT / "review-authorities.json").read_bytes())[
            data["phase"]
        ]
        check(
            data["manifest_sha256"] == expected["files"]["residual.tsv"],
            "unexpected authority at native write",
        )
        summaries.append({"phase": data["phase"], "sha256": digest(path.read_bytes())})
        selected.update(data["members"])
        actual_holds.update(data["writer_holds"])
    held = profile.get("existing_holds", {})
    check(
        set(held) == set(actual_holds)
        and all(actual_holds[s] == {"action": "WRITER_HOLD", **r} for s, r in held.items()),
        "actual and individually reviewed holds differ",
    )
    for sid, bound in held.items():
        check(
            rows[sid]["action"] == "EXISTING_AT_DECLARED_SCOPE"
            and rows[sid]["owner_id"] == bound["owner_id"]
            and rows[sid]["owner_record_sha256"] == bound["owner_record_sha256"],
            "held record changed",
        )
    check(
        selected.keys() == rows.keys() - held.keys()
        and [r["phase"] for r in summaries]
        == (["canary"] if phase == "canary" else ["canary", "full"]),
        "incomplete admitted classes",
    )
    ids = {m["mim_id"] for m in selected.values()}
    check(len(ids) == len(selected), "shared native class owner")
    new = {m["mim_id"]: s for s, m in selected.items() if m["new_owner"]}
    ledger, life = native.REGISTRY_PATH, native.LIFECYCLE_PATH
    oldledger = original(ledger)
    current = (repo / ledger).read_bytes()
    check(
        current.startswith(oldledger) and original(life) == (repo / life).read_bytes(),
        "old native registry changed",
    )
    append = parse(oldledger.splitlines(keepends=True)[0] + current[len(oldledger) :])
    check(
        len(append) == len(new) and {x["mim_id"] for x in append} == new.keys(), "incorrect mints"
    )
    oldcanonical = parse(original(native.SSSOM))
    canonical = parse((repo / native.SSSOM).read_bytes())
    extra = canonical[len(oldcanonical) :]
    check(
        oldcanonical == canonical[: len(oldcanonical)]
        and len(extra) == len(new)
        and {v["subject_id"]: v["object_id"] for v in extra} == new
        and all(
            v["predicate_id"] == "skos:exactMatch" and "class" in v["validation_method"]
            for v in extra
        ),
        "class SSSOM statements differ",
    )
    result = {}
    full = {}
    selected_aggregates = {}
    for group in ("mapped", "unmapped"):
        agg = native.AGGREGATE.with_name(group + "_ingredients.yaml")
        old, now = (
            load(original(agg))["ingredients"],
            load((repo / agg).read_bytes())["ingredients"],
        )
        check(
            len(now) == len(old) + (len(new) if group == "mapped" else 0),
            "incorrect aggregate membership",
        )
        for prev, rec in zip(old, now[: len(old)], strict=True):
            check(
                prev["mim_id"] == rec["mim_id"] and (prev == rec or rec["mim_id"] in ids),
                "unselected prior collection changed",
            )
        for rec in now:
            if rec["mim_id"] in ids:
                selected_aggregates[rec["mim_id"]] = rec
        for path in (repo / "data/ingredients" / group).glob("*.yaml"):
            full[path.relative_to(repo).as_posix()] = load(path.read_bytes())
    validate_records(load_registry(repo), full)
    tree = subprocess.check_output(
        [
            "git",
            "ls-tree",
            "-rz",
            register.DONOR,
            "--",
            "data/ingredients/mapped",
            "data/ingredients/unmapped",
        ],
        cwd=repo,
    )
    prior = {}
    for line in tree.rstrip(b"\0").split(b"\0"):
        metadata, key = line.decode().split("\t", 1)
        k = Path(key)
        if k.suffix == ".yaml" and k.parent.name in {"mapped", "unmapped"}:
            prior[key] = metadata.split()[2]
    alg = subprocess.check_output(
        ["git", "rev-parse", "--show-object-format"], cwd=repo, text=True
    ).strip()
    checkfiles.verify_owner_files(
        prior,
        {p: repo / p for p in full},
        {m["owner_path"] for m in selected.values()},
        {m["owner_path"] for m in selected.values() if m["new_owner"]},
        alg,
    )
    for sid, m in selected.items():
        row = rows[sid]
        path = m["owner_path"]
        rec = full[path]
        mid = m["mim_id"]
        check(
            m["ingredient_type"] == rec["ingredient_type"] == "CHEMICAL_CLASS"
            and rec["mim_id"] == mid
            and digest((repo / path).read_bytes()) == m["owner_sha256"]
            and m["record_mapping_status"] == rec["mapping_status"],
            "class declaration/digest differs",
        )
        check(
            {k: v for k, v in rec.items() if k not in native.PER_RECORD_AUTHORED_FIELDS}
            == selected_aggregates[mid]
            and not validate_ingredient(rec),
            "individual/collection/schema disagreement",
        )
        check(
            not rec.get("chemical_properties")
            and not rec.get("components")
            and rec["ontology_mapping"]["ontology_id"] == sid
            and rec["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH",
            "concrete molecule fields or wrong class target",
        )
        event = rec["curation_history"][-1]
        expected = {
            "category": register.intake.CATEGORY,
            "source": "Rhea",
            "source_role": "reaction_input",
            "source_material_id": sid,
            "source_evidence_sha256": row["source_evidence_sha256"],
            "identity_evidence_sha256": row["material_proof_sha256"],
        }
        check(
            event["inventory_category_evidence"] == expected
            and row["authority_definition_sha256"] in event["changes"],
            "incorrect source or class evidence",
        )
        if m["new_owner"]:
            check(
                row["action"] == "PROPOSE_AT_DECLARED_SCOPE"
                and rec["identifier"] == sid
                and not rec.get("occurrence_statistics")
                and len(rec["curation_history"]) == 1,
                "unproven new class",
            )
        else:
            previous = load(original(path))
            check(
                mid == row["owner_id"]
                and digest(original(path)) == row["owner_record_sha256"]
                and rec["curation_history"][:-1] == previous.get("curation_history", [])
                and {
                    k: v
                    for k, v in rec.items()
                    if k not in {"inventory_categories", "curation_history", "ingredient_type"}
                }
                == {
                    k: v
                    for k, v in previous.items()
                    if k not in {"inventory_categories", "curation_history", "ingredient_type"}
                },
                "former owner identity changed",
            )
        result[mid] = {
            **m,
            "source_id": sid,
            "identity_evidence_sha256": row["material_proof_sha256"],
            "source_evidence_sha256": row["source_evidence_sha256"],
            "authority_definition_sha256": row["authority_definition_sha256"],
        }
    terms = checkfiles.validate_terms(
        transforms, {s: {**r, "chebi_id": s, "action": "NEW_DISTINCT"} for s, r in rows.items()}
    )
    check(
        not terms["absent"] and not terms["label_mismatch"],
        "KGM ChEBI class unavailable or mismatched",
    )
    return {
        "baseline": register.DONOR,
        "original_review_manifest_sha256": profile["files"]["residual.tsv"],
        "registry_count": len(current.splitlines()) - 1,
        "registry_sha256": digest(current),
        "new_owners": len(new),
        "existing_owners": len(result) - len(new),
        "existing_holds": held,
        "owners": result,
        "kgm_terms": terms,
        "source_binding_edges_added": 0,
        "prior_canonical_rows_preserved": len(oldcanonical),
        "applied": summaries,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("review", "ontologies", "out"):
        p.add_argument("--" + arg, type=Path, required=True)
    p.add_argument("--phase", choices=("canary", "full"), required=True)
    p.add_argument("--receipt", action="append", type=Path, required=True)
    a = p.parse_args()
    report = readback(native.ROOT, a.review, a.receipt, a.phase, a.ontologies)
    with a.out.open("x") as f:
        json.dump(report, f, sort_keys=True, indent=2)
        f.write("\n")
    print(
        "verified",
        len(report["owners"]),
        "classes in",
        report["registry_count"],
        "permanent owners",
    )


if __name__ == "__main__":
    main()
