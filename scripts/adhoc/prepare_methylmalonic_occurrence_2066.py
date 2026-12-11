"""Prepare and check the MIM:0003369 occurrence proposal for #2066 (2026-12-11).

Inputs are the original BacDive catalog and this checkout's owner and membership
table. Outputs are a one-row catalog projection and a proposed UNKNOWN declaration
in a fresh directory. An identical table copy lets the native validator read them.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

from audit_occurrence_stats import find_issues, record_address  # noqa: E402

from mediaingredientmech.occurrence_coverage import (  # noqa: E402
    content_sha256,
    load_coverage,
    occurrence_view,
)

CATALOG_SHA = "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205"
OWNER_SHA = "6278b3dc496cf0fed27086410e50dee0b1697703a6bb058412fa34940753b149"
TABLE_SHA = "e17d1fe0e4b82e026cdbb08e193e0a425b312f1cfafe1e86e1655111def3308d"
TABLE = "culturemech_recipe_membership.tsv"
WITNESS = "occurrence-evidence/december-2066/assay-catalog-268.json"
PROPOSAL = "occurrence_coverage.proposed-2066.yaml"
MIM_ID = "MIM:0003369"
CHEBI_ID = "CHEBI:30860"
SCANNED_AT = "2026-12-11T15:42:16Z"


def verified_bytes(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Source digest changed: {path.name}")
    return raw


def prepare(catalog, output):
    row = json.loads(verified_bytes(catalog, CATALOG_SHA))["metabolites"][268]
    owner = yaml.safe_load(
        verified_bytes(ROOT / "data/ingredients/mapped/Methylmalonic_acid.yaml", OWNER_SHA)
    )
    if (owner["mim_id"], owner["identifier"], owner["preferred_term"]) != (
        MIM_ID,
        CHEBI_ID,
        "methylmalonic acid",
    ) or (row["name"], row["chebi_id"]) != (owner["preferred_term"], ["30860"]):
        raise ValueError("BacDive and the current MIM material must identify the same acid")
    projection = {
        "source_file": "assay_kits_simple.json",
        "source_sha256": CATALOG_SHA,
        "json_pointer": "/metabolites/268",
        "source_fields": sorted(row),
        "name": row["name"],
        "chebi_id": row["chebi_id"],
    }
    witness = (json.dumps(projection, indent=2, sort_keys=True) + "\n").encode()
    table = verified_bytes(ROOT / "mappings" / TABLE, TABLE_SHA)
    lines = io.StringIO(table.decode())
    header = lines.readline()
    records = csv.DictReader(lines, delimiter="\t")
    if "culturemech_rev=13c710defa " not in header or records.fieldnames != [
        "mim_identifier",
        "recipe_id",
        "occurrences",
    ]:
        raise ValueError("Unexpected membership table revision or columns")
    row_count = 0
    for entry in records:
        if entry["mim_identifier"] in {MIM_ID, CHEBI_ID}:
            raise ValueError("A matching membership needs evaluation")
        row_count += 1

    evidence = [
        {
            "path": WITNESS,
            "sha256": hashlib.sha256(witness).hexdigest(),
            "description": "Identity fields and field names from the pinned BacDive catalog row.",
        },
        {
            "path": TABLE,
            "sha256": TABLE_SHA,
            "description": "Maintained CultureMech recipe membership table.",
        },
    ]
    scopes = [
        (
            "BacDive metabolite catalog, one-row projection",
            CATALOG_SHA,
            1,
            "Position 268 identifies methylmalonic acid. The catalog row has no recipe identifier or complete media-use count.",
        ),
        (
            "CultureMech recipe membership",
            "13c710defa",
            row_count,
            "Scanned mim_identifier for CHEBI:30860 and MIM:0003369 in this table revision.",
        ),
    ]
    sources = [
        {
            "source": name,
            "revision": revision,
            "evidence_path": ev["path"],
            "source_sha256": ev["sha256"],
            "scanned_at": SCANNED_AT,
            "row_count": count,
            "scope": scope,
        }
        for ev, (name, revision, count, scope) in zip(evidence, scopes, strict=True)
    ]
    declaration = {
        "mim_id": MIM_ID,
        "owner_sha256": OWNER_SHA,
        "owner_content_sha256": content_sha256(owner),
        "state": "UNKNOWN",
        "reason_code": "INCOMPLETE_SOURCE_COVERAGE",
        "reason": "BacDive identifies the tested material. The retained recipe table has no row under either current identifier. Complete media use is unknown.",
        "evidence": evidence,
        "source_coverage": sources,
        "observations": [],
    }
    proposal = {
        "contract": "mim-occurrence-coverage-v1",
        "created_at": SCANNED_AT,
        "declarations": [declaration],
    }
    output.mkdir(parents=True, exist_ok=False)
    (output / WITNESS).parent.mkdir(parents=True)
    (output / WITNESS).write_bytes(witness)
    (output / TABLE).write_bytes(table)
    (output / PROPOSAL).write_text(yaml.safe_dump(proposal, sort_keys=False, allow_unicode=True))


def audit(output):
    coverage = load_coverage(output / PROPOSAL, ROOT / "data/ingredients")
    aggregate = ROOT / "data/curated/mapped_ingredients.yaml"
    records = yaml.load(aggregate.read_bytes(), Loader=yaml.CSafeLoader)["ingredients"]
    (owner,) = [record for record in records if record["mim_id"] == MIM_ID]
    view = occurrence_view(owner, coverage=coverage)
    if (view["occurrence_statistics_state"], view["media_count"], view["total_occurrences"]) != (
        "UNKNOWN",
        None,
        None,
    ):
        raise ValueError("Unexpected occurrence state or counts")
    baseline = find_issues(records)
    proposed = find_issues(records, coverage)
    before = len(baseline["missing"])
    baseline["missing"].remove(record_address(owner))
    if baseline != proposed:
        raise ValueError("Native audit changed beyond the single expected missing address")
    print(
        json.dumps(
            {
                "mapped_collection_records": len(records),
                "missing_before": before,
                "missing_after": len(proposed["missing"]),
                "mim_id": MIM_ID,
                "state": view["occurrence_statistics_state"],
                "media_count": view["media_count"],
                "total_occurrences": view["total_occurrences"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New scratch directory")
    args = parser.parse_args()
    prepare(args.catalog, args.output)
    audit(args.output)
