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
    source_request = json.loads(request.read_bytes())
    claims = source_bindings.consumer_claims(
        root, request, candidate, capabilities={source_request["capability"]}
    )
    coverage_raw = (candidate / "source-coordinate-coverage.json").read_bytes()
    coverage = json.loads(coverage_raw)
    selected = source_request["selected_coordinates"]
    counts = Counter(row["disposition"] for row in coverage["coverage"])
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
        "coverage_sha256": hashlib.sha256(coverage_raw).hexdigest(),
        "consumer_claims_sha256": payload_sha256(claims),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=Path("."), type=Path)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--candidate", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(read_claims(args.root, args.review, args.candidate), indent=2, sort_keys=True))
