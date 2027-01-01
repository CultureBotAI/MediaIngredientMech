"""MIM #2180, 2026-12-31. Trace historical review files through the permanent ID migration.

Use the pinned case history, December continuity comparison, SSSOM trial review
queue and trial graph. Write private review evidence only. References on held
cases must never become source assignments.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
from scripts.adhoc.trace_culturemech_binding_history import index, native, read_pinned, require

ORIGINAL = "53b7237e941534ce53493fce705ef954d143f90d"
MINT = "d8ed9205e38aca7c4b7ac7969083abc0c7c6047a"
DECEMBER = "2d542a71e0fd34309c1345ac48e134a20f0b177e"
MIGRATION = "reports/stable_ids_1265_20261108/migration.json"
PILOT = "575a127e144cb1e36959817be31eeb56c65aa06bee0f4ab26942c7964415c336"
MANIFEST_ONLY = "source/bundle/manifest.json"
PINS = {
    "history": "4975d1cdbdb289653eb00a14c6c3482d9317283c03332ef29f18be55f49d4b09",
    "continuity": "92a2df1a1f86bc3618961bd6cbe052da9e79d8c62f8bb852827cf936849f4b30",
    "comparison": "d13730a291278161c7e4e9e5228b240ba5a3a297aca76e4920bc805f8587c80b",
    "migration": "0c51b35d1f9e9784854627f8c05fd634d6af50530c98f1779e2b5bb8fb746121",
    "graph": "b1c935eac64a429b4ff3040ec024f583da0a26ac5a3548893a2924ace51154f1",
    "registry": "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7",
    "lifecycle": "58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2",
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def rows(raw):
    return csv.DictReader(io.StringIO(raw, newline=""), delimiter="\t")


def snapshot(revision, paths):
    """Read exact Git blob bytes in one process, without checkout or replacement refs."""
    paths = sorted(paths)
    raw = subprocess.check_output(
        ["git", "--no-replace-objects", "cat-file", "--batch"],
        input="".join(f"{revision}:{path}\n" for path in paths).encode(),
        cwd=native.ROOT,
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_ALLOW_PROTOCOL": "file"},
    )
    data = io.BytesIO(raw)
    result = {}
    for path in paths:
        header = data.readline().split()
        require(len(header) == 3 and header[1] == b"blob", f"Missing {revision}:{path}")
        size = int(header[2])
        result[path] = data.read(size)
        require(len(result[path]) == size and data.read(1) == b"\n", "Truncated Git object")
    require(not data.read(), "Unexpected extra Git data")
    return result


def check_positions(actual, comparisons):
    """Check every full payload and its position. Withdrawals must be absent."""

    def triple(row):
        return row["subject_id"], row["predicate_id"], row["object_id"]

    active = {triple(row): (str(i), row_sha256(row)) for i, row in enumerate(actual, 1)}
    require(len(active) == len(actual), "Duplicate trial triple")
    represented = set()
    for row in comparisons:
        key = triple(row)
        require(key not in represented, "Repeated comparison")
        represented.add(key)
        observed = active.pop(key, None)
        if row["reason"] == "withdrawal":
            require(
                observed is None and not row["trial_position"] and not row["trial_row_sha256"],
                "Withdrawal is still present",
            )
        else:
            require(
                observed == (row["trial_position"], row["trial_row_sha256"]),
                "Wrong trial assertion, payload or position",
            )
    require(not active, "Omitted trial assertion")


def trial_records(root, comparisons):
    graph = root / "raw-kgx"
    manifest = json.loads(read_pinned(graph / "manifest.json", PINS["graph"]))
    canonical = "mappings/ingredient_mappings.sssom.tsv"
    pin = manifest["inputs"][canonical]
    raw = read_pinned(root / canonical, pin).encode()
    _, _, actual = read_sssom(root / canonical, content=raw)
    check_positions(actual, comparisons)
    registry = index(
        rows(read_pinned(root / "data/ids/mim_id_registry.tsv", PINS["registry"])), "mim_id"
    )
    read_pinned(root / "data/ids/mim_id_lifecycle.tsv", PINS["lifecycle"])
    records = {}
    for name in ("mim_nodes.tsv", "excluded_records.tsv"):
        excluded = name == "excluded_records.tsv"
        for row in rows(read_pinned(graph / name, manifest["members"][name]["sha256"])):
            if not excluded and row["node_kind"] != "ingredient":
                continue
            path = row["source_record"]
            record = json.loads(row["record_json"])
            owner = record["mim_id"]
            require(
                owner not in records
                and registry[owner]["status"] == "active"
                and not registry[owner]["replaced_by"]
                and (excluded or row["id"] == owner)
                and excluded == (record.get("mapping_status") == "REJECTED"),
                f"Conflicting trial record {owner}",
            )
            records[owner] = (path, manifest["inputs"][path], excluded)
    require(records.keys() == registry.keys(), "Incomplete trial graph")
    return records, {
        "sha256": pin,
        "assertions": len(actual),
        "withdrawals": len(comparisons) - len(actual),
    }


def record_change(before, after):
    return "|".join(
        sorted(
            k
            for k in before.keys() | after.keys()
            if k not in before or k not in after or before[k] != after[k]
        )
    )


def material(row, old, source, minted, trial):
    require(digest(old) == row["before_sha256"] and old == source, "Pre-migration file differs")
    require(digest(minted) == row["after_sha256"], "Mint receipt differs")
    prior, first, current = map(yaml.safe_load, (old, minted, trial))
    require(
        first["mim_id"] == current["mim_id"] == row["mim_id"],
        "Permanent ID differs from receipt",
    )
    return {
        "referenced_record_id": row["mim_id"],
        "original_identifier": prior.get("identifier", ""),
        "minted_sha256": digest(minted),
        "trial_sha256": digest(trial),
        "trial_identifier": current.get("identifier", ""),
        "trial_status": current["mapping_status"],
        "changed_after_mint": record_change(first, current),
    }


def build_records(histories, root, migration, trial):
    mint = index(migration["records"], "path")
    index(migration["records"], "mim_id")
    paths = {h["historical_owner_path"] for h in histories} - {MANIFEST_ONLY}
    original = snapshot(ORIGINAL, paths)
    source = snapshot(migration["source_commit"], paths)
    minted = snapshot(MINT, paths)
    december = snapshot(
        DECEMBER,
        {h["historical_owner_path"] for h in histories if h["historical_decision"] == "SUPPORTED"},
    )
    documents = {}
    for path in sorted(paths):
        receipt = mint[path]
        new_path, sha, excluded = trial[receipt["mim_id"]]
        raw = read_pinned(root / new_path, sha).encode()
        fields = material(receipt, original[path], source[path], minted[path], raw)
        if path in december:
            then = yaml.safe_load(december[path])
            require(then["mim_id"] == receipt["mim_id"], "December ID differs")
            fields["december_owner_sha256"] = digest(december[path])
            fields["changed_since_december"] = record_change(then, yaml.safe_load(raw))
        require(excluded == (fields["trial_status"] == "REJECTED"), "Exclusion mismatch")
        documents[path] = dict(fields, trial_path=new_path, original_sha256=digest(original[path]))
    return documents


def trace_case(h, old_review, doc, exact):
    """Identify the cited document even when the binding itself was refused."""
    path = h["historical_owner_path"]
    result = {
        k: h[k]
        for k in (
            "case_id",
            "source_id",
            "label",
            "producer_target",
            "positive_occurrences",
            "context_only_mentions",
            "held_source_mentions",
            "historical_decision",
            "review_basis",
            "historical_owner_path",
            "earlier_continuity_id",
        )
    }
    result["assignment_authorized"] = "false"
    if path == MANIFEST_ONLY:
        require(h["historical_decision"] == "WITHHOLD" and not old_review, "Source-only support")
        return dict(result, reference_role="source_manifest_only")
    require(doc["original_sha256"] == h["historical_owner_sha256"], "Historical file mismatch")
    owner = doc["referenced_record_id"]
    if h["historical_decision"] == "WITHHOLD":
        require(
            not old_review and not h["earlier_continuity_id"], "Held source cannot inherit support"
        )
        # The same record may also have a supported case. Keep its December
        # comparison scoped to that case without altering the shared document.
        held = doc.copy()
        held.pop("december_owner_sha256", None)
        held.pop("changed_since_december", None)
        return dict(result, reference_role="held_record_reference", **held)
    require(
        h["historical_decision"] == "SUPPORTED"
        and old_review["source_id"] == h["source_id"]
        and old_review["source_target"] == doc["original_identifier"]
        and old_review["historical_owner_sha256"] == doc["original_sha256"]
        and old_review["native_owner_sha256"] == doc["december_owner_sha256"]
        and old_review["mim_id"] == h["earlier_continuity_id"]
        and old_review["mim_id"] in ("", owner),
        "Historical continuity mismatch",
    )
    mapping = exact.get((owner, doc["original_identifier"]))
    if mapping and mapping["trial_position"]:
        require(
            mapping["trial_owner_path"] == doc["trial_path"]
            and mapping["trial_owner_sha256"] == doc["trial_sha256"],
            "Trial assertion belongs to a different owner",
        )
    return dict(
        result,
        reference_role="historically_supported_reference",
        **doc,
        prior_disposition=mapping["prior_disposition"] if mapping else "",
        trial_exact_position=mapping["trial_position"] if mapping else "",
        assertion_comparison=mapping["reason"] if mapping else "no_exact_pair",
    )


def run(args):
    native.output_preflight(
        args.output, [args.history, args.continuity, args.comparison, args.trial]
    )
    history = index(rows(read_pinned(args.history, PINS["history"])), "case_id")
    earlier = index(rows(read_pinned(args.continuity, PINS["continuity"])), "case_id")
    require(
        {k for k, h in history.items() if h["historical_decision"] == "SUPPORTED"}
        == earlier.keys(),
        "Incomplete historical comparison",
    )
    comparisons = list(rows(read_pinned(args.comparison, PINS["comparison"])))
    trial, table = trial_records(args.trial, comparisons)
    exact = {}
    for row in comparisons:
        if row["predicate_id"] == "skos:exactMatch":
            key = (row["subject_id"], row["object_id"])
            require(key not in exact and row["status"] == "UNDECIDED", "Unexpected comparison")
            exact[key] = row
    receipt = snapshot(MINT, [MIGRATION])[MIGRATION]
    require(digest(receipt) == PINS["migration"], "Migration receipt changed")
    migration = json.loads(receipt)
    selected = list(history.values()) if args.full else [history[PILOT]]
    records = build_records(selected, args.trial, migration, trial)
    cases = [
        trace_case(h, earlier.get(h["case_id"]), records.get(h["historical_owner_path"]), exact)
        for h in selected
    ]
    # Earlier support for a source case and support for its external target are separate axes.
    held = sorted(
        (r for r in cases if r.get("prior_disposition") == "WITHHOLD"),
        key=lambda r: (-int(r["positive_occurrences"]), r["case_id"]),
    )
    summary = {
        "assignment_authorized": False,
        "full": args.full,
        "pins": PINS,
        "trial_table": table,
        "revisions": {
            "original": ORIGINAL,
            "before": migration["source_commit"],
            "mint": MINT,
            "continuity": DECEMBER,
        },
        "cases": len(cases),
        "distinct_referenced_records": len(records),
        "reference_roles": Counter(r["reference_role"] for r in cases),
        "supported_source_cases_with_prior_exact_hold": {
            "cases": len(held),
            "positive_occurrences": sum(int(r["positive_occurrences"]) for r in held),
            "distinct_pairs": len(
                {(r["referenced_record_id"], r["original_identifier"]) for r in held}
            ),
        },
        "exact_comparison_for_supported_cases": Counter(
            r["assertion_comparison"] for r in cases if "assertion_comparison" in r
        ),
    }
    with native.staging(args.output) as stage:
        fields = list(dict.fromkeys(k for row in cases for k in row))
        native.write_tsv(stage / "references.tsv", fields, cases)
        summary["references_sha256"] = native.fingerprint(stage / "references.tsv")["sha256"]
        native.write_tsv(stage / "prior-exact-holds.tsv", fields, held)
        summary["prior_exact_holds_sha256"] = native.fingerprint(stage / "prior-exact-holds.tsv")[
            "sha256"
        ]
        native.write_json(stage / "summary.json", summary)
    print(json.dumps(summary, sort_keys=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("history", "continuity", "comparison", "trial", "output"):
        parser.add_argument("--" + option, type=Path, required=True)
    parser.add_argument("--full", action="store_true")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
