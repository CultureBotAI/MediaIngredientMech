"""Independently read back Rhea chemical-category proposals, native files, prior assertions and KGM terms.

December 2026. Inputs are a reviewed material-level manifest, applied native receipts and an
ontology transform. Outputs are an identifier-only receipt. --terms-only checks the same
reviewed chemical roster against the actual KGM transform before any native write.
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from verify_reviewed_substrate_additions import check, digest, load, parse

CANARY = "3ea9b071aa378eba00f7d30ce2cd5c14cf921ac224cc593cb8cb91e0e3236dfd"
FULL = "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be"
CATEGORY = "BIOCHEMICAL_REACTION_SUBSTRATE"
DONOR = "2d542a71e0fd34309c1345ac48e134a20f0b177e"


def validate_terms(directory, cases):
    import validate_sssom_invariants as validator
    from export_individual_records import sanitize_filename

    validator.KGM_TRANSFORMS_DIR = directory.resolve()
    labels = validator._load_ontology_labels("CHEBI")
    check(labels, "missing native ChEBI transform")
    expected = [
        {"object_id": row["chebi_id"], "object_label": row["preferred_name"]}
        for row in cases.values()
        if row["action"] in {"EXISTING_OWNER", "NEW_DISTINCT"}
    ]
    absent = sorted(r["object_id"] for r in expected if r["object_id"] not in labels)
    failures = sorted(r["object_id"] for _, r, _ in validator.evaluate_rule_b4(expected))
    basenames = {
        r["chebi_id"]: sanitize_filename(r["preferred_name"]) + ".yaml"
        for r in cases.values()
        if r["action"] == "NEW_DISTINCT"
    }
    return {
        "native_basename_above_255_bytes": sorted(
            term for term, basename in basenames.items() if len(basename.encode()) > 255
        ),
        "selected": len(expected),
        "absent": absent,
        "label_mismatch": failures,
        "ontology_sha256": digest((directory / "chebi_nodes.tsv").read_bytes()),
    }


def verify_owner_files(previous, files, changed, added, algorithm):
    """Compare exact owner membership and every unselected byte to the Git donor."""
    check(
        set(files) == set(previous) | added and not (added & previous.keys()),
        "unexpected native owner paths",
    )
    for path, before_oid in previous.items():
        if path not in changed:
            raw = files[path].read_bytes()
            encoded = b"blob " + str(len(raw)).encode() + b"\0" + raw
            check(
                hashlib.new(algorithm, encoded).hexdigest() == before_oid,
                f"unselected owner bytes changed: {path}",
            )


def inspect(args, cases, manifest_digest):
    check(args.receipt, "at least one native receipt is required")
    receipts = [json.loads(path.read_bytes()) for path in args.receipt]
    phases = [r["phase"] for r in receipts]
    check(
        phases
        in (
            [["canary"]]
            if manifest_digest == CANARY
            else [["canary", "existing"], ["canary", "existing", "full"]]
        ),
        "wrong phases",
    )
    selected = {}
    writer_holds = set()
    for r in receipts:
        required_pin = CANARY if r["phase"] == "canary" else FULL
        check(
            r["state"] == "dependent_native_draft"
            and r["manifest_sha256"] == required_pin
            and r["source_binding_edges"] == 0,
            "invalid native receipt",
        )
        check(not (selected.keys() & r["members"].keys()), "duplicate source member")
        selected.update(r["members"])
        writer_holds.update(r["writer_holds"])
    expected = (
        {"CHEBI:52051", "CHEBI:6359"}
        if phases == ["canary", "existing"]
        else {k for k, r in cases.items() if r["action"] in {"NEW_DISTINCT", "EXISTING_OWNER"}}
    )
    check(
        not (selected.keys() & writer_holds) and expected == selected.keys() | writer_holds,
        "selected cases and review disagree",
    )
    return inspect_members(args, cases, selected, writer_holds, DONOR)


def inspect_members(args, cases, selected, writer_holds, donor):
    """Read native results against the caller's separately authenticated review and baseline."""
    from export_individual_records import PER_RECORD_AUTHORED_FIELDS

    from mediaingredientmech.stable_ids import load_registry, validate_records
    from mediaingredientmech.validation.write_validated import validate_ingredient

    def original(path):
        return subprocess.check_output(["git", "show", f"{donor}:{path}"], cwd=args.repo)

    member_ids = {v["mim_id"] for v in selected.values()}
    check(len(member_ids) == len(selected), "multiple sources claim the same material owner")
    registry = Path("data/ids/mim_id_registry.tsv")
    old_ledger = original(registry)
    new_ledger = (args.repo / registry).read_bytes()
    check(new_ledger.startswith(old_ledger), "historical mints changed")
    new = {v["mim_id"]: v["chebi_id"] for v in selected.values() if v["new_owner"]}
    appended = parse(old_ledger.splitlines(keepends=True)[0] + new_ledger[len(old_ledger) :])
    check(
        {r["mim_id"] for r in appended} == set(new) and len(appended) == len(new),
        "mint coverage differs",
    )
    lifecycle = Path("data/ids/mim_id_lifecycle.tsv")
    check((args.repo / lifecycle).read_bytes() == original(lifecycle), "prior lifecycle changed")
    category_records = {}
    all_records = {}
    for group in ("mapped", "unmapped"):
        aggregate = Path(f"data/curated/{group}_ingredients.yaml")
        before = load(original(aggregate))["ingredients"]
        current = load((args.repo / aggregate).read_bytes())["ingredients"]
        check(
            [r["mim_id"] for r in before] == [r["mim_id"] for r in current[: len(before)]],
            "prior native aggregate order changed",
        )
        for prev, now in zip(before, current[: len(before)], strict=True):
            mid = now["mim_id"]
            if mid not in member_ids:
                check(prev == now, f"unselected native aggregate changed: {mid}")
        for r in current:
            if r["mim_id"] in member_ids:
                category_records[r["mim_id"]] = r
        for p in (args.repo / "data/ingredients" / group).glob("*.yaml"):
            all_records[p.relative_to(args.repo).as_posix()] = load(p.read_bytes())
    inventory = subprocess.check_output(
        [
            "git",
            "ls-tree",
            "-r",
            "-z",
            donor,
            "--",
            "data/ingredients/mapped",
            "data/ingredients/unmapped",
        ],
        cwd=args.repo,
    )
    previous = {}
    for line in inventory.rstrip(b"\0").split(b"\0"):
        meta, name = line.decode().split("\t", 1)
        member = Path(name)
        if (
            member.parent.as_posix() in {"data/ingredients/mapped", "data/ingredients/unmapped"}
            and member.suffix == ".yaml"
        ):
            previous[name] = meta.split()[2]
    algorithm = subprocess.check_output(
        ["git", "rev-parse", "--show-object-format"], cwd=args.repo, text=True
    ).strip()
    verify_owner_files(
        previous,
        {name: args.repo / name for name in all_records},
        {m["owner_path"] for m in selected.values()},
        {m["owner_path"] for m in selected.values() if m["new_owner"]},
        algorithm,
    )
    validate_records(load_registry(args.repo), all_records)
    owners = {}
    for sid, member in selected.items():
        path = member["owner_path"]
        rec = all_records[path]
        mid = rec["mim_id"]
        row = cases[sid]
        check(
            mid == member["mim_id"]
            and rec["preferred_term"] == member["label"]
            and rec["mapping_status"] == member["record_mapping_status"],
            "owner identity differs",
        )
        check(
            digest((args.repo / path).read_bytes()) == member["owner_sha256"],
            "native owner digest differs",
        )
        check(
            {k: v for k, v in rec.items() if k not in PER_RECORD_AUTHORED_FIELDS}
            == category_records[mid],
            "aggregate projection differs",
        )
        check(not validate_ingredient(rec), "native ingredient validation failed: " + mid)
        ev = rec["curation_history"][-1]
        check(
            CATEGORY in rec["inventory_categories"]
            and ev["action"] == "RECORDED_REACTION_INPUT_CATEGORY"
            and ev["inventory_category_evidence"]
            == {
                "category": CATEGORY,
                "source": "Rhea",
                "source_role": "reaction_input",
                "source_material_id": sid,
                "source_evidence_sha256": row["source_evidence_sha256"],
                "identity_evidence_sha256": row["identity_evidence_sha256"],
            },
            "category evidence differs",
        )
        if member["new_owner"]:
            check(
                row["action"] == "NEW_DISTINCT"
                and rec["identifier"] == rec["ontology_mapping"]["ontology_id"] == row["chebi_id"]
                and rec["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH"
                and rec["inventory_categories"] == [CATEGORY],
                "incorrect new material",
            )
            check(
                set(rec)
                <= {
                    "identifier",
                    "mim_id",
                    "preferred_term",
                    "ingredient_type",
                    "mapping_status",
                    "ontology_mapping",
                    "chemical_properties",
                    "inventory_categories",
                    "curation_history",
                },
                "unexpected new native fields",
            )
        else:
            raw = original(path)
            prev = load(raw)
            check(
                row["action"] == "EXISTING_OWNER"
                and row["owner_id"] == mid
                and digest(raw) == row["owner_record_sha256"],
                "previous owner mismatch",
            )
            check(
                {
                    k: v
                    for k, v in rec.items()
                    if k not in {"inventory_categories", "curation_history"}
                }
                == {
                    k: v
                    for k, v in prev.items()
                    if k not in {"inventory_categories", "curation_history"}
                }
                and rec["curation_history"][:-1] == prev.get("curation_history", [])
                and rec["inventory_categories"]
                == [*prev.get("inventory_categories", []), CATEGORY],
                "existing owner changes exceed category addition",
            )
        owners[mid] = {**member, "source_id": sid}
    canon = Path("mappings/ingredient_mappings.sssom.tsv")
    old, current = parse(original(canon)), parse((args.repo / canon).read_bytes())
    prefix, added = current[: len(old)], current[len(old) :]
    check(
        old == prefix
        and len(added) == len(new)
        and {r["subject_id"]: r["object_id"] for r in added} == new
        and all(r["predicate_id"] == "skos:exactMatch" for r in added),
        "draft canonical scope differs",
    )
    return {
        "owners": owners,
        "new_owners": len(new),
        "existing_owners": len(owners) - len(new),
        "preserved_prior_canonical_rows": len(old),
        "registry_count": len(new_ledger.splitlines()) - 1,
        "registry_sha256": digest(new_ledger),
        "writer_hold_source_ids": sorted(writer_holds),
        "source_binding_edges_added": 0,
        "applied_receipt_sha256": [digest(p.read_bytes()) for p in args.receipt],
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "manifest", "ontologies", "out"):
        p.add_argument("--" + key, type=Path, required=True)
    p.add_argument("--receipt", type=Path, action="append")
    p.add_argument("--terms-only", action="store_true")
    args = p.parse_args()
    sys.path[:0] = [str(args.repo.resolve() / "src"), str(args.repo.resolve() / "scripts")]
    raw = args.manifest.read_bytes()
    pin = digest(raw)
    check(pin in {CANARY, FULL}, "unrecognized reviewed manifest")
    with args.manifest.open(newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    cases = {r["source_id"]: r for r in rows}
    check(len(cases) == len(rows), "duplicated review case")
    data = {
        "manifest_sha256": pin,
        "baseline": DONOR,
        "original_dispositions": dict(Counter(r["action"] for r in rows)),
        "kgm_terms": validate_terms(args.ontologies, cases),
    }
    if not args.terms_only:
        data.update(inspect(args, cases, pin))
    with args.out.open("x") as stream:
        json.dump(data, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(
        data["original_dispositions"],
        data.get("registry_count"),
        "missing targets",
        len(data["kgm_terms"]["absent"]),
        "mismatched labels",
        len(data["kgm_terms"]["label_mismatch"]),
    )


if __name__ == "__main__":
    main()
