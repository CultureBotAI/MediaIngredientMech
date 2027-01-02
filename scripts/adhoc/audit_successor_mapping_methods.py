"""Audit mapping-method provenance in the December successor (#1954, 2026-12-09).

Read the frozen release archive and the physical MIM owners used in its review.
Emit aggregate counts and positions for review. No decisions or records are written.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

ARCHIVE = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
TABLES = {"SUPPORTED": "ingredient_mappings.sssom.tsv", "WITHHOLD": "withheld_mappings.sssom.tsv"}
LEDGER = "mapping-dispositions.tsv"
MANUAL = "semapv:ManualMappingCuration"
AGENT_CURATORS = {"claude", "codex", "agy", "gpt"}
GROUNDING_COMMIT = "92aa3850a3f790b621a7dd6909f67b66907d4500"
GROUNDING_PARENT = "182fcafff50c5afe70809c6a60af5733de974af3"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def release(archive_path):
    raw = archive_path.read_bytes()
    if digest(raw) != ARCHIVE:
        raise ValueError("Expected the frozen December successor archive")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        members = {name: archive.extractfile(name).read() for name in (LEDGER, *TABLES.values())}
    decisions = list(
        csv.DictReader(io.StringIO(members[LEDGER].decode()), delimiter="\t", strict=True)
    )
    rows, population = {}, Counter()
    for status, filename in TABLES.items():
        _, _, table = read_sssom(Path(filename), content=members[filename])
        for row in table:
            key = status, row_sha256(row)
            rows[key] = row
            population[key] += 1
    expected = Counter((d["disposition"], d["row_sha256"]) for d in decisions)
    if population != expected or [int(d["source_position"]) for d in decisions] != list(
        range(1, 9621)
    ):
        raise ValueError("Physical tables and all 9,620 ledger positions must agree")
    return rows, decisions, {k: digest(v) for k, v in members.items()}


def owner_source(root, decision):
    path = (root / decision["owner_record"]).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError("Owner path outside the frozen registry")
    raw = path.read_bytes()
    if digest(raw) != decision["owner_record_sha256"]:
        raise ValueError(f"Changed physical owner at position {decision['source_position']}")
    owner = yaml.safe_load(raw)
    if owner["mim_id"] != decision["subject_id"]:
        raise ValueError("Ledger names a different owner")
    mapping = owner.get("ontology_mapping") or {}
    return {
        "identifier": owner.get("identifier"),
        "ontology_id": mapping.get("ontology_id"),
        "quality": mapping.get("mapping_quality"),
        "evidence_types": frozenset(e.get("evidence_type") for e in mapping.get("evidence") or []),
    }


def owner_role(row, owner):
    primary = row["object_id"] == owner["ontology_id"]
    local = row["object_id"] == owner["identifier"]
    if primary and local:
        return "primary_and_record_identifier"
    if primary:
        return "primary_ontology_target"
    if local:
        return "record_identifier_only"
    return "other_target"


def direct_agent_credits(source):
    """Read only literal MIM curator tokens, without interpreting copied KG credits."""
    prefix = "MIM:curator="
    credits = {token[len(prefix) :] for token in source.split("|") if token.startswith(prefix)}
    return {credit for credit in credits if credit.split("_", 1)[0] in AGENT_CURATORS}


def trace_credit(repo, path, row, position):
    """Check the credited commit's actual change to this original MIM owner."""
    blobs = [
        subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(repo), "show", f"{rev}:{path}"]
        )
        for rev in (GROUNDING_PARENT, GROUNDING_COMMIT)
    ]
    before, after = [yaml.safe_load(raw) for raw in blobs]
    old_events, new_events = before["curation_history"], after["curation_history"]
    if new_events[: len(old_events)] != old_events:
        raise ValueError("Expected the prior record history as an exact prefix")
    added = new_events[len(old_events) :]
    if len(added) != 1 or added[0]["curator"] != "claude_culturemech_residual_grounding":
        raise ValueError("Expected one source-attributed history event")
    return {
        "position": position,
        "owner_record": path,
        "parent": GROUNDING_PARENT,
        "commit": GROUNDING_COMMIT,
        "before_sha256": digest(blobs[0]),
        "after_sha256": digest(blobs[1]),
        "changed_top_level_fields": sorted(
            k
            for k in before.keys() | after.keys()
            if k not in before or k not in after or before[k] != after[k]
        ),
        "original_identifier_already_present": before.get("identifier") == row["object_id"],
        "original_identifier_retained_in_commit": before.get("identifier")
        == after.get("identifier")
        == row["object_id"],
        "recorded_action": added[0]["action"],
    }


