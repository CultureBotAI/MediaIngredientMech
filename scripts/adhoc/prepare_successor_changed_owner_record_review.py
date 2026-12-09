"""Prepare the native 217-row review for MIM issue 1697, reviewed December 8, 2026.

Inputs are the SHA-256-pinned changed-owner docket and exact candidate Git checkout.
Output is a structured review authoring file with the native inspector's hashes.
The separate record_review validate and save commands verify and persist it.
"""

import argparse
import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

from review_successor_changed_owners import CANDIDATE, DECEMBER, DECISIONS_SHA, POLICY_SHA, SOURCE

REPO = "CultureBotAI/MediaIngredientMech"
RELEASE_REF = (
    "https://github.com/CultureBotAI/MediaIngredientMech/releases/tag/mim-sssom-2026-12-05"
)
DOCKET_SHA = "de1f5b7128eb912c9cce26174aa6aed29fca26786fc000262a935776ed3d69c3"
START = "2026-12-09T00:51:28Z"

# Each action concerns the complete row; any edited row receives a new decision.
REMEDIES = {
    "regenerate-rejected-name": (
        {1082, 1122, 1196, 1822, 2108},
        ["other"],
        "Exclude each explicitly rejected alias from the emitted synonym list, then re-review every remaining alias and the complete regenerated row.",
    ),
    "refresh-registry-labels": (
        {1118, 2936},
        ["subject_label", "object_label"],
        "Regenerate the preferred subject label. Confirm the literal registry target label against its owner before retaining or replacing the object label.",
    ),
    "refresh-registry-context": (
        {429, 1571},
        ["comment", "object_id"],
        "Rebuild the local registry assertion against the current primary grounding and mint history. Verify separately whether a legacy local identity row is required and re-review its comment.",
    ),
    "refresh-mapping-method": (
        {2719, 2961},
        ["mapping_justification", "comment", "source"],
        "Regenerate method and provenance from the superseding native event. Independently check the full row, including CAS and form scope where applicable.",
    ),
    "review-qualified-names": (
        {440, 1078, 1959},
        ["other"],
        "Adjudicate the preparation, use or supplier qualifier token by token. Preserve original source provenance separately and publish only evidenced same-material aliases.",
    ),
    "review-peptide-aliases": (
        {482},
        ["other"],
        "Trace the purported exact name equivalences to the originally identified material, or retain only the local registry wording that can be supported.",
    ),
    "review-stereochemical-scope": (
        {2161},
        ["other"],
        "Distinguish the geometry-unspecified acid name from the cis owner. Retain any token only with exact form-specific evidence.",
    ),
    "review-comment-scope": (
        {2459},
        ["comment"],
        "Limit the assertion to its supported family-level identity, or review each extra source observation against its own provenance.",
    ),
}


