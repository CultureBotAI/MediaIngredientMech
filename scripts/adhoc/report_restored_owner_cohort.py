"""Reconcile the November registry additions with the December canonical and #1748 evidence, 2026-12-09.

Reads immutable MIM Git snapshots. Emits one new JSON report with material-ID scope and no source grants.
"""

import argparse
import io
import json
import os
import re
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

import yaml
from review_successor_new_rows import digest, git, require, rows

ROOT = Path(__file__).resolve().parents[2]
BASE = "91b7384e136e146350426b96648a3eb1e06cb899"
ADOPTION = "d557de2d66fe8fed5b0a37bcca9d5cc9cb533958"
DECEMBER = "783620bbf7b891aca8e849891b40f255c98f6e98"
ASSEMBLED = "fe14f9b8453a9b5818b6bc260146f03eb63b56fa"
INTAKE = "1be78cb4b17194ba5c298697fda14286af79270a"
LEDGER = "reports/successor_sssom_20261208/primary-grounding-intake/"
REGISTRY = "data/ids/mim_id_registry.tsv"
CANONICAL = "mappings/ingredient_mappings.sssom.tsv"
PIN = re.compile(rb"^mim_id: (MIM:[0-9]{7})$", re.M)
LOCAL_PREFIXES = {"kgmicrobe.ingredient", "kgmicrobe.compound"}
EXTERNAL_PREFIXES = {"CHEBI", "MICRO", "NCIT", "cas", "mesh"}
OUTCOMES = {
    ("recovered_exact_primary", "INSTALL_SUPPORTED"): "historical_install_supported",
    ("recovered_exact_primary", "INSTALL_WITHHOLD"): "historical_install_withheld",
    ("owner_changed", ""): "current_owner_changed",
}


def keyed(table, field):
    result = {record[field]: record for record in table}
    require(len(result) == len(table), "Duplicate " + field)
    return result


def originals(revision, owner_ids):
    archive = git(ROOT, "archive", revision + ":data/ingredients")
    found = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tree:
        for item in tree:
            if not item.isfile() or not item.name.endswith(".yaml"):
                continue
            raw = tree.extractfile(item).read()
            identifiers = PIN.findall(raw)
            require(len(identifiers) == 1, "Missing or repeated accession at " + item.name)
            owner = identifiers[0].decode()
            if owner in owner_ids:
                require(owner not in found, "Repeated original owner")
                found[owner] = (digest(raw), yaml.safe_load(raw))
    require(found.keys() == owner_ids, "Incomplete owner records")
    return found


def classify(row):
    outcome = (row["archive_result"], row["historical_install_decision"])
    require(outcome in OUTCOMES, "Unexpected historical scope")
    target = row["primary_target"]
    prefix, sep, code = target.partition(":")
    require(
        sep and code and prefix in LOCAL_PREFIXES | EXTERNAL_PREFIXES,
        "Unknown primary target namespace",
    )
    return ("kgmicrobe_local" if prefix in LOCAL_PREFIXES else "external"), OUTCOMES[outcome]


def check(only=None):
    def raw(rev, path):
        return git(ROOT, "show", rev + ":" + path)

    require(
        git(ROOT, "rev-parse", ADOPTION + "^").decode().strip() == BASE, "Different adoption parent"
    )
    inventories = {rev: raw(rev, REGISTRY) for rev in (BASE, ADOPTION, DECEMBER, ASSEMBLED)}
    previous, adopted, current, release = [
        keyed(rows(data), "mim_id") for data in inventories.values()
    ]
    require(
        current == release and set(previous) <= set(adopted),
        "Different release or missing prior accessions",
    )
    cohort = set(adopted) - set(previous)
    require(
        len(cohort) == 412 and all(current.get(k) == adopted[k] for k in cohort),
        "Different restored registry",
    )
    require(
        all(
            adopted[k]["minted_on"] == "2026-11-10" and adopted[k]["status"] == "active"
            for k in cohort
        ),
        "Different mint date or inactive owner",
    )
    selected = cohort if only is None else {only}
    require(selected <= cohort, "Source owner outside restored cohort")
    for path in ("data/ingredients", CANONICAL):
        require(
            git(ROOT, "rev-parse", DECEMBER + ":" + path)
            == git(ROOT, "rev-parse", ASSEMBLED + ":" + path),
            "Different assembled " + path,
        )
    summary = json.loads(raw(INTAKE, LEDGER + "summary.json"))
    ledger_bytes, canonical = raw(INTAKE, LEDGER + "owners.tsv"), raw(ASSEMBLED, CANONICAL)
    require(
        summary["ledger_sha256"] == digest(ledger_bytes)
        and summary["december_source_sha256"] == digest(canonical),
        "Current source or historical ledger differs",
    )
    ledger = keyed(rows(ledger_bytes), "mim_id")
    require(cohort <= ledger.keys(), "Missing cohort member from original gap ledger")
    canonical_rows = rows(
        b"".join(line for line in canonical.splitlines(keepends=True) if not line.startswith(b"#"))
    )
    require(
        not cohort.intersection(row["subject_id"] for row in canonical_rows),
        "Restored owner has a current canonical row",
    )
    original, now = originals(ADOPTION, selected), originals(ASSEMBLED, selected)
    report = []
    counts = Counter()
    for owner in sorted(selected):
        row, (adopted_sha, record), (current_sha, native) = (
            ledger[owner],
            original[owner],
            now[owner],
        )
        events = [
            event
            for event in record["curation_history"]
            if event.get("curator") == "stable_id_adoption"
            and event.get("action") == "ASSIGNED_MIM_ID"
        ]
        require(
            len(events) == 1
            and events[0]["changes"]
            == (
                f"#1303: assigned {owner} to the explicitly reviewed distinct concept; mapping and role holds unchanged."
            ),
            "Different source assignment scope: " + owner,
        )
        require(
            current_sha == row["current_owner_sha256"]
            and native["identifier"] == row["primary_target"]
            and native["mapping_status"] == "MAPPED"
            and row["december_rows"] == "0",
            "Different current owner: " + owner,
        )
        target_class, historical = classify(row)
        counts[(target_class, historical)] += 1
        report.append(
            {
                "mim_id": owner,
                "native_primary": row["primary_target"],
                "target_class": target_class,
                "historical_evidence": historical,
                "historical_applied_row_sha256": row["historical_applied_row_sha256"] or None,
                "original_mint_owner_sha256": adopted_sha,
                "current_owner_sha256": current_sha,
                "current_canonical_rows": 0,
                "current_source_binding_granted": False,
            }
        )
    return {
        "cohort": "November stable-ID adoption registry additions",
        "adoption_parent": BASE,
        "adoption": ADOPTION,
        "december": DECEMBER,
        "assembled": ASSEMBLED,
        "historical_intake": INTAKE,
        "registry_sha256_by_commit": {rev: digest(data) for rev, data in inventories.items()},
        "canonical_sha256": digest(canonical),
        "native_historical_installation_sha256": summary["historical_application_sha256"],
        "validated_historical_ledger_sha256": digest(ledger_bytes),
        "total_registry_additions": len(cohort),
        "selected_owners": len(report),
        "breakdown": [
            {"target_class": k[0], "historical_evidence": k[1], "owners": n}
            for k, n in sorted(counts.items())
        ],
        "owners": report,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only-owner")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = check(args.only_owner)
    with tempfile.NamedTemporaryFile(dir=args.output.parent) as stage:
        stage.write((json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode())
        stage.flush()
        os.link(stage.name, args.output)
