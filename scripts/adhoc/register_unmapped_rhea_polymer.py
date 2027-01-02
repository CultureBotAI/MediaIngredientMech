"""Qualify, register and independently read back one original Rhea polymer class, December 2026.

Use the audited material-only role, original whole provider label and variable polymer index.
A source-local record has a permanent MIM ID and generated unmapped identifier. It never adds
a chemical cross-reference from the source's part or underlying-class relationship.
"""

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import register_reviewed_reaction_substrates as intake
from verify_reviewed_substrate_additions import load, parse

native = intake.native
DONOR = "a8a8d15c36d1f28bf566c5fa1b9d2737fe90267b"
REGISTRY = "482ebb02da6c3fd449e2f93e98ff3bcc14f32b2250d9fdd2f369e633a33dbb54"
CASE_FILE = "2e51cd773049fff942fdded3cd807efefd712390616276d685d8697dfd976a9a"
NAMES = "5724a602d2c3dbc54916b76d33f5b11068134369fa853a96a7dc25dc41773bd1"
INDEX = "744e4bb70f13235513af5afd1d05833587eb0a9ab5508e4a8401f563ce682f29"
MATERIAL = "rheav:Compound_14707"
KEY = "KGMVOCABv1:492db3bbd3f615b4b4aea78d30239129cf0c534df290b1f749de5fc384a4e7ea"
LABEL = "linear maltodextrin"
BROAD = "MIM:0001588"


def source(args):
    for path, pin in (
        (args.materials, intake.MATERIALS),
        (args.review, CASE_FILE),
        (args.names, NAMES),
        (args.polymer_index, INDEX),
    ):
        native.require(native.file_sha(path) == pin, "original reviewed source differs")
    adjudication = json.loads(args.review.read_bytes())
    case = adjudication["source_local_candidate"]
    native.require(
        adjudication["donor"] == DONOR
        and case["native_registry_sha256"] == REGISTRY
        and case["native_record_count"] == 9436,
        "unqualified donor",
    )
    key = "KGMVOCABv1:" + native.sha(("rhea_mappings\0endpoint\0" + MATERIAL).encode())
    role_rows = [
        (r["role"], r["source_id"], r["label"], r["target_id"])
        for r in intake.previous.tsv(args.materials.read_bytes())
        if r["producer"] == "Rhea" and r["source_id"] == key
    ]
    native.require(
        key == KEY == case["source_id"]
        and role_rows == [("reaction_input", key, "", "")]
        and intake.digest_json(role_rows) == case["role_sha256"],
        "original one-material role differs",
    )
    names = [r for r in json.loads(args.names.read_bytes())["cases"] if r["source_key"] == key]
    index = [
        r
        for r in json.loads(args.polymer_index.read_bytes())["cases"]
        if r["original_source_key"] == key
    ]
    native.require(len(names) == len(index) == 1, "nonunique material source")
    n, idx = names[0], index[0]
    native.require(
        n["whole_source_id"] == idx["source_material_id"] == case["whole_material_id"] == MATERIAL
        and idx["whole_provider_label"] == case["label"] == LABEL,
        "source-local whole material differs",
    )
    native.require(
        n["name_sha256"]
        == idx["whole_name_sha256"]
        == case["source_name_sha256"]
        == native.sha(LABEL.encode())
        and not n["name_is_accession"]
        and idx["compounds_with_same_name"] == case["original_sources_with_same_name"] == 1,
        "incomplete original name",
    )
    native.require(
        idx["polymerization_index"] == "n"
        and idx["polymerization_index_sha256"] == case["polymer_index_sha256"] == native.sha(b"n"),
        "variable polymer scope changed",
    )
    native.require(
        case["recommendation"] == "PROPOSE_UNMAPPED_SOURCE_DEFINED_CLASS"
        and not case["external_exact_mappings"]
        and not case["native_exact_owner_hits"]
        and case["history_reference_hits"] == 0
        and case["broader_owner"] == BROAD
        and case["related_predicate"] == "rheav:underlyingChebi",
        "whole source lacks the reviewed unmapped scope",
    )
    return case


