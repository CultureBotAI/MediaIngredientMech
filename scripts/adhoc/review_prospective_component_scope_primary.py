"""Save the primary, present-day #1734 catalog-scope vote against the inspected M5 payload.

Input is the exact native M5 acquisition, including the archival observation and withheld row.
Output is one new native record-review YAML/Markdown pair. 2026-12-09.
"""

import argparse
from pathlib import Path

from mediaingredientmech.curate import prospective_component_scope as operator


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--payload-sha256", required=True)
    parser.add_argument("--finished-at", required=True)
    args = parser.parse_args()
    a = operator.Acquisition(args.root)
    a.saved(operator.PAYLOAD, a.payload)
    a.inputs.read(operator.PAYLOAD, args.payload_sha256)
    target = a.target(False)
    tid = target["target_id"]
    rr = operator.rr
    source = rr.inspect_source(a.root, [target], a.scientific_inputs)["source"]
    pins = {i["path"]: i["sha256"] for i in source["inputs"]}
    primary_evidence = [
        (
            "selected",
            operator.PAYLOAD,
            "Complete prospective operation, preserved historical gap and mapping hold.",
        ),
        (
            "owner",
            operator.OWNER,
            "The compound in the first declared component of this composite is cyclopentanol.",
        ),
        (
            "registered",
            operator.PART,
            "The separately registered material MIM:0003370 owns CHEBI:16133.",
        ),
        (
            "original",
            operator.OBSERVATION,
            "The earlier owner-postimage observation and aggregate roundtrips record this one-field change.",
        ),
        (
            "hold",
            operator.ROWS,
            "Position 868 retains the composite's exactMatch WITHHOLD and its original reason.",
        ),
        (
            "semantics",
            "MAPPING_SEMANTICS.md",
            "A component relation retains independent material and composite identities.",
        ),
    ]
    evidence = [
        {
            "evidence_id": key,
            "kind": "record_content",
            "reference": path,
            "locator": {
                "selected": operator.MIM,
                "owner": operator.SCOPE,
                "registered": operator.PART_MIM,
                "original": "original_change",
                "hold": "entries.868",
                "semantics": "component semantics",
            }[key],
            "snapshot_sha256": pins[path],
            "accessed_at": args.finished_at,
            "support": "supports",
            "summary": summary,
        }
        for key, path, summary in primary_evidence
    ]
    dims = {
        "action": operator.SCOPE_ACTION,
        "owner": operator.MIM,
        "selection": operator.MIM,
        "held_mapping": "868:WITHHOLD",
        "original_assessed_application": "absent",
        "effective": "present_only",
    }
    tag = args.finished_at.replace("-", "").replace(":", "")
    rid = tag + "-prospective-component-scope-primary"
    keys = [r["evidence_id"] for r in evidence]
    report = {
        "schema_version": "1.0.0",
        "review_id": rid,
        "kind": "record",
        "repository": operator.successor.REPOSITORY,
        "title": "Primary decision on the prospective catalog scope of the MIM:0000794 cyclopentanol component",
        "started_at": "2026-12-09T05:27:00Z",
        "finished_at": args.finished_at,
        "reviewer": {
            "identity": "Codex, MIM present-day source-scope primary assessor",
            "kind": "agent",
            "independence": "self_review",
            "independence_basis": "Authored the prospective operation and examined the original and current composite, present standalone material, row evidence and retained historical observation.",
        },
        "skill": "Current MIM material and component review",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Adopt the current MIM_CATALOG scope for this single component.",
        "summary": "The existing cyclopentanol component already names CHEBI:16133. A distinct active standalone owner represents precisely that component. The requested action concerns the present catalog membership of this reference.",
        "source": source,
        "scope": {
            "description": "One existing component reference at the pinned 9,980-owner acquisition.",
            "selection": operator.SCOPE,
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [tid],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": "scope",
                "name": "Exact historical field delta and live standalone identity",
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ["owner", "registered", "original", "semantics"],
                "summary": "Only reference_scope changed, and complete current partonomy passes. Replacing the owner by its original beforeimage produces precisely one STALE_EXTERNAL_SCOPE violation.",
            },
            {
                "check_id": "authority",
                "name": "Held composite mapping and limits of historical evidence",
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ["selected", "original", "hold"],
                "summary": "The operation preserves the missing historical assessed application and current withholding of the composite exactMatch.",
            },
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "scope",
                "topic": "Present adoption of one component catalog reference",
                "outcome": "supported",
                "target_ids": [tid],
                "evidence_ids": keys,
                "dimensions": [
                    {
                        "name": k,
                        "value": v,
                        "definition": {
                            "action": "Source operation assessed here.",
                            "owner": "Permanent composite owner.",
                            "selection": "Single owner whose current reference is assessed.",
                            "held_mapping": "Existing composite row and retained published decision.",
                            "original_assessed_application": "Authority recovered for the original historical operation.",
                            "effective": "Time scope of this scientific decision.",
                        }[k],
                        "evidence_ids": keys,
                    }
                    for k, v in dims.items()
                ],
                "summary": "The reviewed present-day action retains separate identities for MIM:0003370 and MIM:0000794 and leaves position 868 withheld.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "This assessment covers the current source field only. The original assessed application is absent. The prospective action cannot establish retrospective authorization, whole-intake acceptance, or external mapping publication."
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1734",
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1649",
        ],
    }
    schema = a.root / "schema/record_review.yaml"
    relative = f"{rr.REPORT_ROOT}/{rid}/review.yaml"
    a.check()
    if not (a.root / relative).exists():
        rr.save_review(a.root, report, schema)
    assert rr.read_review(a.root, relative, schema) == report
    a.review(relative)
    print(relative, operator.api.sha(a.inputs.read(relative)))


if __name__ == "__main__":
    main()
