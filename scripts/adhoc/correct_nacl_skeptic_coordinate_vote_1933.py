"""Append a native coordinate-wrapper-compatible skeptical review; 2026-12-09.

Inputs: preserved first review, original proposal and frozen material evidence.
Outputs: fresh native inspection, linked successor review and paired request.
Serves the PR 1936 wrapper finding. Never rewrites the earlier native bundle.
"""

from __future__ import annotations

import argparse
import copy
import json
import sys
from pathlib import Path

from mediaingredientmech.export import source_bindings
from scripts import record_review
from scripts.adhoc.review_nacl_successor_skeptic_1933 import (
    BASE,
    CATALOG,
    CATALOG_SHA,
    EXPECTED,
    PROPOSAL,
    ROOT,
    now,
    read,
    require,
    sha,
    write,
)

SELF = "scripts/adhoc/correct_nacl_skeptic_coordinate_vote_1933.py"
OUT = Path(".temp/nacl-successor-skeptic-wrapper-check")
PRIOR = "reviews/structured/20261209T203542Z-nacl-successor-skeptic/review.yaml"
SCHEMA = ROOT / "schema/record_review.yaml"
PRIMARY = "reviews/structured/20261209T202431Z-nacl-successor-primary/review.yaml"
PRIMARY_SHA = "a3caf2b40285b5bed1b482d56e55c14d34d997fa53eec5c8f9ada5c92a64f94c"
PRIMARY_MD_SHA = "447505075e61c0fd1b1a544ece204d99f4b1fd83b15c4bb6f1de0a928525048f"


def inspect():
    started = now()
    prior = record_review.read_review(ROOT, PRIOR, SCHEMA)
    require(
        sha((ROOT / PRIOR).read_bytes())
        == "24681b48e09aa09cf61ed11ffd47a4a188d40d2fde90585f5bfd33b2fec1ecc0",
        "earlier immutable review changed",
    )
    for item in prior["source"]["inputs"]:
        require(
            record_review.file_sha256(ROOT, item["path"]) == item["sha256"],
            "prior physical input changed: " + item["path"],
        )
    native = source_bindings.inspect_candidates(ROOT, PROPOSAL / "successor-request.json")
    require(
        native["targets"] == prior["targets"]
        and native["targets"][0]["semantic_digest"]["sha256"] == EXPECTED,
        "source target changed",
    )
    paths = [item["path"] for item in prior["source"]["inputs"]]
    paths += [SELF, PRIOR, str(Path(PRIOR).with_name("review.md"))]
    capture = record_review.inspect_source(ROOT, native["targets"], paths)
    write(OUT / "capture.json", capture)
    # Reopen the literal material fields after capture; no primary opinion is read.
    request = read(PROPOSAL / "successor-request.json")
    ref = request["sources"]["solutions"]
    solutions = read(ref["path"], ref["sha256"])
    for coordinate in request["selected_coordinates"]:
        parent, index = coordinate.removeprefix("mediadive.solution:").split("#recipe/")
        row = solutions[parent]["recipe"][int(index) - 1]
        require(
            type(row.get("compound_id")) is int
            and row["compound_id"] == 43
            and row["compound"] == "NaCl"
            and row["unit"] == "g"
            and row["optional"] == 0
            and row.get("attribute") in (None, "")
            and row.get("condition") in (None, ""),
            "selected material differs",
        )
    catalogue = read(CATALOG, CATALOG_SHA)
    (chemical,) = [item for item in catalogue["data"] if item["id"] == 43]
    require(
        (chemical["name"], chemical["CAS-RN"]) == ("NaCl", "7647-14-5"),
        "provider material identity differs",
    )
    owner_ref = request["sources"]["owner"]
    owner_raw = (ROOT / owner_ref["path"]).read_bytes()
    require(sha(owner_raw) == owner_ref["sha256"], "owner differs")
    owner = record_review.load_document(owner_raw)
    require(
        owner["mim_id"] == "MIM:0001837"
        and owner["preferred_term"] == "NaCl"
        and owner["chemical_properties"]["smiles"] == "[Cl-].[Na+]",
        "owner material differs",
    )
    held = native["payloads"][0]["final_mapping"]["owner_assertions"]
    require(len(held) == 1 and held[0]["disposition"] == "WITHHOLD", "hold differs")
    summary = {
        "status": "passed",
        "started_at": started,
        "finished_at": now(),
        "original_proposal_commit": BASE,
        "review_workspace_commit": capture["source"]["git_revision"],
        "target_digest": EXPECTED,
        "selected_count": len(request["selected_coordinates"]),
        "open_count": sum(item["scope"] == "OPEN" for item in native["payloads"][0]["coverage"]),
        "external_holds": held,
        "prior_review": PRIOR,
        "required_assessment_id": "disposition",
        "scientific_conclusion": "same_material",
        "all_prior_physical_inputs_unchanged": True,
    }
    write(OUT / "input-recheck.json", summary)
    print(json.dumps(summary, indent=2))


