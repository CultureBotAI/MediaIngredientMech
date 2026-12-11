"""Check the Madin and MediaDive usage cases for #2066, 2026-12-11.

Read two ingredient records, a mixture component, the maintained membership table,
and the original material catalog and endpoint census. Write bounded source
projections, an optional coverage file and the native before/after audit to a fresh directory.
"""

import argparse
import csv
import io
import json
from hashlib import sha256
from pathlib import Path

import yaml  # type: ignore[import-untyped]
from prepare_methylmalonic_occurrence_2066 import (
    ROOT,
    TABLE,
    TABLE_SHA,
    content_sha256,
    find_issues,
    load_coverage,
    occurrence_view,
    record_address,
    verified_bytes,
)

MADIN = "38398c131d4b0918103a6c7e63e09ba740f6c1d140127a2a4695d3f169f6c784"
CATALOG = "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb"
CENSUS = "904fec173117196625edfbf1531f5b84a0dc89cac9f6284b227d17e99825518b"
MIXTURE = "66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c"
INTAKE = "2e6a9fa408eb15ebe8c78a633484cc39960ac4a21f9fd5da1fdde6b17548b75d"
OWNERS = {
    "MIM:0003370": (
        "Cyclopentanol",
        "CHEBI:16133",
        "abcc1862101b872bc3b9189ef440df17cc1e22e96663ef1e1d7c69c25c1180f1",
    ),
    "MIM:0003443": (
        "Kinetin",
        "CHEBI:27407",
        "1899f67397d68dddf3031aac363548d02362172a54972986d09a5d67eb0b9f91",
    ),
}
SID = "mediadive.ingredient:2437"
PROPOSAL = "occurrence_coverage.proposed-madin-mediadive-2066.yaml"
INDIVIDUAL = ROOT / "data/ingredients/mapped"


def rows(data):
    return csv.DictReader(io.StringIO(data.decode()), delimiter="\t")


def sources(owner, args):
    if owner == "MIM:0003370":
        vocabulary = list(rows(verified_bytes(args.madin, MADIN)))
        row = vocabulary[9]  # File line 11, including the header.
        if row != {
            "producer": "Madin et al.",
            "role": "carbon_source",
            "source_id": "CHEBI:16133",
            "label": "cyclopentanol",
            "target_id": "CHEBI:16133",
        }:
            raise ValueError("The Madin material row changed")
        mixture = yaml.safe_load(verified_bytes(INDIVIDUAL / "CyclopentanolCO2.yaml", MIXTURE))
        if mixture["mim_id"] != "MIM:0000794" or not any(
            c.get("component_id") == "CHEBI:16133" and c.get("reference_scope") == "MIM_CATALOG"
            for c in mixture["components"]
        ):
            raise ValueError("The reviewed mixture component changed")
        return (
            {
                "material_table_sha256": MADIN,
                "line": 11,
                "material_row": row,
                "mixture_mim_id": mixture["mim_id"],
                "mixture_owner_sha256": MIXTURE,
                "component_id": "CHEBI:16133",
                "component_reference_scope": "MIM_CATALOG",
            },
            "Madin material vocabulary",
            MADIN,
            "INCOMPLETE_SOURCE_COVERAGE",
            "The Madin row identifies the pure chemical. A separate MIM mixture lists it as a component. Neither establishes the pure chemical's complete media-use counts.",
        )

    entry = json.loads(verified_bytes(args.catalog, CATALOG))["data"][1240]
    census = list(rows(verified_bytes(args.census, CENSUS)))
    (case,) = [r for r in census if r["source_id"] == SID]
    intake_path = ROOT / "reports/mediadive_owner_intake_20261208/native-readback.json"
    intake = json.loads(verified_bytes(intake_path, INTAKE))["owners"][SID]
    if (entry["id"], entry["name"], entry["PubChem"], entry["ChEBI"]) != (
        2437,
        "Kinetin",
        3830,
        None,
    ):
        raise ValueError("The MediaDive identity projection changed")
    if (case["occurrences"], case["ordinary_candidate_endpoints"], case["candidate_route"]) != (
        "1",
        "CHEBI:27407",
        "external",
    ) or (intake["mim_id"], intake["owner_sha256"], intake["source_binding_decision"]) != (
        owner,
        OWNERS[owner][2],
        None,
    ):
        raise ValueError("The recorded source occurrence, endpoint or intake binding changed")
    return (
        {
            "catalog_sha256": CATALOG,
            "json_pointer": "/data/1240",
            "catalog_fields": sorted(entry),
            "id": entry["id"],
            "name": entry["name"],
            "pubchem": entry["PubChem"],
            "catalog_chebi": entry["ChEBI"],
            "census_sha256": CENSUS,
            "source_id": SID,
            "reported_provider_occurrences": int(case["occurrences"]),
            "ordinary_endpoint": case["ordinary_candidate_endpoints"],
            "intake_receipt_sha256": INTAKE,
            "source_binding_at_intake": intake["source_binding_decision"],
        },
        "MediaDive ingredient and KG-Microbe source census",
        CENSUS,
        "SOURCE_REVIEW_PENDING",
        "The pinned KG-Microbe census reports one occurrence under the provider key for kinetin. Its external endpoint is CHEBI:27407. The MIM intake receipt leaves the provider binding undecided. A reviewed owner-specific quantity and complete media-use coverage are pending.",
    )


