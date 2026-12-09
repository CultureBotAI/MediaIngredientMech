"""Read the old and new M5 source candidates and exercise the real MIM consumer (MIM #1716, 2026-12-08).

Run from the new producer root with its source on PYTHONPATH. Compare the
historical private candidate and new native package. Print the readback.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from mediaingredientmech.export.source_bindings import CAPABILITY_V2, consumer_claims


def read_json(path):
    return json.loads(path.read_bytes())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_binding(path):
    with path.open(encoding="utf-8", newline="") as stream:
        (row,) = csv.DictReader(
            (line for line in stream if not line.startswith("#")), delimiter="\t"
        )
    return row


def check(root, review, previous, current):
    legacy = read_json(previous / "manifest.json")
    successor = read_json(current / "manifest.json")
    if (legacy["schema_version"], successor["schema_version"]) != (1, 2):
        raise ValueError("Use a verified v1 candidate and a v2 candidate")
    (old_decision,) = read_json(previous / "source-decisions.json")
    (new_decision,) = read_json(current / "source-decisions.json")
    if old_decision["payload"] != new_decision["payload"]:
        raise ValueError("Source evidence or owner changed between packages")
    if any(
        old_decision[key] != new_decision[key]
        for key in ("payload_sha256", "primary", "skeptic", "disposition")
    ):
        raise ValueError("The native scientific decisions changed")
    if (
        new_decision["disposition"] != "SUPPORTED"
        or len(new_decision["payload"]["occurrences"]) != 11
    ):
        raise ValueError("Unexpected source scope")
    for name in legacy["files"]:
        if (
            name.startswith("external-")
            and (previous / name).read_bytes() != (current / name).read_bytes()
        ):
            raise ValueError(f"External release product changed: {name}")
    original = new_decision["payload"]["source_row"]["raw_source_label"]
    historical_row = source_binding(previous / "source-bindings.sssom.tsv")
    current_row = source_binding(current / "source-bindings.sssom.tsv")
    if (
        historical_row["subject_label"] != original
        or current_row["subject_label"] != ""
        or current_row != dict(historical_row, subject_label="")
    ):
        raise ValueError("Unexpected SSSOM row change")
    claims = consumer_claims(root, review, current, capabilities={CAPABILITY_V2})
    if len(claims) != 1:
        raise ValueError("Expected one material-identity claim")
    claim = claims[0]
    if (
        "subject_label" in claim
        or original in claim.values()
        or claim["original_subject_id"] != "mediadive.ingredient:1855"
        or claim["object_id"] != "MIM.ingredient:0002625"
        or claim["object_label"] != "JCM 403 vitamin solution"
        or claim["predicate_id"] != "skos:exactMatch"
        or successor["production_authorized"]
    ):
        raise ValueError("Consumer claim violates the source-label or identifier policy")
    return {
        "source_id": claim["original_subject_id"],
        "kgm_object_id": claim["object_id"],
        "object_label": claim["object_label"],
        "consumer_has_subject_label": "subject_label" in claim,
        "source_occurrences": len(new_decision["payload"]["occurrences"]),
        "source_evidence_and_both_reviews_identical": True,
        "all_external_products_byte_identical": True,
        "external_counts": successor["external_counts"],
        "verified_source_payload_sha256": new_decision["payload_sha256"],
        "v1_manifest_sha256": digest(previous / "manifest.json"),
        "v2_manifest_sha256": digest(current / "manifest.json"),
        "v1_source_sssom_sha256": digest(previous / "source-bindings.sssom.tsv"),
        "v2_source_sssom_sha256": digest(current / "source-bindings.sssom.tsv"),
        "producer_revision": successor["producer"]["selected_context"]["git_revision"],
        "required_capabilities": successor["required_capabilities"],
        "production_authorized": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("root", "source_review", "historical_package", "current_package"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(
        json.dumps(
            check(args.root, args.source_review, args.historical_package, args.current_package),
            indent=2,
            sort_keys=True,
        )
    )
