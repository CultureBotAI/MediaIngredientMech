"""Check the paired full-row Ardacin B assessments against immutable MIM inputs (#1955, 2026-12-09).

Read both native bundles from their Git commits. Emit one aggregate receipt.
The original registry hold remains a separate publication decision.
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

import yaml

from mediaingredientmech import primary_mapping_methods
from mediaingredientmech.review_claims import payload_sha256
from scripts import record_review

PROPOSAL_REVISION = "2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d"
PROPOSAL_PATH = "reports/ardacin_registry_identity_20261209/mapping-review-proposal.json"
PROPOSAL_SHA = "45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d"
ROW_SHA = "9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75"


def blob(root, revision, path):
    return subprocess.check_output(["git", "-C", str(root), "show", f"{revision}:{path}"])


def digest(content):
    return hashlib.sha256(content).hexdigest()


def check(root, reviews):
    validators = {
        "scripts/record_review.py": Path(record_review.__file__),
        "schema/record_review.yaml": record_review.SCHEMA_PATH,
        "src/mediaingredientmech/primary_mapping_methods.py": Path(
            primary_mapping_methods.__file__
        ),
    }
    validator_pins = {}
    for name, path in validators.items():
        content = path.read_bytes()
        if content != blob(root, PROPOSAL_REVISION, name):
            raise ValueError(f"Review validator differs from the selected source: {name}")
        validator_pins[name] = digest(content)
    raw = blob(root, PROPOSAL_REVISION, PROPOSAL_PATH)
    proposal = json.loads(raw)
    owner = blob(root, PROPOSAL_REVISION, proposal["owner_path"])
    record = yaml.safe_load(owner)
    row = proposal["proposed_row"]
    if (
        digest(raw) != PROPOSAL_SHA
        or digest(owner) != proposal["owner_sha256"]
        or payload_sha256(row) != ROW_SHA
        or row["subject_id"] != record["mim_id"]
        or row["object_id"] != record["identifier"]
        or row["predicate_id"] != "skos:exactMatch"
        or row["object_id"] == record["ontology_mapping"]["ontology_id"]
    ):
        raise ValueError("Expected the original, independently identified registry assertion")
    item = {
        "owner": {"path": proposal["owner_path"], "sha256": digest(owner)},
        "proposal": {"path": PROPOSAL_PATH, "sha256": digest(raw)},
    }
    receipts = {}
    for role, (revision, folder) in reviews.items():
        if not re.fullmatch(r"[0-9a-f]{40}", revision) or not re.fullmatch(
            r"[A-Za-z0-9_-]+", folder
        ):
            raise ValueError("Expected an immutable commit and one review folder name")
        path = f"reviews/structured/{folder}/review.yaml"
        report = blob(root, revision, path)
        markdown = blob(root, revision, path.removesuffix(".yaml") + ".md")
        parsed = record_review.parse_review_bundle(path, report, markdown)
        reviewer = primary_mapping_methods._reviewer(parsed, role, item, ROW_SHA)
        receipts[role] = {
            "path": path,
            "commit": revision,
            "reviewer": reviewer,
            "yaml_sha256": digest(report),
            "markdown_sha256": digest(markdown),
        }
    if receipts["primary"]["reviewer"] == receipts["skeptic"]["reviewer"]:
        raise ValueError("Two distinct assessors are required")
    return {
        "subject_id": row["subject_id"],
        "object_id": row["object_id"],
        "owner": item["owner"],
        "proposal": item["proposal"],
        "proposal_revision": PROPOSAL_REVISION,
        "reviewed_row_sha256": ROW_SHA,
        "original_withheld_row_sha256": proposal["historical_held_registry_sha256"],
        "reviews": receipts,
        "validator_files": validator_pins,
        "release_decisions_added": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mim_repo", type=Path)
    for role in ("primary", "skeptic"):
        parser.add_argument(
            f"--{role}", nargs=2, metavar=("COMMIT", "REVIEW_FOLDER"), required=True
        )
    args = parser.parse_args()
    receipt = check(args.mim_repo, {"primary": args.primary, "skeptic": args.skeptic})
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
