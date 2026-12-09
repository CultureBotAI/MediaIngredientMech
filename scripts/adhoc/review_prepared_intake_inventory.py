"""Review the actual M5 generation-input preparation for MIM #1734 (2026-12-09).

Verify its 17 original receipt pairs, all scoped Git revisions, the present-day
component application and strict native predecessor. Save a technical review
pair only when explicitly requested after all of those checks have succeeded.
"""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech.curate import intake_source_expansion as operation


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inspect(args):
    a = operation.Acquisition(args.root, args.originals, args.archive)
    raw = a.inputs.read(operation.MANIFEST, args.manifest_sha256)
    manifest = json.loads(raw)
    require(raw == operation.api.encoded(a.prepared()), "prepared manifest does not reconstruct")
    require(
        hashlib.sha256(Path(operation.__file__).read_bytes()).hexdigest()
        == manifest["operator"]["intake_source_expansion.py"]
        == args.operator_sha256,
        "wrong generation-input producer",
    )
    require(
        manifest["requested_action"] == "accept_current_generation_source_inventory_only"
        and manifest["source_binding_edges"] == 0
        and manifest["release_approval"] is False
        and manifest["historical_component_authority"] is None
        and manifest["maintained_writes"] == []
        and manifest["apply_requires_strict_predecessor"] is True,
        "requested authority exceeds this review",
    )
    scope = operation.scope
    steps = a.selection["steps"]
    order = (
        operation.api.git(
            a.root,
            "rev-list",
            "--first-parent",
            "--reverse",
            operation.BASE + ".." + scope.HEAD,
            "--",
            "data/ingredients",
            *operation.api.AGGREGATES,
            *operation.successor.LEDGERS,
            operation.successor.MARKER,
        )
        .decode()
        .splitlines()
    )
    require(
        order == [s["revision"] for s in a.lineage["source_steps"]]
        and [rev for rev in order if rev != scope.FIX] == [s["revision"] for s in steps],
        "source change coverage differs from first-parent history",
    )
    require(len(steps) == len({s["revision"] for s in steps}) == 17, "wrong intake roster")
    receipts = set()
    for selected in steps:
        parent = operation.api.git(a.root, "rev-parse", selected["revision"] + "^").decode().strip()
        for role in ("application", "authorized_dry_run"):
            ref = selected[role]
            require(ref["path"] not in receipts, "repeated source receipt")
            receipts.add(ref["path"])
        app = a.originals.ref(selected["application"])
        dry = a.originals.ref(selected["authorized_dry_run"])
        require(
            app["state"] == "dependent_native_draft"
            and dry["state"] == "dry_run_only"
            and {**app, "state": dry["state"]} == dry
            and selected["first_parent"]
            == parent
            == app.get("baseline", app.get("dependent_mim_head"))
            and app["source_binding_edges"] == 0
            and app.get("new_public_release_assertions", 0) == 0,
            "original pairs do not authorize the selected source-only content",
        )
    require(len(receipts) == 34, "wrong number of original inputs")
    coverage = a.lineage["receipt_coverage"]["historical_owner_postimages"]
    require(
        coverage["matched"] == 6774
        and coverage["total"] == 6775
        and [row["owner"] for row in coverage["missing"]] == ["MIM:0000794"]
        and a.scoped["historical_application_authority"] is None
        and a.scoped["authorized_effect"] == scope.SCOPE_ACTION
        and a.scope_guard.payload["held_mapping"]["disposition"] == "WITHHOLD"
        and a.scope_guard.payload["held_mapping"]["source_position"] == 868,
        "historical gap, present application, or composite hold differs",
    )
    print(
        "Verified the 17 original pairs and the separate present-day component application.",
        flush=True,
    )
    # Invoke the original endpoint's own captured producer, separately from the
    # timestamped acceptance. Attaching the guard keeps all native inputs live.
    a.predecessor = operation.successor.Predecessor(a.root, a.prior)
    require(
        operation.api.hashes(a.predecessor.owners) == a.prior_owners
        and len(a.prior_owners) == 3368
        and len(a.owners) == 9980,
        "strict predecessor inventory does not reconstruct",
    )
    a.check()
    print("Reopened the strict predecessor and checked the 9,980-owner inventory.", flush=True)
    return a


