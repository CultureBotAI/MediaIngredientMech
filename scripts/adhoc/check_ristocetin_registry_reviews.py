"""Replay native Ristocetin B reviews and method-only application (#1960, 2026-12-09).

Inputs are MIM review commits and the physical November SSSOM generation.
Emit a diagnostic for one skeptical review or a complete paired-review receipt.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

from mediaingredientmech import primary_mapping_methods as native
from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
from scripts import record_review
from scripts.adhoc.prepare_ristocetin_registry_row import (
    HELD_SHA,
    MIM_ID,
    NOVEMBER_SHA,
    OWNER_SHA,
    RECORD,
    digest,
    material_row,
    verified,
)

REV = "bca2d50df926ba95be2161402dea5434dcc3c6dd"
TARGET = "reports/ristocetin_registry_identity_20261209/proposal.json"
TARGET_SHA = "ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee"
ROW_SHA = "ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0"
DESIGNATED_REVIEWS = {
    "primary": (
        "17a5c40a94e913b9d4ddb65a2c872cf84a50543b",
        "20261209T231145Z-ristocetin-b-registry-primary",
    ),
    "skeptic": (
        "daf4fe9a4b504160a955af78aa3ed562342c5383",
        "20261209T230428Z-ristocetin-b-registry-skeptic",
    ),
}


def blob(repo, commit, name):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(repo), "show", f"{commit}:{name}"]
    )


def verified_review_inputs(repo, source, review_commit, evidence):
    revision = source["git_revision"]
    if revision != REV:
        raise ValueError("Review source differs from the assessed proposal revision")
    parent = subprocess.check_output(
        [
            "git",
            "--no-replace-objects",
            "-C",
            str(repo),
            "rev-parse",
            "--verify",
            f"{review_commit}^",
        ],
        text=True,
    ).strip()
    if parent != revision:
        raise ValueError("The assessed source must be the original parent of the saved review")
    inputs = {}
    for ref in source["inputs"]:
        name, pin = ref["path"], ref["sha256"]
        if name in inputs or not re.fullmatch(r"[a-f0-9]{64}", pin):
            raise ValueError("Duplicate review input or invalid input digest")
        if source["state"] == "working_tree" and name.startswith(".temp/"):
            if evidence is None:
                raise ValueError(f"Retained working-tree input is required: {name}")
            root = evidence.resolve(strict=True)
            path = (root / name).resolve(strict=True)
            if not path.is_relative_to(root):
                raise ValueError("Working-tree input outside retained evidence")
            raw = path.read_bytes()
        else:
            raw = blob(repo, review_commit if source["state"] == "working_tree" else revision, name)
        verified(raw, pin, name)
        inputs[name] = pin
    return inputs


def replay(repo, generation, reviews, evidence):
    if set(reviews) not in ({"skeptic"}, {"primary", "skeptic"}) or any(
        tuple(ref) != DESIGNATED_REVIEWS[role] for role, ref in reviews.items()
    ):
        raise ValueError(
            "Expected each designated original review commit and folder in its own role"
        )
    captured = {p: blob(repo, REV, p) for p in (RECORD, TARGET, native.SCHEMA)}
    for name, path in {
        "scripts/record_review.py": Path(record_review.__file__),
        "src/mediaingredientmech/primary_mapping_methods.py": Path(native.__file__),
        native.SCHEMA: record_review.SCHEMA_PATH,
    }.items():
        if path.read_bytes() != blob(repo, REV, name):
            raise ValueError(f"Native reader differs from the selected revision: {name}")
    verified(captured[RECORD], OWNER_SHA, "frozen owner")
    proposal = json.loads(verified(captured[TARGET], TARGET_SHA, "complete proposal JSON"))
    row = proposal["proposed_row"]
    _, _, rows = read_sssom(
        generation,
        content=verified(generation.read_bytes(), NOVEMBER_SHA, "November native generation"),
    )
    pos, original = material_row(rows)
    if (row_sha256(row), row_sha256(original), HELD_SHA) != (
        ROW_SHA,
        proposal["historical_replacement_sha256"],
        proposal["historical_held_registry_sha256"],
    ):
        raise ValueError("Released, generated or proposed registry assertion differs")
    item = {
        "subject_id": MIM_ID,
        "generated_row_sha256": row_sha256(original),
        "owner": {"path": RECORD, "sha256": OWNER_SHA},
        "proposal": {"path": TARGET, "sha256": TARGET_SHA},
    }
    reports = {}
    for role, (commit, folder) in reviews.items():
        stem = f"reviews/structured/{folder}/review"
        path, markdown = stem + ".yaml", stem + ".md"
        for name in (path, markdown):
            captured[name] = blob(repo, commit, name)
        report = record_review.parse_review_bundle(path, captured[path], captured[markdown])
        reference = {
            "path": path,
            "sha256": digest(captured[path]),
            "markdown_sha256": digest(captured[markdown]),
        }
        item[role] = reference
        reviewer = native._reviewer(report, role, item, ROW_SHA)
        reports[role] = {
            **reference,
            "commit": commit,
            "reviewer": reviewer,
            "verified_inputs": verified_review_inputs(repo, report["source"], commit, evidence),
        }
    result = {
        "proposal": item["proposal"],
        "owner": item["owner"],
        "reviewed_row_sha256": ROW_SHA,
        "historical_held_row_sha256": HELD_SHA,
        "generated_position": pos,
        "generated_row_sha256": item["generated_row_sha256"],
        "reviews": reports,
        "release_decisions_added": 0,
        "source_bindings_added": 0,
    }
    if "primary" not in reports:
        return {**result, "scope": "single_skeptical_review"}
    index = json.dumps({"schema_version": 1, "entries": [item]}).encode()
    loaded = native.load_reviewed(
        index, captured, parse_review_bundle=record_review.parse_review_bundle
    )[MIM_ID]
    if loaded.reviewed_row != row:
        raise ValueError("The paired native reader returned a different reviewed row")
    changes = sorted(k for k in original if original[k] != row[k])
    try:
        native.apply_reviewed(loaded, original, RECORD)
    except ValueError as exc:
        if str(exc) != "Reviewed primary mapping: review would change another field":
            raise
        application = str(exc)
    else:
        raise ValueError("Expected the pinned method-only adapter to refuse the source change")
    return {
        **result,
        "scope": "native_scientific_pair",
        "changed_fields": changes,
        "native_method_only_application": application,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("generation", type=Path)
    parser.add_argument("--skeptic", nargs=2, required=True, metavar=("COMMIT", "FOLDER"))
    parser.add_argument("--primary", nargs=2, metavar=("COMMIT", "FOLDER"))
    parser.add_argument(
        "--evidence",
        type=Path,
        help="Root containing original .temp paths for a working-tree assessment",
    )
    args = parser.parse_args()
    reviews = {"skeptic": args.skeptic}
    if args.primary:
        reviews["primary"] = args.primary
    print(
        json.dumps(
            replay(args.repo, args.generation, reviews, args.evidence), indent=2, sort_keys=True
        )
    )


if __name__ == "__main__":
    main()
