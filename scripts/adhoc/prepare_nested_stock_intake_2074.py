"""Prepare one occurrence-bound material intake for KG-Microbe #2074 (2026-12-09).

Inputs: frozen provider triplet, native nested-position audit, real KG census,
two paired December MIM assets, two native stock reviews and original Git blobs.
Output: reproducible, identifier/hash-only JSON, with no ingredient-graph grant.
"""

import argparse
import csv
import io
import json
import sys
import tarfile
from collections import Counter
from pathlib import Path

import yaml
from prioritize_withheld_mediadive_endpoints import capture, mapping_rows
from rank_nested_mediadive_materials import PINS, ROOT, encoded, provider_uri, require, sha

from mediaingredientmech.identity_projection import revision_files
from mediaingredientmech.stable_ids import LIFECYCLE_PATH, REGISTRY_PATH, parse_registry

sys.path.insert(0, str(ROOT / "scripts"))
import record_review as native

NUMBER = 5980
KEY = f"mediadive.solution:{NUMBER}"
OWNER = "MIM:0002997"
REVISION = "783620bbf7b891aca8e849891b40f255c98f6e98"
COMPANION_REVISION = "3d44f8229e58e9d35783473b71ba2435095e088a"
OWNER_SHA = "4144014788e64526a4f17239854549a54e2a8002904a8faf7bc4e2b574446b37"
ROLES = {
    "primary": (
        "a1b63da1bf4fc0599e66a5d7ee7c43c2269775a7",
        "20261209T161914Z-mediadive-solution-5980-owner",
        "08c12609ca6d92e8f1a48b592f0193c8c6564ea703ff9e359da97b505b66ea40",
        "26eda19eed44ab500573fb380fded59fc7a0bd556659d0a192ddb0b23ffa5129",
    ),
    "skeptic": (
        "6bbd0b69f515e9311600a5b84fd198cac40cd9a8",
        "20261209T162601Z-mediadive-5980-stock-skeptic",
        "75604ee40064183e29f828d474dbfe662b6aa2f28ff4155bfd3141939539fd9a",
        "6cbc61b43a4e532526837f1bb48e3048782d736421b313644086256ebcf61ae7",
    ),
}


def original_positions(directory):
    catalogue, media, solutions = (
        json.loads(capture(directory / f"{key}.json", key, PINS))
        for key in ("catalogue", "media_detailed", "solutions")
    )
    definition = solutions[str(NUMBER)]
    require(type(definition["id"]) is int and definition["id"] == NUMBER, "Wrong child definition")
    positions = {}
    parents = set()
    copies = 0
    for entry in catalogue["data"]:
        for embedded in media[str(entry["id"])].get("solutions", []):
            parent = str(embedded["id"])
            original = solutions[parent]
            parents.add(parent)
            if "recipe" not in embedded and "steps" not in embedded:
                continue
            require(encoded(embedded) == encoded(original), "Embedded and standalone parent differ")
            copies += parent == str(NUMBER)
            for pos, row in enumerate(embedded.get("recipe") or [], 1):
                if row.get("solution_id") == NUMBER:
                    locator = f"mediadive.solution:{parent}#recipe/{pos}"
                    positions[locator] = encoded(row)
    standalone = {
        f"mediadive.solution:{parent}#recipe/{pos}": encoded(row)
        for parent in parents
        for pos, row in enumerate(solutions[parent].get("recipe") or [], 1)
        if row.get("solution_id") == NUMBER
    }
    require(
        len(positions) == copies == 308 and standalone == positions, "Nested source scope differs"
    )
    return definition, positions


def bind_coordinate(locator, raw_row, entry, stock_name):
    row = json.loads(raw_row)
    require(
        type(row.get("solution_id")) is int
        and row["solution_id"] == NUMBER
        and row.get("compound_id") is None
        and row.get("solution") == stock_name
        and entry["source_assertion_id"] == locator
        and entry["retained_identifier"] == KEY
        and entry["source_input_sha256"] == PINS["solutions"]
        and entry["disposition"] == "native_reference_retained"
        and entry["child_status"] == "present"
        and entry["source_record"].encode() == raw_row
        and entry["source_record_sha256"] == sha(raw_row),
        "Original nested material role, location, row or retained recipe identity differs",
    )
    return {
        "coordinate_sha256": sha(locator.encode()),
        "source_record_sha256": sha(raw_row),
        "native_audit_row_sha256": sha(encoded(entry)),
    }


