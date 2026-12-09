"""Prepare a complete unreleased chemical-comment row from frozen inputs (MIM #1900, 2026-12-09).

Inputs are the real stable generator TSV, held release archive, and immutable MIM
review and owner Git blobs. Write one exclusive proposal JSON or complete row TSV.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path

from mediaingredientmech import primary_mapping_methods as methods
from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom
from mediaingredientmech.identity_projection import revision_files
from mediaingredientmech.review_claims import payload_sha256

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import record_review as native  # noqa: E402

SCIENCE = "ea11dc681a9f88d49495c5855929c542a77e51b1"
REVIEW = "reviews/structured/20261209T165043Z-rifamycin-xanthine-comment-scope/review"
SELECTION = "reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json"
CANONICAL = "mappings/ingredient_mappings.sssom.tsv"
TERMS = {
    "xanthine": (
        "MIM:0002647",
        2961,
        3334,
        (
            "This ingredient record uses the 9H-xanthine representation (CHEBI:17712). "
            "CAS 69-89-6 and the name xanthine are shared with 7H-xanthine (CHEBI:48517). "
            "Unqualified xanthine is represented by the parent CHEBI:15318. "
            "The source name, CAS and standard InChI do not establish the tautomer supplied."
        ),
    ),
    "rifamycin": (
        "MIM:0002202",
        2459,
        2769,
        (
            "This record denotes the rifamycins family (CHEBI:26580). "
            "A particular member and a single CAS number are unspecified. "
            "Rifamycin SV is a separate member (CHEBI:29673)."
        ),
    ),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(body):
    return hashlib.sha256(body).hexdigest()


def verify_complete_wording(term, wording, summary):
    """Check every reviewed sentence while keeping the Rifamycin scope note outside the TSV."""
    suffix = ""
    if term == "rifamycin":
        suffix = (
            " The recommendation excludes source-observation claims and does not reinstate "
            "the superseded NCIT:C29406 mapping."
        )
    require(
        summary == "Recommended wording for source curation: " + wording + suffix,
        "Chemical wording differs from the complete scientific assessment",
    )


def prepare(term, generated_path, archive_path):
    subject, pos, genpos, wording = TERMS[term]
    ypath, mpath = REVIEW + ".yaml", REVIEW + ".md"
    evidence = revision_files(ROOT, SCIENCE, [ypath, mpath, SELECTION])
    selection = json.loads(evidence[SELECTION])
    review = native.parse_review_bundle(
        ypath, evidence[ypath], evidence[mpath], ROOT / methods.SCHEMA
    )
    require(
        native.source_provenance(ROOT, review)["status"] == "git_commit_verified",
        "Unverified review source",
    )
    (assessment,) = (
        a for a in review["assessments"] if a["assessment_id"] == term + "-chemical-scope"
    )
    require(
        review["scientific_review"] is True
        and review["completion"] == "completed"
        and review["reviewer"]["independence"] == "independent"
        and assessment["outcome"] == "supported"
        and assessment["target_ids"] == [term + "-comment"]
        and any(
            item["path"] == SELECTION and item["sha256"] == sha(evidence[SELECTION])
            for item in review["source"]["inputs"]
        ),
        "Unverified scientific wording or selection",
    )
    verify_complete_wording(term, wording, assessment["summary"])
    (entry,) = (
        e
        for e in selection["all_subject_rows"]
        if e["subject_id"] == subject and e["original_generation_position"] == genpos
    )
    (preimage,) = entry["canonical_preimages"]
    source = selection["current_owner_source_revision"]
    owner_path = entry["owner_path"]
    frozen = revision_files(ROOT, source, [owner_path, CANONICAL])
    require(
        sha(frozen[owner_path]) == entry["owner_sha256"]
        and any(
            item["path"] == owner_path and item["sha256"] == entry["owner_sha256"]
            for item in review["source"]["inputs"]
        ),
        "Changed owner",
    )
    generated, archive = generated_path.read_bytes(), archive_path.read_bytes()
    require(
        sha(generated) == selection["generated_sssom_sha256"]
        and sha(archive) == selection["release_sha256"]
        and sha(frozen[CANONICAL]) == selection["canonical_sha256"],
        "Changed original input",
    )
    _, fields, generated_rows = read_sssom(generated_path, content=generated)
    _, original_fields, canonical = read_sssom(Path(CANONICAL), content=frozen[CANONICAL])
    original = generated_rows[genpos - 1]
    require(
        fields == original_fields
        and len(generated_rows) == 3543
        and len(canonical) == 9620
        and original == entry["generated_row"]
        and original["subject_id"] == subject
        and preimage["original_position"] == pos
        and canonical[pos - 1] == preimage["row"]
        and payload_sha256(preimage["row"]) == preimage["row_sha256"]
        and preimage["release_disposition"] == "WITHHOLD",
        "Original row, position or disposition differs",
    )
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as packed:
        ledger = csv.DictReader(
            io.StringIO(packed.extractfile("mapping-dispositions.tsv").read().decode()),
            delimiter="\t",
        )
        (held,) = (item for item in ledger if item["source_position"] == str(pos))
    require(
        held["disposition"] == "WITHHOLD"
        and held["row_sha256"] == preimage["row_sha256"]
        and held["subject_id"] == subject
        and held["owner_record"] == owner_path
        and held["owner_record_sha256"] == entry["owner_sha256"]
        and held["predicate_id"] == original["predicate_id"]
        and held["object_id"] == original["object_id"],
        "Archived full-row hold differs",
    )
    proposed = methods.propose_chemical_comment(original, wording)
    tsv = _tsv(fields, [proposed])
    require(
        list(csv.DictReader(io.StringIO(tsv.decode()), delimiter="\t")) == [proposed],
        "TSV replay differs",
    )
    return {
        "correction_scope": methods.COMMENT_SCOPE,
        "subject_id": subject,
        "owner_path": owner_path,
        "owner_sha256": entry["owner_sha256"],
        "source_revision": source,
        "selection_sha256": sha(evidence[SELECTION]),
        "historical_generation_sha256": sha(generated),
        "historical_generation_position": genpos,
        "historical_replacement_sha256": payload_sha256(original),
        "historical_generated_row": original,
        "withheld_canonical_position": pos,
        "withheld_canonical_sha256": preimage["row_sha256"],
        "archived_disposition": held["disposition"],
        "reviewed_archive_sha256": sha(archive),
        "chemical_scope_assessment": {
            "revision": SCIENCE,
            "path": ypath,
            "yaml_sha256": sha(evidence[ypath]),
            "markdown_sha256": sha(evidence[mpath]),
            "assessment_id": assessment["assessment_id"],
        },
        "proposed_row": proposed,
        "proposed_row_sha256": payload_sha256(proposed),
        "proposed_tsv_sha256": sha(tsv),
        "full_row_reviews": [],
        "release_approval": False,
    }, tsv


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("term", choices=TERMS)
    for name in ("generated", "archive", "out"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    proposal, row_tsv = prepare(args.term, args.generated, args.archive)
    require(args.out.suffix in (".json", ".tsv"), "Output must end in .json or .tsv")
    body = (
        row_tsv
        if args.out.suffix == ".tsv"
        else (json.dumps(proposal, indent=2, sort_keys=True) + "\n").encode()
    )
    with args.out.open("xb") as stream:
        stream.write(body)
    require(args.out.read_bytes() == body, "Persisted proposal differs")
    print(sha(body))
