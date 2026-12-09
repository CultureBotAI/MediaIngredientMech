"""Replay MIM #1910 on the historical generated TSV and save a one-row receipt, 2026-12-09."""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech import primary_mapping_methods as methods
from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom
from mediaingredientmech.review_claims import payload_sha256
from scripts.adhoc.prepare_chemical_comment_proposal import prepare
from scripts.record_review import parse_review_bundle

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL = (
    ROOT
    / "reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json"
)
SUBJECT = "MIM:0002202"
PROPOSAL_SHA256 = "b6069404e39d8003856e501c7fff7f52a89311475b535ab41d994d016f77bb23"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def replay(generation, archive, index):
    return replay_proposal(
        generation, archive, index, "rifamycin", SUBJECT, PROPOSAL, PROPOSAL_SHA256
    )


def replay_proposal(
    generation, archive, index, term, subject, proposal_path, proposal_sha256, *, index_sha256=None
):
    """Check one pinned chemical proposal against its two source snapshots and selected reviews."""
    proposal_bytes = proposal_path.read_bytes()
    if sha(proposal_bytes) != proposal_sha256:
        raise ValueError("Different reviewed proposal")
    proposal = json.loads(proposal_bytes)
    archived, _ = prepare(term, generation, archive)
    for key in (
        "archived_disposition",
        "reviewed_archive_sha256",
        "withheld_canonical_position",
        "withheld_canonical_sha256",
        "historical_generation_sha256",
        "historical_replacement_sha256",
    ):
        if archived[key] != proposal[key]:
            raise ValueError(f"Different archived evidence for {key}")
    raw = generation.read_bytes()
    if sha(raw) != proposal["historical_generation_sha256"]:
        raise ValueError("Different historical generation")
    _, fields, rows = read_sssom(generation, content=raw)
    original = rows[proposal["historical_generation_position"] - 1]
    owner = proposal["owner_path"]
    if (
        original["subject_id"] != subject
        or sha((ROOT / owner).read_bytes()) != proposal["owner_sha256"]
    ):
        raise ValueError("Different subject or owner")
    if index:
        index_bytes = index.read_bytes()
        if index_sha256 is not None and sha(index_bytes) != index_sha256:
            raise ValueError("Different scientific review roster")
        captured = {
            name: (ROOT / name).read_bytes() for name in methods.required_inputs(index_bytes)
        }
        enrolled = next(
            item for item in json.loads(index_bytes)["entries"] if item["subject_id"] == subject
        )
        proposal_name = proposal_path.relative_to(ROOT).as_posix()
        if (
            enrolled["proposal"] != {"path": proposal_name, "sha256": proposal_sha256}
            or captured[proposal_name] != proposal_bytes
        ):
            raise ValueError("Index selects a different reviewed proposal")
        entry = methods.load_reviewed(
            index_bytes, captured, parse_review_bundle=parse_review_bundle
        )[subject]
    else:
        entry = methods.ReviewedPrimary(
            owner,
            proposal["historical_replacement_sha256"],
            tuple(proposal["proposed_row"].items()),
            methods.UNSCORED_COMMENT_SCOPE,
        )
    revised = methods.apply_reviewed(entry, original, owner)
    digest = payload_sha256(revised)
    tsv_hash = sha(_tsv(fields, [revised]))
    changes = sorted(key for key in original if original[key] != revised[key])
    signed_tsv = proposal_path.with_suffix(".tsv").read_bytes()
    if (
        changes != proposal["prospective_edit_fields_from_generation"]
        or revised != proposal["proposed_row"]
        or digest != proposal["proposed_row_sha256"]
        or tsv_hash != sha(signed_tsv)
        or tsv_hash != proposal["proposed_tsv_sha256"]
    ):
        raise ValueError("Replayed row differs from the reviewed candidate")
    return {
        "subject_id": subject,
        "source_generation_sha256": sha(raw),
        "original_row_sha256": payload_sha256(original),
        "replayed_row_sha256": digest,
        "physical_one_row_tsv_sha256": tsv_hash,
        "changed_fields": changes,
        "review_index_sha256": sha(index_bytes) if index else None,
        "proposal_sha256": proposal_sha256,
        "reviewed_archive_sha256": archived["reviewed_archive_sha256"],
        "withheld_canonical_position": archived["withheld_canonical_position"],
        "withheld_canonical_sha256": archived["withheld_canonical_sha256"],
        "archived_disposition": archived["archived_disposition"],
        "release_approval": False,
    }


def write_receipt(path, result):
    with path.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2, sort_keys=True)
        out.write("\n")
    if json.loads(path.read_bytes()) != result:
        raise ValueError("Receipt readback differs")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generation", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("--index", type=Path)
    args = parser.parse_args()
    result = replay(args.generation, args.archive, args.index)
    write_receipt(args.receipt, result)
