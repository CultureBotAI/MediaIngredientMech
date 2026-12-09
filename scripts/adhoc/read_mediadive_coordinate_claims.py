"""Read a reviewed MIM coordinate package through its ordinary consumer.

For KG-Microbe #1985, 2026-12-09. Given the signed request and the on-disk
candidate, print a portable JSON receipt for the selected claims and remainder.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from mediaingredientmech.export import source_bindings
from mediaingredientmech.review_claims import payload_sha256


def read_claims(root, request, candidate):
    root = root.resolve()
    request = root / request
    candidate = root / candidate
    request_raw = request.read_bytes()
    source_request = json.loads(request_raw)
    coverage_member = "source-coordinate-coverage.json"
    coverage_raw = (candidate / coverage_member).read_bytes()
    coverage_sha = hashlib.sha256(coverage_raw).hexdigest()
    manifest = source_bindings.validate_candidate(root, request, candidate)
    if (
        coverage_sha != manifest["files"][coverage_member]
        or hashlib.sha256(request_raw).hexdigest()
        != manifest["inputs"][request.relative_to(root).as_posix()]
    ):
        raise ValueError("Readback bytes differ from the validated manifest")
    claims = source_bindings.consumer_claims(
        root, request, candidate, capabilities={source_request["capability"]}
    )
    coverage = json.loads(coverage_raw)
    selected = source_request["selected_coordinates"]
    counts = Counter(row["disposition"] for row in coverage["coverage"])
    expected = [
        {
            **row,
            "source_id": coverage["source_id"],
            "graph_id": source_bindings.graph_id(row["owner_id"]),
            "scope": "listed_source_coordinate",
        }
        for row in coverage["coverage"]
        if row["disposition"] == "SUPPORTED"
    ]
    if claims != expected:
        raise ValueError("Consumer claims differ from the validated coverage")
    if [row["coordinate"] for row in claims] != sorted(selected):
        raise ValueError("The consumer did not verify every selected coordinate")
    if any(row["owner_id"] != source_request["owner_id"] for row in claims):
        raise ValueError("The consumer returned a different permanent owner")
    if len(coverage["coverage"]) != len(claims) + counts["OPEN"]:
        raise ValueError("Additional coverage dispositions require their own review")
    return {
        "source_id": coverage["source_id"],
        "owner_id": source_request["owner_id"],
        "target": coverage["target"]["semantic_digest"]["sha256"],
        "source_occurrences": len(coverage["coverage"]),
        "selected_supported": len(claims),
        "remaining_open": counts["OPEN"],
        "external_assertions": coverage["final_mapping"]["owner_assertions"],
        "coverage_sha256": coverage_sha,
        "consumer_claims_sha256": payload_sha256(claims),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path("."), type=Path)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(read_claims(args.root, args.review, args.candidate), indent=2, sort_keys=True))
