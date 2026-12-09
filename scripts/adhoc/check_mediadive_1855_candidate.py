"""Check M5 native export and validate-only receipts against the release (MIM #1711, 2026-12-08).

Read the private source candidate, both native JSON receipts and the reviewed
successor release directory. Emit a compact readback with no provider aliases.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def table(path):
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader((line for line in stream if not line.startswith("#")), delimiter="\t"))


def check(package, export, validation, release):
    manifest = json.loads((package / "manifest.json").read_bytes())
    if export.read_bytes() != validation.read_bytes() or json.loads(validation.read_bytes()) != manifest:
        raise ValueError("Persisted manifest and independent native receipts differ")
    for name, expected in manifest["files"].items():
        if digest(package / name) != expected:
            raise ValueError(f"Native artifact changed: {name}")
    release_hashes = {}
    for name in ("ingredient_mappings.sssom.tsv", "withheld_mappings.sssom.tsv", "mapping-dispositions.tsv"):
        if (package / ("external-" + name)).read_bytes() != (release / name).read_bytes():
            raise ValueError(f"Source candidate altered the external table: {name}")
        release_hashes[name] = digest(release / name)
    decisions = json.loads((package / "source-decisions.json").read_bytes())
    if len(decisions) != 1:
        raise ValueError("Expected one reviewed source")
    decision = decisions[0]
    accepted = table(package / "source-bindings.sssom.tsv")
    if accepted != [decision["binding"]] or table(package / "withheld-source-bindings.sssom.tsv"):
        raise ValueError("Source partitions disagree with the reviewed decision")
    binding = decision["binding"]
    if (decision["disposition"] != "SUPPORTED" or binding["subject_id"] != "mediadive.ingredient:1855"
            or binding["object_id"] != "MIM:0002625" or binding["object_label"] != "JCM 403 vitamin solution"
            or binding["predicate_id"] != "skos:exactMatch" or manifest["production_authorized"]):
        raise ValueError("Unexpected source-binding claim or release scope")
    if len(decision["payload"]["occurrences"]) != 11:
        raise ValueError("Wrong number of original occurrences")
    original = decision["payload"]["source_row"]["raw_source_label"]
    if binding["subject_label"] != original:
        raise ValueError("Unexpected source-label rendering for this historical producer")
    owner = [row for row in table(package / "external-mapping-dispositions.tsv")
             if row["subject_id"] == binding["object_id"]]
    if len(owner) != 2 or any(row["disposition"] != "WITHHOLD" for row in owner):
        raise ValueError("External assertions for this MIM entry changed")
    return {
        "producer_revision": manifest["producer"]["selected_context"]["git_revision"],
        "source_id": binding["subject_id"], "mim_id": binding["object_id"],
        "source_counts": manifest["counts"], "external_counts": manifest["external_counts"],
        "verified_source_payload_sha256": decision["payload_sha256"],
        "verified_external_table_sha256": release_hashes,
        "source_bindings_sha256": manifest["files"]["source-bindings.sssom.tsv"],
        "persisted_manifest_sha256": digest(package / "manifest.json"),
        "identical_export_and_validate_only_receipt_sha256": digest(validation),
        "both_external_owner_assertions": "WITHHOLD", "source_candidate": "SUPPORTED",
        "source_label_is_original_provider_provenance": True, "production_authorized": False,
        "publication_hold_issue": "https://github.com/CultureBotAI/MediaIngredientMech/issues/1716",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("package", "export_receipt", "validation_receipt", "reviewed_release"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(check(args.package, args.export_receipt, args.validation_receipt,
                           args.reviewed_release), indent=2, sort_keys=True))
