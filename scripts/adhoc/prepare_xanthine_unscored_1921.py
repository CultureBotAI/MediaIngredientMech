"""Prepare one physical unscored Xanthine successor without changing enrollment.

Inputs: authentic generation/archive, pinned original full-row reviews, and the
v3 contract from MIM #1916. Outputs: exclusive JSON, complete TSV and replay receipt.
Preserve the original #1903 candidate and both original judgments. 2026-12-09.
"""

import argparse
import csv
import io
import json
import sys
import types
from pathlib import Path

from prepare_chemical_comment_proposal import ROOT, native, prepare, require, sha

from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom
from mediaingredientmech.identity_projection import revision_files
from mediaingredientmech.review_claims import payload_sha256

ORIGINAL = "reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json"
PRIMARY_REV = "9af10f85b677281d507dbb8e4f580016dd800be3"
PRIMARY = "reviews/structured/20261209T191653Z-xanthine-full-row-primary/review.yaml"
V3_REV = "1d20fd4448fc61f10b62c106cd1b0337804605d2"
V3_PATH = "src/mediaingredientmech/primary_mapping_methods.py"
V3_SHA = "03a0e7442af33dae37d627ff125b6b4fe6c45de112c4587cc4cc1124eeb00937"


def review_reference(revision, path, expected_row):
    markdown = str(Path(path).with_name("review.md"))
    captured = revision_files(ROOT, revision, [path, markdown])
    review = native.parse_review_bundle(path, captured[path], captured[markdown], ROOT / "schema/record_review.yaml")
    require(native.source_provenance(ROOT, review)["status"] == "git_commit_verified", "unverified original review")
    require(any(t.get("semantic_digest", {}).get("sha256") == expected_row for t in review["targets"]), "original review targets another row")
    return {"revision": revision, "path": path, "sha256": sha(captured[path]),
            "markdown_sha256": sha(captured[markdown]), "verdict": review["verdict"],
            "reviewer": review["reviewer"]["identity"]}


def write_exclusive(path, raw):
    with path.open("xb") as handle:
        handle.write(raw)
    require(path.read_bytes() == raw, "persisted successor artifact differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generated", type=Path, required=True)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--skeptic-revision", required=True)
    parser.add_argument("--skeptic-review", required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    original_raw = (ROOT / ORIGINAL).read_bytes()
    original = json.loads(original_raw)
    reconstructed, original_tsv = prepare("xanthine", args.generated, args.archive)
    require(reconstructed == original, "original full proposal no longer reproduces")
    require(original_tsv == (ROOT / ORIGINAL).with_suffix(".tsv").read_bytes(), "original physical TSV differs")
    old_hash = original["proposed_row_sha256"]
    prior_reviews = [review_reference(PRIMARY_REV, PRIMARY, old_hash),
                     review_reference(args.skeptic_revision, args.skeptic_review, old_hash)]
    require(prior_reviews[0]["reviewer"] != prior_reviews[1]["reviewer"], "original reviewers are not distinct")
    v3_raw = revision_files(ROOT, V3_REV, [V3_PATH])[V3_PATH]
    require(sha(v3_raw) == V3_SHA, "v3 source pin differs")
    v3 = types.ModuleType("xanthine_primary_v3_pinned")
    sys.modules[v3.__name__] = v3
    exec(compile(v3_raw, f"{V3_REV}:{V3_PATH}", "exec"), v3.__dict__)
    generated = original["historical_generated_row"]
    proposed = v3.propose_chemical_comment(generated, original["proposed_row"]["comment"])
    proposed["confidence"] = ""
    require(set(proposed) == v3.FIELDS and len(proposed) == 13, "successor is not a full row")
    require([key for key in proposed if proposed[key] != original["proposed_row"][key]] == ["confidence"], "successor changes more than confidence")
    require(sorted(key for key in proposed if proposed[key] != generated[key]) == ["comment", "confidence"], "unexpected generation delta")
    _, fields, rows = read_sssom(args.generated)
    require(rows[original["historical_generation_position"] - 1] == generated, "physical generation changed")
    tsv = _tsv(fields, [proposed])
    new_hash = payload_sha256(proposed)
    result = dict(original,
                  correction_scope=v3.UNSCORED_COMMENT_SCOPE,
                  proposed_row=proposed,
                  proposed_row_sha256=new_hash,
                  proposed_tsv_sha256=sha(tsv),
                  prospective_edit_fields_from_generation=["comment", "confidence"],
                  previous_proposal={"path": ORIGINAL, "sha256": sha(original_raw), "row_sha256": old_hash},
                  previous_full_row_reviews=prior_reviews,
                  proposal_contract={"revision": V3_REV, "path": V3_PATH, "sha256": V3_SHA},
                  full_row_reviews=[], release_approval=False)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    json_path, tsv_path = (args.output_dir / name for name in ("xanthine-no-confidence.json", "xanthine-no-confidence.tsv"))
    write_exclusive(json_path, (json.dumps(result, indent=2, sort_keys=True) + "\n").encode())
    write_exclusive(tsv_path, tsv)
    # Like the original proposal, this is a full row artifact, not a release
    # mapping set. The release reader correctly requires extra set metadata.
    reader = csv.DictReader(io.StringIO(tsv_path.read_text()), delimiter="\t")
    reopened_fields, reopened_rows = reader.fieldnames, list(reader)
    require(reopened_fields == fields and reopened_rows == [proposed] and tsv.endswith(b"\t\n"), "physical successor TSV replay differs")
    require((ROOT / ORIGINAL).read_bytes() == original_raw, "original proposal changed")
    receipt = {"original_row_sha256": old_hash, "proposed_row_sha256": new_hash,
               "proposal_sha256": sha(json_path.read_bytes()), "tsv_sha256": sha(tsv),
               "field_count": len(proposed), "changes_from_original_proposal": ["confidence"],
               "changes_from_historical_generation": ["comment", "confidence"],
               "archived_disposition": result["archived_disposition"],
               "proposal_contract_revision": V3_REV, "full_review_gate_executed": False,
               "enrollment_changes": 0, "release_decisions_added": 0}
    write_exclusive(args.output_dir / "replay-receipt.json", (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    main()
