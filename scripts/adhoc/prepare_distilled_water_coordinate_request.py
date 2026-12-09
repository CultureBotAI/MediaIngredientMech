"""Prepare a native inspection request from the M5 #1800 proposal for #1798, 2026-12-09.

Read the frozen proposal, MediaDive originals and mapping archive in the selected
MIM checkout. Write the selected inspection request to stdout without authorizing it.
"""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech.stable_ids import LIFECYCLE_PATH, REGISTRY_PATH

PROPOSAL = "5a5528f04489deac6c446531f95ee5892e44ce5ee22031cca3b4288a0f8014bf"
ORIGINALS = {
    "compounds": (
        "compounds.json",
        "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729",
    ),
    "solutions": (
        "solutions.json",
        "5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63",
    ),
    "media_detailed": (
        "media_detailed.json",
        "82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81",
    ),
}
ARCHIVE = "4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d"


def pin(root, path, expected=None):
    relative = path.resolve().relative_to(root.resolve())
    digest = hashlib.sha256((root / relative).read_bytes()).hexdigest()
    if expected and digest != expected:
        raise ValueError("Different selected artifact: " + str(relative))
    return {"path": relative.as_posix(), "sha256": digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    for field in ("originals", "archive", "proposal"):
        parser.add_argument("--" + field, required=True, type=Path)
    for role in ("primary", "skeptic"):
        parser.add_argument(
            "--" + role, type=Path, help="An existing native scientific review YAML"
        )
    parser.add_argument("--coordinate", help="One eligible source position for a canary")
    args = parser.parse_args()
    root = args.repo
    raw = args.proposal.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PROPOSAL:
        raise ValueError("Different frozen coordinate proposal")
    proposal = json.loads(raw)
    selected = sorted(row["coordinate"] for row in proposal["occurrences"])
    if args.coordinate:
        if args.coordinate not in selected:
            raise ValueError("Outside the proposed cohort")
        selected = [args.coordinate]
    refs = {
        role: pin(root, args.originals / name, expected)
        for role, (name, expected) in ORIGINALS.items()
    }
    for role, name, expected in (
        ("archive", args.archive, ARCHIVE),
        (
            "mapping_review",
            root / "reports/successor_sssom_20261208/mapping-review.json",
            "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2",
        ),
        (
            "canonical",
            root / "mappings/ingredient_mappings.sssom.tsv",
            "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e",
        ),
        ("owner", root / "data/ingredients/mapped/Distilled_Water.yaml", proposal["owner_sha256"]),
        ("registry", root / REGISTRY_PATH, None),
        ("lifecycle", root / LIFECYCLE_PATH, None),
    ):
        refs[role] = pin(root, name, expected)
    reviews = {}
    for role in ("primary", "skeptic"):
        path = getattr(args, role)
        reviews[role] = (
            None
            if path is None
            else {
                **pin(root, path),
                "markdown_sha256": pin(root, path.with_name("review.md"))["sha256"],
                "target_id": "coordinate-cohort",
                "assessment_id": "disposition",
            }
        )
    print(
        json.dumps(
            {
                "schema_version": 1,
                "capability": "reviewed-source-coordinate-bindings-v1",
                "source_id": proposal["source"],
                "owner_id": proposal["material_owner"],
                "sources": refs,
                "selected_coordinates": selected,
                "remainder": "OPEN",
                **reviews,
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
