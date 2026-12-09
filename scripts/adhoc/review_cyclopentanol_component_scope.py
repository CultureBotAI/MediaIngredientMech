"""Replay the current single-field assessment for MIM #1734 and #1649 (2026-12-09).

At the pinned candidate, check the exact historical one-field delta, the current
standalone owner, individual/aggregate parity and native catalog partonomy.
Save the fixed-time native current review and verify it from YAML and Markdown.
"""

import argparse
import copy
import sys
from pathlib import Path

import yaml
from audit_successor_owner_intake_continuity import AGGREGATES, FINAL, REGISTRY, check, git, sha

SCOPE_FIX = "104eccc1518277a005736b16909e078937cb1872"
PARENT = "data/ingredients/mapped/CyclopentanolCO2.yaml"
PART = "data/ingredients/mapped/Cyclopentanol.yaml"
HISTORY = "reports/defined_substrate_intake_20261208/README.md"
POLICY = "MAPPING_SEMANTICS.md"
NATIVE = "src/mediaingredientmech/validation/component_partonomy.py"
TOOL = "scripts/validate_component_partonomy.py"
REPOSITORY = "CultureBotAI/MediaIngredientMech"
ISSUE = "https://github.com/CultureBotAI/MediaIngredientMech/issues/"
REVIEW_ID = "20261209T050419Z-cyclopentanol-catalog-component"
FINISHED = "2026-12-09T05:04:19Z"


