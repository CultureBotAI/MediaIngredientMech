"""Prepare one unchanged original Madin parent for a material-only writer canary.

Inputs: frozen original CSV, exact native cache/template files, M5 output mirror,
source-key ledger and original KG Git tree. Outputs: private canary inputs and a
public aggregate preflight. No organism or condition values are emitted. 2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import json
import sqlite3
import subprocess
import tarfile
from pathlib import Path
from urllib.parse import quote

import yaml

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / ".temp/madin-material-canary"
KG = "f10fb3909ed32898a54176ca77e509a950d16b84"
TERM = "ethanol"
CURIE = "CHEBI:16236"
RAW_PINS = {
    "madin_etal.csv": "6100fc11679cd9facae65cad37a2969978bc64c3e57984d896f8147f78db6440",
    "chebi.db": "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7",
    "environments.csv": "99299fe635159712f95568783ad3b484230fb31781262f1f6f8bd84db4bc3048",
    "metpo_sheet.tsv": "ec9700569bf5e83d39fe4c29f525c06d3c396adfad2ce0bf33072b8b1a1b1409",
    "metpo-properties.tsv": "8ef8929f3f8d3ed61ba41f062548a3d4d2e058932c522b7ddb3a01d1e06cef63",
    "nlp/output/chebi_ner.tsv": "c7a622ef8b02c2e1f754f0b4048938d878f5306767aff4b0825fc82bbc8f932f",
    "nlp/output/go_ner.tsv": "593123935aa9986a064dffaf33ead492967a9db172bc094e10618692ec51c19f",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def store(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == raw, f"Refusing changed retained {path.name}")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    require(path.read_bytes() == raw, "Persisted bytes differ")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def table(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream, delimiter="\t")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("raw", "kg", "inventory_root", "frozen_output"):
        parser.add_argument("--" + key.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    for name, expected in RAW_PINS.items():
        require(file_sha(args.raw / name) == expected, f"Different original source {name}")
    inventory = args.inventory_root / "source-inputs/other.tsv"
    status = (
        args.inventory_root / "all-source-status-1aadd0e6-with-empirical/material-source-status.tsv"
    )
    require(
        file_sha(inventory) == "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e",
        "Inventory differs",
    )
    require(
        file_sha(status) == "762a3c63e0ae63340265da0c0736b14caf10ef8750a1f73c9b9bb2345ede30f4",
        "Source ledger differs",
    )
    terms = [
        row
        for row in table(inventory)
        if row["producer"] == "Madin et al." and row["label"] == TERM
    ]
    require(
        len(terms) == 2
        and {row["role"] for row in terms} == {"carbon_source", "original_carbon_substrate_label"},
        "Different source views",
    )
    source_ids = {row["source_id"] for row in terms}
    scopes = [
        {
            key: row[key]
            for key in (
                "source_id",
                "material_scope",
                "build_source_decision",
                "build_source_mim_id",
            )
        }
        for row in table(status)
        if row["producer"] == "Madin et al." and row["source_id"] in source_ids
    ]
    require(
        len(scopes) == 2 and all(row["build_source_decision"] == "open" for row in scopes),
        "Source status requires reassessment",
    )
    with (args.raw / "madin_etal.csv").open(newline="") as stream:
        reader = csv.DictReader(stream)
        header = reader.fieldnames
        selected = None
        for ordinal, row in enumerate(reader, 1):
            if TERM in [token.strip() for token in row["carbon_substrates"].split(",")]:
                selected = {"ordinal": ordinal, "parent": row}
                break
    require(selected is not None, "Exact original scalar absent")
    store(
        PRIVATE / "selected-original-parent.json",
        (json.dumps(selected, indent=2, sort_keys=True) + "\n").encode(),
    )
    buff = io.StringIO(newline="")
    writer = csv.DictWriter(buff, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    writer.writerow(selected["parent"])
    canary_csv = buff.getvalue().encode()
    require(
        list(csv.DictReader(io.StringIO(canary_csv.decode()))) == [selected["parent"]],
        "Complete parent changed",
    )
    matches = [
        row
        for row in table(args.raw / "nlp/output/chebi_ner.tsv")
        if row["traits_dataset_term"] == TERM
    ]
    require(
        matches and {row["object_id"] for row in matches} == {CURIE},
        "Native material cache is ambiguous",
    )
    uri = "file:" + quote(str((args.raw / "chebi.db").resolve())) + "?mode=ro"
    with sqlite3.connect(uri, uri=True) as db:
        labels = [
            row[0]
            for row in db.execute(
                "SELECT value FROM statements WHERE subject=? AND predicate='rdfs:label'", (CURIE,)
            )
        ]
        retired = list(
            db.execute(
                "SELECT value FROM statements WHERE subject=? AND predicate IN ('owl:deprecated','IAO:0100001')",
                (CURIE,),
            )
        )
    require(labels == [TERM] and not retired, "Frozen chemical authority differs")
    owner_path = ROOT / "data/ingredients/mapped/Ethanol.yaml"
    owner_raw = owner_path.read_bytes()
    owner = yaml.safe_load(owner_raw)
    require(
        owner["ontology_mapping"]["ontology_id"] == CURIE,
        "MIM candidate refers to another material",
    )
    native = PRIVATE / "native-code"
    archive = PRIVATE / "kg-f10fb390-madin.tar"
    if not archive.exists():
        raw = subprocess.check_output(
            [
                "git",
                "--no-replace-objects",
                "-C",
                str(args.kg),
                "archive",
                KG,
                "kg_microbe",
                "mappings",
                "stopwords.yaml",
            ]
        )
        store(archive, raw)
    if not native.exists():
        native.mkdir(parents=True)
        with tarfile.open(archive) as bundle:
            bundle.extractall(native, filter="data")
    raw_root = native / "data/raw"
    store(raw_root / "one-original-parent.csv", canary_csv)
    for name in RAW_PINS:
        if name in {"madin_etal.csv", "chebi.db"}:
            continue
        store(raw_root / name, (args.raw / name).read_bytes())
        if name.endswith("_ner.tsv"):
            marker = (args.raw / (name + ".complete")).read_bytes()
            require(
                marker.decode().strip() == RAW_PINS[name], "Native cache completion marker differs"
            )
            store(raw_root / (name + ".complete"), marker)
    database = raw_root / "chebi.db"
    if not database.exists():
        subprocess.run(["cp", "-c", str(args.raw / "chebi.db"), str(database)], check=True)
    require(file_sha(database) == RAW_PINS["chebi.db"], "Independent DB clone differs")
    require(
        file_sha(native / "kg_microbe/transform_utils/madin_etal/madin_etal.py")
        == "5535f7e956238c3816b86988eb4ca1f06272b1349aae1ca02db4a75c9363fe9a",
        "Native writer changed",
    )
    require(
        file_sha(native / "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz")
        == "f1314a41ede9b143c595399ada5178e52306364e69b467810cf71e7cdc4be23d",
        "Selected mapping table changed",
    )
    manifest = json.loads((args.frozen_output / "source_finalization.json").read_bytes())
    require(
        file_sha(args.frozen_output / "source_finalization.json")
        == "50516eeaf3727988edd88377787a8827c08ef00b323c783bebfceac6b4add63d",
        "Frozen finalization differs",
    )
    for name, expected in {
        "nodes.tsv": "658d35f2566e9503cb11c1d1383698cc572f1193e68815d5e5b49bc5e904d02d",
        "edges.tsv": "cc4ecda514b5db7673d2e2904d62c6d73e8f24c36ab61df257ffadfc7012451d",
    }.items():
        require(file_sha(args.frozen_output / name) == expected, "Frozen graph member differs")
    nodes = [
        {key: row[key] for key in ("id", "name", "category")}
        for row in table(args.frozen_output / "nodes.tsv")
        if row["id"] == CURIE
    ]
    require(len(nodes) == 1 and nodes[0]["name"] == TERM, "Frozen native material node absent")
    private_subject = "NCBITaxon:" + selected["parent"]["tax_id"]
    original_link = sum(
        row["subject"] == private_subject and row["object"] == CURIE
        for row in table(args.frozen_output / "edges.tsv")
    )
    receipt = {
        "status": "PREFLIGHT_PASSED",
        "material": TERM,
        "chemical_id": CURIE,
        "original_field": "carbon_substrates",
        "selected_complete_parents": 1,
        "original_parent_sha256": sha(canonical(selected["parent"])),
        "canary_csv_sha256": sha(canary_csv),
        "source_files": RAW_PINS,
        "source_views": terms,
        "source_decisions": scopes,
        "existing_mim_owner": {
            "mim_id": owner["mim_id"],
            "path": str(owner_path.relative_to(ROOT)),
            "sha256": sha(owner_raw),
        },
        "native_material_cache_rows": len(matches),
        "frozen_material_node": nodes[0],
        "selected_parent_material_edges_in_frozen_output": original_link,
        "kg_revision": KG,
        "kg_archive_sha256": file_sha(archive),
        "frozen_output_finalizer_code": manifest["finalizer_code"],
        "older_m1_graph_excluded_sha256": "81b8cd6058e5c8a2b7c5062d5713127a52196e38f312959907d89e13b9e4af2c",
        "accepted_source_bindings": 0,
        "new_release_decisions": 0,
        "limits": [
            "Two source views do not mean two substances.",
            "A stable material owner is not source-binding approval.",
            "No organism or condition values are published.",
        ],
    }
    store(
        ROOT / "reports/madin_ethanol_canary/preflight.json",
        (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(),
    )
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
