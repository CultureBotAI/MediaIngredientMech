"""Reconcile the native one-coordinate NaCl request with the M1/M5 intake.

Issue #1829, 2026-12-09. Reads original MediaDive inputs, the reviewed MIM
archive, original graph intake and two registry owners. Emits a compact JSON
receipt with the selected scientific target and native review input digests.
"""

import hashlib
import json
from pathlib import Path

import yaml

from mediaingredientmech.export import source_bindings
from mediaingredientmech.review_claims import payload_sha256


ROOT = Path(__file__).resolve().parents[2]
REQUEST = "reports/successor_sssom_20261208/mediadive-nacl-native/proposed-request.json"
INTAKE = ".temp/nacl-source-canary/graph-intake.json"
CATALOGUE = ".temp/mediadive-release-inputs/mediadive-catalog-download.json"
OTHER = "data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml"
COORDINATE = "mediadive.solution:171#recipe/3"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verified(path, expected):
    data = (ROOT / path).read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, f"Input changed: {path}")
    return data


def inspect():
    intake_hash = "8425993681249ff9b3a51b8e72cb63b610eebbd56dce5defbf2f91699b912c91"
    intake = json.loads(verified(INTAKE, intake_hash))
    request = json.loads(
        verified(REQUEST, "34a93b9780c89faab2ebb5c30ec0edbaba9181c58655558d23671237dbdab79a")
    )
    native = source_bindings.inspect_candidates(ROOT, Path(REQUEST))
    (payload,) = native["payloads"]
    (target,) = native["targets"]
    refs = request["sources"]
    hashes = dict(native["inputs"])
    other_hash = "6b7e7c1ac17563f97820c1be38f097f9abb6fef44bf4ae639acfdff6569e9be6"
    other = yaml.safe_load(verified(OTHER, other_hash))
    owner = yaml.safe_load(verified(refs["owner"]["path"], intake["current_owner_sha256"]))
    require(
        (owner["mim_id"], owner["ingredient_type"], owner["preferred_term"])
        == ("MIM:0001837", "SINGLE_INGREDIENT", "NaCl")
        and (other["mim_id"], other["ingredient_type"]) == ("MIM:0002722", "NAMED_MEDIUM"),
        "Competing material identity changed",
    )
    catalogue = json.loads(verified(CATALOGUE, intake["inputs"]["catalogue"]))
    (item,) = (r for r in catalogue["data"] if r["id"] == 43)
    require(
        (item["name"], item["ChEBI"], item["CAS-RN"]) == ("NaCl", 26710, "7647-14-5"),
        "Provider identity changed",
    )
    solution = json.loads(verified(refs["solutions"]["path"], intake["inputs"]["solutions.json"]))[
        "171"
    ]
    medium = json.loads(
        verified(refs["media_detailed"]["path"], intake["inputs"]["media_detailed.json"])
    )["101"]
    record = solution["recipe"][2]
    require(
        medium["solutions"] == [solution]
        and not medium["medium"].get("description")
        and not solution.get("steps")
        and medium["medium"]["name"] == "NUTRIENT AGAR or BROTH WITH NaCl"
        and solution["name"] == "Main sol. 101"
        and (record["compound_id"], record["compound"], record["unit"], record["optional"])
        == (43, "NaCl", "g", 0)
        and not record.get("condition")
        and not record.get("attribute"),
        "Original constituent or parent context differs",
    )
    require(
        (payload_sha256(record), payload_sha256(solution), payload_sha256(medium))
        == (
            intake["source_row_sha256"],
            intake["source_solution_sha256"],
            intake["source_medium_context_sha256"],
        ),
        "Native source and graph intake refer to different originals",
    )
    require(
        payload["source_id"] == intake["source"]
        and payload["owner_id"] == intake["proposed_permanent_source_owner"]
        and target["semantic_digest"]["sha256"] == payload_sha256(payload),
        "Native target or candidate owner differs",
    )
    (held,) = payload["final_mapping"]["owner_assertions"]
    require(
        held
        == {
            "position": 2048,
            "sha256": intake["external_assertion_sha256"],
            "predicate": "skos:exactMatch",
            "object": "CHEBI:26710",
            "disposition": "WITHHOLD",
        },
        "External mapping disposition changed",
    )
    coverage = payload["coverage"]
    (selected,) = (r for r in coverage if r["scope"] == "SELECTED")
    require(
        selected["coordinate"] == intake["locator"] == COORDINATE
        and selected["medium_detail_copies"] == 1
        and selected["source_row_sha256"] == intake["source_row_sha256"]
        and len(coverage) == intake["current_source_census"]["occurrences"] == 1654
        and sum(r["scope"] == "OPEN" for r in coverage) == 1653,
        "Native coordinate partition differs",
    )
    hashes.update(
        {
            OTHER: other_hash,
            CATALOGUE: intake["inputs"]["catalogue"],
            INTAKE: intake_hash,
            REQUEST: hashlib.sha256((ROOT / REQUEST).read_bytes()).hexdigest(),
        }
    )
    return {
        "status": native["status"],
        "target": target,
        "inputs": hashes,
        "selected": selected,
        "open_count": 1653,
        "source_positions": len(coverage),
        "owner": owner["mim_id"],
        "held_external_assertion": held,
        "source_decisions_added": 0,
    }


if __name__ == "__main__":
    print(json.dumps(inspect(), indent=2, sort_keys=True))