def retained_positions(ledger, census, positions):
    scope = json.loads(capture(census, "census", PINS))["mediadive_nested_solutions"]
    reader = csv.DictReader(
        io.StringIO(capture(ledger, "audit", PINS).decode()), delimiter="\t", quoting=csv.QUOTE_NONE
    )
    entries = {}
    for row in reader:
        locator = row["source_assertion_id"]
        require(locator not in entries, "Duplicate nested source coordinate in the native audit")
        entries[locator] = row
    counts = Counter(row["retained_identifier"] for row in entries.values())
    selected = {loc: row for loc, row in entries.items() if row["retained_identifier"] == KEY}
    require(
        len(entries) == scope["occurrences"] == 4821
        and counts == scope["occurrences_by_source_solution"]
        and len(counts) == 1960
        and counts[KEY] == len(positions) == 308
        and selected.keys() == positions.keys()
        and scope["reviewed_whole_material_occurrences"] == 0,
        "Incomplete native nested census",
    )
    return selected


def stock_owner(companion, external):
    sssom = capture(external, "sssom", PINS)
    with tarfile.open(fileobj=io.BytesIO(capture(companion, "companion", PINS)), mode="r:gz") as ar:
        meta = json.load(ar.extractfile("manifest.json"))
        require(
            meta["source_revision"] == COMPANION_REVISION
            and meta["sssom_package_sha256"] == sha(sssom)
            and ar.extractfile("mim-reviewed-sssom.tar.gz").read() == sssom,
            "MIM pair differs",
        )
        (owner,) = (
            r for r in mapping_rows(ar, "registered-identities.tsv") if r["mim_id"] == OWNER
        )
        (node,) = (r for r in mapping_rows(ar, "mim_nodes.tsv") if r["id"] == OWNER)
    with tarfile.open(fileobj=io.BytesIO(sssom), mode="r:gz") as ar:
        for member in (
            "mapping-dispositions.tsv",
            "ingredient_mappings.sssom.tsv",
            "withheld_mappings.sssom.tsv",
        ):
            require(
                all(r["subject_id"] != OWNER for r in mapping_rows(ar, member)),
                "New external assertion",
            )
    path = owner["source_record"]
    registry, lifecycle = str(REGISTRY_PATH), str(LIFECYCLE_PATH)
    inputs = [path, registry, lifecycle]
    blobs = revision_files(ROOT, REVISION, inputs)
    require(
        revision_files(ROOT, COMPANION_REVISION, inputs) == blobs,
        "Package and reviewed source differ",
    )
    require(
        sha(blobs[registry]) == meta["registry_sha256"]
        and sha(blobs[lifecycle]) == meta["lifecycle_sha256"],
        "Original MIM identity ledgers differ",
    )
    states = parse_registry(blobs[registry], blobs[lifecycle]).states
    require(
        states[OWNER] == ("active", "")
        and owner["ingredient_node"] == "true"
        and owner["registry_status"] == "active"
        and not owner["replaced_by"]
        and owner["supported_sssom_rows"] == owner["withheld_sssom_rows"] == "0"
        and sha(blobs[path]) == owner["owner_sha256"] == OWNER_SHA,
        "Frozen owner differs",
    )
    record = yaml.safe_load(blobs[path])
    require(
        record["mim_id"] == OWNER
        and node["source_record"] == path
        and node["name"] == record["preferred_term"]
        and record["mapping_status"] == owner["mapping_status"] == "MAPPED"
        and record["ingredient_type"]
        == owner["ingredient_type"]
        == node["ingredient_type"]
        == "STOCK_SOLUTION",
        "Native whole-stock identity differs",
    )
    for field in ("component_assertion", "ontology_mapping"):
        require(
            any(provider_uri(e.get("source")) == KEY for e in record[field]["evidence"]),
            f"Missing explicit {field} supplier link",
        )
    return {
        "mim_id": OWNER,
        "path": path,
        "owner_sha256": OWNER_SHA,
        "registry_sha256": meta["registry_sha256"],
        "lifecycle_sha256": meta["lifecycle_sha256"],
        "declaration_sha256": sha(encoded(owner)),
        "ingredient_node_sha256": sha(encoded(node)),
        "reviewed_source_revision": REVISION,
        "companion_source_revision": COMPANION_REVISION,
        "ingredient_type": "STOCK_SOLUTION",
        "external_assertions": 0,
    }


