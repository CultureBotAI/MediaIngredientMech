"""Read back reviewed allocations, native owner files and real ChEBI labels, 2026-12-08."""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
from pathlib import Path

import yaml


def check(value, why):
    if not value:
        raise ValueError(why)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def load(raw):
    return yaml.load(raw, Loader=yaml.CSafeLoader)


def parse(raw):
    return list(
        csv.DictReader(
            io.StringIO(
                "\n".join(line for line in raw.decode().splitlines() if not line.startswith("#"))
            ),
            delimiter="\t",
        )
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("repo", "ontologies", "out"):
        parser.add_argument("--" + key, required=True, type=Path)
    parser.add_argument("--receipt", action="append", type=Path, required=True)
    args = parser.parse_args()
    base = "104eccc1518277a005736b16909e078937cb1872"
    receipts = [json.loads(p.read_bytes()) for p in args.receipt]
    check(
        [r["phase"] for r in receipts] in (["canary"], ["canary", "remaining"]),
        "wrong receipt phases",
    )
    selected = {}
    for receipt in receipts:
        check(receipt["state"] == "dependent_native_draft", "requires actual applied products")
        check(not selected.keys() & receipt["new_owners"].keys(), "repeated allocated owner")
        selected.update(receipt["new_owners"])
    reports = args.repo / "reports/reviewed_substrate_intake_20261208"
    rows = json.loads((reports / "first-42.json").read_bytes()) + json.loads(
        (reports / "last-42.json").read_bytes()
    )
    active = rows[:1] if len(receipts) == 1 else rows
    check(
        set(selected.values()) == {r["chebi_id"] for r in active if r["decision"] == "ADMIT"},
        "applied owners disagree with the original decisions",
    )
    for name, pin in receipts[0]["review_inputs"].items():
        check(digest((reports / name).read_bytes()) == pin, "review inputs changed")
    check(len(set(selected.values())) == len(selected), "owner targets not one-to-one")
    sys.path[:0] = [str(args.repo / "src"), str(args.repo / "scripts")]
    import export_individual_records as exporter
    import validate_sssom_invariants as validator

    from mediaingredientmech.validation.write_validated import validate_ingredient

    def at(ref, path):
        return subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=args.repo)

    registry_file = "data/ids/mim_id_registry.tsv"
    raw = (args.repo / registry_file).read_bytes()
    old = at(base, registry_file)
    check(raw.startswith(old), "prior registry altered")
    appended = list(
        csv.DictReader(
            io.StringIO((old.splitlines(keepends=True)[0] + raw[len(old) :]).decode()),
            delimiter="\t",
        )
    )
    check(
        {r["mim_id"] for r in appended} == set(selected)
        and all(r["status"] == "active" for r in appended),
        "unexpected mint",
    )
    for path in ("data/ids/mim_id_lifecycle.tsv", "data/curated/unmapped_ingredients.yaml"):
        check((args.repo / path).read_bytes() == at(base, path), path + " changed")
    sssom = "mappings/ingredient_mappings.sssom.tsv"
    before, after = parse(at(base, sssom)), parse((args.repo / sssom).read_bytes())
    additions = after[len(before) :]
    check(
        before == after[: len(before)] and len(additions) == len(selected),
        "prior SSSOM rows altered",
    )
    check(
        {r["subject_id"]: r["object_id"] for r in additions} == selected
        and all(r["predicate_id"] == "skos:exactMatch" for r in additions),
        "new SSSOM differs",
    )
    aggregate_path = "data/curated/mapped_ingredients.yaml"
    oldrows = load(at(base, aggregate_path))["ingredients"]
    newrows = load((args.repo / aggregate_path).read_bytes())["ingredients"]
    check(
        oldrows == newrows[: len(oldrows)] and len(newrows) - len(oldrows) == len(selected),
        "prior aggregate changed",
    )
    items = {r["mim_id"]: r for r in newrows[len(oldrows) :]}
    check(set(items) == set(selected), "new aggregate and registry disagree")
    check(not args.out.exists(), "new output directory required")
    args.out.mkdir(parents=True)
    canon = (args.repo / sssom).read_bytes().splitlines(keepends=True)
    first_data = next(i for i, line in enumerate(canon) if not line.startswith(b"#")) + 1
    (args.out / "new-owners.sssom.tsv").write_bytes(
        b"".join([*canon[:first_data], *canon[first_data + len(before) :]])
    )
    projected = args.out / "selected-collection.yaml"
    projected.write_text(yaml.safe_dump({"ingredients": list(items.values())}, sort_keys=False))
    names = {}

    def inspect(path, record):
        sid = record["mim_id"]
        member = args.repo / "data/ingredients/mapped" / path.name
        check(record == items[sid] == load(member.read_bytes()), "native forward readback differs")
        check(
            record["identifier"] == selected[sid] == record["ontology_mapping"]["ontology_id"],
            "owner mismatch",
        )
        check(not validate_ingredient(record), "native closed-schema validation failed")
        names[sid] = {
            "owner_path": member.relative_to(args.repo).as_posix(),
            "owner_sha256": digest(member.read_bytes()),
            "label": record["preferred_term"],
            "chebi": record["identifier"],
        }

    tally = exporter.export_collection_to_individual_files(
        projected, args.out / "virtual", record_sink=inspect
    )
    check(
        set(names) == set(selected) and tally["created"] == len(selected),
        "incomplete native forward export",
    )
    validator.KGM_TRANSFORMS_DIR = args.ontologies.resolve()
    declared = validator._load_ontology_labels("CHEBI")
    check(
        declared is not None and set(selected.values()) <= set(declared),
        "target absent from actual native transform",
    )
    check(
        not list(validator.evaluate_rule_b4(additions, transforms_present={"CHEBI": True})),
        "B4 label rejection",
    )
    check(
        len(raw.splitlines()) == len(old.splitlines()) + len(selected),
        "unexpected final registry size",
    )
    evidence = {
        "baseline": base,
        "registry_sha256": digest(raw),
        "native_source_count": len(selected),
        "prior_registry_entries": len(old.splitlines()) - 1,
        "current_registry_entries": len(raw.splitlines()) - 1,
        "preserved_prior_mapped_records": len(oldrows),
        "preserved_prior_canonical_rows": len(before),
        "source_decisions_created": 0,
        "owners": names,
        "normal_rule_b4_checked": len(additions),
        "applied_receipt_sha256": [digest(p.read_bytes()) for p in args.receipt],
    }
    (args.out / "readback.json").write_text(json.dumps(evidence, indent=2) + "\n")
    roster = {
        r["chebi_id"]: r["preferred_name"]
        for r in csv.DictReader((reports / "roster.tsv").read_text().splitlines(), delimiter="\t")
    }
    reverse = {term: owner for owner, term in selected.items()}
    with (args.out / "dispositions.tsv").open("x") as table:
        writer = csv.writer(table, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ("ordinal", "chebi_id", "label", "review_decision", "mim_id", "source_role", "reason")
        )
        for row in active:
            term = row["chebi_id"]
            writer.writerow(
                (
                    row["ordinal"],
                    term,
                    roster[term],
                    row["decision"],
                    reverse.get(term, ""),
                    row.get("source", {}).get("role", ""),
                    row["reason"],
                )
            )
    print(
        "All new owners, earlier canonical rows, original aggregates and the real ChEBI transform passed."
    )


if __name__ == "__main__":
    main()
