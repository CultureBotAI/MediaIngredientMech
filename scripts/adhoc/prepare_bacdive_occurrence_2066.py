# ruff: noqa: E402 -- isolated execution uses the checkout's native MIM source and #2067 helper.
"""Prepare opt-in BacDive material UNKNOWN declarations for MIM #2066, 2026-12-11.

Read the original catalog and material-field TSV, reviewed MIM positions, current
owner bytes and membership table. Retain material identities and coverage limits.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts/adhoc"), str(ROOT / "src"), str(ROOT / "scripts")]
import prepare_methylmalonic_occurrence_2066 as original
from audit_occurrence_stats import find_issues, record_address

from mediaingredientmech.occurrence_coverage import content_sha256, load_coverage, occurrence_view

FIRST = "reports/defined_substrate_intake_20261208/README.md"
SECOND = "reports/reviewed_substrate_intake_20261208"
LEDGER = "reports/successor_sssom_20261208/corrected_new_rows.tsv"
PINS = {
    FIRST: "80b2b875e8f9cf3204053cb60fb4658dc77390ca3fb602ce742044e37047f666",
    SECOND
    + "/dispositions.tsv": "ea8057c2e977484e443bdb01c2ce2f593b029c7f3826ec0383e39ece54ac3b6c",
    SECOND + "/first-42.json": "1e4616d94924d0a77df53c4f5c7a5b23118f2a4321269959078c2acc22c96e99",
    SECOND + "/last-42.json": "3a2ba806cdf5bd51d44430ffd64eef35f84541598a1686eeceb2e183f0a76283",
    LEDGER: "ed6ce4b32520f7b76068a9a58fc780dc29ab24c183c9f740e4776d0a606398ef",
}
SCALAR_SHA = "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969"
OLD_PROPOSAL_SHA = "9e40f29cc6043bd383c1ca711b2cfa27571034cec276ef743617a1421ab8b908"
AGGREGATE_SHA = "8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863"
WITNESS = "occurrence-evidence/december-2066/bacdive-material-identities.json"
PROPOSAL = "occurrence_coverage.proposed-bacdive-2066.yaml"
CANARY = "MIM:0003395"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tsv(raw):
    return csv.DictReader(io.StringIO(raw.decode()), delimiter="\t")


def cohort():
    inputs = {name: original.verified_bytes(ROOT / name, pin) for name, pin in PINS.items()}
    cases = {}
    for owner, label, term, position in re.findall(
        r"^\| (MIM:\d+) \| ([^|]+) \| (CHEBI:\d+) \| BacDive (\d+) \|$",
        inputs[FIRST].decode(),
        re.M,
    ):
        cases[owner] = (
            term,
            {"kind": "bacdive_catalog", "position": int(position), "label": label},
            FIRST,
        )
    require(len(cases) == 13, "First BacDive intake differs")
    decisions = {int(row["ordinal"]): row for row in tsv(inputs[SECOND + "/dispositions.tsv"])}
    for filename in ("first-42.json", "last-42.json"):
        review = SECOND + "/" + filename
        for case in json.loads(inputs[review]):
            row = decisions[case["ordinal"]]
            require(
                (case["chebi_id"], case["decision"]) == (row["chebi_id"], row["review_decision"]),
                "Published intake decisions disagree",
            )
            if case["decision"] == "ADMIT":
                owner = row["mim_id"]
                require(owner not in cases, "Duplicate admitted owner")
                cases[owner] = (row["chebi_id"], case["source"], review)
    ledger = {row["subject_id"]: row for row in tsv(inputs[LEDGER])}
    require(
        len(cases) == 72 and len({value[0] for value in cases.values()}) == 72,
        "Expected 72 distinct BacDive materials",
    )
    return cases, ledger


def source_identity(source, term, catalog, scalars, lines):
    if source["kind"] == "bacdive_catalog":
        position = source["position"]
        row = catalog[position]
        if row.get("name") != source["label"] or row.get("chebi_id") not in (
            [term],
            [term.removeprefix("CHEBI:")],
        ):
            return None
        return {
            "source_file": "assay_kits_simple.json",
            "source_sha256": original.CATALOG_SHA,
            "locator": f"/metabolites/{position}",
            "field_names": sorted(row),
            "name": row["name"],
            "chebi_id": row["chebi_id"],
        }
    require(
        source["kind"] == "scalar" and source["table_sha256"] == SCALAR_SHA,
        "Unexpected source reference",
    )
    number = source["line"]
    row = scalars[number - 2]
    if (row["producer"], row["source_id"], row["label"], row["target_id"]) != (
        "bacdive",
        source["source_id"],
        source["label"],
        term,
    ):
        return None
    return {
        "source_file": "bacdive.tsv",
        "source_sha256": SCALAR_SHA,
        "locator": f"line {number}",
        "field_names": sorted(row),
        "source_id": row["source_id"],
        "label": row["label"],
        "target_id": row["target_id"],
        "source_line_sha256": hashlib.sha256(lines[number - 1]).hexdigest(),
    }


def declaration(owner, term, record, row, identity, evidence_sha, total, scanned_at):
    evidence = [
        {
            "path": WITNESS,
            "sha256": evidence_sha,
            "description": "Original material identifiers, labels, field names, source positions and file digests.",
        },
        {
            "path": original.TABLE,
            "sha256": original.TABLE_SHA,
            "description": "Maintained CultureMech recipe membership table.",
        },
    ]
    scopes = [
        (
            "BacDive material identity",
            identity["source_sha256"],
            1,
            f'Checked {identity["source_file"]} {identity["locator"]} for {term}. This material entry has no recipe identifier or complete media-use counts.',
        ),
        (
            "CultureMech recipe membership",
            "13c710defa",
            total,
            f"Scanned mim_identifier for {term} and {owner} in this table revision.",
        ),
    ]
    return {
        "mim_id": owner,
        "owner_sha256": row["owner_record_sha256"],
        "owner_content_sha256": content_sha256(record),
        "state": "UNKNOWN",
        "reason_code": "INCOMPLETE_SOURCE_COVERAGE",
        "reason": "The source identifies this material. The retained membership table has no entry under either current identifier. Complete media usage is unknown.",
        "evidence": evidence,
        "source_coverage": [
            {
                "source": name,
                "revision": rev,
                "evidence_path": ev["path"],
                "source_sha256": ev["sha256"],
                "scanned_at": scanned_at,
                "row_count": count,
                "scope": scope,
            }
            for ev, (name, rev, count, scope) in zip(evidence, scopes, strict=True)
        ],
        "observations": [],
    }


def prepare(args):
    cases, ledger = cohort()
    catalog = json.loads(original.verified_bytes(args.catalog, original.CATALOG_SHA))["metabolites"]
    raw = original.verified_bytes(args.scalar, SCALAR_SHA)
    scalars, lines = list(tsv(raw)), raw.splitlines(keepends=True)
    require(
        len(scalars) + 1 == len(lines)
        and list(scalars[0]) == ["producer", "role", "source_id", "label", "target_id"],
        "Unexpected provider material table",
    )
    table = original.verified_bytes(ROOT / "mappings" / original.TABLE, original.TABLE_SHA)
    header, body = table.split(b"\n", 1)
    require(b"culturemech_rev=13c710defa " in header, "Wrong membership revision")
    membership = tsv(body)
    require(
        membership.fieldnames == ["mim_identifier", "recipe_id", "occurrences"],
        "Wrong membership columns",
    )
    identifiers = set()
    count = 0
    for entry in membership:
        identifiers.add(entry["mim_identifier"])
        count += 1
    require(count == 201486, "Wrong membership size")
    old = yaml.safe_load(
        original.verified_bytes(ROOT / "mappings" / original.PROPOSAL, OLD_PROPOSAL_SHA)
    )["declarations"]
    require(len(old) == 1 and old[0]["mim_id"] == original.MIM_ID, "Wrong prior proposal")
    selected = [CANARY] if args.canary else sorted(cases)
    held, admitted, material = {}, {}, {}
    for owner in selected:
        term, source, review = cases[owner]
        row = ledger[owner]
        require(
            row["object_id"] == term and row["disposition"] == "SUPPORTED",
            "Identity ledger differs: " + owner,
        )
        record = yaml.safe_load(
            original.verified_bytes(ROOT / row["owner_record"], row["owner_record_sha256"])
        )
        identity = source_identity(source, term, catalog, scalars, lines)
        if identity is None:
            held[owner] = "Original material fields disagree with the reviewed source"
        elif (record["mim_id"], record["identifier"], record["mapping_status"]) != (
            owner,
            term,
            "MAPPED",
        ):
            held[owner] = "Current material identity differs"
        elif "occurrence_statistics" in record or {owner, term} & identifiers:
            held[owner] = "Existing usage statistics or matching membership identifier"
        else:
            material[owner] = {
                "material_id": term,
                "owner_sha256": row["owner_record_sha256"],
                "reviewed_positions": review,
                **identity,
            }
            admitted[owner] = (term, record, row, identity)
    require(admitted, "No eligible materials")
    witness = (
        json.dumps(
            {"material_identities": material, "source_position_review_sha256": PINS},
            ensure_ascii=False,
            sort_keys=True,
            indent=2,
        )
        + "\n"
    ).encode()
    witness_sha = hashlib.sha256(witness).hexdigest()
    items = []
    for owner, (term, record, row, identity) in admitted.items():
        if owner == original.MIM_ID:
            require(
                identity["locator"] == "/metabolites/268"
                and content_sha256(record) == old[0]["owner_content_sha256"],
                "Prior reviewed canary differs from actual source",
            )
            items.append(old[0])
        else:
            items.append(
                declaration(owner, term, record, row, identity, witness_sha, count, args.scanned_at)
            )
    proposal = yaml.safe_dump(
        {
            "contract": "mim-occurrence-coverage-v1",
            "created_at": args.scanned_at,
            "declarations": items,
        },
        sort_keys=False,
        allow_unicode=True,
    ).encode()
    return proposal, witness, admitted, held


def validate_and_save(args):
    proposal, witness, admitted, held = prepare(args)
    # Validate in an isolated directory beside the original table. Hard links keep the native
    # evidence layout without making another recipe or source data product.
    scratch = ROOT / ".temp"
    scratch.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix="bacdive-occurrence-", dir=scratch) as tmp:
        stage = Path(tmp)
        (stage / WITNESS).parent.mkdir(parents=True)
        (stage / WITNESS).write_bytes(witness)
        (stage / PROPOSAL).write_bytes(proposal)
        os.link(ROOT / "mappings" / original.TABLE, stage / original.TABLE)
        os.link(ROOT / "mappings" / original.WITNESS, stage / original.WITNESS)
        coverage = load_coverage(stage / PROPOSAL, ROOT / "data/ingredients")
        aggregate = original.verified_bytes(
            ROOT / "data/curated/mapped_ingredients.yaml", AGGREGATE_SHA
        )
        records = yaml.load(aggregate, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))[
            "ingredients"
        ]
        before, after = find_issues(records), find_issues(records, coverage)
        baseline = len(before["missing"])
        for owner, (_, record, _, _) in admitted.items():
            view = occurrence_view(record, coverage=coverage)
            require(
                (
                    view["occurrence_statistics_state"],
                    view["media_count"],
                    view["total_occurrences"],
                )
                == ("UNKNOWN", None, None),
                "Unexpected usage result: " + owner,
            )
            before["missing"].remove(record_address(record))
        require(before == after, "Audit changed beyond the individually admitted materials")
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / WITNESS).parent.mkdir(parents=True)
    (args.output / WITNESS).write_bytes(witness)
    (args.output / PROPOSAL).write_bytes(proposal)
    print(
        json.dumps(
            {
                "reviewed_materials": len(admitted) + len(held),
                "proposed_unknown": len(admitted),
                "held": held,
                "numeric_observations": 0,
                "membership_rows_scanned": 201486,
                "mapped_collection_records": len(records),
                "missing_before": baseline,
                "missing_with_proposal": len(after["missing"]),
                "proposal_sha256": hashlib.sha256(proposal).hexdigest(),
                "identity_projection_sha256": hashlib.sha256(witness).hexdigest(),
            },
            sort_keys=True,
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--scalar", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--scanned-at", required=True, help="UTC timestamp of the recorded source inspection"
    )
    parser.add_argument(
        "--canary",
        action="store_true",
        help="Check the original material-field identity at line 3941",
    )
    validate_and_save(parser.parse_args())