def scientific_reviews(owner):
    evidence = {
        "primary": {
            "provider": PINS["solutions"],
            "native": OWNER_SHA,
            "registry": PINS["companion"],
            "producer": PINS["audit"],
            "gate": PINS["census"],
        },
        "skeptic": {
            "provider": PINS["solutions"],
            "second-view": PINS["media_detailed"],
            "owner": OWNER_SHA,
            "register": PINS["companion"],
            "alternatives": PINS["solutions"],
        },
    }
    reviewed = {}
    for role, (revision, name, ypin, mpin) in ROLES.items():
        prefix = f"reviews/structured/{name}/review"
        ypath, mpath = prefix + ".yaml", prefix + ".md"
        blobs = revision_files(ROOT, revision, [ypath, mpath])
        require(
            sha(blobs[ypath]) == ypin and sha(blobs[mpath]) == mpin, "Changed scientific review"
        )
        doc = native.parse_review_bundle(
            ypath, blobs[ypath], blobs[mpath], ROOT / "schema/record_review.yaml"
        )
        require(
            native.source_provenance(ROOT, doc)["status"] == "git_commit_verified",
            "Unverified native source",
        )
        (target,) = doc["targets"]
        (assessment,) = doc["assessments"]
        require(
            doc["scientific_review"] is True
            and doc["completion"] == "completed"
            and doc["verdict"] == "pass_with_limitations"
            and doc["source"]["git_revision"] == REVISION
            and target["path"] == owner["path"]
            and target["label"] == OWNER
            and target["target_id"] == "stock-5980"
            and assessment["outcome"] == "supported"
            and assessment["target_ids"] == ["stock-5980"]
            and all(c["status"] == "passed" for c in doc["checks"] if c["required"])
            and {e["evidence_id"]: e["snapshot_sha256"] for e in doc["evidence"]} == evidence[role],
            "Native scientific assessment or evidence differs",
        )
        independence = doc["reviewer"]["independence"]
        require(
            independence == ("self_review" if role == "primary" else "independent"),
            "Wrong scientific role",
        )
        reviewed[role] = {
            "review_id": name,
            "revision": revision,
            "yaml_sha256": ypin,
            "markdown_sha256": mpin,
            "assessment_id": assessment["assessment_id"],
            "target_id": target["target_id"],
            "independence": independence,
            "outcome": assessment["outcome"],
        }
    return reviewed


def prepare(args):
    definition, positions = original_positions(args.raw)
    entries = retained_positions(args.ledger, args.census, positions)
    owner = stock_owner(args.companion, args.sssom)
    reviews = scientific_reviews(owner)
    locators = sorted(entries)
    if args.canary:
        locators = locators[:1]
    rows = sorted(
        (
            bind_coordinate(loc, positions[loc], entries[loc], definition["name"])
            for loc in locators
        ),
        key=lambda r: r["coordinate_sha256"],
    )
    require(len({r["coordinate_sha256"] for r in rows}) == len(rows), "Duplicate coordinate digest")
    return {
        "profile": "mediadive-nested-stock-intake-2074-v1",
        "selection": "canary" if args.canary else "complete",
        "source_id": KEY,
        "source_definition_sha256": sha(encoded(definition)),
        "source_files_sha256": PINS,
        "owner": owner,
        "scientific_scope": "source_defined_whole_stock",
        "reviews": reviews,
        "candidate_role": "ingredient",
        "retained_native_role": "nested_recipe_reference",
        "original_cohort_positions": len(entries),
        "packet_positions": len(rows),
        "graph_positions_admitted": 0,
        "production_release_approval": False,
        "coordinates_sha256": sha(encoded(rows)),
        "coordinates": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "ledger", "census", "companion", "sssom", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument(
        "--canary", action="store_true", help="Bind one original position through the same intake"
    )
    args = parser.parse_args()
    raw = json.dumps(prepare(args), indent=2, sort_keys=True, ensure_ascii=False).encode() + b"\n"
    with args.out.open("xb") as stream:
        stream.write(raw)
    require(args.out.read_bytes() == raw, "Persisted intake differs")
    print(sha(raw))


if __name__ == "__main__":
    main()
