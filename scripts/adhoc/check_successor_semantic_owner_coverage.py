"""Inspect native KGX owner requirements against the current canonical selection (#1431, 2026-12-09).

Reads a MIM checkout and emits owner requirement gaps, original nonmapping
assertion identities awaiting review, and aggregate counts. These diagnostics
do not supply scientific decisions.
"""

import argparse
import csv
import hashlib
import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

from mediaingredientmech.additional_mappings import assertions, row_assertion
from mediaingredientmech.export import kgx, reviewed_sssom
from mediaingredientmech.sssom_grading import predicate_for
from mediaingredientmech.stable_ids import load_registry, validate_id, validate_records
from mediaingredientmech.validation.semantic_release import current_assertions


def requirements(record, rows, label_owners):
    """Check the full native mapped-owner requirements even after an earlier check would fail."""
    owner = record["mim_id"]
    result = []
    if not rows:
        result.append(("subject_absent", "", ""))
    if label_owners.get(record["preferred_term"], set()) != {owner}:
        result.append(("preferred_label_binding_differs", "", ""))
    pairs = {(row["predicate_id"], row["object_id"]) for row in rows}
    if ("skos:exactMatch", record["identifier"]) not in pairs:
        result.append(("primary_exact_absent", "skos:exactMatch", record["identifier"]))
    grounding = record.get("ontology_mapping") or {}
    target = grounding.get("ontology_id")
    if target:
        predicate = (
            "skos:exactMatch"
            if target == record["identifier"]
            else predicate_for(grounding.get("mapping_quality"))
        )
        if (predicate, target) not in pairs:
            result.append(("declared_grounding_absent", predicate, target))
    targets = Counter(row["object_id"] for row in rows)
    for item in assertions(record):
        target = item["ontology_id"]
        if targets[target] != 1:
            result.append(("additional_target_count_differs", item["predicate_id"], target))
    for row in rows:
        try:
            row_assertion(record, row)
        except ValueError:
            result.append(
                ("additional_assertion_binding_differs", row["predicate_id"], row["object_id"])
            )
    return result


def nonmapping_intake(records, native_hashes, canonical_sha):
    """Use the native assertion identity and withhold all release decisions."""
    for claim in current_assertions(dict(records), [], native_hashes, canonical_sha):
        yield {**claim, "intake_status": "PENDING_CURRENT_REVIEW"}


def inspect(root, output, review_path, selected_owner=None):
    """Expose the complete diagnostic only after every file is written."""
    if selected_owner is not None:
        validate_id(selected_owner)
    if output.exists() or output.is_symlink():
        raise FileExistsError(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".semantic-intake-", dir=output.parent) as directory:
        staging = Path(directory) / "inventory"
        summary = _inspect(root, staging, review_path, selected_owner)
        if output.exists() or output.is_symlink():
            raise FileExistsError(output)
        staging.rename(output)
    return summary


def _inspect(root, output, review_path, selected_owner):
    """Reconcile complete native owner inputs and registered permanent IDs before filtering the canary."""
    records, native_hashes = kgx._load_inputs(root)
    validate_records(load_registry(root), dict(records))
    canonical = root / "mappings/ingredient_mappings.sssom.tsv"
    pin = kgx.digest(canonical)
    mapping_review = reviewed_sssom.load_review(root, review_path)
    if mapping_review["review"]["source_sssom"] != canonical.relative_to(root).as_posix():
        raise ValueError("Selected scientific review is for another canonical table")
    mappings = mapping_review["rows"]
    by_owner = defaultdict(list)
    by_label = defaultdict(set)
    dispositions = defaultdict(set)
    for row, decision in zip(mappings, mapping_review["decisions"], strict=True):
        by_owner[row["subject_id"]].append(row)
        by_label[row["subject_label"]].add(row["subject_id"])
        dispositions[row["subject_id"]].add(decision["disposition"])
    known = {record["mim_id"] for _, record in records}
    if set(by_owner) - known or (selected_owner is not None and selected_owner not in known):
        raise ValueError("Canonical subjects or selected owner are outside the registered corpus")
    statuses = Counter()
    affected = set()
    findings = []
    selected_records = [
        (path, record)
        for path, record in records
        if selected_owner is None or record["mim_id"] == selected_owner
    ]
    for path, record in selected_records:
        owner = record["mim_id"]
        status = record["mapping_status"]
        statuses[status] += 1
        if status != "MAPPED":
            continue
        for reason, predicate, target in requirements(record, by_owner.get(owner, []), by_label):
            affected.add(owner)
            findings.append((owner, path, native_hashes[path], reason, predicate, target))
    intake = list(nonmapping_intake(selected_records, native_hashes, pin))
    for name, expected in native_hashes.items():
        if kgx.digest(root / name) != expected:
            raise ValueError("Current owner input changed during inspection: " + name)
    reviewed_sssom._check_snapshot(mapping_review)
    if kgx.digest(canonical) != pin:
        raise ValueError("Current canonical mapping table changed during inspection")
    output.mkdir(parents=True, exist_ok=False)
    result = output / "owner-requirements.tsv"
    with result.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
        writer.writerow(
            ("mim_id", "owner_path", "owner_sha256", "requirement", "predicate", "target")
        )
        writer.writerows(findings)
    pending = output / "nonmapping-review-intake.tsv"
    with pending.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=[
                "assertion_id",
                "source_record",
                "source_record_sha256",
                "assertion_type",
                "source_position",
                "assertion_sha256",
                "intake_status",
            ],
            delimiter="\t",
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(intake)
    summary = {
        "selected_owner": selected_owner,
        "native_record_count": len(records),
        "canonical_rows": len(mappings),
        "canonical_subjects": len(by_owner),
        "canonical_sha256": pin,
        "inspected_statuses": dict(statuses),
        "mapped_owners_with_requirement_gaps": len(affected),
        "existing_row_dispositions_for_affected_owners": dict(
            Counter(
                "+".join(sorted(dispositions[owner])) or "NO_CANONICAL_ROW" for owner in affected
            )
        ),
        "mapping_review_sha256": mapping_review["review_sha256"],
        "mapped_owners_passing_owner_requirements": statuses["MAPPED"] - len(affected),
        "requirement_counts": dict(Counter(row[3] for row in findings)),
        "owner_requirements_sha256": kgx.digest(result),
        "nonmapping_intake_counts": dict(Counter(row["assertion_type"] for row in intake)),
        "nonmapping_intake_rows": len(intake),
        "nonmapping_intake_sha256": kgx.digest(pending),
        "scientific_approvals_added": 0,
        "native_owner_input_hashes_sha256": hashlib.sha256(
            json.dumps(native_hashes, sort_keys=True).encode()
        ).hexdigest(),
        "full_graph_generated": False,
        "production_authorized": False,
    }
    with (output / "summary.json").open("x") as stream:
        json.dump(summary, stream, indent=2, sort_keys=True)
        stream.write("\n")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--review", type=Path, default=Path("reports/successor_sssom_20261208/mapping-review.json")
    )
    parser.add_argument("--owner", help="Inspect precisely one owner on the same full-input path")
    options = parser.parse_args()
    print(
        json.dumps(
            inspect(options.root.resolve(), options.output, options.review, options.owner),
            sort_keys=True,
        )
    )