def author(issue):
    checked = read(OUT / "input-recheck.json")
    capture = read(OUT / "capture.json")
    require(checked["status"] == "passed", "source reassessment not completed")
    record_review.assert_current_source(ROOT, capture)
    prior = record_review.read_review(ROOT, PRIOR, SCHEMA)
    paths = [item["path"] for item in capture["source"]["inputs"]]
    paths.append(str(OUT / "input-recheck.json"))
    captured = record_review.inspect_source(ROOT, capture["targets"], paths)
    finished = now()
    review = copy.deepcopy(prior)
    review["review_id"] = finished.replace("-", "").replace(":", "") + "-nacl-skeptic-native-vote"
    review["title"] = "Independent NaCl material review with the native coordinate vote interface"
    review["started_at"] = checked["started_at"]
    review["finished_at"] = finished
    review["source"] = captured["source"]
    review["source"]["snapshot_id"] = "Unchanged original PR 1933 proposal at " + BASE
    review["summary"] = (
        "SUPPORT the same exact 1582 selected coordinates as NaCl material MIM:0001837. "
        "Fresh original-field and native-target readback confirms the earlier independent science. "
        "This appended review supplies the ordinary coordinate wrapper's required disposition "
        "assessment ID. The first bundle remains immutable, 72 coordinates remain OPEN, "
        "and the external exact assertion remains WITHHOLD."
    )
    review["assessments"][0]["assessment_id"] = "disposition"
    review["assessments"][0]["summary"] = (
        "Reopened literal selected material fields, frozen catalogue identity and the unchanged "
        "permanent owner. They support the same NaCl material at every explicitly selected "
        "coordinate. Native reinspection reproduces the full original target including embedded "
        "source contexts and external holds. No new qualifier or identity conflict is introduced. "
        "This scientific judgment is independent of the primary review and is expressed through "
        "the required ordinary-exporter disposition assessment."
    )
    review["reviewer"]["independence_basis"] = (
        "Same independent skeptical task, separately reopened frozen material fields and "
        "physical pins. No primary opinion was read before this successor judgment. The "
        "previous independent bundle is preserved and linked."
    )
    review["evidence"].append(
        {
            "evidence_id": "wrapper-recheck",
            "kind": "validation",
            "reference": str(OUT / "input-recheck.json"),
            "accessed_at": finished,
            "support": "supports",
            "locator": EXPECTED,
            "snapshot_sha256": sha((ROOT / OUT / "input-recheck.json").read_bytes()),
            "summary": "All previous physical evidence pins remain unchanged. Fresh original-field "
            "inspection and native target reconstruction retain 1582 selected coordinates, 72 OPEN "
            "coordinates and the external WITHHOLD. The ordinary wrapper requires assessment ID disposition.",
        }
    )
    review["assessments"][0]["evidence_ids"].append("wrapper-recheck")
    for check in review["checks"]:
        if check["status"] == "passed":
            check["scope_note"] = (
                "Preserved earlier execution against the same now-rechecked physical inputs."
            )
    review["checks"].append(
        {
            "check_id": "wrapper-source-recheck",
            "name": "Fresh exact-input material reassessment",
            "status": "passed",
            "required": True,
            "target_ids": ["coordinate-cohort"],
            "command": f"PYTHONPATH=src:. {sys.executable} {SELF} inspect",
            "exit_code": 0,
            "summary": "Reopened selected original material fields and verified all prior physical inputs "
            "and the full current native target before this independently authored successor.",
            "evidence_ids": ["wrapper-recheck"],
        }
    )
    review["related_reviews"] = [
        {
            "repository": review["repository"],
            "review_id": prior["review_id"],
            "relationship": "Append-only native vote-interface successor. Preserves the scientific conclusion "
            "and frozen target while replacing the incompatible source-identity assessment reference.",
        }
    ]
    review["links"].extend(
        [
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1936",
            f"https://github.com/CultureBotAI/MediaIngredientMech/issues/{issue}",
        ]
    )
    review["notes"] = [
        "The predecessor used source-identity, accepted by the lower-level _assessment "
        "reader but refused by the ordinary paired coordinate wrapper. The linked issue records this "
        "integration finding. There was no scientific finding to resolve or manufacture in the prior bundle."
    ]
    record_review.validate_review(review, SCHEMA)
    write(OUT / "completed-review.json", review)
    saved = record_review.save_review(ROOT, review, SCHEMA)
    result = {
        "review": str(saved.relative_to(ROOT)),
        "assessment_id": "disposition",
        "target_id": "coordinate-cohort",
        "source_commit": review["source"]["git_revision"],
        "original_proposal_commit": BASE,
        "target_digest": EXPECTED,
        "sha256": sha(saved.read_bytes()),
        "markdown_sha256": sha(saved.with_name("review.md").read_bytes()),
    }
    write(OUT / "saved.json", result)
    print(json.dumps(result, indent=2))


def request():
    saved = read(OUT / "saved.json")
    for path, expected in [
        (PRIMARY, PRIMARY_SHA),
        (str(Path(PRIMARY).with_name("review.md")), PRIMARY_MD_SHA),
    ]:
        require(sha((ROOT / path).read_bytes()) == expected, "primary reference changed")
    proposed = read(PROPOSAL / "successor-request.json")
    proposed["primary"] = {
        "path": PRIMARY,
        "sha256": PRIMARY_SHA,
        "markdown_sha256": PRIMARY_MD_SHA,
        "target_id": "coordinate-cohort",
        "assessment_id": "disposition",
    }
    proposed["skeptic"] = {
        "path": saved["review"],
        **{key: saved[key] for key in ("sha256", "markdown_sha256", "target_id", "assessment_id")},
    }
    path = OUT / "paired-request.json"
    digest = write(path, proposed)
    print(json.dumps({"request": str(path), "sha256": digest}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inspect", "author", "request"))
    parser.add_argument("--issue", type=int)
    args = parser.parse_args()
    if args.mode == "author":
        require(args.issue is not None, "the filed wrapper issue is required")
        author(args.issue)
    else:
        {"inspect": inspect, "request": request}[args.mode]()


if __name__ == "__main__":
    main()