def make_review(a, started, finished):
    rr = operation.rr
    target = a.target()
    target_id = target["target_id"]
    files = {
        operation.MANIFEST,
        operation.SELECTOR,
        operation.TRANSITION,
        operation.scope.APPLICATION,
    }
    files.update(a.scope_guard.science_union)
    field_vote = Path(a.scoped["acceptance"]["path"])
    files.update(
        {
            a.scoped["manifest"]["path"],
            field_vote.as_posix(),
            field_vote.with_name("review.md").as_posix(),
        }
    )
    source = rr.inspect_source(a.root, [target], sorted(files))["source"]
    pins = {i["path"]: i["sha256"] for i in source["inputs"]}
    observations = [
        (
            "prepared",
            operation.MANIFEST,
            "requested_action, predecessor, source_sha256",
            "The stored preparation reproduced exactly. Its requested action selects the current owner inventory for generation.",
        ),
        (
            "originals",
            operation.SELECTOR,
            "steps[*].application, steps[*].authorized_dry_run",
            "All seventeen disjoint pairs matched the original files, their commit parent and the declared native source postimages.",
        ),
        (
            "lineage",
            operation.TRANSITION,
            "source_steps, predecessor_endpoint_sha256, protected_cas_owner_sha256",
            "The frozen first-parent chain contains eighteen owner-inventory steps. The native predecessor reconstructed 3,368 owners and the current inventory contains 9,980.",
        ),
        (
            "component",
            operation.scope.APPLICATION,
            "authorized_effect, historical_application_authority",
            "MIM:0000794 has a separate present-day one-field adoption. Its absent historical application and the hold on mapping 868 were retained.",
        ),
    ]
    evidence = [
        {
            "evidence_id": key,
            "kind": "record_content",
            "reference": path,
            "locator": locator,
            "snapshot_sha256": pins[path],
            "accessed_at": finished,
            "support": "supports",
            "summary": summary,
        }
        for key, path, locator, summary in observations
    ]
    checks = [
        (
            "lineage",
            "Original receipts and complete source changes",
            ["originals", "lineage"],
            "The acquisition checked each declared output against its Git postimage. The selected receipt pairs agree on every field except draft state and account for all seventeen intake commits.",
        ),
        (
            "predecessor",
            "Strict native lookup and current inventory",
            ["prepared", "lineage"],
            "The original predecessor producer reopened its archive, reviews and protected owner bytes. The terminal verification rechecked the original inputs and current source.",
        ),
        (
            "limits",
            "Source-only authority and prospective field",
            ["prepared", "component"],
            "No source binding or release-science authority is claimed. The single field decision applies in the present. The existing whole-material mapping remains withheld.",
        ),
    ]
    dims = {
        "action": "The exact requested operation.",
        "role": "Permitted use of the owner inventory.",
        "source_binding": "Source-to-MIM binding authority.",
        "release_authority": "Release or scientific mapping approval.",
        "historical_component_authority": "Original historical field-application evidence.",
    }
    ids = [entry["evidence_id"] for entry in evidence]
    return {
        "schema_version": "1.0.0",
        "review_id": finished.replace("-", "").replace(":", "")
        + "-whole-source-inventory-technical",
        "kind": "record",
        "repository": operation.successor.REPOSITORY,
        "title": "Technical acceptance of the prepared MIM source inventory for generation",
        "started_at": started,
        "finished_at": finished,
        "reviewer": {
            "kind": "agent",
            "identity": "Codex, independent whole-source inventory reviewer",
            "independence": "independent",
            "independence_basis": "I did not author the intake applications, either component scientific review, the whole-source writer or its preparation. I independently reviewed the earlier component-scope manifest and separately reopened the original intake and predecessor here.",
        },
        "skill": "Independent generation-input provenance review",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": False,
        "native_verdict": "Accept only the prepared source inventory for generation.",
        "summary": "The selected current inventory is accounted for by seventeen original source-only drafts and one separate present-day field decision.",
        "source": source,
        "scope": {
            "description": "One prepared whole-source inventory for generation.",
            "selection": operation.MANIFEST,
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [target_id],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": key,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": [target_id],
                "evidence_ids": refs,
                "summary": summary,
            }
            for key, name, refs, summary in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "scope",
                "topic": "Generation input for the selected owner inventory",
                "outcome": "supported",
                "target_ids": [target_id],
                "evidence_ids": ids,
                "dimensions": [
                    {"name": key, "value": value, "definition": dims[key], "evidence_ids": ids}
                    for key, value in operation.DIMS.items()
                ],
                "summary": "The scope is limited to using the verified inventory as input to generation.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "This review certifies the selected source inventory. Historical authority for the original MIM:0000794 edit remains absent. Scientific promotion, canonical publication, release and source-to-MIM bindings have separate requirements."
        ],
        "links": ["https://github.com/CultureBotAI/MediaIngredientMech/issues/1734"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("root", "originals", "archive"):
        parser.add_argument("--" + field, type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--operator-sha256", required=True)
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    started = operation.rr.utc_now()
    a = inspect(args)
    if args.record:
        rr = operation.rr
        report = make_review(a, started, rr.utc_now())
        schema = a.root / "schema/record_review.yaml"
        rr.save_review(a.root, report, schema)
        name = f"{rr.REPORT_ROOT}/{report['review_id']}/review.yaml"
        require(rr.read_review(a.root, name, schema) == report, "native review readback differs")
        ref = a.acceptance(name)
        a.check()
        print(name, ref["sha256"], ref["markdown_sha256"])


if __name__ == "__main__":
    main()
