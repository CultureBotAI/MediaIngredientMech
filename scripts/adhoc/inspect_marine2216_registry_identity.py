"""Inspect original Marine Broth 2216 registry identity evidence, MIM #1960.

Inputs: frozen row/owner, immutable December archive, original mint and actual
KG material tables. Outputs: private captures and material/provenance-only facts.
No recipe, composition, organism or operating-condition values are emitted.
2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BASE = "783620bbf7b891aca8e849891b40f255c98f6e98"
CREATION = "268c03c9b95006b5ae17e2ffc91d6d31f7a02104"
OWNER = "data/ingredients/mapped/Marine_Broth_2216.yaml"
SUBJECT = "MIM:0001605"
OBJECT = "kgmicrobe.ingredient:marine_broth_2216"
PRIVATE = ROOT / ".temp/marine2216-identity"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def require(value, reason):
    if not value:
        raise ValueError(reason)


def git(repo, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args])


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == raw, "Refusing to overwrite different retained input")
        return
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "Persisted bytes differ")


def rows(raw):
    content = "\n".join(line for line in raw.decode().splitlines() if not line.startswith("#"))
    return list(csv.DictReader(io.StringIO(content), delimiter="\t"))


def owner_projection(body):
    item = yaml.safe_load(body)
    mapping = item["ontology_mapping"]
    return {"identifier": item["identifier"], "preferred_term": item["preferred_term"],
            "mim_id": item.get("mim_id"), "ingredient_type": item.get("ingredient_type"),
            "ontology_mapping": {key: mapping.get(key) for key in
                                 ("ontology_id", "ontology_label", "ontology_source", "mapping_quality")},
            "mapping_evidence": [{key: evidence.get(key) for key in ("evidence_type", "source")}
                                 for evidence in mapping.get("evidence", [])],
            "activities": [{key: event.get(key) for key in ("timestamp", "curator", "action", "llm_assisted")}
                           for event in item.get("curation_history", [])]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "kg", "raw"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    mapping = git(ROOT, "show", f"{BASE}:mappings/ingredient_mappings.sssom.tsv")
    review_raw = git(ROOT, "show", f"{BASE}:reports/successor_sssom_20261208/mapping-review.json")
    review = json.loads(review_raw)
    require(sha(mapping) == review["source_sha256"], "Frozen mapping differs")
    row = rows(mapping)[1804]
    require(row["subject_id"] == SUBJECT and row["object_id"] == OBJECT and len(row) == 13, "Different row")
    decision = review["decisions"][1804]
    require(decision["source_position"] == 1805 and decision["row_sha256"] == sha(canonical(row)), "Decision differs")
    require(decision["disposition"] == "WITHHOLD", "Original hold changed")
    owner = git(ROOT, "show", f"{BASE}:{OWNER}")
    require(sha(owner) == review["record_inputs"][OWNER], "Frozen owner differs")
    require((ROOT / OWNER).read_bytes() == owner, "Current owner differs")
    original = git(ROOT, "show", f"{CREATION}:{OWNER}")
    creator = git(ROOT, "show", f"{CREATION}:scripts/add_culturemech_gap_labels.py")
    for name, body in (("frozen-mappings.tsv", mapping), ("frozen-owner.yaml", owner),
                       ("original-owner.yaml", original), ("original-mint.py", creator)):
        write(PRIVATE / name, body)
    archive_bytes = args.archive.read_bytes()
    require(sha(archive_bytes) == "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9", "Different December archive")
    with tarfile.open(args.archive, "r:gz") as archive:
        manifest = json.load(archive.extractfile("manifest.json"))
        held = None
        for name, expected in manifest["files"].items():
            body = archive.extractfile(name).read()
            require(sha(body) == expected, "Changed archive member")
            if name == "withheld_mappings.sssom.tsv":
                held = rows(body)
        require(held is not None and row in held, "Exact held row absent from original archive")
    native_tables = {}
    for name in ("compound_mappings_strict.tsv", "compound_mappings_strict_hydrate.tsv"):
        path = args.raw / name
        body = path.read_bytes()
        write(PRIVATE / name, body)
        parsed = rows(body)
        permitted = ("original", "mapped", "mapping_status", "matching_method", "source")
        matches = [{key: item[key] for key in permitted} for item in parsed
                   if "marine" in item["original"].casefold() and "2216" in item["original"]]
        native_tables[name] = {"sha256": sha(body), "projected_fields": list(permitted),
                               "matching_rows": matches}
    kg_revision = git(args.kg, "rev-parse", "HEAD").decode().strip()
    imported_path = "mappings/culturebotai_reviewed_ingredients.tsv"
    imported = git(args.kg, "show", f"{kg_revision}:{imported_path}")
    write(PRIVATE / "kg-reviewed-ingredients.tsv", imported)
    imported_matches = [{key: item[key] for key in ("ingredient_name", "mim_id", "synonyms", "mapping_status", "kg_microbe_node_id")}
                        for item in rows(imported) if OBJECT in item.values()]
    packet = {"source_revision": BASE, "original_position": 1805, "historical_row": row,
              "row_sha256": sha(canonical(row)), "original_decision": decision,
              "owner_path": OWNER, "owner_sha256": sha(owner)}
    write(ROOT / "reports/marine2216_registry_identity_1960/historical-row.json", (json.dumps(packet, indent=2, sort_keys=True) + "\n").encode())
    facts = {"archive_sha256": sha(archive_bytes), "mapping_sha256": sha(mapping),
             "row_sha256": packet["row_sha256"], "original_decision": decision,
             "frozen_owner": owner_projection(owner), "frozen_owner_sha256": sha(owner),
             "original_owner": owner_projection(original), "original_owner_sha256": sha(original),
             "original_mint_revision": CREATION, "original_mint_script_sha256": sha(creator),
             "native_material_tables": native_tables,
             "kg_reviewed_table": {"revision": kg_revision, "path": imported_path,
                                    "sha256": sha(imported), "matching_rows": imported_matches},
             "release_decisions_added": 0}
    write(ROOT / "reports/marine2216_registry_identity_1960/material-inspection.json", (json.dumps(facts, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps({"row_sha256": packet["row_sha256"], "owner_sha256": sha(owner),
                      "native_material_tables": native_tables, "original_mint_revision": CREATION}, indent=2))


if __name__ == "__main__":
    main()