def owner(row, originals, when):
    others = {r["mim_id"]: (Path(name), r) for name, r in originals.items()}
    path, broad = others[BROAD]
    native.require(
        native.file_sha(native.ROOT / path) == row["broader_owner_sha256"]
        and broad["ontology_mapping"]["ontology_id"] == row["broader_ontology_id"],
        "broader owner changed",
    )
    return new_unmapped_owner(
        originals,
        when,
        LABEL,
        MATERIAL,
        KEY,
        row["role_sha256"],
        intake.digest_json(row),
        row["source_name_sha256"],
        DONOR,
    )


def new_unmapped_owner(
    originals, when, label, accession, key, role_digest, identity_digest, name_digest, donor
):
    """Serialize one authenticated whole variable polymer without an external identifier."""
    from demote_alphabet_letter_mapping import next_unmapped_id

    claimed_labels = {intake.base.normalized(label)}
    for rec in originals.values():
        native.require(
            not (intake.names(rec) & claimed_labels)
            and not any(
                (event.get("inventory_category_evidence") or {}).get("source_material_id")
                == accession
                for event in (rec.get("curation_history") or [])
            )
            and accession
            not in {
                rec["identifier"],
                *(rec.get("legacy_identifiers") or []),
                (rec.get("ontology_mapping") or {}).get("ontology_id"),
            },
            "exact source/owner question remains",
        )
    current = next_unmapped_id(list(originals.values()))
    for ref in (native.PUBLIC, native.BASE, "2d542a71e0fd34309c1345ac48e134a20f0b177e", donor):
        found = subprocess.run(
            [
                "git",
                "grep",
                "-w",
                "-F",
                "-l",
                current,
                ref,
                "--",
                "data",
                "mappings",
                "history",
                "reports",
            ],
            cwd=native.ROOT,
            capture_output=True,
        )
        native.require(
            found.returncode == 1,
            "unmapped placeholder collision or unreadable archive: " + current,
        )
    rec = {
        "identifier": current,
        "preferred_term": label,
        "mapping_status": "UNMAPPED",
        "ingredient_type": "CHEMICAL_CLASS",
        "notes": "Rhea identifies this source-defined polymer class by its whole material accession, name and variable degree of polymerization.",
    }
    evidence = {
        "source_id": accession,
        "source_evidence_sha256": role_digest,
        "identity_evidence_sha256": identity_digest,
    }
    intake.append_category(rec, evidence, when)
    proof = rec["curation_history"][-1]["inventory_category_evidence"]
    proof.update(original_source_key=key, source_name_sha256=name_digest, polymer_index="n")
    dest = Path("data/ingredients/unmapped") / (intake.owner_filename(label, accession) + ".yaml")
    native.require(not (native.ROOT / dest).exists(), "native class filename already owned")
    return dest, rec


