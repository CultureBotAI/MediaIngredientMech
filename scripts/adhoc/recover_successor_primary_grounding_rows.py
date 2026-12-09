"""Locate historical native primary rows for the M5 #1724 owner gaps, 2026-12-09.

Reads the pinned owner-gap ledger, December canonical review and the original
November generation and completed application. Writes an intake table, proposed
rows and counts under a fresh directory. Release decisions stay in their
original ledgers.
"""

import argparse
import csv
import io
import json
import os
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from project_successor_rejected_aliases import (
    REPORT,
    REVIEW_SHA,
    ROOT,
    SOURCE,
    SOURCE_SHA,
    canonical,
    checked_bytes,
    require,
    row_sha256,
    sha,
)
from project_three_native_ontology_rows import APPLICATION, load_publication

GAPS_SHA = "6fb16d56808b0f64132a72ae4fa792776b5a7e1a6dbaffc112e89f08fd407795"
EXACT = "skos:exactMatch"


def to_tsv(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def recover(archive, gaps, only):
    manifest, historic, generated, applied, literals = load_publication(archive)
    installed = defaultdict(list)
    for index, row in enumerate(applied):
        installed[row_sha256(row)].append(index)
    selections = defaultdict(list)
    for record in historic:
        if record["candidate_position"] is not None:
            selections[record["owner"]].append(record)
    grouped = defaultdict(list)
    for item in csv.DictReader(io.StringIO(checked_bytes(gaps, GAPS_SHA).decode()), delimiter="\t"):
        grouped[item["mim_id"]].append(item)
    require(
        len(grouped) == 523 and (only is None or only in grouped), "Unknown owner-gap inventory"
    )
    review = json.loads(checked_bytes(REPORT / "mapping-review.json", REVIEW_SHA))
    header, current_rows, _ = canonical(checked_bytes(SOURCE, SOURCE_SHA))
    current = defaultdict(list)
    for position, (row, vote) in enumerate(zip(current_rows, review["decisions"], strict=True), 1):
        require(
            vote["source_position"] == position and vote["row_sha256"] == row_sha256(row),
            f"Current row/decision mismatch at {position}",
        )
        current[row["subject_id"]].append((row, vote["disposition"]))
    ledger = []
    proposed = []
    for owner_id in sorted([only] if only else grouped):
        requirements = grouped[owner_id]
        path, digest = requirements[0]["owner_path"], requirements[0]["owner_sha256"]
        require(
            all((r["owner_path"], r["owner_sha256"]) == (path, digest) for r in requirements),
            f"Inconsistent owner in gap input at {owner_id}",
        )
        owner = yaml.safe_load(checked_bytes(ROOT / path, digest))
        target = owner["identifier"]
        require(
            owner["mim_id"] == owner_id and owner["mapping_status"] == "MAPPED",
            f"Current owner mismatch at {owner_id}",
        )
        existing = current[owner_id]
        require(
            all(vote == "WITHHOLD" for _, vote in existing),
            f"Unexpected current acceptance at {owner_id}",
        )
        require(
            bool(existing) == ("subject_absent" not in {r["requirement"] for r in requirements}),
            f"Canonical presence differs at {owner_id}",
        )
        existing_primary = [
            row for row, _ in existing if (row["predicate_id"], row["object_id"]) == (EXACT, target)
        ]
        entry = {
            "mim_id": owner_id,
            "primary_target": target,
            "current_owner_sha256": digest,
            "december_rows": len(existing),
            "december_held_exact_primary_rows": len(existing_primary),
            "requirements": "|".join(sorted({r["requirement"] for r in requirements})),
            "archive_result": "",
            "historical_install_decision": "",
            "historical_source_position": "",
            "historical_applied_position": "",
            "historical_applied_row_sha256": "",
            "historical_generated_row_sha256": "",
            "matches_current_primary_row": "",
            "intake_position": "",
            "next_review": "review_current_owner",
        }
        ledger.append(entry)
        if manifest["owners"].get(path) != digest:
            entry["archive_result"] = (
                "owner_changed" if path in manifest["owners"] else "owner_absent"
            )
            continue
        matches = [
            s
            for s in selections[path]
            if (
                s["proposed_row"]["subject_id"],
                s["proposed_row"]["predicate_id"],
                s["proposed_row"]["object_id"],
            )
            == (owner_id, EXACT, target)
        ]
        if not matches:
            entry["archive_result"] = "no_historical_exact_primary"
            continue
        require(len(matches) == 1, f"Ambiguous historical primary for {owner_id}")
        selected = matches[0]
        pos = selected["candidate_position"]
        proposed_row = selected["proposed_row"]
        require(
            selected["owner_sha256"] == digest and selected["candidate_row"] == generated[pos - 1],
            f"Unbound generated assertion for {owner_id}",
        )
        row_digest = row_sha256(proposed_row)
        (idx,) = installed[row_digest]
        require(
            applied[idx] == proposed_row
            and list(applied[idx]) == list(current_rows[0])
            and selected["disposition"] in {"INSTALL_SUPPORTED", "INSTALL_WITHHOLD"},
            f"Unbound historical installation for {owner_id}",
        )
        require(
            (
                generated[pos - 1]["subject_id"],
                generated[pos - 1]["predicate_id"],
                generated[pos - 1]["object_id"],
            )
            == (owner_id, EXACT, target),
            f"Generated and applied primary identity differs at {owner_id}",
        )
        entry.update(
            {
                "archive_result": "recovered_exact_primary"
                if proposed_row["subject_label"] == owner["preferred_term"]
                else "recovered_with_label_difference",
                "historical_install_decision": selected["disposition"],
                "historical_source_position": pos,
                "historical_applied_position": idx + 1,
                "historical_applied_row_sha256": row_digest,
                "historical_generated_row_sha256": row_sha256(generated[pos - 1]),
                "matches_current_primary_row": row_digest
                in {row_sha256(r) for r in existing_primary},
                "intake_position": len(proposed) + 1,
                "next_review": "review_complete_historical_assertion_against_current_release",
            }
        )
        proposed.append((literals[idx], proposed_row))
    ledger_bytes = to_tsv(ledger)
    # This is an intake of archived rows with no December mapping-set declaration.
    columns = header.splitlines(keepends=True)[-1]
    proposed_bytes = (columns + "".join(literal for literal, row in proposed)).encode()
    require(
        canonical(proposed_bytes)[1] == [row for _, row in proposed],
        "Candidate extraction changed a row",
    )
    groups = Counter(
        (
            entry["archive_result"],
            entry["historical_install_decision"],
            "all_withheld" if entry["december_rows"] else "no_row",
        )
        for entry in ledger
    )
    summary = {
        "issue": 1724,
        "december_source_sha256": SOURCE_SHA,
        "review_sha256": REVIEW_SHA,
        "owner_requirements_sha256": GAPS_SHA,
        "historical_application_sha256": APPLICATION,
        "owner_count": len(ledger),
        "historical_intake_rows": len(proposed),
        "intake_by_target_prefix": dict(
            sorted(Counter(r["object_id"].partition(":")[0] for _, r in proposed).items())
        ),
        "historical_rows_with_installation_field_changes": sum(
            bool(entry["intake_position"])
            and entry["historical_applied_row_sha256"] != entry["historical_generated_row_sha256"]
            for entry in ledger
        ),
        "current_approvals_added": 0,
        "intake_tsv_sha256": sha(proposed_bytes),
        "ledger_sha256": sha(ledger_bytes),
        "groups": [
            {
                "archive_result": result,
                "historical_install_decision": decision,
                "december_owner_rows": state,
                "owners": n,
            }
            for (result, decision, state), n in sorted(groups.items())
        ],
    }
    return ledger_bytes, proposed_bytes, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence-dir", type=Path, required=True)
    parser.add_argument("--requirements", type=Path, required=True)
    parser.add_argument("--only-owner")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dest = args.output.absolute()
    require(not dest.exists(), "Choose a fresh output directory")
    ledger, candidates, summary = recover(args.evidence_dir, args.requirements, args.only_owner)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "products"
        stage.mkdir()
        (stage / "owners.tsv").write_bytes(ledger)
        (stage / "historical-intake.tsv").write_bytes(candidates)
        (stage / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        os.rename(stage, dest)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
