"""2026-12-31, #1999 and #1723. Trace the unsigned MIM trial to two earlier ledgers.

Inputs are pinned tables, prior assessment files, the review scope and the graph
manifest after the 31-alias rehearsal. Print diagnostic TSV only. A matching
row and owner do not authorize a current mapping, alias or change of disposition.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

PINS = {
    "assessed": "47bb4130695219121ea870bbd4617cb193fd107cb8a58fc13a67c656460e39ed",
    "applied": "f7437aed0a7be888aa985581b215b5cb6c3909472bfb9c23da2a253ba2c7c1dd",
    "previous": "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e",
    "review": "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2",
    "trial": "e44ecc410fa67089e265adffbc7fa72aaf468dfd3e786297dfd7ffddd6f2d8a5",
    "scope": "f75d0f3a9738cde9ee768c76a3a74ad23c7191cfeadb72e65fef56059e453814",
    "manifest": "b1c935eac64a429b4ff3040ec024f583da0a26ac5a3548893a2924ace51154f1",
}
PILOT = "MIM:0002957"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pinned(path, name):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == PINS[name], f"Changed {name} input")
    return raw


def key(row):
    return row["subject_id"], row["predicate_id"], row["object_id"]


def index(rows):
    result = {}
    for position, row in enumerate(rows, 1):
        require(key(row) not in result, f"Duplicate assertion at {position}")
        result[key(row)] = (position, row)
    return result


def owner_index(manifest, members):
    """Read both live and excluded records. An excluded owner can make a key ambiguous."""
    owners = {}
    aliases = defaultdict(set)
    for name in ("mim_nodes.tsv", "excluded_records.tsv"):
        data = members[name]
        digest = manifest["members"][name]["sha256"]
        require(hashlib.sha256(data).hexdigest() == digest, f"Changed {name}")
        table = csv.DictReader(io.StringIO(data.decode()), delimiter="\t", quoting=csv.QUOTE_NONE)
        for row in table:
            if row.get("node_kind", "ingredient") != "ingredient":
                continue
            record = json.loads(row["record_json"])
            sid = record["mim_id"]
            require(sid not in owners and row.get("id", sid) == sid, "Wrong graph owner")
            owners[sid] = row["source_record"]
            for alias in record.get("legacy_identifiers", []):
                aliases[alias].add(sid)
    return owners, aliases


def alias_status(sid, owners):
    if not owners:
        return "missing"
    if sid not in owners:
        return "conflict"
    return "unique_same" if len(owners) == 1 else "ambiguous"


def historical_index(assessed, applied):
    """Separate withdrawals from both kinds of installed rows."""
    history = {}
    removals = {}
    installed = index(applied)
    for entry in assessed["rows"]:
        disposition = entry["disposition"]
        if disposition == "REMOVE_WITH_HISTORY":
            require(entry["proposed_row"] is None, "Invalid historical removal")
            for before in entry["before_rows"]:
                triple = key(before["row"])
                require(triple not in installed and triple not in removals, "Conflicting removal")
                removals[triple] = entry
            continue
        require(disposition in {"INSTALL_SUPPORTED", "INSTALL_WITHHOLD"}, "Unassessed row")
        row = entry["proposed_row"]
        triple = key(row)
        require(triple not in history, "Repeated historical triple")
        require(triple in installed and installed[triple][1] == row, "Applied row mismatch")
        history[triple] = entry
    require(history.keys() == installed.keys(), "Incomplete applied history")
    return history, removals


def proposed(candidate, prior):
    """Model default source/comment retention only, without validation stamps."""
    result = dict(candidate)
    for field, separator in (("source", "|"), ("comment", " ")):
        pieces = []
        for row in (prior, candidate):
            value = row.get(field, "")
            pieces.extend(value.split("|") if field == "source" else [value])
        result[field] = separator.join(dict.fromkeys(filter(None, pieces)))
    return result


def owner_match(entry, path, digest):
    return entry["owner"] == path and entry["owner_sha256"] == digest


def changed_fields(a, b):
    return "|".join(sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k)))


def reason(previous, current, same_owner):
    if not current:
        return "withdrawal"
    if not previous:
        return "new_to_previous"
    if current != previous:
        return "payload_changed" if same_owner else "payload_and_owner_changed"
    return "unchanged" if same_owner else "owner_only"


def trace(inputs, *, pilot):
    def table(name):
        return read_sssom(Path(name), content=inputs[name])

    history, removals = historical_index(json.loads(inputs["assessed"]), table("applied")[2])
    review = json.loads(inputs["review"])
    require(review["source_sha256"] == PINS["previous"], "Wrong reviewed table")
    graph = json.loads(inputs["manifest"])
    owners, aliases = owner_index(graph, inputs)
    manifest = graph["inputs"]
    require(manifest["mappings/ingredient_mappings.sssom.tsv"] == PINS["trial"], "Graph input")
    before_meta, fields, previous = table("previous")
    after_meta, columns, current = table("trial")
    require(fields == columns, "Column change")
    for name in ("mapping_date", "mapping_set_version"):
        before_meta.pop(name, None)
        after_meta.pop(name, None)
    require(before_meta == after_meta, "Unexpected metadata difference")
    prior, trial = index(previous), index(current)
    decisions = review["decisions"]
    require(len(prior) == len(decisions), "Incomplete previous ledger")
    for position, (row, decision) in enumerate(zip(previous, decisions, strict=True), 1):
        require(decision["source_position"] == position, "Incorrect previous position")
        require(decision["row_sha256"] == row_sha256(row), "Incorrect previous digest")

    gained = defaultdict(set)
    existing = defaultdict(set)
    for subject, predicate, target in trial.keys() & prior.keys():
        existing[predicate, target].add(subject)
    for subject, predicate, target in trial.keys() - prior.keys():
        gained[predicate, target].add(subject)

    scope = csv.DictReader(io.StringIO(inputs["scope"].decode()), delimiter="\t", strict=True)
    seen = set()
    for item in scope:
        triple = (item["permanent_id"], item["predicate"], item["target"])
        sid, predicate, target = triple
        if pilot and sid != PILOT:
            continue
        require(triple not in seen and (triple in prior or triple in trial), "Wrong scope")
        seen.add(triple)
        old_pos, old = prior.get(triple, (None, {}))
        pos, row = trial.get(triple, (None, {}))
        require(item["status"] == "UNDECIDED", "Expected unsigned trial")
        for location, payload, number, digest in (
            (old_pos, old, "old_position", "prior_row_sha256"),
            (pos, row, "trial_position", "trial_row_sha256"),
        ):
            require(str(location or "") == item[number], f"Position mismatch for {triple}")
            require((row_sha256(payload) if payload else "") == item[digest], "Row mismatch")
        path = item["owner"]
        require(owners[sid] == path, "Graph owner path mismatch")
        sha = manifest[path]
        decision = decisions[old_pos - 1] if old_pos else None
        previous_status = decision["disposition"] if decision else "NO_PRIOR_ROW"
        require(previous_status == item["previous_disposition"], "Prior disposition mismatch")
        previous_path = decision["owner_record"] if decision else ""
        previous_sha = review["record_inputs"][previous_path] if decision else ""
        same_owner = (path, sha) == (previous_path, previous_sha)
        proposal = proposed(row, old) if row else {}
        fingerprint = row_sha256(proposal) if proposal else ""
        require(fingerprint == item["default_retention_row_sha256"], "Retention mismatch")
        earlier = history.get(triple)
        removal = removals.get(triple)
        local = bool(row and predicate == "skos:exactMatch" and target.startswith("kgmicrobe."))
        yield {
            "subject_id": sid,
            "predicate_id": predicate,
            "object_id": target,
            "subject_label": (row or old)["subject_label"],
            "previous_position": old_pos,
            "trial_position": pos,
            "reason": reason(old, proposal, same_owner),
            "prior_disposition": previous_status,
            "obligation": item["obligation"],
            "changed_fields": changed_fields(old, proposal) if row and old else "",
            "registration_changed_owner": sha != item["owner_sha256"],
            "other_new_subjects": "|".join(sorted(gained[predicate, target] - {sid})),
            "historical_entry": earlier["entry_id"] if earlier else "",
            "historical_disposition": earlier["disposition"] if earlier else "",
            "historical_payload_match": bool(earlier and earlier["proposed_row"] == proposal),
            "historical_owner_match": bool(earlier and owner_match(earlier, path, sha)),
            "historical_changes": (
                changed_fields(earlier["proposed_row"], proposal) if row and earlier else ""
            ),
            "consumer_condition": item["draft_consumer_constraint"],
            "trial_exact_positions": item["requires_trial_exact_positions"],
            "previous_owner_path": previous_path,
            "previous_owner_sha256": previous_sha,
            "trial_owner_path": path,
            "trial_owner_sha256": sha,
            "prior_row_sha256": item["prior_row_sha256"],
            "trial_row_sha256": item["trial_row_sha256"],
            "modeled_row_sha256": fingerprint,
            "status": "UNDECIDED",
            "other_retained_subjects": "|".join(sorted(existing[predicate, target] - {sid})),
            "historical_removal": removal["entry_id"] if removal else "",
            "historical_owner_sha256": earlier["owner_sha256"] if earlier else "",
            "historical_row_sha256": row_sha256(earlier["proposed_row"]) if earlier else "",
            "legacy_lookup": alias_status(sid, aliases[target]) if local else "",
            "legacy_owners": "|".join(sorted(aliases[target])) if local else "",
            # All entries in the pinned older selection, including removals,
            # are restricted to the installation action (#2176).
            "historical_scope": "canonical_installation_only" if earlier or removal else "",
            "prior_scope": "december_release_draft" if decision else "",
        }
    expected = prior.keys() | trial.keys()
    if pilot:
        expected = {t for t in expected if t[0] == PILOT}
    require(seen and seen == expected, "Incomplete review scope")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in PINS:
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--all", action="store_true", help="Include every owner after the pilot")
    args = parser.parse_args()
    inputs = {name: pinned(getattr(args, name), name) for name in PINS}
    for member in ("mim_nodes.tsv", "excluded_records.tsv"):
        inputs[member] = args.manifest.with_name(member).read_bytes()
    rows = list(trace(inputs, pilot=not args.all))
    writer = csv.DictWriter(
        sys.stdout, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
