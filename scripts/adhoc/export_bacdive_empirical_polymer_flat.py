"""Project the one registered BacDive polymer into the material flat tables, 2026-12-08, #1690."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_reviewed_local_polymer_flat as prior  # noqa: E402

flat = prior.flat
NATIVE = "1aadd0e69040c2a331b8e1e6c009fcdd921b36c0"
PRIOR = "e246ffadb22c620baf2c61f9e5b635ea387aac8d"
PROOF = "8bf277f0b6c6590d04eb83e30483be33b88c4f65766e85ce708b9ec94197aa22"
SUBJECT = "MIM:0009980"
NATIVE_ID = "UNMAPPED_0858"
DIR = "reports/bacdive_source_local_polymer_20261208/"


def check_empirical_scope(record, item):
    """Keep the registered empirical class separate from ontology targets and Rhea categories."""
    flat.require(
        record["mim_id"] == item["mim_id"] == SUBJECT
        and record["preferred_term"] == item["label"]
        and record["identifier"] == item["native_identifier"] == NATIVE_ID
        and record["ingredient_type"] == item["ingredient_type"] == "CHEMICAL_CLASS"
        and record["mapping_status"] == item["record_mapping_status"] == "UNMAPPED"
        and item["source_role"] == "native_tested_utilization_substrate"
        and item["source_material_id"]
        == item["source_id"]
        == "bacdive.material-label:" + quote(record["preferred_term"], safe=""),
        "Wrong empirical polymer scope",
    )
    flat.require(
        item["external_target"] is None
        and item["chebi_id"] is None
        and not item["inventory_categories"]
        and set(record)
        == {
            "mim_id",
            "preferred_term",
            "identifier",
            "ingredient_type",
            "mapping_status",
            "notes",
            "curation_history",
        },
        "Unexpected mapped property or inventory category",
    )
    (event,) = record["curation_history"]
    flat.require(
        event["action"] == "CREATED_FROM_ASSAY_SUBSTRATE"
        and event["new_status"] == "UNMAPPED"
        and "inventory_category_evidence" not in event
        and all(
            value in event["changes"]
            for value in (
                item["source_id"],
                item["source_evidence_sha256"],
                item["identity_evidence_sha256"],
            )
        ),
        "Missing empirical source evidence or unexpected category assertion",
    )


def owner():
    raw = flat.blob(NATIVE, DIR + "native-readback.json")
    flat.require(flat.sha(raw) == PROOF, "Native readback has changed")
    proof = json.loads(raw)
    flat.require(
        set(proof["owners"]) == {SUBJECT}
        and proof["new_owners"] == 1
        and proof["existing_owners"]
        == proof["external_assertions_added"]
        == proof["source_binding_edges_added"]
        == 0
        and proof["registry_count"] == 9980,
        "Different native membership",
    )
    item = proof["owners"][SUBJECT]
    old = flat.blob(PRIOR, flat.REGISTRY)
    new = flat.blob(NATIVE, flat.REGISTRY)
    flat.require(
        new.startswith(old)
        and flat.sha(new) == proof["registry_sha256"]
        and flat.blob(proof["baseline"], flat.REGISTRY) == old,
        "Changed earlier registry",
    )
    (mint,) = flat.parsed(old.splitlines(keepends=True)[0] + new[len(old) :], "\t")
    flat.require(
        mint["mim_id"] == SUBJECT
        and mint["status"] == "active"
        and mint["label_at_minting"] == item["label"],
        "Incorrect mint",
    )
    mapped = flat.blob(NATIVE, prior.SSSOM)
    flat.require(
        mapped == flat.blob(PRIOR, prior.SSSOM)
        and flat.sha(mapped) == proof["canonical_sssom_sha256"]
        and not any(line.startswith((SUBJECT + "\t").encode()) for line in mapped.splitlines()),
        "Unexpected SSSOM assertion",
    )
    data = flat.blob(NATIVE, item["owner_path"])
    flat.require(flat.sha(data) == item["owner_sha256"], "Physical record differs")
    record = yaml.safe_load(data)
    check_empirical_scope(record, item)
    return record, item


def project():
    record, item = owner()
    with tempfile.TemporaryDirectory() as directory:
        lists, browser, rename = flat.maintained_exporters(Path(directory).resolve())
        files, selected = flat.assemble_records(
            argparse.Namespace(revision=NATIVE, flat_base=PRIOR),
            [(record, item["owner_path"].removeprefix("data/ingredients/"))],
            lists,
            browser,
        )
    flat.require(selected == {SUBJECT}, "Wrong ordinary export membership")
    category = prior.classes.previous.TABLE
    class_name = prior.classes.CLASS_TABLE
    prefix = flat.blob(PRIOR, "docs/data/" + class_name)
    old_category = flat.blob(PRIOR, "docs/data/" + category)
    cat_rows = prior.category_rows(old_category)
    flat.require(
        flat.sha(old_category) == "2bb4088d18e1741aaeb2b9971e3fb2c2101f9e54782b687275abff04ff5d9d45"
        and flat.sha(prefix) == "e54fa227ad6d8f82adb71421f9984edede7211be6e9c07407722646413fa4f70"
        and all(r["mim_id"] != SUBJECT for r in cat_rows)
        and len(cat_rows) == 6698,
        "Earlier material role evidence differs",
    )
    files[category] = old_category
    added = [SUBJECT, "CHEMICAL_CLASS", NATIVE_ID, "UNMAPPED", "", item["owner_sha256"]]
    files[class_name] = prefix + prior.classes.tsv([added])
    class_rows = prior.class_rows(files[class_name])
    flat.require(
        len(class_rows) == 623
        and class_rows[-1] == added
        and sum(r[0] == SUBJECT for r in class_rows) == 1,
        "Wrong declaration of whole class",
    )
    for scope in ("all", "unmapped"):
        name = scope + "_ingredients.json"
        before = json.loads(flat.blob(PRIOR, "docs/data/" + name))
        now = json.loads(files[name])
        flat.require(
            now[:-1] == before
            and now[-1]["mim_id"] == SUBJECT
            and now[-1]["identifier"] == NATIVE_ID
            and now[-1]["mapping_status"] == "UNMAPPED"
            and not now[-1]["ontology_id"]
            and now[-1]["occurrence_statistics_state"] == "MISSING",
            "Earlier ordinary rows changed or new owner acquired an unsupported assertion",
        )
    return files, rename


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    targets = parser.add_mutually_exclusive_group(required=True)
    targets.add_argument("--out", type=Path)
    targets.add_argument("--verify", type=Path)
    parser.add_argument("--receipt", type=Path)
    args = parser.parse_args()
    files, rename = project()
    if args.out:
        flat.publish(files, args.out, rename)
    target = args.out or args.verify
    for name, data in files.items():
        flat.require((target / name).read_bytes() == data, "Flat readback differs: " + name)
    if args.receipt:
        receipt = {
            "native_revision": NATIVE,
            "prior_flat_revision": PRIOR,
            "native_readback_sha256": PROOF,
            "mim_id": SUBJECT,
            "native_id": NATIVE_ID,
            "native_owners": 9980,
            "flat_owners": len(json.loads(files["all_ingredients.json"])),
            "chemical_class_rows": 623,
            "category_rows": 6698,
            "source_binding_edges_added": 0,
            "external_assertions_added": 0,
            "products": {n: flat.sha(data) for n, data in sorted(files.items())},
        }
        with args.receipt.open("x") as dest:
            json.dump(receipt, dest, indent=2, sort_keys=True)
            dest.write("\n")


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
