"""Read the source state needed for MIM #1780, 2026-12-09.

Compare the original four-owner correction and its immediate predecessor with
the real December acquisition, its 18 intake steps and its final mapping review.
Print source evidence only. No application, mapping or source assignment is made.
"""

import argparse
import json
import os
from pathlib import Path

from review_successor_new_rows import canonical, compact, digest, git, indexed, require

from mediaingredientmech.curate import stable_id_adoption as native
from mediaingredientmech.export.reviewed_sssom import row_sha256

BASE = "1118cc679d1f5ccb292f2fa1a91e24c58f70ad01"
CURRENT = "783620bbf7b891aca8e849891b40f255c98f6e98"
PREPARED = "a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e"
CURRENT_REVIEW = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
PROPOSAL_RECEIPT = {
    "path": ".temp/four-owner-successor-application-0a3dd6fe-reboot-20261119-v2/application.json",
    "sha256": "e295dfa880ee349e1549d3b51654c7d7d1fa4948e074ec5f7e32d486bd6440c7",
}
IDS = {"MIM:0001521", "MIM:0003275", "MIM:0003279", "MIM:0003288"}
MARKER = "data/curation_successor.json"
TABLE = "mappings/ingredient_mappings.sssom.tsv"
AGGREGATES = ("data/curated/mapped_ingredients.yaml", "data/curated/unmapped_ingredients.yaml")
LEDGERS = ("data/ids/mim_id_registry.tsv", "data/ids/mim_id_lifecycle.tsv")
PUBLICATION = (
    TABLE,
    "mappings/suppressed_aliases.tsv",
    "mappings/stable_sssom_generation.json",
    "mappings/stable_sssom_publication.json",
)


def object_sha(value):
    return digest(compact(value).encode())


def read_ref(inputs, ref):
    return inputs.read(ref["path"], ref["sha256"])


def check_maintained(inputs, repo, rev, expected, absences):
    require(
        set(expected) == {MARKER, *AGGREGATES, *LEDGERS, *PUBLICATION},
        "Incomplete maintained state",
    )
    tracked = set(
        git(repo, "ls-tree", "-r", "--name-only", rev, "--", *expected).decode().splitlines()
    )
    for path, pin in expected.items():
        if pin is None:
            require(
                path not in tracked and not os.path.lexists(inputs.root / path),
                f"Unexpected {path} at {rev}",
            )
            absences.add(inputs.root / path)
        else:
            raw = inputs.read(path, pin)
            require(
                raw == git(repo, "show", rev + ":" + path),
                f"Git and physical source disagree at {path}",
            )


def completed(receipt, stage):
    require(
        receipt["state"] == "COMPLETE"
        and not receipt["recovery_required"]
        and not receipt["release_approval_added"]
        and receipt["outputs"] == stage["outputs"],
        "Historical source application did not complete with the selected outputs",
    )


def scope_for(holds):
    if isinstance(holds, list):
        require(all(isinstance(s, str) and s for s in holds), "Invalid historical restriction")
        return {"type": "array", "items": len(holds)}
    require(
        set(holds)
        == {"concept_holds_verbatim", "preserved_limits", "publication_obligation_verbatim"},
        "Unexpected stock hold sections",
    )
    concept = holds["concept_holds_verbatim"]
    require(
        set(concept) == {"identity_holds", "other_holds"}
        and all(isinstance(v, list) for v in concept.values())
        and all(
            isinstance(holds[k], str) and holds[k]
            for k in ("preserved_limits", "publication_obligation_verbatim")
        ),
        "Historical stock source constraints differ",
    )
    return {
        "type": "object",
        "sections": sorted(holds),
        "concept_hold_items": {k: len(v) for k, v in concept.items()},
    }


