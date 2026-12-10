"""Prepare one native MIM source identity inspection for KG-Microbe #2002, 2026-12-09.

Read the frozen material inventory, current MIM records, and the KG declaration
and quinic-acid readbacks at an explicit Git commit. Write the unsigned request
and its source tables under the MIM root. No chemical or source decision is made.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

from audit_bacdive_source_key_roundtrip import INVENTORY, LEDGER, PREFIX, pinned_rows

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

ROOT = Path(__file__).resolve().parents[2]
OUT = Path("reports/bacdive_quinic_source_review_20261209")
KEY = PREFIX + "%28-%29-quinic%20acid"
BASE = "https://kghub.org/kg-microbe/index.html#bacdive.material-label:"
OWNER = "data/ingredients/mapped/(-)-quinic_Acid.yaml"
REVIEW = "reports/successor_sssom_20261208/mapping-review.json"
KG_DOCS = "docs/bacdive-material-readback-2002/"
ORIGINAL = KG_DOCS + "quinic-occurrences/source-full.json"
WRITER = KG_DOCS + "quinic-occurrences/writer-full.json"
CATALOGUE = KG_DOCS + "quinic-canary.json"
PREFIXMAP = "kg_microbe/transform_utils/prefixmap.json"
KG_PINS = {
    ORIGINAL: "842183886c2cd3493803ff67e10a655b640acc89dd0b5fa84ff17c6c72314dd6",
    WRITER: "4be31c84ab9444bc7f224e9bfa8629d896cc5269cd6f89b10122113453326e6c",
    CATALOGUE: "feb1bc6473fcf32a25121e2da7e4742e59c443c509e1c0301b0aad6015be40ae",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def document(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def table(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode("utf-8")


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def load_kg(root, revision):
    require(re.fullmatch(r"[0-9a-f]{40}", revision), "A full KG commit is required")
    raw = {name: git(root, "show", f"{revision}:{name}") for name in [PREFIXMAP, *KG_PINS]}
    for name, expected in KG_PINS.items():
        require(sha(raw[name]) == expected, f"Different frozen readback: {name}")
    require(json.loads(raw[PREFIXMAP]).get(PREFIX[:-1]) == BASE, "Different KG namespace")
    return raw


def prepare(inventory, kg_root, revision):
    kg = load_kg(kg_root, revision)
    source, writer = (json.loads(kg[name]) for name in (ORIGINAL, WRITER))
    (material,) = json.loads(kg[CATALOGUE])["materials"]
    ledger = ROOT / "reports/bacdive_typed_inventory_131/material-counts.tsv"
    (row,) = (row for row in pinned_rows(ledger, LEDGER) if row["source_key"] == KEY)
    roles = [row for row in pinned_rows(inventory, INVENTORY) if row["source_id"] == KEY]
    literal = row["literal_material"]
    require(PREFIX + quote(literal, safe="") == KEY, "Original spelling differs")
    require(
        len(roles) == 6
        and all(r["label"] == literal and r["target_id"] == "CHEBI:17521" for r in roles),
        "Frozen catalogue or native inventory differs",
    )
    require(
        all(
            e["source_key"] == KEY and e["native_chemical_id"] == row["native_chemical_id"]
            for e in (source, writer, material)
        ),
        "KG source or endpoint differs",
    )
    require(
        source["proposed_mim_owner"] == row["proposed_mim_owner"] == "MIM:0000002",
        "Permanent owner differs",
    )
    coordinates = {c["coordinate_sha256"]: c for c in source["selected"]}
    observed = {c["coordinate_sha256"]: c for c in writer["material_coordinates"]}
    no_predicate = set(writer["fields_without_native_predicate"])
    require(
        len(coordinates) == len(source["selected"]) == int(row["label_and_id"]) == 96
        and len(observed) == len(writer["material_coordinates"]) == 94
        and len(no_predicate) == 2
        and observed.keys().isdisjoint(no_predicate)
        and observed.keys() | no_predicate == coordinates.keys()
        and all(coordinates[key] == value for key, value in observed.items()),
        "Source coordinates or native writer coverage differ",
    )
    occurrences = [
        {
            "source_key": KEY,
            **c,
            "focused_writer_result": (
                "emitted_native_endpoint"
                if c["coordinate_sha256"] in observed
                else "no_eligible_predicate"
            ),
        }
        for c in source["selected"]
    ]
    review_raw = (ROOT / REVIEW).read_bytes()
    require(
        sha(review_raw) == "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2",
        "Different successor mapping review",
    )
    review = json.loads(review_raw)
    source_path = ROOT / review["source_sssom"]
    source_bytes = source_path.read_bytes()
    require(sha(source_bytes) == review["source_sha256"], "Different SSSOM table")
    _, _, mappings = read_sssom(source_path, content=source_bytes)
    position = material["sssom_position"]
    decision = review["decisions"][position - 1]
    mapping = mappings[position - 1]
    require(
        decision["source_position"] == position
        and decision["owner_record"] == OWNER
        and decision["disposition"] == "SUPPORTED"
        and decision["row_sha256"] == material["sssom_row_sha256"] == row_sha256(mapping)
        and (mapping["subject_id"], mapping["predicate_id"], mapping["object_id"])
        == ("MIM:0000002", "skos:exactMatch", "CHEBI:17521")
        and sha((ROOT / OWNER).read_bytes()) == material["owner_sha256"],
        "Different reviewed chemical assertion or owner",
    )
    evidence = {
        "kg_repository": "Knowledge-Graph-Hub/kg-microbe",
        "kg_commit": revision,
        "kg_files": {name: sha(raw) for name, raw in kg.items()},
        "kg_prefix": PREFIX[:-1],
        "kg_prefix_base": BASE,
        "source_iri": BASE + KEY[len(PREFIX) :],
        "inventory_sha256": INVENTORY,
        "typed_ledger_sha256": LEDGER,
        "selected_catalogue": material,
        "original_source_sha256": source["original_source_sha256"],
        "original_fields": len(occurrences),
        "native_writer_observations": len(observed),
        "without_eligible_predicate": len(no_predicate),
    }
    products = {
        "nodes.tsv": table([row]),
        "occurrences.tsv": table(occurrences),
        "source-roles.tsv": table(roles),
        "source-evidence.json": document(evidence),
    }
    paths = (
        git(
            ROOT,
            "ls-files",
            "-z",
            "data/ingredients/mapped/*.yaml",
            "data/ingredients/unmapped/*.yaml",
        )
        .decode()
        .split("\0")
    )
    records = {p: sha((ROOT / p).read_bytes()) for p in paths if p}
    ledgers = {
        p: sha((ROOT / p).read_bytes())
        for p in ["data/ids/mim_id_registry.tsv", "data/ids/mim_id_lifecycle.tsv"]
    }
    source_definition = {
        "nodes": str(OUT / "nodes.tsv"),
        "nodes_sha256": sha(products["nodes.tsv"]),
        "occurrences": str(OUT / "occurrences.tsv"),
        "occurrences_sha256": sha(products["occurrences.tsv"]),
        "id_column": "source_key",
        "label_column": "literal_material",
        "occurrence_id_column": "source_key",
        "curie_map": {PREFIX[:-1]: BASE},
    }
    request = {
        "schema_version": 1,
        "capability": "reviewed-source-bindings-v1",
        "source": source_definition,
        "record_inputs": records,
        "ledger_inputs": ledgers,
        "inputs": {str(OUT / p): sha(raw) for p, raw in products.items()},
        "external_review": {"path": REVIEW, "sha256": sha(review_raw)},
        "cases": [
            {
                "source_position": 1,
                "owner_record": OWNER,
                "holds": [],
                "primary": None,
                "skeptic": None,
            }
        ],
    }
    products["source-review.json"] = document(request)
    destination = ROOT / OUT
    destination.mkdir(exist_ok=True, parents=True)
    for name, raw in products.items():
        path = destination / name
        if path.exists():
            require(path.read_bytes() == raw, f"Different existing output: {name}")
        else:
            with path.open("xb") as stream:
                stream.write(raw)
        require(path.read_bytes() == raw, f"Incomplete output: {name}")
    return evidence


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("kg_root", type=Path)
    parser.add_argument("kg_revision")
    args = parser.parse_args()
    print(document(prepare(args.inventory, args.kg_root, args.kg_revision)).decode(), end="")
