"""Check the ordinary MIM coordinate consumer against the original #1800 dossier, 2026-12-09.

Read the frozen proposal, source request and generated candidate. Emit a compact
terminal readback while checking each original selected row and its complete complement.
"""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech.export import source_bindings as producer

PROPOSAL_SHA = "5a5528f04489deac6c446531f95ee5892e44ce5ee22031cca3b4288a0f8014bf"
TARGET_SHA = "fc4ef961ee31fc88114296b8bbd1069c2b366d846317cf5018792f954e874739"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    for name in ("review", "output", "proposal"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    raw = args.proposal.read_bytes()
    require(sha(raw) == PROPOSAL_SHA, "Different proposal")
    proposal = json.loads(raw)
    eligible = {row["coordinate"]: row for row in proposal["occurrences"]}
    manifest = producer.validate_candidate(args.root, args.review, args.output)
    coverage_bytes = (args.output / "source-coordinate-coverage.json").read_bytes()
    require(
        sha(coverage_bytes) == manifest["files"]["source-coordinate-coverage.json"],
        "Different validated coverage",
    )
    document = json.loads(coverage_bytes)
    require(
        document["target"]["semantic_digest"]["sha256"] == TARGET_SHA,
        "Unexpected native review target",
    )
    claims = producer.consumer_claims(
        args.root, args.review, args.output, capabilities={producer.coordinates.CAPABILITY}
    )
    require(
        {c["coordinate"] for c in claims} == set(eligible) and len(claims) == len(eligible) == 118,
        "Different source coordinate selection",
    )
    for claim in claims:
        row = eligible[claim["coordinate"]]
        require(
            claim["source_id"] == proposal["source"]
            and claim["owner_id"] == proposal["material_owner"]
            and claim["graph_id"] == producer.graph_id(proposal["material_owner"])
            and claim["source_row_sha256"] == row["source_row_sha256"]
            and claim["medium_detail_copies"] == row["medium_detail_copies"]
            and claim["disposition"] == "SUPPORTED"
            and claim["scope"] == "listed_source_coordinate",
            "Source claim differs",
        )
    coverage = document["coverage"]
    remaining = [row for row in coverage if row["coordinate"] not in eligible]
    require(
        len({row["coordinate"] for row in coverage}) == len(coverage) == 3958
        and len(remaining) == 3840
        and all(
            row["owner_id"] is None and row["scope"] == row["disposition"] == "OPEN"
            for row in remaining
        ),
        "Incomplete open complement",
    )
    require(
        sum(row["medium_detail_copies"] for row in coverage) == 6779
        and sum(row["medium_detail_copies"] for row in claims) == 120,
        "Different source copies",
    )
    require(
        any(
            item["position"] == 1078
            and item["sha256"] == proposal["external_exact_row_sha256"]
            and item["object"] == "CHEBI:15377"
            and item["disposition"] == "WITHHOLD"
            for item in document["final_mapping"]["owner_assertions"]
        ),
        "Lost canonical external hold",
    )
    require(
        manifest["production_authorized"] is False
        and set(manifest["files"]) == {"source-coordinate-coverage.json", "producer.json"},
        "Candidate semantics differ",
    )
    print(
        json.dumps(
            {
                "native_target_sha256": TARGET_SHA,
                "source": proposal["source"],
                "owner": proposal["material_owner"],
                "coverage_sha256": sha(coverage_bytes),
                "counts": manifest["counts"],
                "selected_medium_copies": 120,
                "all_medium_copies": 6779,
                "external_exact_disposition": "WITHHOLD",
                "external_exact_position": 1078,
                "production_authorized": False,
                "claims_sha256": sha(
                    json.dumps(
                        claims, ensure_ascii=False, sort_keys=True, separators=(",", ":")
                    ).encode()
                ),
                "manifest_sha256": sha((args.output / "manifest.json").read_bytes()),
                "producer_sha256": manifest["files"]["producer.json"],
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
