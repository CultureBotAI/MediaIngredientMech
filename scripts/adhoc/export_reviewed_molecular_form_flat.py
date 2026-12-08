"""Render and verify the 2026-12-08 source-declared molecular materials against the physical native intake."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_reviewed_class_flat_rows as classes  # noqa: E402
import export_reviewed_reaction_flat_rows as prior  # noqa: E402
from verify_reviewed_reaction_flat_rows import category_rows, flat_products  # noqa: E402

flat = prior.flat
NATIVE = "0e846179c5cb9d8e02388300ab6f68e13e2cffbc"
PRIOR = "7d7cb11560ad8f7584e8237381c386315f80a689"
REPORT = "reports/rhea_declared_molecules_20261208/"
READBACK = "7944bfc8230a841670c02ea0716b3a906158c07c155025ad72235a2a8edbbcd7"
MANIFEST = "90ba1ce48d88a4d005ddcadb8000438ba999b1ea80f4eb1b0270d4beb739012b"


def old(name):
    return flat.blob(PRIOR, "docs/data/" + name)


def category_selection(only):
    raw = flat.blob(NATIVE, REPORT + "native-readback.json")
    review = flat.blob(NATIVE, REPORT + "full-review.json")
    flat.require(
        flat.sha(raw) == READBACK and flat.sha(review) == MANIFEST,
        "Unqualified native cohort or scientific review",
    )
    proof, scientific = json.loads(raw), json.loads(review)
    science = {r["source_id"]: r for r in scientific["cases"]}
    members = proof["owners"]
    held = set(proof["writer_hold_source_ids"])
    by_source = {r["source_id"] for r in members.values()}
    flat.require(
        proof["baseline"] == scientific["donor"]
        and proof["new_owners"] == 539
        and proof["existing_owners"] == 8
        and len(held) == 10
        and len(members) == 547
        and by_source.isdisjoint(held)
        and by_source | held == set(science)
        and proof["registry_count"] == 9976
        and proof["source_binding_edges_added"] == 0,
        "Rejected, duplicated or missing material scope",
    )
    base = flat.blob(PRIOR, flat.REGISTRY)
    current = flat.blob(NATIVE, flat.REGISTRY)
    flat.require(
        base == flat.blob(proof["baseline"], flat.REGISTRY)
        and current.startswith(base)
        and flat.sha(current) == proof["registry_sha256"],
        "Incorrect native mint history",
    )
    minted = flat.parsed(base.splitlines(keepends=True)[0] + current[len(base) :], "\t")
    flat.require(
        len(minted) == 539
        and {r["mim_id"] for r in minted if r["status"] == "active"}
        == {mid for mid, m in members.items() if m["new_owner"]},
        "New owner membership differs",
    )
    flat.require(only is None or only in members, "Requested owner outside reviewed case set")
    chosen = sorted((mid, m) for mid, m in members.items() if only is None or mid == only)
    cats, additions, new = {}, [], {}
    for mid, member, rec in prior.records(chosen, NATIVE):
        sid = member["source_id"]
        src = science[sid]
        h = flat.sha(
            json.dumps(src, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        )
        ev = {
            "source": "Rhea",
            "source_role": "reaction_input",
            "category": prior.CATEGORY,
            "source_material_id": sid,
            "source_evidence_sha256": src["role_sha256"],
            "identity_evidence_sha256": h,
        }
        event = rec["curation_history"][-1]
        flat.require(
            rec["mim_id"] == mid == member["mim_id"]
            and rec["mapping_status"] == member["record_mapping_status"] == "MAPPED"
            and member["chebi_id"] == rec["ontology_mapping"]["ontology_id"] == sid
            and rec["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH"
            and rec["preferred_term"] == member["label"],
            "Changed native material identity",
        )
        flat.require(
            rec["inventory_categories"] == member["inventory_categories"] == [prior.CATEGORY]
            and event["action"] == "RECORDED_REACTION_INPUT_CATEGORY"
            and event["inventory_category_evidence"] == ev
            and member["source_evidence_sha256"] == ev["source_evidence_sha256"]
            and member["identity_evidence_sha256"] == h
            and not src["additional_external_mappings"],
            "Unbound category evidence",
        )
        if member["new_owner"]:
            flat.require(
                rec["identifier"] == sid
                and rec["ingredient_type"] == member["ingredient_type"] == "SINGLE_INGREDIENT"
                and rec["chemical_properties"] == {"molecular_formula": src["formula"]}
                and not rec.get("occurrence_statistics")
                and src["disposition"] == "PROPOSE_DECLARED_MOLECULAR_MATERIAL",
                "Invalid new source-declared form",
            )
            additions.append((rec, member["owner_path"].removeprefix("data/ingredients/")))
            new[mid] = member
        else:
            before = flat.blob(PRIOR, member["owner_path"])
            old_owner = yaml.load(before, Loader=yaml.CSafeLoader)
            flat.require(
                flat.sha(before) == src["owner_sha256"]
                and src["owner_id"] == mid
                and src["disposition"] == "EXISTING_ROLE_ONLY"
                and old_owner.get("chemical_properties") == rec.get("chemical_properties")
                and old_owner["identifier"] == rec["identifier"],
                "Existing chemistry changed",
            )
        cats[mid] = [
            mid,
            rec["identifier"],
            "MAPPED",
            prior.CATEGORY,
            "Rhea",
            "reaction_input",
            sid,
            ev["source_evidence_sha256"],
            h,
            member["owner_sha256"],
        ]
    return cats, additions, new, sorted(held)


def project(only):
    cats, additions, new, held = category_selection(only)
    historical = old(prior.TABLE)
    prefix = category_rows(historical)
    flat.require(
        len(prefix) == 6148 and set(cats).isdisjoint(r["mim_id"] for r in prefix),
        "Changed or repeated previous category row",
    )
    with tempfile.TemporaryDirectory() as temp:
        lists, browser, rename = flat.maintained_exporters(Path(temp).resolve())
        if additions:
            files, ids = flat.assemble_records(
                argparse.Namespace(flat_base=PRIOR, revision=NATIVE), additions, lists, browser
            )
            flat.require(ids == set(new), "Missing new native owner")
        else:
            files = {}
    files[prior.TABLE] = historical + classes.tsv(cats.values())
    return files, rename, cats, new, held


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--out", type=Path)
    group.add_argument("--verify", type=Path)
    p.add_argument("--only")
    p.add_argument("--receipt", type=Path)
    args = p.parse_args()
    files, rename, cats, new, held = project(args.only)
    if args.out:
        flat.publish(files, args.out, rename)
    dest = args.out or args.verify
    for name, raw in files.items():
        flat.require((dest / name).read_bytes() == raw, "Published product differs: " + name)
    projected = category_rows((dest / prior.TABLE).read_bytes())
    flat.require(
        [list(r.values()) for r in projected[6148:]] == list(cats.values())
        and len(projected) == 6148 + len(cats),
        "Flat category readback differs",
    )
    products = flat_products(dest, set(files) - {prior.TABLE}, new, old)
    products[prior.TABLE] = {
        "previous": 6148,
        "added": len(cats),
        "rows": len(projected),
        "sha256": flat.sha(files[prior.TABLE]),
    }
    if args.receipt:
        output = {
            "native_revision": NATIVE,
            "prior_flat_revision": PRIOR,
            "native_readback_sha256": READBACK,
            "scientific_review_sha256": MANIFEST,
            "new_owners": len(new),
            "existing_category_only": len(cats) - len(new),
            "writer_holds": held,
            "products": products,
        }
        with args.receipt.open("x") as s:
            json.dump(output, s, indent=2, sort_keys=True)
            s.write("\n")


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
