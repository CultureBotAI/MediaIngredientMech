"""Prepare the full Rifamycin proposal that omits optional confidence, MIM #1910, 2026-12-09.

Read the authentic historical generation, reviewed release and separately held proposal.
Emit one prospective JSON/TSV or a private native validation trial. No selector enrollment.
"""

import argparse
import json
from pathlib import Path

from prepare_chemical_comment_proposal import prepare, require, sha

import record_review as native
from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom
from mediaingredientmech.review_claims import payload_sha256


ROOT = Path(__file__).resolve().parents[2]
PREVIOUS = "reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json"
REVIEW = (
    "reviews/structured/20261209T184515Z-primary-rifamycin-historical-row/review.yaml"
)
PREVIOUS_ROW = "1c2f542ffdc69711a5adb8c2894334ab8233f750a1b312f02d72485a8d5da9ef"


def candidate(generation, archive, product):
    old, _ = prepare("rifamycin", generation, archive)
    previous_bytes = (ROOT / PREVIOUS).read_bytes()
    require(
        sha(previous_bytes)
        == "76d4bb5332d24ba96bd6c92f88ef880b98fa1225f0a4546b7b1e7c6a484e9fb4"
        and json.loads(previous_bytes) == old
        and old["proposed_row_sha256"] == PREVIOUS_ROW,
        "Historical proposal differs",
    )
    yaml_bytes = (ROOT / REVIEW).read_bytes()
    md_bytes = (ROOT / REVIEW).with_suffix(".md").read_bytes()
    require(
        sha(yaml_bytes)
        == "a6c637ab2b03de0a0c7f0ba8407ab68fe50d6cae5a263f4082f8518c343825a4"
        and sha(md_bytes)
        == "a6447bfa88a8b91ad3cca6e029d94ac6ce7c5276b288d5a796fa251c49ef959a",
        "Primary hold differs",
    )
    hold = native.parse_review_bundle(
        REVIEW, yaml_bytes, md_bytes, ROOT / "schema/record_review.yaml"
    )
    require(
        native.source_provenance(ROOT, hold)["status"] == "git_commit_verified"
        and hold["verdict"] == "needs_curation"
        and hold["targets"][0]["semantic_digest"]["sha256"] == PREVIOUS_ROW,
        "Original scientific hold not verified",
    )
    source = generation.read_bytes()
    require(
        sha(source) == old["historical_generation_sha256"],
        "Historical generation changed",
    )
    metadata, fields, rows = read_sssom(generation, content=source)
    pos = old["historical_generation_position"] - 1
    require(
        len(rows) == 3543
        and rows[pos] == old["historical_generated_row"]
        and old["proposed_row"]["confidence"] == "0.9",
        "Wrong original row or population",
    )
    revised = {**old["proposed_row"], "confidence": ""}
    one_row = _tsv(fields, [revised])
    if product == "json":
        doc = {
            "prospective_edit_fields_from_generation": ["comment", "confidence"],
            "subject_id": old["subject_id"],
            "owner_path": old["owner_path"],
            "owner_sha256": old["owner_sha256"],
            "source_revision": old["source_revision"],
            "reviewed_archive_sha256": old["reviewed_archive_sha256"],
            "archived_disposition": old["archived_disposition"],
            "withheld_canonical_position": old["withheld_canonical_position"],
            "withheld_canonical_sha256": old["withheld_canonical_sha256"],
            "historical_generation_sha256": old["historical_generation_sha256"],
            "historical_generation_position": pos + 1,
            "historical_replacement_sha256": old["historical_replacement_sha256"],
            "chemical_scope_assessment": old["chemical_scope_assessment"],
            "previous_held_proposal": {
                "path": PREVIOUS,
                "sha256": sha(previous_bytes),
                "row_sha256": PREVIOUS_ROW,
                "review": REVIEW,
                "review_sha256": sha(yaml_bytes),
                "markdown_sha256": sha(md_bytes),
            },
            "proposed_row": revised,
            "proposed_row_sha256": payload_sha256(revised),
            "proposed_tsv_sha256": sha(one_row),
            "release_approval": False,
        }
        return (json.dumps(doc, indent=2, sort_keys=True) + "\n").encode()
    if product == "row":
        return one_row
    lines = source.splitlines(keepends=True)
    header_position = next(
        i for i, line in enumerate(lines) if not line.startswith(b"#")
    )
    if product == "one":
        # The literal metadata from the historic generation is used only for local validation.
        out = b"".join(lines[:header_position]) + one_row
        expected = [revised]
    else:
        header, corrected = one_row.split(b"\n", 1)
        original_line = _tsv(fields, [rows[pos]]).split(b"\n", 1)[1]
        orig_pos = header_position + 1 + pos
        require(
            lines[header_position] == header + b"\n"
            and lines[orig_pos] == original_line,
            "Original TSV row does not occupy the expected physical line",
        )
        lines[orig_pos] = corrected
        out = b"".join(lines)
        expected = rows.copy()
        expected[pos] = revised
    require(
        read_sssom(generation, content=out) == (metadata, fields, expected),
        "The MIM native SSSOM readback differs",
    )
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product", choices=("json", "row", "one", "all"))
    for name in ("generation", "archive", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    content = candidate(args.generation, args.archive, args.product)
    with args.out.open("xb") as stream:
        stream.write(content)
    require(args.out.read_bytes() == content, "Persisted product differs")
    print(sha(content))