def audit(archive, owner_root, history_repo, position):
    rows, decisions, members = release(archive)
    root = owner_root.resolve(strict=True)
    if position is not None:
        if not 1 <= position <= len(decisions):
            raise ValueError("Requested position is outside the ledger")
        decisions = [decisions[position - 1]]
    counts = defaultdict(Counter)
    roles = defaultdict(Counter)
    agent_credits = defaultdict(Counter)
    credited_rows = Counter()
    grounding_positions = defaultdict(list)
    historical_changes = []
    owners = {}
    flagged = []
    inspected = []
    for d in decisions:
        status = d["disposition"]
        row = rows[status, d["row_sha256"]]
        if any(row[field] != d[field] for field in ("subject_id", "object_id", "predicate_id")):
            raise ValueError("Table triple conflicts with its physical ledger row")
        counts[status][row["mapping_justification"]] += 1
        if row["mapping_justification"] != MANUAL:
            continue
        pin = d["owner_record"], d["owner_record_sha256"], d["subject_id"]
        if pin not in owners:
            owners[pin] = owner_source(root, d)
        owner = owners[pin]
        role = owner_role(row, owner)
        roles[status][role] += 1
        credits = direct_agent_credits(row["source"])
        if credits:
            credited_rows[status] += 1
            agent_credits[status].update(credits)
        if "claude_culturemech_residual_grounding" in credits:
            grounding_positions[status].append(int(d["source_position"]))
            historical_changes.append(
                trace_credit(history_repo, d["owner_record"], row, int(d["source_position"]))
            )
        reasons = []
        if role in {"primary_ontology_target", "primary_and_record_identifier"}:
            if owner["quality"] == "LLM_ASSISTED":
                reasons.append("primary_mapping_grade_is_LLM_ASSISTED")
            if owner["evidence_types"] == {"LLM_SUGGESTION"}:
                reasons.append("only_listed_primary_evidence_type_is_LLM_SUGGESTION")
        item = {
            "source_position": int(d["source_position"]),
            "disposition": status,
            "subject_id": row["subject_id"],
            "object_id": row["object_id"],
            "row_sha256": d["row_sha256"],
            "owner_record": d["owner_record"],
            "owner_sha256": d["owner_record_sha256"],
            "target_role": role,
        }
        if reasons:
            flagged.append({**item, "follow_up_reasons": reasons})
        if position is not None:
            inspected.append(item)
    if position == 429 and (
        len(inspected) != 1
        or inspected[0]["row_sha256"]
        != "1133bb7ad1421b4c3e84d39b3ef1956bfd056394835db39dc482817bb585a822"
        or inspected[0]["target_role"] != "record_identifier_only"
    ):
        raise ValueError("Expected the held Ardacin B registry sibling at position 429")
    if position == 665 and grounding_positions["SUPPORTED"] != [665]:
        raise ValueError("Expected the original residual-grounding source credit at position 665")
    return {
        "archive_sha256": ARCHIVE,
        "member_sha256": members,
        "positions_counted": len(decisions),
        "method_counts": dict(counts),
        "manual_rows_by_owner_target": dict(roles),
        "manual_rows_with_direct_named_agent_credit": dict(credited_rows),
        "manual_rows_by_direct_named_agent_credit": dict(agent_credits),
        "manual_positions_with_direct_residual_grounding_credit": dict(grounding_positions),
        "historical_changes_for_residual_grounding_credit": historical_changes,
        "physical_manual_owners_checked": len(owners),
        "flagged_current_primary_rows": flagged,
        "canary_rows": inspected,
        "release_decisions_changed": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("owner_root", type=Path)
    parser.add_argument("history_repo", type=Path)
    parser.add_argument("--position", type=int, help="Count a single original ledger position")
    args = parser.parse_args()
    print(
        json.dumps(
            audit(args.archive, args.owner_root, args.history_repo, args.position),
            sort_keys=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
