"""Independently check the two scoped native MediaDive owner allocations, 2026-12-08."""

import argparse
import csv
import io
import json
from pathlib import Path

import intake_mediadive_source_owners as intake
import verify_reviewed_substrate_additions as verify

from mediaingredientmech.validation.write_validated import validate_ingredient


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--salt", type=Path, required=True)
    p.add_argument("--kinetin", type=Path)
    p.add_argument("--ontologies", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    native = intake.native
    receipts = [json.loads(x.read_bytes()) for x in (a.salt, a.kinetin) if x]
    verify.check(
        all(
            r["state"] == "dependent_native_draft" and r["source_binding_edges"] == 0
            for r in receipts
        ),
        "requires actual applied owner data",
    )
    names = {
        "mediadive.ingredient:1035": ("NaHSeO3", "UNMAPPED", "unmapped"),
        "mediadive.ingredient:2437": ("Kinetin", "MAPPED", "mapped"),
    }
    expected = ["mediadive.ingredient:1035", "mediadive.ingredient:2437"][: len(receipts)]
    verify.check([r["source_id"] for r in receipts] == expected, "scope differs")

    def before(path):
        return native.git("show", f"{intake.PREDECESSOR}:{path}")

    def after(path):
        return (native.ROOT / path).read_bytes()

    old = before(native.REGISTRY_PATH)
    new = after(native.REGISTRY_PATH)
    verify.check(new.startswith(old), "registry prefix changed")
    rows = list(
        csv.DictReader(
            io.StringIO((old.splitlines(keepends=True)[0] + new[len(old) :]).decode()),
            delimiter="\t",
        )
    )
    verify.check(
        [r["mim_id"] for r in rows] == [r["mim_id"] for r in receipts]
        and all(r["status"] == "active" for r in rows),
        "unexpected allocator or owner status",
    )
    verify.check(
        after(native.LIFECYCLE_PATH) == before(native.LIFECYCLE_PATH), "prior lifecycle changed"
    )
    projections = {}
    report = {}
    for receipt in receipts:
        sid = receipt["source_id"]
        label, status, category = names[sid]
        member = Path("data/ingredients") / category / (native.sanitize_filename(label) + ".yaml")
        raw = after(member)
        rec = native.document(raw)
        verify.check(
            receipt["draft_sha256"][str(member)] == native.sha(raw)
            and rec["mim_id"] == receipt["mim_id"]
            and rec["identifier"] == receipt["identifier"]
            and rec["preferred_term"] == label
            and rec["mapping_status"] == status
            and not validate_ingredient(rec),
            "native record mismatch",
        )
        if status == "UNMAPPED":
            verify.check(
                rec["identifier"].startswith("UNMAPPED_")
                and "ontology_mapping" not in rec
                and not rec.get("chemical_properties")
                and not rec.get("legacy_identifiers"),
                "unmapped owner acquired an external identity",
            )
        else:
            verify.check(
                rec["identifier"] == rec["ontology_mapping"]["ontology_id"] == "CHEBI:27407",
                "external owner differs",
            )
        projections[category] = rec
        report[sid] = {
            "mim_id": rec["mim_id"],
            "kgm_id": rec["mim_id"].replace("MIM:", "MIM.ingredient:"),
            "record_mapping_status": status,
            "owner_path": str(member),
            "owner_sha256": native.sha(raw),
            "native_identifier": rec["identifier"],
            "external_target": rec.get("ontology_mapping", {}).get("ontology_id"),
            "source_binding_decision": None,
        }
    for category in ("mapped", "unmapped"):
        path = Path("data/curated") / (category + "_ingredients.yaml")
        if category not in projections:
            verify.check(after(path) == before(path), "unexpected collection change")
            continue
        previous = native.document(before(path))
        expected_rows = previous["ingredients"] + [projections[category]]
        current = native.document(after(path))
        verify.check(
            current["ingredients"] == expected_rows
            and current["total_count"] == len(expected_rows)
            and current[category + "_count"] == previous[category + "_count"] + 1,
            "collection differs",
        )
    old_canon = verify.parse(before(native.SSSOM))
    new_canon = verify.parse(after(native.SSSOM))
    verify.check(new_canon[: len(old_canon)] == old_canon, "prior external rows changed")
    additions = new_canon[len(old_canon) :]
    verify.check(
        [(r["subject_id"], r["object_id"], r["predicate_id"]) for r in additions]
        == ([(receipts[-1]["mim_id"], "CHEBI:27407", "skos:exactMatch")] if a.kinetin else []),
        "unexpected exactMatch",
    )
    if a.kinetin:
        import validate_sssom_invariants as validator

        validator.KGM_TRANSFORMS_DIR = a.ontologies.resolve()
        verify.check(
            "CHEBI:27407" in (validator._load_ontology_labels("CHEBI") or {}),
            "missing KGM ChEBI target",
        )
        verify.check(
            not list(validator.evaluate_rule_b4(additions, transforms_present={"CHEBI": True})),
            "KGM ChEBI label mismatch",
        )
    else:
        verify.check(
            after(native.SSSOM) == before(native.SSSOM),
            "external file bytes changed at salt registration",
        )
    result = {
        "registry_count": len(new.splitlines()) - 1,
        "registry_sha256": native.sha(new),
        "baseline": intake.PREDECESSOR,
        "decision_files_added": 0,
        "prior_external_rows_preserved": len(old_canon),
        "new_external_rows": len(additions),
        "owners": report,
        "source_review": intake.REPORT,
    }
    with a.out.open("x") as dest:
        json.dump(result, dest, indent=2, sort_keys=True)
        dest.write("\n")
    print(len(receipts), "native owners verified,", len(additions), "external rows")


if __name__ == "__main__":
    main()
