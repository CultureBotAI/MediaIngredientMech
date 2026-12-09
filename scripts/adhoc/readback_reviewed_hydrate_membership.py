"""Reconstruct the complete audited recipe-membership product on M5 for #1245, 2026-12-09.

Inputs are the pinned CultureMech occurrence table and original Git tree, and
the two products of the ordinary MIM membership builder. Output is aggregate only.
"""

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from mediaingredientmech.utils.culturemech_occurrences import (  # noqa: E402
    mim_identifier_for_occurrence,
)
from scripts import build_culturemech_membership as build  # noqa: E402
from scripts import reviewed_recipe_membership as reviewed  # noqa: E402
from scripts.adhoc.verify_successor_hydrate_source_rows import COHORTS, verify  # noqa: E402


def readback(source, culturemech, label=None):
    groups = [label] if label else list(COHORTS)
    verified = verify(source, culturemech, groups, original_digest=True)["labels"]
    scope = reviewed.load_scope(ROOT)
    policy = {entry["source_label"]: entry for entry in scope["checked_groups"]}
    known = build.mim_identifiers(scope)
    expected = Counter()
    baseline = Counter()
    unknown = defaultdict(set)
    group_recipes = defaultdict(set)
    source_counts = Counter()
    with source.open(newline="", encoding="utf-8") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            original, recipe = mim_identifier_for_occurrence(row), row["recipe_id"]
            if original and recipe and original in known:
                baseline[original, recipe] += 1
            name = row["preferred_term"]
            if name in policy:
                source_counts[name] += 1
                group_recipes[name].add(recipe)
                endpoint = policy[name]["endpoint"]
                if endpoint:
                    expected[endpoint, recipe] += 1
            elif original and recipe:
                if original in known:
                    expected[original, recipe] += 1
                else:
                    unknown[original].add(recipe)
    for name in groups:
        reviewed.check(
            verified[name]["source_rows"] == source_counts[name]
            and verified[name]["original_components_sha256"]
            == policy[name]["original_components_sha256"],
            "original source differs from retained decision",
        )
    for path, keys, column, wanted in (
        (build.OUTPUT, ["mim_identifier", "recipe_id"], "occurrences", expected),
        (
            build.UNKNOWN_REPORT,
            ["upstream_identifier"],
            "recipes_it_would_have_contributed",
            {(k,): len(v) for k, v in unknown.items()},
        ),
    ):
        with path.open(newline="", encoding="utf-8") as stream:
            reviewed.check(
                "reviewed_source_receipt_sha256=" + reviewed.RECEIPT_SHA in next(stream),
                "missing source provenance",
            )
            actual = {}
            for row in csv.DictReader(stream, delimiter="\t"):
                key = tuple(row[k] for k in keys)
                reviewed.check(key not in actual, "duplicate native output key")
                actual[key] = int(row[column])
        reviewed.check(
            actual == wanted, "native product differs from full independent reconstruction"
        )
    permanent = {recipe: n for (owner, recipe), n in expected.items() if owner == "MIM:0001680"}
    reviewed.check(
        sum(permanent.values()) == 36
        and not any(
            owner in {"cas:17830-18-1", "kgmicrobe.compound:mgso4_x_6_h2o"} for owner, _ in expected
        ),
        "unexpected magnesium endpoint multiplicity",
    )
    return {
        "input_occurrences_sha256": reviewed.sha(source),
        "source_decision_receipt_sha256": reviewed.RECEIPT_SHA,
        "groups": {
            n: {
                "occurrences": source_counts[n],
                "distinct_recipes": len(group_recipes[n]),
                "endpoint": policy[n]["endpoint"],
                "original_components_sha256": verified[n]["original_components_sha256"],
            }
            for n in groups
        },
        "permanent_endpoint": "MIM:0001680",
        "magnesium_occurrences": sum(permanent.values()),
        "magnesium_distinct_recipes": len(permanent),
        "ordinary_baseline_edges": len(baseline),
        "candidate_edges": len(expected),
        "candidate_occurrences": sum(expected.values()),
        "ordinary_occurrences_removed": sum((baseline - expected).values()),
        "ordinary_occurrences_added": sum((expected - baseline).values()),
        "membership_sha256": reviewed.sha(build.OUTPUT),
        "unknown_ids": len(unknown),
        "unknown_report_sha256": reviewed.sha(build.UNKNOWN_REPORT),
        "release_approval": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("culturemech", type=Path)
    parser.add_argument("--label", choices=COHORTS)
    args = parser.parse_args()
    print(
        json.dumps(
            readback(args.source, args.culturemech, args.label),
            ensure_ascii=False,
            indent=2,
            sort_keys=True,
        )
    )