def final_rows(inputs, selected, live):
    name = "reports/successor_sssom_20261208/mapping-review.json"
    review = inputs.ref({"path": name, "sha256": CURRENT_REVIEW})
    raw = inputs.read(TABLE, live[TABLE])
    require(
        review["source_sha256"] == live[TABLE] and len(review["decisions"]) == 9620,
        "Wrong canonical source",
    )
    result = {key: [] for key in selected}
    for ordinal, (row, vote) in enumerate(
        zip(canonical(raw)[1], review["decisions"], strict=True), 1
    ):
        require(
            ordinal == vote["source_position"] and row_sha256(row) == vote["row_sha256"],
            "Unbound final row",
        )
        mid = row["subject_id"]
        if mid in selected:
            before = selected[mid]["before"]
            require(
                vote["owner_record"] == before["path"]
                and review["record_inputs"][before["path"]] == before["sha256"],
                "Different current canonical owner",
            )
            result[mid].append(
                {
                    "position": ordinal,
                    "row_sha256": vote["row_sha256"],
                    "predicate": row["predicate_id"],
                    "object_id": row["object_id"],
                    "disposition": vote["disposition"],
                }
            )
    return result


def git_identity(root):
    return git(root, "rev-parse", "HEAD").decode().strip(), digest(
        git(root, "ls-files", "--stage", "-z")
    )


def verify_readback(root, starting_identity, held_owners, captures, absences):
    for inputs in captures:
        inputs.verify()
    require(
        native.inventory(root) == held_owners,
        "Complete live owner inventory changed during readback",
    )
    require(
        not any(os.path.lexists(p) for p in absences),
        "Absent publication path appeared during readback",
    )
    require(git_identity(root) == starting_identity, "Source HEAD or index changed during readback")


