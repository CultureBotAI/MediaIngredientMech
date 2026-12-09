"""Read the five emitted native MIM claims against both original water cohorts, #1820, 2026-12-09.

Check the ordinary producer and its enrolled consumer. Emit a compact verification receipt.
"""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech.export import source_bindings as native
from mediaingredientmech.review_claims import payload_sha256

EVIDENCE = "f62c960b473c2d8df49f5924d725bf553eff5c3a54d2318be38f09e03e264055"
PRIOR = "4f34c75a1c8fa92aba53da9778d2d44ba8b16f5c5765d9d3cd8aae7eaebf1f7c"
TARGET = "ef19ebd8d16010ed291d9611e0277653469dde1a1ad1519650b543fd9df3e379"
HELD = "ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a"
FIELDS = ("source_row_sha256", "source_context_sha256", "medium_detail_copies")


def require(value, message):
    if not value:
        raise ValueError(message)


def capture(path, digest):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, f"changed evidence at {path}")
    return json.loads(raw)


def indexed(rows):
    result = {r["coordinate"]: r for r in rows}
    require(len(rows) == len(result), "duplicate coordinate")
    return result


def check(args):
    evidence = capture(args.evidence, EVIDENCE)
    prior = capture(args.prior_coverage, PRIOR)
    earlier = indexed(prior["coverage"])
    expected = indexed(
        evidence["description_only_candidates"] + evidence["peer_equipment_only_candidates"]
    )
    manifest = native.validate_candidate(args.root, args.review, args.output)
    current_sha = manifest["files"]["source-coordinate-coverage.json"]
    current = capture(args.output / "source-coordinate-coverage.json", current_sha)
    claims = native.consumer_claims(
        args.root, args.review, args.output, capabilities={native.coordinates.CAPABILITY}
    )
    actual = indexed(claims)
    coverage = indexed(current["coverage"])
    require(
        manifest["production_authorized"] is False
        and current["target"]["semantic_digest"]["sha256"] == TARGET
        and set(coverage) == set(earlier)
        and len(coverage) == 3958
        and set(expected) == set(actual)
        and len(actual) == 5,
        "unexpected producer target, population or admitted scope",
    )
    source, owner = "mediadive.ingredient:4", "MIM:0000963"
    prior_supported = {k for k, v in earlier.items() if v["disposition"] == "SUPPORTED"}
    require(
        len(prior_supported) == 118 and prior_supported.isdisjoint(actual), "overlapping cohorts"
    )
    for key, row in coverage.items():
        previous = earlier[key]
        require(all(row[f] == previous[f] for f in FIELDS), "changed original source row/context")
        if key not in expected:
            require(
                row["scope"] == row["disposition"] == "OPEN" and row["owner_id"] is None,
                "unexpected additional endpoint",
            )
            continue
        claim = actual[key]
        require(
            all(claim[f] == row[f] == expected[key][f] for f in FIELDS)
            and previous["disposition"] == "OPEN"
            and previous["owner_id"] is None
            and row["scope"] == "SELECTED"
            and claim["disposition"] == row["disposition"] == "SUPPORTED"
            and claim["owner_id"] == row["owner_id"] == owner
            and claim["source_id"] == source
            and claim["graph_id"] == native.graph_id(owner)
            and claim["scope"] == "listed_source_coordinate",
            "authenticated consumer claim differs from the assessed ingredient",
        )
    require(
        current["final_mapping"]["owner_assertions"]
        == prior["final_mapping"]["owner_assertions"]
        == [
            {
                "disposition": "WITHHOLD",
                "object": "CHEBI:15377",
                "position": 1078,
                "predicate": "skos:exactMatch",
                "sha256": HELD,
            }
        ],
        "changed external water assertion",
    )
    return {
        "native_scientific_target_sha256": TARGET,
        "new_coordinate_coverage_sha256": current_sha,
        "new_consumer_claims_sha256": payload_sha256(claims),
        "new_claims": len(claims),
        "source_id": source,
        "owner_id": owner,
        "graph_endpoint": native.graph_id(owner),
        "open_in_five_position_request": len(coverage) - len(actual),
        "previous_separate_supported_positions": len(prior_supported),
        "outside_both_distinct_supported_sets": len(
            coverage.keys() - prior_supported - actual.keys()
        ),
        "prior_coordinate_coverage_sha256": PRIOR,
        "external_row_1078": "WITHHOLD",
        "production_authorized": manifest["production_authorized"],
        "producer_sha256": manifest["files"]["producer.json"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    for argument in ("review", "output", "evidence", "prior-coverage"):
        parser.add_argument("--" + argument, type=Path, required=True)
    print(json.dumps(check(parser.parse_args()), indent=2, sort_keys=True))
