"""Project and read back the single native source-defined polymer on its real class predecessor, 2026-12-08."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import export_reviewed_class_flat_rows as classes  # noqa: E402
import export_selected_substrate_flat_rows as flat  # noqa: E402
from verify_reviewed_class_flat_rows import class_rows  # noqa: E402
from verify_reviewed_reaction_flat_rows import category_rows  # noqa: E402

NATIVE = "9d1a9887f194741fc9301f118db70e8f5914fccb"
PRIOR = "46fd6e8f6391d31a9e3209f8607c2067ada29f3e"
PROOF = "e617f2205975ca9feeb5d78e1d4b0a55eb0ba9dde8528907293ad577c1dd29f2"
MID = "MIM:0009437"
SID = "rheav:Compound_14707"
SSSOM = "mappings/ingredient_mappings.sssom.tsv"


def owner():
    raw = flat.blob(NATIVE, "reports/rhea_local_ingredient_20261208/native-readback.json")
    flat.require(flat.sha(raw) == PROOF, "Changed native polymer receipt")
    proof = json.loads(raw)
    flat.require(
        set(proof["owners"]) == {MID}
        and proof["new_owners"] == 1
        and proof["external_assertions_added"] == proof["source_binding_edges_added"] == 0
        and proof["registry_count"] == 9437,
        "Wrong source-local cohort",
    )
    src = proof["owners"][MID]
    row_bytes = flat.blob(NATIVE, src["owner_path"])
    flat.require(
        flat.sha(row_bytes) == src["owner_sha256"]
        and src["owner_path"] == "data/ingredients/unmapped/Linear_maltodextrin.yaml",
        "Unrecognized native record bytes",
    )
    rec = yaml.safe_load(row_bytes)
    old = flat.blob(PRIOR, flat.REGISTRY)
    new = flat.blob(NATIVE, flat.REGISTRY)
    flat.require(
        new.startswith(old)
        and flat.sha(new) == proof["registry_sha256"]
        and flat.blob(proof["baseline"], flat.REGISTRY) == old,
        "Changed mint evidence",
    )
    appended = flat.parsed(old.splitlines(keepends=True)[0] + new[len(old) :], "\t")
    flat.require(
        len(appended) == 1 and appended[0]["mim_id"] == MID and appended[0]["status"] == "active",
        "Wrong native mint",
    )
    sssom = flat.blob(NATIVE, SSSOM)
    flat.require(
        sssom == flat.blob(PRIOR, SSSOM)
        and flat.sha(sssom) == proof["canonical_sssom_sha256"]
        and not any(line.startswith((MID + "\t").encode()) for line in sssom.splitlines()),
        "Unmapped polymer received an external assertion",
    )
    ev = validate_owner_fields(rec, src, MID, SID, "UNMAPPED_0854")
    return rec, src, ev, proof


def validate_owner_fields(rec, src, mid, sid, identifier):
    """Read the full native source-local polymer identity and prohibit external or individual fields."""
    flat.require(
        rec["mim_id"] == src["mim_id"] == mid
        and rec["preferred_term"] == src["label"]
        and rec["identifier"] == src["native_identifier"] == identifier
        and rec["ingredient_type"] == src["ingredient_type"] == "CHEMICAL_CLASS"
        and rec["mapping_status"] == src["record_mapping_status"] == "UNMAPPED",
        "Changed local owner or scope",
    )
    flat.require(
        src["external_target"] is None
        and src["chebi_id"] is None
        and not any(
            rec.get(k)
            for k in (
                "ontology_mapping",
                "additional_ontology_mappings",
                "chemical_properties",
                "components",
                "occurrence_statistics",
            )
        ),
        "External or individual data on local polymer",
    )
    ev = rec["curation_history"][-1]["inventory_category_evidence"]
    flat.require(
        ev["original_source_key"]
        == src["source_id"]
        == "KGMVOCABv1:" + flat.sha(("rhea_mappings\0endpoint\0" + sid).encode())
        and ev["source_name_sha256"] == flat.sha(rec["preferred_term"].encode())
        and ev["polymer_index"] == "n"
        and ev["source_material_id"] == src["source_material_id"] == sid,
        "Original whole material differs",
    )
    flat.require(
        rec["inventory_categories"]
        == src["inventory_categories"]
        == [ev["category"]]
        == [classes.previous.CATEGORY]
        and ev["source"] == "Rhea"
        and ev["source_role"] == "reaction_input"
        and ev["source_evidence_sha256"] == src["source_evidence_sha256"]
        and ev["identity_evidence_sha256"] == src["identity_evidence_sha256"],
        "Invalid material role or adjudicated identity",
    )
    return ev


def materials():
    rec, src, ev, proof = owner()
    with tempfile.TemporaryDirectory() as tmp:
        lists, browser, rename = flat.maintained_exporters(Path(tmp).resolve())
        data, selected = flat.assemble_records(
            argparse.Namespace(flat_base=PRIOR, revision=NATIVE),
            [(rec, src["owner_path"].removeprefix("data/ingredients/"))],
            lists,
            browser,
        )
    flat.require(selected == {MID}, "Wrong new owner in ordinary flat products")
    cat_name = classes.previous.TABLE
    hist = flat.blob(PRIOR, "docs/data/" + cat_name)
    old_class = flat.blob(PRIOR, "docs/data/" + classes.CLASS_TABLE)
    flat.require(
        flat.sha(hist) == "9bff4da0d53339170acfab474a772c85dc7bdb1646549a8c37fc84541ad93b85"
        and flat.sha(old_class)
        == "de67fc062a7bd59ee9cb315747d6886a3593a59489d79b9a68a7017d65cb8ffe",
        "Changed prior class metadata",
    )
    cat_row = [
        MID,
        rec["identifier"],
        "UNMAPPED",
        ev["category"],
        "Rhea",
        "reaction_input",
        SID,
        src["source_evidence_sha256"],
        src["identity_evidence_sha256"],
        src["owner_sha256"],
    ]
    data[cat_name] = hist + classes.tsv([cat_row])
    class_row = [MID, "CHEMICAL_CLASS", rec["identifier"], "UNMAPPED", "", src["owner_sha256"]]
    data[classes.CLASS_TABLE] = old_class + classes.tsv([class_row])
    cats = category_rows(data[cat_name])
    scoped = class_rows(data[classes.CLASS_TABLE])
    flat.require(
        len(cats) == 6148
        and list(cats[-1].values()) == cat_row
        and len(scoped) == 619
        and scoped[-1] == class_row,
        "Bad source-only class metadata",
    )
    for scope in ("all", "unmapped"):
        index = json.loads(data[scope + "_ingredients.json"])
        previous = json.loads(flat.blob(PRIOR, "docs/data/" + scope + "_ingredients.json"))
        row = [r for r in index if r["mim_id"] == MID]
        flat.require(
            len(row) == 1
            and [r for r in index if r["mim_id"] != MID] == previous
            and row[0]["identifier"] == rec["identifier"]
            and not row[0].get("ontology_id")
            and row[0]["mapping_status"] == "UNMAPPED"
            and row[0]["occurrence_statistics_state"] == "MISSING",
            "Incorrect archived flat source-only identity",
        )
    return data, rename, proof


def main():
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--out", type=Path)
    g.add_argument("--verify", type=Path)
    p.add_argument("--receipt", type=Path)
    a = p.parse_args()
    files, rename, proof = materials()
    target = a.verify or a.out
    if a.out:
        flat.publish(files, a.out, rename)
    for n, raw in files.items():
        flat.require((target / n).read_bytes() == raw, "File readback differs: " + n)
    if a.receipt:
        result = {
            "native_revision": NATIVE,
            "prior_flat_revision": PRIOR,
            "native_owner_readback_sha256": PROOF,
            "mim_id": MID,
            "source_material_id": SID,
            "registry_count": proof["registry_count"],
            "chemical_class_rows": 619,
            "category_rows": 6148,
            "flat_owners": len(json.loads(files["all_ingredients.json"])),
            "external_assertions_added": 0,
            "source_binding_edges_added": 0,
            "products": {n: flat.sha(raw) for n, raw in sorted(files.items())},
        }
        with a.receipt.open("x") as f:
            json.dump(result, f, sort_keys=True, indent=2)
            f.write("\n")


if __name__ == "__main__":
    if not sys.flags.isolated:
        sys.exit(subprocess.call([sys.executable, "-I", "-B", __file__, *sys.argv[1:]]))
    main()