def check(args):
    root = args.current
    live, old, four, evidence = (
        native.Inputs(p) for p in (root, args.prior, args.four, args.evidence)
    )
    absences = set()
    starting_identity = git_identity(root)
    require(
        starting_identity[0] == CURRENT,
        "Select the exact December acquisition",
    )
    prepared = evidence.ref(
        {
            "path": "reports/native_expanded_intake_20261209/prepared-guarded.json",
            "sha256": PREPARED,
        }
    )
    prior = prepared["predecessor"]
    require(
        prior["kind"] == "successor"
        and prior["identity"]["head"] == BASE
        and prepared["source_acquisition"]["head"] == CURRENT
        and prepared["state"] == "PREPARED"
        and prepared["maintained_writes"] == []
        and prepared["capability"] == "reviewed-source-inventory-for-generation-v1",
        "Unexpected baseline or acquisition scope",
    )
    prior_manifest = old.ref(prior["manifest"])
    prior_receipt = old.ref(prior["receipt"])
    prior_request = old.ref(prior_manifest["request"])
    four_receipt = four.ref(PROPOSAL_RECEIPT)
    four_manifest = four.ref(four_receipt["manifest"])
    four_request = four.ref(four_manifest["request"])
    completed(prior_receipt, prior_manifest)
    completed(four_receipt, four_manifest)
    require(
        prior_receipt["manifest"] == prior["manifest"]
        and prior
        == four_request["predecessor"]
        == four_manifest["predecessor"]
        == four_receipt["predecessor"]
        and prior["historical_reviews"] == prior_request["predecessor"]["historical_reviews"]
        and len(prior["historical_reviews"]) == 2
        and prior_manifest["after_inventory"]
        == four_manifest["before_inventory"]
        == four_request["target_inventory"]
        and len(four_request["target_inventory"]) == 3368,
        "The two histories do not start at the same complete predecessor",
    )
    context = read_ref(old, prior_request["source_context"])
    require(
        context == read_ref(four, four_request["source_context"]), "Different historical context"
    )
    prior_state = {
        **{p: prior_manifest["outputs"][p] for p in [*AGGREGATES, MARKER]},
        **prior_manifest["ledger_sha256"],
        **prior["publication_beforeimages"],
    }
    current_state = prepared["source_sha256"]
    check_maintained(old, root, BASE, prior_state, absences)
    check_maintained(live, root, CURRENT, current_state, absences)
    marker = json.loads(live.read(MARKER, current_state[MARKER]))
    require(
        current_state[MARKER] == prior_state[MARKER]
        and marker["request"] == prior_manifest["request"]
        and marker["predecessor"] == prior_manifest["predecessor"],
        "Marker refers to a different operation",
    )
    transition = evidence.ref(prepared["lineage"])
    prior_git = native.baseline_inventory(root, BASE)
    current_git = native.baseline_inventory(root, CURRENT)
    held_owners = native.inventory(root)
    require(
        prior_git == prior_manifest["after_inventory"]
        and object_sha(current_git) == prepared["owner_inventory_sha256"]
        and native.hashes(held_owners) == current_git,
        "Complete native inventory differs from historical or physical evidence",
    )
    history = (
        git(root, "rev-list", "--reverse", "--first-parent", BASE + ".." + CURRENT)
        .decode()
        .splitlines()
    )
    require(
        git(root, "rev-parse", history[0] + "^1").decode().strip() == BASE
        and history[-1] == CURRENT,
        "Common precursor is outside first-parent history",
    )
    scoped_paths = ["data/ingredients", *AGGREGATES, *LEDGERS, MARKER]
    transitions = (
        git(
            root,
            "rev-list",
            "--reverse",
            "--first-parent",
            BASE + ".." + CURRENT,
            "--",
            *scoped_paths,
        )
        .decode()
        .splitlines()
    )
    require(
        transitions == [s["revision"] for s in transition["source_steps"]]
        and len(transitions) == 18
        and len(history) == 77
        and transition["live_source_sha256"] == current_state
        and transition["complete_live_owner_inventory_sha256"] == prepared["owner_inventory_sha256"]
        and transition["complete_live_owners"] == prepared["native_owners"] == 9980,
        "Changed source history",
    )
    owners = indexed(four_request["operations"], "mim_id")
    require(
        set(owners) == IDS
        and not IDS.intersection(o["mim_id"] for o in prior_request["operations"]),
        "Historical operation scopes overlap",
    )
    selected = {args.only_owner: owners[args.only_owner]} if args.only_owner else owners
    paths = [op["before"]["path"] for op in selected.values()]
    require(
        not git(root, "rev-list", "--first-parent", BASE + ".." + CURRENT, "--", *paths).strip(),
        "A selected owner changed on the December branch",
    )
    rows = final_rows(live, selected, current_state)
    result = {}
    for mid, op in sorted(selected.items()):
        before, proposal, holds = op["before"], op["proposal"], op["residual_holds"]
        path = before["path"]
        require(
            path == op["after_path"]
            and prior_manifest["after_inventory"][path] == before["sha256"]
            and four_manifest["after_inventory"][path]
            == four_receipt["outputs"][path]
            == proposal["sha256"],
            "Changed historical operation or receipt",
        )
        require(
            read_ref(live, before)
            == read_ref(old, before)
            == read_ref(four, four_receipt["beforeimages"][path])
            == git(root, "show", BASE + ":" + path)
            == git(root, "show", CURRENT + ":" + path),
            "Owner bytes differ",
        )
        read_ref(four, proposal)
        require(holds == op["inherited_holds"], "Different preserved obligations")
        result[mid] = {
            "path": path,
            "before_sha256": before["sha256"],
            "proposal": proposal,
            "residual_holds_sha256": object_sha(holds),
            "residual_holds_shape": scope_for(holds),
            "current_canonical_rows": rows[mid],
        }
    verify_readback(root, starting_identity, held_owners, (live, old, four, evidence), absences)
    return {
        "schema_version": 1,
        "scope": "Source evidence for a prospective correction predecessor",
        "source_qualification_granted": False,
        "four_owner_request": four_manifest["request"],
        "four_owner_application": PROPOSAL_RECEIPT,
        "prior_manifest": prior["manifest"],
        "prior_receipt": prior["receipt"],
        "prior_request": prior_manifest["request"],
        "shared_predecessor_sha256": object_sha(prior),
        "historical_review_refs_sha256": object_sha(prior["historical_reviews"]),
        "source_context_sha256": digest(context),
        "prior_owner_inventory_sha256": object_sha(prior_manifest["after_inventory"]),
        "current_owner_inventory_sha256": prepared["owner_inventory_sha256"],
        "prior_source_sha256": prior_state,
        "current_source_sha256": current_state,
        "prior_revision": BASE,
        "current_revision": CURRENT,
        "generation_prepared_sha256": PREPARED,
        "mapping_review_sha256": CURRENT_REVIEW,
        "first_parent_commits": len(history),
        "native_source_steps": len(transitions),
        "selected_owner_changes_on_lineage": 0,
        "owners": result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("current", "prior", "four", "evidence"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--only-owner", choices=sorted(IDS))
    print(json.dumps(check(parser.parse_args()), sort_keys=True, indent=2))
