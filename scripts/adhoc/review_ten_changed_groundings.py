"""Review ten changed MIM owners from the original application for #1724 (2026-12-09).

Read the historical native publication, both owner populations, the frozen graph-gap
ledger, Rhea crosswalk and one of the frozen ChEBI tables. Print the evidence as JSON.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import yaml
from check_recovered_external_targets import LEDGER_SHA, records
from check_successor_kgm_terms import ontology_labels
from project_successor_rejected_aliases import (
    REVIEW_SHA,
    SOURCE_SHA,
    canonical,
    checked_bytes,
    require,
    row_sha256,
    sha,
)
from project_three_native_ontology_rows import load_publication
from recover_successor_primary_grounding_rows import GAPS_SHA

RHEA_SHA = "3477cb7dc8de99411980f5a1edadda306db2de54da756dfaea116c90d9f26a31"
CHEBI_SNAPSHOTS = {
    "c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152",
    "02024ca0a29cafaac16b43a06a786edd0368a8a646b75ab1002b6239c1219f60",
}
REPORTS = Path("reports/successor_sssom_20261208")
REACTION = "BIOCHEMICAL_REACTION_SUBSTRATE"


def changed_fields(old, current):
    return sorted(
        key
        for key in old.keys() | current.keys()
        if key not in old or key not in current or old[key] != current[key]
    )


def installed_primary(subject, target, owner_hash, historical, generated, installed):
    matches = [
        s
        for s in historical
        if s["candidate_position"]
        and (
            s["proposed_row"]["subject_id"],
            s["proposed_row"]["predicate_id"],
            s["proposed_row"]["object_id"],
        )
        == (subject, "skos:exactMatch", target)
    ]
    require(len(matches) == 1, f"Missing or duplicate installed historical primary for {subject}")
    item = matches[0]
    pos = item["candidate_position"]
    row = item["proposed_row"]
    digest = row_sha256(row)
    require(
        item["owner_sha256"] == owner_hash
        and item["candidate_row"] == generated[pos - 1]
        and item["disposition"] in {"INSTALL_WITHHOLD", "INSTALL_SUPPORTED"}
        and len(installed[digest]) == 1
        and installed[digest][0][1] == row,
        f"Historical full-row installation proof differs for {subject}",
    )
    return row, {
        "generation_position": pos,
        "applied_position": installed[digest][0][0],
        "row_sha256": digest,
        "decision": item["disposition"],
    }


def assess_rhea(old, current, crosswalk, current_digest, primary_row, terms):
    mid, target = current["mim_id"], current["identifier"]
    require(
        changed_fields(old, current) == ["curation_history", "inventory_categories"]
        and current["inventory_categories"] == [*old.get("inventory_categories", []), REACTION]
        and current["curation_history"][:-1] == old["curation_history"]
        and target.startswith("CHEBI:"),
        f"Unexpected change to {mid}",
    )
    event = current["curation_history"][-1]["inventory_category_evidence"]
    matched = [r for r in crosswalk if r["mim_id"] == mid or r["source_key"] == target]
    require(len(matched) == 1, f"Ambiguous Rhea source evidence for {mid}")
    original = matched[0]
    require(
        (event["category"], event["source"], event["source_role"], event["source_material_id"])
        == (REACTION, "Rhea", "reaction_input", target)
        and (
            original["mim_id"],
            original["source_key"],
            original["source_material_id"],
            original["native_record_sha256"],
            original["preferred_term"],
            original["mapping_status"],
        )
        == (mid, target, target, current_digest, current["preferred_term"], "MAPPED")
        and all(
            original[k] == event[k] for k in ("source_evidence_sha256", "identity_evidence_sha256")
        ),
        f"Current Rhea crosswalk does not bind the source and owner at {mid}",
    )
    authority_name, synonyms = terms[target]
    label = primary_row["object_label"]
    return {
        "source_material_id": target,
        "source_evidence_sha256": original["source_evidence_sha256"],
        "identity_evidence_sha256": original["identity_evidence_sha256"],
        "ontology_preferred_label": authority_name,
        "historical_row_label": label,
        "label_check": "preferred"
        if label == authority_name
        else "synonym"
        if label in synonyms
        else "differs",
    }


def verified_four_operations(source, publication):
    """Follow the native source receipt selected by the completed table publication."""
    lineage = publication["curation_successor"]
    selected = lineage["reference"]

    def read(ref):
        require(
            lineage["target"].get(ref["path"]) == ref["sha256"], "Receipt outside selected source"
        )
        return json.loads(checked_bytes(source / ref["path"], ref["sha256"]))

    receipt = read(selected["receipt"])
    prepared = read(selected["manifest"])
    require(
        receipt["manifest"] == selected["manifest"]
        and receipt["state"] == "COMPLETE"
        and receipt["release_approval_added"] is False
        and not receipt["recovery_required"],
        "Source applied state differs",
    )
    request = read(prepared["request"])
    acceptance = read(receipt["acceptance"])
    require(
        acceptance["manifest_sha256"] == selected["manifest"]["sha256"],
        "Whole-source technical acceptance differs",
    )
    reports = {}

    def assessment(ref, scientific):
        path = Path(ref["path"])
        key = (path, ref["sha256"], ref["markdown_sha256"])
        if key not in reports:
            reports[key] = yaml.safe_load(checked_bytes(source / path, ref["sha256"]))
            checked_bytes((source / path).with_name("review.md"), ref["markdown_sha256"])
        report = reports[key]
        rows = [a for a in report["assessments"] if a["assessment_id"] == ref["assessment_id"]]
        require(
            report["scientific_review"] is scientific
            and report["reviewer"]["independence"] == "independent"
            and report["completion"] == "completed"
            and report["verdict"] in {"pass", "pass_with_limitations"}
            and len(rows) == 1
            and rows[0]["outcome"] == "supported"
            and ref["target_id"] in rows[0]["target_ids"],
            "Original assessment does not cover its selected target",
        )
        return report["reviewer"]["identity"]

    technical = assessment(acceptance["review"], False)
    operations = {}
    for item in request["operations"]:
        mid, path, before, proposal = (
            item["mim_id"],
            item["after_path"],
            item["before"],
            item["proposal"],
        )
        receipt_before = receipt["beforeimages"][path]
        checked_bytes(source / receipt_before["path"], receipt_before["sha256"])
        checked_bytes(source / proposal["path"], proposal["sha256"])
        require(
            mid not in operations
            and path == before["path"]
            and item["inherited_holds"] == item["residual_holds"]
            and receipt_before["sha256"] == before["sha256"] == prepared["before_inventory"][path]
            and proposal["sha256"]
            == prepared["after_inventory"][path]
            == receipt["outputs"][path]
            == publication["owners"][path],
            "Original corrective bytes differ",
        )
        require(
            item["primary"]["target_id"] == item["skeptic"]["target_id"] == mid
            and len(
                {technical, assessment(item["primary"], True), assessment(item["skeptic"], True)}
            )
            == 3,
            "Distinct scoped assessments required",
        )
        operations[mid] = {
            "input_sha256": before["sha256"],
            "proposal_sha256": proposal["sha256"],
            "proposal_path": proposal["path"],
            "primary_review": item["primary"]["sha256"],
            "skeptical_review": item["skeptic"]["sha256"],
            "rejected_identifiers": item["rejected_identifiers"],
            "inherited_holds": len(item["inherited_holds"]),
            "residual_holds": len(item["residual_holds"]),
            "issues": item["issues"],
        }
    require(
        set(operations) == {"MIM:0001521", "MIM:0003275", "MIM:0003279", "MIM:0003288"},
        "Unexpected historical operation population",
    )
    return operations, {
        "request": prepared["request"],
        "receipt": selected["receipt"],
        "prepared": selected["manifest"],
        "acceptance": receipt["acceptance"],
        "technical_review": acceptance["review"]["sha256"],
    }


def audit(args):
    manifest, selection, generated, applied, _ = load_publication(args.publication)
    operations, source_proof = verified_four_operations(args.historical_owners, manifest)
    installed, by_path, by_current = defaultdict(list), defaultdict(list), defaultdict(list)
    for pos, row in enumerate(applied, 1):
        installed[row_sha256(row)].append((pos, row))
    for item in selection:
        by_path[item["owner"]].append(item)
    base = args.current / REPORTS
    ledger = list(records(checked_bytes(base / "primary-grounding-intake/owners.tsv", LEDGER_SHA)))
    affected = [r for r in ledger if r["archive_result"] == "owner_changed"]
    require(
        len(affected) == len({r["mim_id"] for r in affected}) == 10,
        "Different changed-owner population",
    )
    gaps = list(records(checked_bytes(args.requirements, GAPS_SHA)))
    current_rows = canonical(
        checked_bytes(args.current / "mappings/ingredient_mappings.sssom.tsv", SOURCE_SHA)
    )[1]
    decisions = json.loads(checked_bytes(base / "mapping-review.json", REVIEW_SHA))["decisions"]
    for pos, (row, decision) in enumerate(zip(current_rows, decisions, strict=True), 1):
        require(
            decision["source_position"] == pos and decision["row_sha256"] == row_sha256(row),
            "Current canonical decision differs",
        )
        by_current[row["subject_id"]].append(
            {
                "position": pos,
                "predicate": row["predicate_id"],
                "object_id": row["object_id"],
                "disposition": decision["disposition"],
            }
        )
    crosswalk = list(records(checked_bytes(args.rhea_crosswalk, RHEA_SHA)))
    raw = args.chebi_nodes.read_bytes()
    table_hash = sha(raw)
    require(table_hash in CHEBI_SNAPSHOTS, "Unrecognized ChEBI input")
    terms = ontology_labels(raw)
    output = []
    for entry in affected:
        mid = entry["mim_id"]
        if args.only_owner and args.only_owner != mid:
            continue
        owners = {(r["owner_path"], r["owner_sha256"]) for r in gaps if r["mim_id"] == mid}
        require(len(owners) == 1, "Nonunique current owner")
        path, new_hash = owners.pop()
        old_hash = manifest["owners"][path]
        old = yaml.safe_load(checked_bytes(args.historical_owners / path, old_hash))
        current = yaml.safe_load(checked_bytes(args.current / path, new_hash))
        require(
            new_hash == entry["current_owner_sha256"]
            and new_hash != old_hash
            and old["mim_id"] == current["mim_id"] == mid
            and old["mapping_status"] == current["mapping_status"] == "MAPPED"
            and current["identifier"] == entry["primary_target"],
            "Owner did not match ledger",
        )
        row, proof = installed_primary(
            mid, old["identifier"], old_hash, by_path[path], generated, installed
        )
        changed = changed_fields(old, current)
        evidence = None
        correction = operations.get(mid)
        if correction:
            require(
                correction["input_sha256"] == new_hash
                and correction["proposal_sha256"] == old_hash,
                "Current owner is not the exact reviewed beforeimage of the completed correction",
            )
        if changed == ["curation_history", "inventory_categories"]:
            evidence = assess_rhea(old, current, crosswalk, new_hash, row, terms)
            action = "review_same_primary_with_verified_reaction_category_addition"
        elif old["identifier"] != current["identifier"]:
            action = "reassess_competing_primary_and_mapping_relation"
        else:
            action = "review_changed_preparation_record_and_original_identity_scope"
            require(
                correction
                and changed == ["curation_history", "notes"]
                and [row["other"]]
                == [
                    s["synonym_text"]
                    for s in current["synonyms"]
                    if s["synonym_type"] == "RAW_TEXT"
                ],
                "Historical stock row no longer carries the recorded source label",
            )
        require(
            len(by_current[mid]) == int(entry["december_rows"])
            and all(r["disposition"] == "WITHHOLD" for r in by_current[mid]),
            "Current approval changed",
        )
        output.append(
            {
                "mim_id": mid,
                "owner_path": path,
                "historical_owner_sha256": old_hash,
                "current_owner_sha256": new_hash,
                "old_primary": old["identifier"],
                "current_primary": current["identifier"],
                "changed_fields": changed,
                "historical_primary": proof,
                "current_canonical": by_current[mid],
                "rhea_source": evidence,
                "next_action": action,
                "previously_applied_source_operation": correction,
            }
        )
    require(
        len(output) == (1 if args.only_owner else len(affected)), "Empty or incomplete selection"
    )
    return {
        "input_sha256": {
            "current_canonical": SOURCE_SHA,
            "changed_owner_ledger": LEDGER_SHA,
            "gap_requirements": GAPS_SHA,
            "rhea_crosswalk": RHEA_SHA,
            "chebi_nodes": table_hash,
        },
        "current_mapping_votes_added": 0,
        "historical_four_owner_source": source_proof,
        "rows": output,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "publication",
        "historical-owners",
        "current",
        "requirements",
        "rhea-crosswalk",
        "chebi-nodes",
    ):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--only-owner")
    print(json.dumps(audit(parser.parse_args()), indent=2, sort_keys=True))
