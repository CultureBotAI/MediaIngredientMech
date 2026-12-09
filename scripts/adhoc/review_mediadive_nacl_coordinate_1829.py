"""Reconcile one held MediaDive salt occurrence on the frozen December build.

Issue #1829, 2026-12-09. Reads original provider JSON, graph evidence, both
release partitions and the native MIM owner. Prints an identity-only intake
receipt. This single-coordinate evidence does not issue a source decision.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import row_sha256

OWNER = "MIM:0001837"
TARGET = "CHEBI:26710"
LOCATOR = "mediadive.solution:171#recipe/3"
PINS = {
    "compounds.json": "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729",
    "solutions.json": "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    "media_detailed.json": "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
    "catalogue": "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb",
    "release": "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9",
    "edges": "470ff6c8f623be5f3fd21931e1f193e59c1b7f361395b41ad3e5cfbd423196a1",
    "census": "20e9b5a3c6e325f204519b76e5e300cd7d6e2f3c8086d7863f3e582557b3a1ca",
    "owner": "cb0278d64ef3218f5ee194f0f3e5cbc50b9bfd1245bf8271406f059c2b3db438",
    "registry": "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def captured(path, key):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == PINS[key], f"Different input: {key}")
    return data


def table(data):
    return csv.DictReader((line for line in io.StringIO(data.decode()) if not line.startswith("#")),
                          delimiter="\t", quoting=csv.QUOTE_NONE)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("originals", "catalogue", "release", "edges", "census", "mim-root"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    compound = json.loads(captured(args.originals / "compounds.json", "compounds.json"))["43"]
    catalogue, = (r for r in json.loads(captured(args.catalogue, "catalogue"))["data"] if r["id"] == 43)
    require(compound["compound_id"] == 43 and compound["compound"] == catalogue["name"] == "NaCl"
            and catalogue["ChEBI"] == 26710 and catalogue["CAS-RN"] == "7647-14-5",
            "Provider material identity differs")
    solutions = json.loads(captured(args.originals / "solutions.json", "solutions.json"))
    media = json.loads(captured(args.originals / "media_detailed.json", "media_detailed.json"))
    solution = solutions["171"]
    record = solution["recipe"][2]
    copies = [(m, sol) for m in media.values() for sol in m.get("solutions", []) if sol["id"] == 171]
    (medium, embedded), = copies
    require(solution["id"] == 171 and embedded == solution and medium["medium"]["id"] == 101 and
            len(medium["solutions"]) == 1 and not medium["medium"].get("description") and not solution.get("steps"),
            "Selected parent context differs")
    require(record["compound_id"] == 43 and record["compound"] == "NaCl" and
            record.get("optional") == 0 and not record.get("attribute") and not record.get("condition"),
            "Original coordinate or material qualifiers differ")
    owner = yaml.safe_load(captured(args.mim_root / "data/ingredients/mapped/Nacl.yaml", "owner"))
    registry = captured(args.mim_root / "data/ids/mim_id_registry.tsv", "registry")
    mint, = (r for r in table(registry) if r["mim_id"] == OWNER)
    require(mint["status"] == "active" and not mint["replaced_by"] and owner["mim_id"] == OWNER and
            owner["preferred_term"] == record["compound"] and owner["identifier"] == TARGET, "Owner differs")
    with tarfile.open(fileobj=io.BytesIO(captured(args.release, "release")), mode="r:gz") as archive:
        def selected(name):
            return [r for r in table(archive.extractfile(name).read())
                    if r["subject_id"] == OWNER and r["object_id"] == TARGET]
        require(not selected("ingredient_mappings.sssom.tsv"), "External pair is now supported; reassess")
        held, = selected("withheld_mappings.sssom.tsv")
        disposition, = selected("mapping-dispositions.tsv")
    require(disposition["disposition"] == "WITHHOLD" and disposition["source_position"] == "2048" and
            disposition["row_sha256"] == row_sha256(held) and disposition["owner_record_sha256"] == PINS["owner"]
            and held["predicate_id"] == "skos:exactMatch", "Full release decision differs")
    graph_row, = (r for r in table(captured(args.edges, "edges")) if r["source_assertion_id"] == LOCATOR)
    require(graph_row["subject"] == "mediadive.solution:171" and graph_row["predicate"] == "biolink:has_part"
            and graph_row["object"] == TARGET and json.loads(graph_row["source_record"]) == record,
            "Graph occurrence differs from the original")
    census = json.loads(captured(args.census, "census"))
    cohort, = (r for r in census["curation_rows"] if r["source_id"] == "mediadive.ingredient:43")
    require(cohort["endpoint"] == TARGET and cohort["identity_evidence"] == "missing_current_source_identity_review"
            and census["source_members"]["edges.tsv"]["sha256"] == PINS["edges"], "Original source census differs")
    result = {
        "source": "mediadive.ingredient:43", "locator": LOCATOR, "medium_id": medium["medium"]["id"],
        "source_label": record["compound"], "embedded_copies": len(copies), "source_row_sha256": row_sha256(record),
        "source_solution_sha256": row_sha256(solution), "source_medium_context_sha256": row_sha256(medium),
        "provider_cross_reference": TARGET, "ordinary_graph_endpoint": graph_row["object"],
        "proposed_permanent_source_owner": OWNER, "current_owner_sha256": PINS["owner"],
        "external_assertion_position": 2048, "external_assertion_disposition": disposition["disposition"],
        "external_assertion_sha256": disposition["row_sha256"], "supported_pair_rows": 0,
        "reason": disposition["review_reason"], "current_source_census": cohort,
        "source_decisions_added": 0, "inputs": PINS,
    }
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
