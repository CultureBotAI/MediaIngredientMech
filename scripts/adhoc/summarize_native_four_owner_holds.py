"""Summarize the native four-owner restrictions for MIM #1781 (2026-12-09).

Read the original assessed request, frozen ten-owner diagnostic and December
canonical review. Print a type-aware report. All inputs remain read-only.
"""

import argparse
import json
from pathlib import Path

from project_successor_rejected_aliases import (
    REVIEW_SHA,
    SOURCE_SHA,
    canonical,
    checked_bytes,
    require,
    row_sha256,
)
from review_successor_new_rows import indexed
from trial_four_source_corrections import TEN_SHA

from mediaingredientmech.curate.stable_id_adoption import digest

STOCKS = {"MIM:0003275", "MIM:0003279", "MIM:0003288"}
LEVORIN = "MIM:0001521"
REPORT = Path("reports/successor_sssom_20261208")


def string_list(value):
    return isinstance(value, list) and all(isinstance(item, str) and item.strip() for item in value)


def shape(mid, holds):
    if mid == LEVORIN:
        require(string_list(holds), "Levorin restrictions must be an array of statements")
        return {"type": "array", "statement_count": len(holds)}
    sections = {"concept_holds_verbatim", "preserved_limits", "publication_obligation_verbatim"}
    require(isinstance(holds, dict) and set(holds) == sections, "Unexpected stock hold sections")
    concepts = holds["concept_holds_verbatim"]
    require(
        isinstance(concepts, dict)
        and set(concepts) == {"identity_holds", "other_holds"}
        and all(string_list(statements) for statements in concepts.values()),
        "Unexpected stock concept restriction structure",
    )
    for key in ("preserved_limits", "publication_obligation_verbatim"):
        require(isinstance(holds[key], str) and holds[key].strip(), f"Missing stock {key}")
    return {
        "type": "object",
        "sections": {
            "concept_holds_verbatim": {
                key: {"type": "array", "statement_count": len(value)}
                for key, value in concepts.items()
            },
            "preserved_limits": {
                "type": "string",
                "value_sha256": digest(holds["preserved_limits"]),
            },
            "publication_obligation_verbatim": {
                "type": "string",
                "value_sha256": digest(holds["publication_obligation_verbatim"]),
            },
        },
    }


def audit(args):
    ledger = json.loads(checked_bytes(args.evidence, TEN_SHA))
    source = ledger["historical_four_owner_source"]
    request_ref = source["request"]
    request = json.loads(
        checked_bytes(args.historical / request_ref["path"], request_ref["sha256"])
    )
    ops = indexed(request["operations"], "mim_id")
    original = {
        row["mim_id"]: row for row in ledger["rows"] if row["previously_applied_source_operation"]
    }
    require(set(ops) == set(original) == STOCKS | {LEVORIN}, "Four-owner selection differs")

    table = checked_bytes(args.current / "mappings/ingredient_mappings.sssom.tsv", SOURCE_SHA)
    review = json.loads(checked_bytes(args.current / REPORT / "mapping-review.json", REVIEW_SHA))
    require(
        review["source_sha256"] == SOURCE_SHA and len(review["decisions"]) == 9620, "Wrong review"
    )
    current = {mid: [] for mid in ops}
    for pos, (row, vote) in enumerate(
        zip(canonical(table)[1], review["decisions"], strict=True), 1
    ):
        require(
            vote["source_position"] == pos and vote["row_sha256"] == row_sha256(row),
            "Unbound decision",
        )
        mid = row["subject_id"]
        if mid in current:
            require(
                vote["owner_record"] == original[mid]["owner_path"],
                "Current row has different owner",
            )
            current[mid].append(
                {
                    "source_position": pos,
                    "predicate_id": row["predicate_id"],
                    "object_id": row["object_id"],
                    "disposition": vote["disposition"],
                    "row_sha256": vote["row_sha256"],
                }
            )
    require(all(not current[mid] for mid in STOCKS), "A stock now has a current canonical row")
    require(len(current[LEVORIN]) == 1, "Different current Levorin population")
    lev = current[LEVORIN][0]
    require(
        (lev["source_position"], lev["predicate_id"], lev["object_id"], lev["disposition"])
        == (1704, "skos:exactMatch", "mesh:D002174", "WITHHOLD"),
        "Levorin descriptor hold changed",
    )

    results = []
    for mid in [args.only_owner] if args.only_owner else sorted(ops):
        op = ops[mid]
        old = original[mid]["previously_applied_source_operation"]
        require(
            old["input_sha256"] == op["before"]["sha256"]
            and old["proposal_sha256"] == op["proposal"]["sha256"]
            and old["primary_review"] == op["primary"]["sha256"]
            and old["skeptical_review"] == op["skeptic"]["sha256"],
            "Historical source or reviewers differ",
        )
        inherited, residual = op["inherited_holds"], op["residual_holds"]
        require(inherited == residual, "Complete inherited and residual values differ")
        results.append(
            {
                "mim_id": mid,
                "inherited_holds_sha256": digest(inherited),
                "residual_holds_sha256": digest(residual),
                "historical_structure": shape(mid, inherited),
                "current_canonical_decisions": current[mid],
            }
        )
    return {
        "ten_owner_evidence_sha256": TEN_SHA,
        "original_assessed_request": request_ref,
        "current_canonical_sha256": SOURCE_SHA,
        "current_review_sha256": REVIEW_SHA,
        "digest_method": "SHA-256 of UTF-8 JSON, sorted object keys, compact separators, no ASCII escaping",
        "owners": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("historical", "current", "evidence"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--only-owner", choices=sorted(STOCKS | {LEVORIN}))
    print(json.dumps(audit(parser.parse_args()), indent=2, sort_keys=True))
