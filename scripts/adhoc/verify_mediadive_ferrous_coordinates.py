"""Verify the source, material and KG evidence for the first ferrous sulfate coordinates.

December 9, 2026, KG-Microbe #1985. Reads the native MIM inspection, frozen
MediaDive data, December source graph and ChEBI record. Prints a JSON receipt.
"""

import argparse
import csv
import hashlib
import io
import json
from collections import defaultdict
from pathlib import Path

from mediaingredientmech.export import source_bindings
from mediaingredientmech.mapping_scope import _load_yaml
from mediaingredientmech.review_claims import payload_sha256

SOURCE = "mediadive.ingredient:12"
OWNER = "MIM:0001089"
TARGET = "CHEBI:75836"
LABEL = "FeSO4 x 7 H2O"
REVIEWED_REQUEST = "8b636a16702aad59fcaba483554d863b4d817e443c9b115623e8496a7d7d44b2"
REVIEWED_COVERAGE = "7a0de1a316c4fd7d5280281444b438e6169c090b901e5df28e9e2cc9a6861313"
CANARY = "mediadive.solution:1351#recipe/9"
SELECTION = [
    CANARY,
    "mediadive.solution:3691#recipe/6",
    "mediadive.solution:3725#recipe/9",
    "mediadive.solution:3744#recipe/6",
]
INSPECTIONS = {
    (CANARY,): "15b565d26d94a909c9f51c02d7e7868bc5f621c51ddb53b8701ae1fe0e50eaa9",
    tuple(SELECTION): "24fb8887c55ca37a506c4197ff694db3fe9551155cbbb230fffb05bea3ba3e4d",
}
EXTRA = {
    ".temp/ferrous-source/mediadive-catalog-download.json": "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    ".temp/ferrous-source/chebi-75836.json": "660f9a3e9db82e3aed76c1249472c80cc06883c7d75d7f260fc040d9a6ffce3e",
    ".temp/ferrous-source/census-final.json": "35d8dcfe5b8a03a8fd30e1ea2406c0d5df262fbe6b23a652f45c38166ba97172",
    ".temp/ferrous-source/edges.tsv": "699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866",
    "data/ingredients/mapped/Feso4_X_7h2o.yaml": "417fb42a7b8e26a5c6939f2c868192a868ab86ff82dc3a0a9440f90fd7088316",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def count_source_edges(edges, entries, *, compound_id=12, target=TARGET):
    """Reconcile edges selected by their source record with edges selected by their locator."""
    seen = set()
    for edge in edges:
        locator = edge["source_assertion_id"]
        record = json.loads(edge["source_record"]) if edge["source_record"] else None
        from_ingredient = isinstance(record, dict) and record.get("compound_id") == compound_id
        require(
            from_ingredient == (locator in entries),
            "Graph source ingredient and original coordinate membership differ",
        )
        if locator not in entries:
            continue
        _, item = entries[locator]
        require(
            locator not in seen
            and edge["subject"] == locator.split("#")[0]
            and edge["predicate"] == "biolink:has_part"
            and edge["object"] == target
            and record == item,
            "Different original graph occurrence",
        )
        seen.add(locator)
    require(seen == set(entries), "Graph omits original positions")
    return len(seen)


def verify(root, inspection_path):
    inspection = json.loads(inspection_path.read_bytes())
    (payload,) = inspection["payloads"]
    (target,) = inspection["targets"]
    inventory = {entry["coordinate"]: entry for entry in payload["coverage"]}
    selected = tuple(sorted(k for k, e in inventory.items() if e["scope"] == "SELECTED"))
    require(
        target["semantic_digest"]["sha256"] == payload_sha256(payload) == INSPECTIONS[selected]
        and payload["source_id"] == SOURCE
        and payload["owner_id"] == OWNER,
        "Different native scientific target",
    )
    inputs = {ref["path"]: ref["sha256"] for ref in payload["sources"].values()}
    require(inputs == inspection["inputs"], "Inspection index differs from enrolled source inputs")
    inputs.update(EXTRA)
    captured = {}
    for path, expected in inputs.items():
        content = (root / path).read_bytes()
        require(hashlib.sha256(content).hexdigest() == expected, f"Input changed: {path}")
        captured[path] = content

    def original(filename):
        return json.loads(captured[".temp/ferrous-source/" + filename])

    (catalog,) = (
        entry for entry in original("mediadive-catalog-download.json")["data"] if entry["id"] == 12
    )
    chebi = original("chebi-75836.json")
    require(
        catalog["name"] == LABEL
        and catalog["ChEBI"] == 75836
        and catalog["CAS-RN"] == "7782-63-0"
        and catalog["formula"] == "FeH14O11S"
        and chebi["is_released"] is True
        and chebi["chebi_accession"] == TARGET
        and chebi["name"] == "iron(2+) sulfate heptahydrate"
        and chebi["chemical_data"]["formula"] == "Fe.7H2O.O4S",
        "Material authorities differ",
    )
    owner = _load_yaml(captured[payload["sources"]["owner"]["path"]].decode())
    twin = _load_yaml(captured["data/ingredients/mapped/Feso4_X_7h2o.yaml"].decode())
    require(
        owner["mim_id"] == OWNER
        and owner["preferred_term"] == LABEL
        and owner["identifier"] == TARGET
        and owner["mapping_status"] == "MAPPED"
        and twin["mim_id"] == "MIM:0001090"
        and twin["mapping_status"] == "REJECTED"
        and any(e["action"] == "MERGED_INTO" for e in twin["curation_history"]),
        "Owner or twin differs",
    )
    require(
        payload["final_mapping"]["owner_assertions"]
        == [
            {
                "position": 1213,
                "predicate": "skos:exactMatch",
                "object": TARGET,
                "disposition": "SUPPORTED",
                "sha256": "2b32692cdf3c24a6413e52bcee804f60a343114057deba3ad330bf4013d8ac05",
            }
        ],
        "Released assertion differs",
    )

    parents = original("solutions.json")
    entries = {}
    parent_ids = set()
    for key, parent in parents.items():
        for index, item in enumerate(parent.get("recipe", []), start=1):
            if item.get("compound_id") == 12:
                require(
                    str(parent["id"]) == key and item["compound"] == LABEL,
                    "Original identity differs",
                )
                locator = f"mediadive.solution:{key}#recipe/{index}"
                entries[locator] = (parent, item)
                parent_ids.add(parent["id"])
    require(set(inventory) == set(entries) and len(entries) == 409, "Different original population")
    copies = defaultdict(list)
    for key, medium in original("media_detailed.json").items():
        for embedded in medium.get("solutions", []):
            if embedded["id"] in parent_ids:
                require(
                    embedded == parents[str(embedded["id"])] and str(medium["medium"]["id"]) == key,
                    "Embedded parent differs",
                )
                copies[embedded["id"]].append(medium)

    edges = csv.DictReader(
        io.StringIO(captured[".temp/ferrous-source/edges.tsv"].decode()),
        delimiter="\t",
        quoting=csv.QUOTE_NONE,
    )
    graph_positions = count_source_edges(edges, entries)
    census = original("census-final.json")
    (cohort,) = (r for r in census["curation_rows"] if r["source_id"] == SOURCE)
    require(
        cohort["occurrences"] == graph_positions
        and cohort["endpoint"] == TARGET
        and cohort["identity_evidence"] == "missing_current_source_identity_review"
        and census["source_members"]["edges.tsv"]["sha256"]
        == EXTRA[".temp/ferrous-source/edges.tsv"],
        "Different graph or prior admission",
    )
    results = []
    for locator, (parent, item) in entries.items():
        detail = copies[parent["id"]]
        require(
            len(detail) == inventory[locator]["medium_detail_copies"]
            and payload_sha256(item) == inventory[locator]["source_row_sha256"],
            "Coordinate evidence differs",
        )
        if locator not in selected:
            continue
        (medium,) = detail
        require(
            item.get("unit") == "mg"
            and item.get("amount", 0) > 0
            and item.get("optional") == 0
            and not item.get("attribute")
            and not item.get("condition")
            and not parent.get("steps")
            and not parent.get("equipment")
            and len(medium["solutions"]) == 1
            and not medium["medium"].get("description")
            and not any(row.get("solution_id") for row in parent["recipe"]),
            "Selected position has a different preparation context",
        )
        results.append(inventory[locator])
    return {
        "source": SOURCE,
        "material": OWNER,
        "target": TARGET,
        "native_target": target["semantic_digest"]["sha256"],
        "prior_census": cohort,
        "full_original_positions": len(entries),
        "graph_positions_recovered": graph_positions,
        "embedded_parent_copies": sum(len(v) for v in copies.values()),
        "positions_with_nonempty_attribute": sum(
            bool(item.get("attribute")) for _, item in entries.values()
        ),
        "selected": sorted(results, key=lambda e: e["coordinate"]),
        "remainder_open": len(entries) - len(results),
        "additional_evidence_sha256": EXTRA,
        "release_assertion": payload["final_mapping"]["owner_assertions"][0],
    }


def read_claims(root, review, output, receipt):
    """Read the ordinary consumer's claims and reconcile their exact original coordinates."""
    root, review, output = root.resolve(), review.resolve(), output.resolve()
    require(
        hashlib.sha256(review.read_bytes()).hexdigest() == REVIEWED_REQUEST,
        "Different reviewed coordinate request",
    )
    claims = source_bindings.consumer_claims(
        root, review, output, capabilities={source_bindings.coordinates.CAPABILITY}
    )
    coverage = (output / "source-coordinate-coverage.json").read_bytes()
    coverage_sha256 = hashlib.sha256(coverage).hexdigest()
    require(coverage_sha256 == REVIEWED_COVERAGE, "Different reviewed coverage bytes")
    expected = {item["coordinate"]: item for item in receipt["selected"]}
    require(
        len(claims) == len(expected) == 4
        and {row["coordinate"] for row in claims} == set(expected),
        "Different consumer scope",
    )
    for row in claims:
        item = expected[row["coordinate"]]
        require(
            row["source_id"] == SOURCE
            and row["owner_id"] == OWNER
            and row["graph_id"] == source_bindings.graph_id(OWNER)
            and row["scope"] == "listed_source_coordinate"
            and row["disposition"] == "SUPPORTED"
            and all(
                row[key] == item[key]
                for key in ("source_row_sha256", "source_context_sha256", "medium_detail_copies")
            ),
            "Consumer selected a different material or position",
        )
    return {
        "candidate_status": "reviewed_source_coordinates",
        "claims": claims,
        "consumer_claims_sha256": payload_sha256(claims),
        "source_occurrences": receipt["full_original_positions"],
        "open": receipt["remainder_open"],
        "target": receipt["native_target"],
        "coverage_sha256": coverage_sha256,
        "external_assertion": receipt["release_assertion"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--inspection", type=Path, required=True)
    parser.add_argument("--review", type=Path)
    parser.add_argument("--candidate", type=Path)
    args = parser.parse_args()
    if bool(args.review) != bool(args.candidate):
        parser.error("--review and --candidate must be supplied together")
    result = verify(args.root, args.inspection)
    if args.candidate:
        result = read_claims(args.root, args.review, args.candidate, result)
    print(json.dumps(result, indent=2, sort_keys=True))
