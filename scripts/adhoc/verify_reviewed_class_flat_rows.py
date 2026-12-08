"""Reconcile the December 2026 class flat files against the native owner receipt and every previous flat row."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from verify_reviewed_reaction_flat_rows import category_rows, flat_products, read_rows, require

NATIVE = "a8a8d15c36d1f28bf566c5fa1b9d2737fe90267b"
PRIOR = "5f781acc6b2a3fab111403e5c4b508dbb3711004"
CATEGORY = "BIOCHEMICAL_REACTION_SUBSTRATE"
TABLE = "material_inventory_categories.tsv"
CLASSES = "reviewed_material_classes.tsv"
REPORT = "reports/reviewed_rhea_classes_20261208/"
EXPECTED_HEADER = "mim_id\tingredient_type\tnative_identifier\trecord_mapping_status\tdefinition_sha256\towner_sha256"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def class_rows(data):
    require(
        data.endswith(b"\n") and b"\r" not in data and b"\0" not in data, "Bad class TSV newline"
    )
    lines = data.decode()[:-1].split("\n")
    require(lines[0] == EXPECTED_HEADER, "Unexpected physical class columns")
    rows = [line.split("\t") for line in lines[1:]]
    require(all(len(row) == 6 for row in rows), "Unexpected physical class column width")
    return rows


def verify(repo, directory, only=None):
    def git(revision, path):
        return subprocess.check_output(["git", "-C", str(repo), "show", revision + ":" + path])

    def prior(name):
        return git(PRIOR, "docs/data/" + name)

    proof_raw = git(NATIVE, REPORT + "native-readback.json")
    require(
        sha(proof_raw) == "05c81929b01aaa476889330c33bef758b645d49117f311c8b438859037d55bcb",
        "Unrecognized native readback",
    )
    proof = json.loads(proof_raw)
    manifest = git(NATIVE, REPORT + "full-review/residual.tsv")
    require(sha(manifest) == proof["original_review_manifest_sha256"], "Wrong scientific review")
    science = {row["source_id"]: row for row in read_rows(manifest, "\t")}
    selected = {i: r for i, r in proof["owners"].items() if only is None or i == only}
    require(
        selected
        and len(proof["owners"]) == 618
        and proof["new_owners"] == 618
        and proof["source_binding_edges_added"] == 0,
        "Wrong native cohort",
    )
    previous = prior(TABLE)
    table = (directory / TABLE).read_bytes()
    require(table.startswith(previous), "Original metadata changed")
    categories = category_rows(table)
    require(len(categories) == 5529 + len(selected), "Wrong category membership")
    current = categories[5529:]
    class_data = (directory / CLASSES).read_bytes()
    classes = class_rows(class_data)
    require(
        [v[0] for v in classes] == [r["mim_id"] for r in current] == sorted(selected),
        "Wrong class membership or order",
    )
    for cat, cls in zip(current, classes, strict=True):
        mid, typ, sid, status, definition, owner_digest = cls
        rec = selected[mid]
        row = science[sid]
        require(
            rec["new_owner"]
            and row["action"] == "PROPOSE_AT_DECLARED_SCOPE"
            and sid not in proof["existing_holds"]
            and row["identity_scope"] == "chemical_class",
            "Unapproved class",
        )
        require(
            mid == rec["mim_id"]
            and sid
            == rec["source_id"]
            == rec["chebi_id"]
            == cat["source_material_id"]
            == cat["native_identifier"]
            and typ == rec["ingredient_type"] == "CHEMICAL_CLASS"
            and status == cat["record_mapping_status"] == rec["record_mapping_status"] == "MAPPED",
            "Incorrect flat type or owner fields",
        )
        require(
            definition == row["authority_definition_sha256"] == rec["authority_definition_sha256"]
            and owner_digest == cat["owner_sha256"] == rec["owner_sha256"]
            and rec["inventory_categories"] == [cat["inventory_category"]] == [CATEGORY]
            and cat["source"] == "Rhea"
            and cat["source_role"] == "reaction_input"
            and cat["source_evidence_sha256"] == row["source_evidence_sha256"]
            and cat["identity_evidence_sha256"] == row["material_proof_sha256"],
            "Incorrect flat class authority",
        )
    ordinary = {
        "ingredients.json",
        "label_index.csv",
        *(
            scope + "_ingredients." + end
            for scope in ("all", "mapped")
            for end in ("csv", "json", "md")
        ),
    }
    require(
        {p.name for p in directory.iterdir()} == ordinary | {CLASSES, TABLE},
        "Unexpected class products",
    )
    products = flat_products(directory, ordinary, selected, prior)
    products[TABLE] = {
        "previous": 5529,
        "added": len(selected),
        "rows": len(categories),
        "sha256": sha(table),
    }
    products[CLASSES] = {"rows": len(classes), "sha256": sha(class_data)}
    return {
        "native_revision": NATIVE,
        "prior_flat_revision": PRIOR,
        "native_readback_sha256": sha(proof_raw),
        "reviewed_manifest_sha256": sha(manifest),
        "new_classes": len(selected),
        "existing_owners_changed": 0,
        "source_binding_edges_added": 0,
        "existing_class_holds": sorted(proof["existing_holds"]),
        "native_registry_count": proof["registry_count"],
        "products": products,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    p.add_argument("--directory", type=Path, required=True)
    p.add_argument("--only")
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    result = verify(a.repo, a.directory, a.only)
    with a.out.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