def readback(args, row):
    from mediaingredientmech.stable_ids import load_registry, validate_records
    from mediaingredientmech.validation.write_validated import validate_ingredient

    def prior(path):
        return native.git("show", f"{DONOR}:{path}")

    original = json.loads(args.applied.read_bytes())
    native.require(
        original["state"] == "dependent_native_draft"
        and original["manifest_sha256"] == CASE_FILE
        and set(original["members"]) == {KEY}
        and original["new_owners"] == 1,
        "unrelated native source receipt",
    )
    member = original["members"][KEY]
    path = Path(member["owner_path"])
    mid = member["mim_id"]
    whole = native.read_owners()
    validate_records(load_registry(native.ROOT), whole)
    instance = whole[str(path)]
    raw = (native.ROOT / path).read_bytes()
    native.require(
        native.sha(raw) == member["owner_sha256"]
        and member["ingredient_type"] == instance["ingredient_type"] == "CHEMICAL_CLASS"
        and instance["mim_id"] == mid
        and member["record_mapping_status"] == instance["mapping_status"] == "UNMAPPED"
        and member["source_material_id"] == MATERIAL
        and member["external_target"] is None
        and member["chebi_id"] is None,
        "wrong native record",
    )
    native.require(
        set(instance)
        == {
            "preferred_term",
            "identifier",
            "mapping_status",
            "ingredient_type",
            "mim_id",
            "curation_history",
            "inventory_categories",
            "notes",
        }
        and not validate_ingredient(instance),
        "source-local record includes unsolicited fields",
    )
    proof = instance["curation_history"][-1]["inventory_category_evidence"]
    native.require(
        proof
        == {
            "category": intake.CATEGORY,
            "source": "Rhea",
            "source_role": "reaction_input",
            "source_material_id": MATERIAL,
            "source_evidence_sha256": row["role_sha256"],
            "identity_evidence_sha256": intake.digest_json(row),
            "original_source_key": KEY,
            "source_name_sha256": row["source_name_sha256"],
            "polymer_index": "n",
        },
        "original material attestation differs",
    )
    selected = (native.ROOT / native.REGISTRY_PATH).read_bytes()
    donor = prior(native.REGISTRY_PATH)
    appended = parse(donor.splitlines(keepends=True)[0] + selected[len(donor) :])
    native.require(
        selected.startswith(donor) and len(appended) == 1 and appended[0]["mim_id"] == mid,
        "native mint scope changed",
    )
    for fixed in (native.SSSOM, native.LIFECYCLE_PATH, native.AGGREGATE):
        native.require(
            (native.ROOT / fixed).read_bytes() == prior(fixed), "existing canonical table changed"
        )
    agg = native.AGGREGATE.with_name("unmapped_ingredients.yaml")
    before = load(prior(agg))
    now = load((native.ROOT / agg).read_bytes())
    native.require(
        now["ingredients"] == before["ingredients"] + [instance]
        and now["total_count"] == before["total_count"] + 1
        and now["unmapped_count"] == before["unmapped_count"] + 1,
        "old unmapped collection changed",
    )
    broad_path, _ = next((p, r) for p, r in whole.items() if r["mim_id"] == BROAD)
    native.require(
        native.file_sha(native.ROOT / broad_path)
        == native.sha(prior(broad_path))
        == row["broader_owner_sha256"],
        "broader native record changed",
    )
    # Git compares every original tracked physical file, including unchanged scientific history.
    delta = native.git("diff", "--name-only", DONOR, "--", "data", "mappings").decode().splitlines()
    expected = {str(agg), str(native.REGISTRY_PATH)}
    native.require(
        set(delta) in (expected, expected | {str(path)})
        and instance["identifier"].startswith("UNMAPPED_"),
        "unexpected tracked native changes",
    )
    native.require(
        len(whole) == len(selected.splitlines()) - 1 == 9437,
        "native inventory has an additional member",
    )
    return {
        "baseline": DONOR,
        "registry_count": len(whole),
        "registry_sha256": native.sha(selected),
        "owners": {
            mid: {
                **member,
                "source_id": KEY,
                "source_evidence_sha256": row["role_sha256"],
                "identity_evidence_sha256": intake.digest_json(row),
                "kgm_id": mid.replace("MIM:", "MIM.ingredient:"),
            }
        },
        "new_owners": 1,
        "external_assertions_added": 0,
        "source_binding_edges_added": 0,
        "broader_owner": BROAD,
        "broader_owner_sha256": row["broader_owner_sha256"],
        "canonical_sssom_sha256": native.sha(prior(native.SSSOM)),
        "applied_receipt_sha256": native.file_sha(args.applied),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("review", "names", "materials", "polymer-index", "claw", "receipt"):
        p.add_argument("--" + name, required=True, type=Path)
    p.add_argument("--accept-dry-run", type=Path)
    p.add_argument("--readback", dest="applied", type=Path)
    args = p.parse_args()
    native.require(not args.receipt.exists(), "fresh output required")
    evidence = source(args)
    if args.applied:
        result = readback(args, evidence)
    else:
        head = native.git("rev-parse", "HEAD").decode().strip()
        intake.check_snapshot(head, DONOR)
        approved = json.loads(args.accept_dry_run.read_bytes()) if args.accept_dry_run else None
        when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
        originals = native.read_owners()
        path, rec = owner(evidence, originals, when)
        args.phase = "source-local"
        args.manifest_sha256 = CASE_FILE
        rows = {
            KEY: {
                "chebi_id": None,
                "source_material_id": MATERIAL,
                "case_sha256": intake.digest_json(evidence),
            }
        }
        result = intake.persist_plans(
            args,
            rows,
            head,
            when,
            approved,
            originals,
            {path: (rec, True, KEY)},
            {KEY: {"action": "NEW_UNMAPPED_SOURCE_CLASS"}},
            case_count=1,
            canary_id=KEY,
            baseline=DONOR,
        )
    with args.receipt.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print("verified", result.get("state", "readback"), result["registry_count"])


if __name__ == "__main__":
    main()
