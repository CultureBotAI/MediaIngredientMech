"""Prepare coordinate-scoped MIM owner proposals for KG-Microbe #1988, 2026-12-09.

Read both reviewed source packets and the original solutions. Emit a review
proposal with a permanent MIM owner for each selected constituent occurrence.
"""

import argparse
import json
from pathlib import Path

from check_successor_mediadive_source_proposals import CURRENT, PINS, read_input
from review_distilled_water_source_contexts import (
    HELD_ROW_SHA,
    NAME,
    OWNER,
    SOURCE,
    TARGET,
    check_owner,
)
from review_successor_new_rows import compact, digest, indexed, require

COORDINATES = "28d193a5cccd0238fc98f72bf371a8c83737890f6ce048c1b733f4147dc9693e"
TITLES = "7f0cfe9f4db4683d534bb87612aad1b5669e907d9ce018f391d15caaeb40c548"


def packet(path, expected):
    raw = path.read_bytes()
    require(digest(raw) == expected, "Source evidence differs from the reviewed packet")
    return indexed([json.loads(line) for line in raw.splitlines()], "coordinate")


def proposals(args):
    coordinates = packet(args.ledger, COORDINATES)
    titles = packet(args.titles, TITLES)
    eligible = {
        key for key, row in coordinates.items() if row["scope"] == "no_listed_context_fields"
    }
    require(eligible == titles.keys() and len(eligible) == 118, "Different coordinate cohort")
    require(
        args.coordinate is None or args.coordinate in eligible, "Outside the title-reviewed cohort"
    )
    source = json.loads(read_input(args.solutions, "solutions"))
    owner_sha = check_owner(args.repo)
    result = []
    for key in [args.coordinate] if args.coordinate else sorted(eligible):
        locator, position = key.split("#recipe/")
        solution = source[locator.removeprefix("mediadive.solution:")]
        recipe = solution["recipe"]
        row = recipe[int(position) - 1]
        context = coordinates[key]
        title = titles[key]
        require(
            digest(compact(row).encode()) == context["row_sha256"]
            and row["compound"] == NAME
            and row["compound_id"] == 4,
            "The named water constituent or source row changed",
        )
        require(
            any(
                type(other.get("compound_id")) is int
                and other["compound_id"] > 0
                and other["compound_id"] != 4
                for other in recipe
            ),
            "No other identified constituent in the source solution",
        )
        require(
            solution["name"] == title["original_solution_title"]
            and all(v["solution_title"] == solution["name"] for v in title["medium_views"]),
            "Inconsistent original and embedded solution titles",
        )
        require(
            sorted([v["medium_key"], v["solution_index"]] for v in title["medium_views"])
            == context["medium_copies"],
            "The reviewed medium copies changed",
        )
        result.append(
            {
                "coordinate": key,
                "source_row_sha256": context["row_sha256"],
                "reviewed_titles_sha256": digest(compact(title).encode()),
                "medium_detail_copies": len(context["medium_copies"]),
            }
        )
    return {
        "scope": "listed ingredient occurrences only",
        "status": "PROPOSED",
        "source": SOURCE,
        "material_owner": OWNER,
        "owner_sha256": owner_sha,
        "mim_revision": CURRENT,
        "external_exact_target": TARGET,
        "external_exact_disposition": "WITHHOLD",
        "external_exact_row_sha256": HELD_ROW_SHA,
        "inputs": {"coordinates": COORDINATES, "titles": TITLES, "solutions": PINS["solutions"]},
        "source_bindings_added": 0,
        "occurrences": result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("ledger", "titles", "solutions"):
        parser.add_argument("--" + field, type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument("--coordinate")
    print(json.dumps(proposals(parser.parse_args()), indent=2, sort_keys=True))
