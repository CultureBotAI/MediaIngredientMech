"""Prepare the plain MediaDive yeast-extract cohort for KG-Microbe #1985, 2026-12-09.

Reads frozen source, graph, census and MIM files. Writes an unsigned request, native
inspection and counts. Public outputs contain source coordinates and content digests.
"""

import argparse
import csv
import io
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

from prepare_distilled_water_coordinate_request import ORIGINALS
from verify_mediadive_ferrous_coordinates import count_source_edges

from mediaingredientmech.export import source_bindings
from mediaingredientmech.mapping_scope import _load_yaml
from mediaingredientmech.review_claims import payload_sha256

ROOT = Path(__file__).resolve().parents[2]
BOX = ".temp/mediadive-release-inputs/"
WORK = ".temp/mediadive-yeast-extract"
PUBLIC = "reports/successor_sssom_20261208/mediadive-yeast-extract"
LABEL, OWNER, EXTERNAL = "Yeast extract", "MIM:0002661", "FOODON:03315426"
SOURCE = "mediadive.ingredient:16"
CANARY = "mediadive.solution:1351#recipe/1"
HELD = {
    "position": 2976,
    "predicate": "skos:exactMatch",
    "object": EXTERNAL,
    "disposition": "WITHHOLD",
    "sha256": "9fa0511125ace9b949bbad3529b7333a6337ced4008ccc6e5dcdf46354e40694",
}
SOURCES = {
    **{role: (BOX + name, pin) for role, (name, pin) in ORIGINALS.items()},
    "archive": (
        BOX + "mim-reviewed-sssom.tar.gz",
        "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9",
    ),
    "canonical": (
        "mappings/ingredient_mappings.sssom.tsv",
        "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e",
    ),
    "owner": (
        "data/ingredients/mapped/Yeast_Extract.yaml",
        "4d4ebb3d838185ca291e1a592d5b7aaed05dbf7017320eef060f8466cecf79c2",
    ),
    "registry": (
        "data/ids/mim_id_registry.tsv",
        "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7",
    ),
    "lifecycle": (
        "data/ids/mim_id_lifecycle.tsv",
        "58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2",
    ),
    "mapping_review": (
        "reports/successor_sssom_20261208/mapping-review.json",
        "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2",
    ),
}
EXTRA = {
    "catalogue": (
        BOX + "mediadive-catalog-download.json",
        "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    ),
    "edges": (
        BOX + "edges.tsv",
        "699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866",
    ),
    "census": (
        BOX + "census.json",
        "c0e0bc8f09e5696f843db11ff07b33f64f1f8b17424092d09039ee22bc8c5163",
    ),
    "one_percent_stock": (
        "data/ingredients/mapped/jcm_1344_yeast_extract_1_percent_stock.yaml",
        "f0ece42ffc64fb48f206cddc7510d90870fce9227e04109913cc0e73a9d1e3f3",
    ),
    "branded_stock": (
        "data/ingredients/mapped/jcm_1435_oxoid_yeast_extract_10_percent_stock.yaml",
        "72de838a73a537cbf5f1ca2506f54b4e535ad195be7539774a75eb1aedb9623f",
    ),
    "bakers_preparation": (
        "data/ingredients/mapped/nbrc_1407_boiled_bakers_yeast_extract.yaml",
        "3e11dd184347538b876a8fb3211a31457a9d21dab07b15a7f1e00260119c0b11",
    ),
}
MASS_UNITS = {"g", "mg", "g/l", "mg/l"}
TITLE_MATERIAL = re.compile(
    r"yeast|hefe|extract|baker|stock|filtrate|autoly|hydrolys|fresh|substitut|alternative", re.I
)
TITLE_EXPRESS = {(69, 2), (301, 2), (313, 1), (1738, 2), (2196, 2), (3376, 1), (3885, 2)}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def locator(parent, ordinal):
    return f"mediadive.solution:{parent}#recipe/{ordinal}"


def classify(row):
    """Partition all source rows before considering the surrounding material context."""
    attr = (row.get("attribute") or "").strip().lower()
    if "baker's yeast" in attr:
        return "dry_bakers_yeast"
    if row.get("condition"):
        return "other_conditional"
    if "%" in attr:
        return "percentage_in_attribute"
    if attr in {"fresh", "autoclaved", "wako, dried"}:
        return "other_marked_form_or_processing"
    if row["unit"] not in MASS_UNITS:
        return "other_volume_or_percentage_unit"
    if attr:
        return "other_qualified_mass"
    return "plain_mass"


def write_once(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == raw, "Existing product differs: " + str(path))
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    require(path.read_bytes() == raw, "Readback changed: " + str(path))
    return source_bindings.coordinates.sha(raw)


def select(raw):
    parents = json.loads(raw["solutions"])
    details = json.loads(raw["media_detailed"])
    entries, copies = {}, defaultdict(list)
    for key, parent in parents.items():
        require(key == str(parent["id"]), "Original parent identifier differs")
        for order, row in enumerate(parent.get("recipe", []), 1):
            if row.get("compound_id") == 16:
                require(
                    row["compound"] == LABEL and row["optional"] == 0, "Different original material"
                )
                entries[locator(key, order)] = parent, row
    for mid, medium in details.items():
        require(str(medium["medium"]["id"]) == mid, "Different original medium ID")
        for slot, parent in enumerate(medium.get("solutions", [])):
            for order, row in enumerate(parent.get("recipe", []), 1):
                coord = locator(parent["id"], order)
                if row.get("compound_id") != 16 and coord not in entries:
                    continue
                require(
                    coord in entries and entries[coord] == (parent, row),
                    "Different embedded row or parent",
                )
                copies[coord].append((mid, slot, medium))
    require(
        entries.keys() == copies.keys() and len(entries) == 1876, "Different complete denominator"
    )
    require(sum(map(len, copies.values())) == 1922, "Different embedded occurrence count")
    classes, cohort, title_exclusions = Counter(), [], []
    for coord, (parent, row) in entries.items():
        bucket = classify(row)
        classes[bucket] += 1
        if (
            bucket != "plain_mass"
            or row.get("attribute")
            or row["amount"] <= 0
            or parent.get("steps")
            or parent.get("equipment")
            or len(copies[coord]) != 1
            or any(item.get("solution_id") for item in parent["recipe"])
        ):
            continue
        _, _, medium = copies[coord][0]
        if len(medium["solutions"]) != 1 or medium["medium"].get("description"):
            continue
        require(parent["name"].lower().startswith("main sol"), "Different parent scope")
        require(
            any(item.get("compound_id") not in {None, 16} for item in parent["recipe"]),
            "Not a distinct constituent",
        )
        if TITLE_MATERIAL.search(medium["medium"]["name"]):
            title_exclusions.append(coord)
        else:
            cohort.append(coord)
    require(
        set(title_exclusions) == {locator(*key) for key in TITLE_EXPRESS},
        "Different title exclusions",
    )
    require(len(cohort) == 27 and CANARY in cohort, "Different proposed plain cohort")
    return sorted(cohort), entries, copies, dict(classes), sorted(title_exclusions)


def verify(mode):
    require(mode in {"canary", "full"}, "Unknown source selection")
    frozen = {**SOURCES, **EXTRA}
    raw = {role: (ROOT / path).read_bytes() for role, (path, _) in frozen.items()}
    require(
        all(source_bindings.coordinates.sha(raw[k]) == pin for k, (_, pin) in frozen.items()),
        "Input changed",
    )
    entries = json.loads(raw["catalogue"])["data"]
    (catalog,) = [entry for entry in entries if entry["id"] == 16]
    require(
        catalog["name"] == LABEL
        and catalog["CAS-RN"] == "8013-01-2"
        and catalog["ChEBI"] is None
        and catalog["formula"] is None
        and json.loads(raw["compounds"])["16"]["compound"] == LABEL,
        "Catalogue changed",
    )
    owner = _load_yaml(raw["owner"].decode())
    require(
        (owner["mim_id"], owner["preferred_term"], owner["ingredient_type"])
        == (OWNER, LABEL, "UNDEFINED_MIXTURE"),
        "Owner changed",
    )
    distinct = {
        key: _load_yaml(raw[key].decode())["mim_id"]
        for key in ("one_percent_stock", "branded_stock", "bakers_preparation")
    }
    require(
        list(distinct.values()) == ["MIM:0003270", "MIM:0003273", "MIM:0003312"],
        "Different preparation owners",
    )
    cohort, entries, copies, classes, title_exclusions = select(raw)
    selected = [CANARY] if mode == "canary" else cohort
    rows = csv.DictReader(
        io.StringIO(raw["edges"].decode()), delimiter="\t", quoting=csv.QUOTE_NONE
    )
    require(
        count_source_edges(rows, entries, compound_id=16, target=EXTERNAL) == 1876,
        "Different physical graph population",
    )
    census = json.loads(raw["census"])
    (baseline,) = [row for row in census["curation_rows"] if row["source_id"] == SOURCE]
    require(
        baseline
        == {
            "source_id": SOURCE,
            "emitted_kind": "external",
            "endpoint": EXTERNAL,
            "occurrences": 1876,
            "identity_evidence": "missing_current_source_identity_review",
        }
        and census["source_members"]["edges.tsv"]["sha256"] == EXTRA["edges"][1],
        "Different source gate",
    )
    refs = {k: {"path": p, "sha256": pin} for k, (p, pin) in SOURCES.items()}
    request = {
        "schema_version": 1,
        "capability": source_bindings.coordinates.CAPABILITY,
        "sources": refs,
        "source_id": SOURCE,
        "owner_id": OWNER,
        "selected_coordinates": selected,
        "remainder": "OPEN",
        "primary": None,
        "skeptic": None,
    }
    path = ROOT / WORK / f"{mode}-request.json"
    request_sha = write_once(path, request)
    inspection = source_bindings.inspect_candidates(ROOT, path)
    (target,), (payload,) = inspection["targets"], inspection["payloads"]
    require(
        target["semantic_digest"]["sha256"] == payload_sha256(payload)
        and payload["final_mapping"]["owner_assertions"] == [HELD],
        "Different native target or mapping disposition",
    )
    selected_set = set(selected)
    original_coverage = []
    medium_digests = {}
    for coord, (parent, row) in sorted(entries.items()):
        memberships = []
        for mid, slot, medium in copies[coord]:
            if mid not in medium_digests:
                medium_digests[mid] = payload_sha256(medium)
            memberships.append([mid, slot, medium_digests[mid]])
        context = {
            "original_solution_sha256": payload_sha256(parent),
            "medium_copies": sorted(memberships),
        }
        original_coverage.append(
            {
                "coordinate": coord,
                "source_row_sha256": payload_sha256(row),
                "source_context_sha256": payload_sha256(context),
                "medium_detail_copies": len(memberships),
                "scope": "SELECTED" if coord in selected_set else "OPEN",
            }
        )
    require(
        payload["coverage"] == original_coverage
        and inspection["inputs"] == {r["path"]: r["sha256"] for r in refs.values()},
        "Native coordinate or enrolled input differs",
    )
    inspected = write_once(ROOT / WORK / f"{mode}-inspection.json", inspection)
    result = {
        "status": "unsigned_source_identity_proposal",
        "source_id": SOURCE,
        "owner_id": OWNER,
        "request_sha256": request_sha,
        "target_sha256": target["semantic_digest"]["sha256"],
        "inspection_sha256": inspected,
        "source_positions": len(entries),
        "source_parents": len({p["id"] for p, _ in entries.values()}),
        "embedded_positions": sum(map(len, copies.values())),
        "source_row_classes": classes,
        "plain_context_before_title_review": 34,
        "title_deferred": title_exclusions,
        "selected": len(selected),
        "remaining_open": len(entries) - len(selected),
        "native_preparation_owners": distinct,
        "external_assertions": [HELD],
        "baseline_source_census": baseline,
        "source_binding_edges_added": 0,
        "additional_input_sha256": dict(EXTRA.values()),
    }
    write_once(ROOT / WORK / f"{mode}-evidence.json", result)
    if mode == "full":
        write_once(ROOT / PUBLIC / "proposed-coordinate-request.json", request)
        write_once(ROOT / PUBLIC / "proposal-evidence.json", result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["canary", "full"])
    print(json.dumps(verify(parser.parse_args().mode), indent=2, sort_keys=True))
