"""Exercise native per-role admission on actual saved Ardacin primary bytes.

Inputs: one saved native YAML/Markdown pair and exact owner/proposal. Output:
a private or durable receipt, without enrollment. Owner-input finding, 2026-12-09.
"""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech import primary_mapping_methods as methods
from scripts.record_review import parse_review_bundle

ROOT = Path(__file__).resolve().parents[2]
OWNER = "data/ingredients/mapped/Ardacin_B.yaml"
PROPOSAL = "reports/ardacin_registry_identity_20261209/mapping-review-proposal.json"


def sha(body):
    return hashlib.sha256(body).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("review")
    parser.add_argument("output", type=Path)
    parser.add_argument("--expect", choices=("pass", "refuse"), required=True)
    args = parser.parse_args()
    review_path = ROOT / args.review
    yaml_bytes, markdown_bytes = review_path.read_bytes(), review_path.with_name("review.md").read_bytes()
    report = parse_review_bundle(args.review, yaml_bytes, markdown_bytes, ROOT / methods.SCHEMA)
    proposal = json.loads((ROOT / PROPOSAL).read_bytes())
    item = {role: {"path": path, "sha256": sha((ROOT / path).read_bytes())}
            for role, path in (("owner", OWNER), ("proposal", PROPOSAL))}
    try:
        identity = methods._reviewer(report, "primary", item, proposal["proposed_row_sha256"])
        status, message = "pass", identity
    except ValueError as error:
        status, message = "refuse", str(error)
    if status != args.expect:
        raise ValueError(f"Expected {args.expect}, observed {status}: {message}")
    if status == "refuse" and message != "Reviewed primary mapping: primary reviewed different input bytes":
        raise ValueError(f"Unexpected refusal: {message}")
    receipt = {"scope": "native saved-bundle parser and primary per-role checker only; no enrollment",
               "review": args.review, "review_yaml_sha256": sha(yaml_bytes),
               "review_markdown_sha256": sha(markdown_bytes),
               "inputs": item, "row_sha256": proposal["proposed_row_sha256"],
               "source_revision": report["source"]["git_revision"],
               "native_operator_sha256": sha((ROOT / "src/mediaingredientmech/primary_mapping_methods.py").read_bytes()),
               "result": status, "message": message}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(receipt, stream, indent=2, sort_keys=True)
        stream.write("\n")
    if json.loads(args.output.read_bytes()) != receipt:
        raise ValueError("Persisted receipt differs")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