def load(raw):
    return yaml.load(raw, Loader=yaml.CSafeLoader)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    a = parser.parse_args()
    root = a.root.resolve()
    check(git(root, "rev-parse", "HEAD").decode().strip() == FINAL, "wrong acquisition HEAD")
    sys.path.insert(0, str(root / "src"))
    sys.path.insert(0, str(root / "scripts"))
    import record_review as native

    from mediaingredientmech.validation.component_partonomy import validate_component_partonomy

    refs = [
        PARENT,
        PART,
        HISTORY,
        POLICY,
        NATIVE,
        TOOL,
        REGISTRY,
        "scripts/record_review.py",
        "schema/record_review.yaml",
        *AGGREGATES,
    ]
    pins = {}
    for path in refs:
        current = (root / path).read_bytes()
        check(current == git(root, "show", f"{FINAL}:{path}"), "changed current input " + path)
        pins[path] = sha(current)
    before = load(git(root, "show", f"{SCOPE_FIX}^:{PARENT}"))
    now = load((root / PARENT).read_bytes())
    part = load((root / PART).read_bytes())
    check(
        (root / PARENT).read_bytes() == git(root, "show", f"{SCOPE_FIX}:{PARENT}"),
        "historical postimage differs from current owner",
    )
    proposed = copy.deepcopy(before)
    selected = [
        c
        for c in proposed["components"]
        if c.get("component_id") == "CHEBI:16133" and c.get("component_name") == "cyclopentanol"
    ]
    check(
        len(selected) == 1 and selected[0]["reference_scope"] == "EXTERNAL_TERM",
        "historical membership differs",
    )
    selected[0]["reference_scope"] = "MIM_CATALOG"
    check(
        proposed == now
        and now["mim_id"] == "MIM:0000794"
        and pins[PARENT] == "66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c",
        "unexpected additional difference",
    )
    check(
        part["mim_id"] == "MIM:0003370"
        and part["identifier"] == part["ontology_mapping"]["ontology_id"] == "CHEBI:16133"
        and part["mapping_status"] == "MAPPED",
        "standalone owner identity differs",
    )
    records = [
        rec for path in AGGREGATES for rec in load((root / path).read_bytes())["ingredients"]
    ]
    for owner in (part, now):
        check(
            [r for r in records if r["mim_id"] == owner["mim_id"]] == [owner],
            "native individual/aggregate parity differs",
        )
    check(
        len(records) == 9980 and not validate_component_partonomy(records),
        "candidate native partonomy QC failed",
    )
    target = "cyclopentanol-reference-scope"
    targets = [
        {
            "target_id": target,
            "kind": "maintained",
            "label": "MIM:0000794 cyclopentanol component catalog reference",
            "path": PARENT,
            "selector": "components[component_id=CHEBI:16133].reference_scope",
            "owner_paths": [
                {"repository": REPOSITORY, "path": PARENT, "role": "Maintained composite owner"}
            ],
        }
    ]
    source = native.inspect_source(root, targets, refs)["source"]
    source["state"] = "git_commit"

    def evidence(eid, kind, path, locator, summary):
        return {
            "evidence_id": eid,
            "kind": kind,
            "reference": path,
            "locator": locator,
            "snapshot_sha256": pins[path],
            "accessed_at": FINISHED,
            "support": "supports",
            "summary": summary,
        }

    doc = {
        "schema_version": "1.0.0",
        "review_id": REVIEW_ID,
        "kind": "record",
        "repository": REPOSITORY,
        "title": "Current catalog scope for the cyclopentanol component of MIM:0000794",
        "started_at": "2026-12-09T05:03:45Z",
        "finished_at": FINISHED,
        "reviewer": {
            "identity": "Codex, current MIM component-scope assessor",
            "kind": "agent",
            "independence": "self_review",
            "independence_basis": "Inspected the retained change, current material records and native component rules while auditing the expanded source lineage.",
        },
        "skill": "MIM component partonomy",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "The current component reference_scope is MIM_CATALOG.",
        "summary": "The composite includes cyclopentanol by CHEBI:16133. The active standalone MIM:0003370 record represents that identity, so the current catalog scope is supported. The earlier scope edit preserved the component identifier, label, source and the other component.",
        "source": source,
        "scope": {
            "description": "Current catalog membership for one reference on MIM:0000794.",
            "selection": "The single component whose identifier is CHEBI:16133.",
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [target],
        },
        "targets": targets,
        "evidence": [
            evidence(
                "composite",
                "record_content",
                PARENT,
                "components[component_id=CHEBI:16133]",
                "The current exact YAML retains the same cyclopentanol component with catalog scope.",
            ),
            evidence(
                "part",
                "record_content",
                PART,
                "identifier, ontology_mapping, mapping_status and mim_id",
                "The active standalone record grounds cyclopentanol to CHEBI:16133.",
            ),
            evidence(
                "semantics",
                "record_content",
                POLICY,
                "Component references and has-part semantics",
                "The catalog scope applies when an active material record represents the component identity.",
            ),
            evidence(
                "prior",
                "prior_review",
                HISTORY,
                "Opening paragraph and issue 1649",
                "The historical correction selected this one component reference after the standalone owner was registered.",
            ),
        ],
        "checks": [
            {
                "check_id": "delta",
                "name": "Single historical scope delta and current individual/aggregate owner parity",
                "required": True,
                "status": "passed",
                "target_ids": [target],
                "evidence_ids": ["composite", "part", "prior"],
                "summary": "Reconstructed the one-field delta and matched the two complete individual records to their unique aggregate entries.",
            },
            {
                "check_id": "native-partonomy",
                "name": "Current native component partonomy",
                "required": True,
                "status": "passed",
                "target_ids": [target],
                "evidence_ids": ["composite", "semantics"],
                "summary": "The native partonomy validator accepted all 9,980 aggregate records, including the selected component and its active target.",
            },
        ],
        "assessments": [
            {
                "assessment_id": "current-scope",
                "area": "scope",
                "topic": "Present catalog membership of the referenced component",
                "outcome": "supported",
                "target_ids": [target],
                "evidence_ids": ["composite", "part", "semantics", "prior"],
                "summary": "CHEBI:16133 resolves to active MIM:0003370. MIM:0000794 retains its own composite identity and its existing cyclopentanol relation.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "This current field assessment does not supply the historical application receipt for the edit or authorize the proposed cross-lineage source endpoint. It covers neither whole-recipe equivalence, a source-to-MIM binding, nor external SSSOM release approval."
        ],
        "links": [ISSUE + "1649", ISSUE + "1734"],
    }
    path = root / native.REPORT_ROOT / REVIEW_ID / "review.yaml"
    if not path.parent.exists():
        path = native.save_review(root, doc, root / "schema/record_review.yaml")
    verified = native.read_review(
        root, str(path.relative_to(root)), root / "schema/record_review.yaml"
    )
    check(
        verified == doc and native.source_provenance(root, doc)["status"] == "git_commit_verified",
        "native current single-record readback differs",
    )
    print(f"{path.relative_to(root)} {sha(path.read_bytes())}")


if __name__ == "__main__":
    main()