def make(root, scratch, finished, subject_check):
    docket = root / "reports/successor_sssom_20261208/changed_owners.tsv"
    if hashlib.sha256(docket.read_bytes()).hexdigest() != DOCKET_SHA:
        raise ValueError("Unexpected changed-owner docket")
    with docket.open(newline="") as fp:
        rows = list(csv.DictReader(fp, delimiter="\t"))
    repository = subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True
    ).strip()
    if repository != CANDIDATE:
        raise ValueError("Use the pinned native candidate checkout")
    scratch.mkdir(parents=True, exist_ok=True)
    targets = []
    assessments = []
    evidence = [
        {
            "evidence_id": "december",
            "kind": "prior_review",
            "reference": RELEASE_REF,
            "locator": "mapping-dispositions.tsv, individually selected SUPPORTED assertions",
            "snapshot_sha256": DECISIONS_SHA,
            "accessed_at": finished,
            "support": "supports",
            "summary": "The published decision identifies each original assertion and its then-current owner by SHA-256.",
        },
        {
            "evidence_id": "policy",
            "kind": "record_content",
            "reference": "MAPPING_SEMANTICS.md",
            "locator": "Grounding quality and identity predicates; exactMatch and registry identity; separate additional assertions",
            "snapshot_sha256": POLICY_SHA,
            "accessed_at": finished,
            "support": "context_only",
            "summary": "The candidate policy preserves the exact-match and local-identity distinctions used in these primary rows.",
        },
    ]
    findings = []
    actions = []
    for row in rows:
        n = int(row["source_position"])
        target_id = "december-row-" + str(n)
        eid = "owner-" + str(n)
        owner = {
            "repository": REPO,
            "path": row["owner_record"],
            "role": "Maintained ingredient identity and curation evidence",
        }
        targets.append(
            {
                "target_id": target_id,
                "path": SOURCE,
                "kind": "snapshot_row",
                "label": row["subject_id"] + " to " + row["object_id"],
                "selector": f"subject_id={row['subject_id']}; predicate_id={row['predicate_id']}; object_id={row['object_id']}",
                "semantic_digest": {
                    "algorithm": "sha256-sorted-json-full-row-v1",
                    "sha256": row["row_sha256"],
                    "description": "SHA-256 of the UTF-8 native sorted-key complete-row JSON",
                },
                "owner_paths": [owner],
            }
        )
        support = row["disposition"] == "SUPPORTED"
        evidence.append(
            {
                "evidence_id": eid,
                "kind": "record_content",
                "reference": row["owner_record"],
                "locator": (
                    f"Before {DECEMBER}:{row['prior_owner_sha256']}; after {CANDIDATE}; "
                    f"changed fields {row['changed_fields']}; literal assertion SHA-256 {row['raw_row_sha256']}."
                ),
                "snapshot_sha256": row["owner_record_sha256"],
                "accessed_at": finished,
                "support": "supports" if support else "partial",
                "summary": row["review_reason"],
            }
        )
        assessments.append(
            {
                "assessment_id": "row-" + str(n),
                "area": "grounding",
                "topic": "Current support for the complete previously published exact assertion",
                "outcome": "supported" if support else "concern",
                "target_ids": [target_id],
                "evidence_ids": [eid, "december", "policy"],
                "summary": row["review_reason"],
            }
        )
        if support:
            continue
        matches = [
            (group, fields, remedy)
            for group, (positions, fields, remedy) in REMEDIES.items()
            if n in positions
        ]
        if len(matches) != 1:
            raise ValueError(f"Missing or duplicate action for {n}")
        group, fields, remedy = matches[0]
        fid = "withhold-" + str(n)
        confirmed = group in {
            "regenerate-rejected-name",
            "refresh-registry-context",
            "refresh-mapping-method",
            "refresh-registry-labels",
        }
        findings.append(
            {
                "finding_id": fid,
                "issue_key": f"successor-1697-row-{n}-{group}",
                "category": "grounding",
                "severity": "major",
                "status": "open",
                "certainty": "confirmed" if confirmed else "provisional",
                "title": f"Withhold the complete row for {row['subject_id']}",
                "description": row["review_reason"],
                "target_ids": [target_id],
                "field_paths": fields,
                "evidence_ids": [eid, "december"],
                "owner_paths": [owner],
                "normalization_reason": "The complete assertion is currently unsafe to carry forward. A stable material ID can remain active.",
                "external_issues": [
                    "https://github.com/CultureBotAI/MediaIngredientMech/issues/1697"
                ],
            }
        )
        actions.append(
            {
                "action_id": "review-" + str(n),
                "description": remedy,
                "target_ids": [target_id],
                "finding_ids": [fid],
                "owner_paths": [owner],
                "acceptance_checks": [
                    "Trace supplied names, identifiers, methods and qualifications to the maintained owner.",
                    "Regenerate and bind the complete literal assertion and current owner to fresh row evidence.",
                ],
            }
        )
    spec = scratch / "targets.json"
    spec.write_text(json.dumps({"targets": targets}, indent=2))
    tool = str(root / "scripts/record_review.py")
    inputs = [
        "MAPPING_SEMANTICS.md",
        "data/ids/mim_id_registry.tsv",
        "data/ids/mim_id_lifecycle.tsv",
        ".claude/skills/review-sssom-output/SKILL.md",
        *[r["owner_record"] for r in rows],
    ]
    command = [
        sys.executable,
        "-B",
        tool,
        "--repo-root",
        str(root),
        "inspect",
        "--targets",
        str(spec),
    ]
    for path in inputs:
        command.extend(["--input", path])
    inspected = json.loads(subprocess.check_output(command))
    source = inspected["source"]
    if source["git_revision"] != CANDIDATE:
        raise ValueError("Inspector captured a different checkout")
    for row in rows:
        raw_hash = next(i["sha256"] for i in source["inputs"] if i["path"] == row["owner_record"])
        if raw_hash != row["owner_record_sha256"]:
            raise ValueError("A target differs from the adjudicated owner bytes")
    # Saving a git_commit source revalidates every native input against Git.
    source["state"] = "git_commit"
    selected = [t["target_id"] for t in targets]
    if Counter(r["disposition"] for r in rows) != {"SUPPORTED": 200, "WITHHOLD": 17}:
        raise ValueError("Wrong docket counts")
    review_id = finished.translate(str.maketrans("", "", ":-")) + "-successor-changed-owners"
    checks = [
        {
            "check_id": "current-inputs",
            "name": "Native batch input inspection",
            "required": True,
            "status": "passed",
            "summary": "Captured the canonical table and 217 current owner files, the two ID ledgers, mapping policy and rubric.",
            "target_ids": selected,
            "evidence_ids": ["policy"],
            "exit_code": 0,
            "command": "python scripts/record_review.py inspect --targets targets.json --input <each native owner, policy, ledgers and rubric>",
        },
        {
            "check_id": "published-replay",
            "name": "Replay of original decisions, native owners and complete candidate rows",
            "required": True,
            "status": "passed",
            "summary": "217 distinct original rows reproduced. The single-row Ardacin B canary retained its hold.",
            "target_ids": selected,
            "evidence_ids": ["december"],
            "exit_code": 0,
            "command": "python scripts/adhoc/review_successor_changed_owners.py --repo . --release-decisions december-mapping-dispositions.tsv --output changed_owners.tsv",
        },
        {
            "check_id": "native-identifier-check",
            "name": "Native current SSSOM subject resolution",
            "required": False,
            "status": "passed" if subject_check == 0 else "failed",
            "exit_code": subject_check,
            "summary": "Checked current SSSOM subjects against the permanent registry and native owner corpus.",
            "target_ids": selected,
            "command": "python scripts/check_sssom_subject_files.py --root .",
        },
    ]
    return {
        "schema_version": "1.0.0",
        "review_id": review_id,
        "kind": "batch",
        "repository": REPO,
        "title": "December MIM mappings with changed owners in the KG-Microbe candidate",
        "started_at": START,
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex, changed-owner scientific assessment",
            "kind": "agent",
            "independence": "self_review",
            "independence_basis": "The assessor authored these row decisions and their replay using the earlier independent M5 continuity audit and the December published review.",
        },
        "skill": "review-sssom-output",
        "completion": "completed",
        "verdict": "needs_curation",
        "scientific_review": True,
        "native_verdict": "200 supported complete current rows; 17 full assertions withheld",
        "summary": "Of 217 previously supported exact-match rows whose native owner changed, 200 retain full assertion support and 17 require correction or curation. These are row decisions on the pinned native candidate.",
        "source": source,
        "scope": {
            "description": "Historical candidate reviewed at the pinned native commit.",
            "selection": "Every supported row in the December release with different owner bytes at the candidate revision, identified by the permanent MIM subject.",
            "coverage": "full",
            "population_size": 217,
            "reviewed_target_ids": selected,
            "exclusions": [
                {
                    "target": "All other canonical rows",
                    "reason": "The release coordinator reviews unchanged December owners, prior withdrawals and additions separately.",
                }
            ],
        },
        "targets": targets,
        "evidence": evidence,
        "checks": checks,
        "assessments": assessments,
        "findings": findings,
        "actions": actions,
        "limitations": [
            "This assessment covers the indicated complete mappings. Reaction roles, empirical source bindings, registry graph selection, release packaging and newly added assertions require their own evidence.",
            "Unchanged chemistry relies on the original published review for the original row and a comparison of current native changes. There was no new full literature search for those unchanged claims.",
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1697",
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1698",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--scratch", type=Path, required=True)
    parser.add_argument(
        "--finished", required=True, help="Actual completion UTC timestamp, to whole seconds"
    )
    parser.add_argument("--subject-check-exit", required=True, type=int)
    args = parser.parse_args()
    document = make(
        args.repo.resolve(), args.scratch.resolve(), args.finished, args.subject_check_exit
    )
    (args.scratch / "completed-review.json").write_text(json.dumps(document, indent=2) + "\n")
    print(document["review_id"])