def run(args):
    table = verified_bytes(ROOT / "mappings" / TABLE, TABLE_SHA)
    membership = list(rows(table.split(b"\n", 1)[1]))
    keys = {entry["mim_identifier"] for entry in membership}
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / TABLE).write_bytes(table)
    chosen = [args.only] if args.only else list(OWNERS)
    declarations = []
    for owner in chosen:
        name, identifier, owner_sha = OWNERS[owner]
        record = yaml.safe_load(verified_bytes(INDIVIDUAL / (name + ".yaml"), owner_sha))
        tested = [owner, identifier] + ([SID] if owner == "MIM:0003443" else [])
        if (record["mim_id"], record["identifier"]) != (owner, identifier) or keys.intersection(
            tested
        ):
            raise ValueError(f"Review the current owner and material keys for {owner}")
        witness, source, revision, code, reason = sources(owner, args)
        path = f"occurrence-evidence/madin-mediadive-2066/{owner[4:]}.json"
        raw = (json.dumps(witness, indent=2, sort_keys=True) + "\n").encode()
        (args.output / path).parent.mkdir(parents=True, exist_ok=True)
        (args.output / path).write_bytes(raw)
        evidence, scopes = [], []
        for label, rev, file, digest, count, scope in [
            (
                source,
                revision,
                path,
                sha256(raw).hexdigest(),
                1,
                f"One selected material. {reason}",
            ),
            (
                "CultureMech recipe membership",
                "13c710defa",
                TABLE,
                TABLE_SHA,
                len(membership),
                "Scanned the material column for " + ", ".join(tested) + " in this table.",
            ),
        ]:
            evidence.append({"path": file, "sha256": digest, "description": label})
            scopes.append(
                {
                    "source": label,
                    "revision": rev,
                    "evidence_path": file,
                    "source_sha256": digest,
                    "scanned_at": args.scanned_at,
                    "row_count": count,
                    "scope": scope,
                }
            )
        declarations.append(
            {
                "mim_id": owner,
                "owner_sha256": owner_sha,
                "owner_content_sha256": content_sha256(record),
                "state": "UNKNOWN",
                "reason_code": code,
                "reason": reason,
                "evidence": evidence,
                "source_coverage": scopes,
                "observations": [],
            }
        )
    proposal = args.output / PROPOSAL
    proposal.write_text(
        yaml.safe_dump(
            {
                "contract": "mim-occurrence-coverage-v1",
                "created_at": args.scanned_at,
                "declarations": declarations,
            },
            sort_keys=False,
        )
    )
    coverage = load_coverage(proposal, ROOT / "data/ingredients")
    aggregate = ROOT / "data/curated/mapped_ingredients.yaml"
    records = yaml.load(aggregate.read_bytes(), Loader=yaml.CSafeLoader)["ingredients"]
    before, after = find_issues(records), find_issues(records, coverage)
    total = len(before["missing"])
    for owner in chosen:
        (record,) = [r for r in records if r["mim_id"] == owner]
        view = occurrence_view(record, coverage=coverage)
        if (
            view["occurrence_statistics_state"],
            view["media_count"],
            view["total_occurrences"],
        ) != ("UNKNOWN", None, None):
            raise ValueError(f"Unexpected native counts for {owner}")
        before["missing"].remove(record_address(record))
    if before != after:
        raise ValueError("Unexpected change elsewhere in the native audit")
    print(
        json.dumps(
            {
                "mim_ids": chosen,
                "records": len(records),
                "missing_before": total,
                "missing_after": len(after["missing"]),
                "proposal_sha256": coverage.sha256,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("madin", "catalog", "census", "output"):
        parser.add_argument("--" + flag, type=Path, required=True)
    parser.add_argument(
        "--scanned-at", required=True, help="UTC timestamp of the original source scan"
    )
    parser.add_argument("--only", choices=OWNERS, help="Run one owner through the same native path")
    run(parser.parse_args())
