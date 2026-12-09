"""Review MediaDive distilled-water source contexts for KG-Microbe #1988, 2026-12-09.

Read the original provider data, two finalized MediaDive graphs and the December MIM
review. Emit aggregate counts or a reproducible coordinate ledger of evidence pointers.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import yaml
from check_successor_mediadive_source_proposals import (
    CURRENT,
    PINS,
    graph_occurrences,
    positions,
    read_input,
    target_assertions,
)
from review_successor_new_rows import compact, digest, git, require

SOURCE = "mediadive.ingredient:4"
OWNER = "MIM:0000963"
NAME = "Distilled water"
TARGET = "CHEBI:15377"
COMPOUNDS_SHA = "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729"
HELD_ROW_SHA = "ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a"


def check_owner(repo):
    exact, owners = target_assertions(repo)
    matches = [vote for subject, vote in exact[TARGET] if subject == OWNER]
    require(len(matches) == 1, "The water assertion changed")
    vote = matches[0]
    require(
        (vote["source_position"], vote["row_sha256"], vote["disposition"])
        == (1078, HELD_ROW_SHA, "WITHHOLD"),
        "The reviewed exact mapping hold changed",
    )
    path = vote["owner_record"]
    raw = git(repo, "show", CURRENT + ":" + path)
    record = yaml.safe_load(raw)
    require(
        digest(raw) == owners[path]
        and record["mim_id"] == OWNER
        and record["preferred_term"] == NAME,
        "The reviewed material owner changed",
    )
    return digest(raw)


def medium_contexts(details, selected):
    contexts = defaultdict(list)
    for medium_key, entry in details.items():
        original_solutions = entry.get("solutions", [])
        for index, solution in enumerate(original_solutions):
            matched = [key for key, _ in positions(solution) if key in selected]
            if not matched:
                continue
            medium = entry["medium"]
            peer_instructions = any(
                peer.get("steps") or peer.get("equipment")
                for other, peer in enumerate(original_solutions)
                if other != index
            )
            flags = {
                "parent_equipment": bool(solution.get("equipment")),
                "medium_description": bool((medium.get("description") or "").strip()),
                "other_solution_steps_or_equipment": peer_instructions,
            }
            for key in matched:
                contexts[key].append((medium_key, index, flags))
    return contexts


def review(args):
    catalogue_raw = args.compounds.read_bytes()
    require(digest(catalogue_raw) == COMPOUNDS_SHA, "Different ingredient dictionary")
    catalogue = json.loads(catalogue_raw)["4"]
    require(
        (catalogue["compound_id"], catalogue["compound"]) == (4, NAME),
        "Different original ingredient",
    )
    owner_sha = check_owner(args.repo)
    original, steps, copies, endpoints = graph_occurrences(args, {4})
    require(
        len(original) == 3958
        and sum(copies.values()) == 6779
        and endpoints[4] == {SOURCE: len(original)},
        "Different water population or endpoint",
    )
    require(args.coordinate is None or args.coordinate in original, "Unknown source coordinate")
    selected = [args.coordinate] if args.coordinate else sorted(original)
    details = json.loads(read_input(args.detail, "detail"))
    detail_contexts = medium_contexts(details, set(selected))
    solutions = json.loads(read_input(args.solutions, "solutions")) if args.titles else {}
    titles = []
    scopes, flags_count, lines = Counter(), Counter(), []
    for key in selected:
        row = original[key]
        require(
            row["compound"] == NAME and row["optional"] == 0,
            "Different source material or optionality",
        )
        contexts = detail_contexts[key]
        require(len(contexts) == copies[key], "Missing medium detail context")
        flags = {f: any(c[f] for _, _, c in contexts) for f in contexts[0][2]}
        flags.update(
            attribute=bool((row.get("attribute") or "").strip()),
            condition=bool((row.get("condition") or "").strip()),
            parent_steps=bool(steps[key]),
        )
        if flags["attribute"] or flags["condition"]:
            scope = "ingredient_row_qualifier"
        elif flags["parent_steps"] or flags["parent_equipment"]:
            scope = "parent_solution_steps_or_equipment"
        elif flags["medium_description"] or flags["other_solution_steps_or_equipment"]:
            scope = "other_medium_context"
        else:
            scope = "no_listed_context_fields"
            if args.titles:
                solution_id = key.split("#")[0].removeprefix("mediadive.solution:")
                titles.append(
                    compact(
                        {
                            "coordinate": key,
                            "original_solution_title": solutions[solution_id]["name"],
                            "medium_views": [
                                {
                                    "medium_key": medium,
                                    "solution_index": index,
                                    "medium_title": details[medium]["medium"]["name"],
                                    "solution_title": details[medium]["solutions"][index]["name"],
                                }
                                for medium, index, _ in sorted(contexts, key=lambda c: (c[0], c[1]))
                            ],
                        }
                    )
                    + "\n"
                )
        scopes[scope] += 1
        flags_count.update(name for name, present in flags.items() if present)
        # The file hashes and array positions recover the complete native texts,
        # including titles, quantities and any other solution in each medium.
        lines.append(
            compact(
                {
                    "coordinate": key,
                    "row_sha256": digest(compact(row).encode()),
                    "medium_copies": sorted((m, i) for m, i, _ in contexts),
                    "context_flags": flags,
                    "scope": scope,
                }
            )
            + "\n"
        )
    ledger = "".join(lines)
    summary = {
        "release_mim_revision": CURRENT,
        "source": SOURCE,
        "candidate_mim_id": OWNER,
        "owner_sha256": owner_sha,
        "held_exact_target": TARGET,
        "held_row_sha256": HELD_ROW_SHA,
        "source_bindings_added": 0,
        "inputs": {
            "compounds": COMPOUNDS_SHA,
            **{k: PINS[k] for k in ("solutions", "detail", "edges", "selected_edges", "review")},
        },
        "coordinate": args.coordinate,
        "positions": len(selected),
        "medium_detail_copies": sum(copies[k] for k in selected),
        "mutually_exclusive_contexts": dict(sorted(scopes.items())),
        "overlapping_source_fields": dict(sorted(flags_count.items())),
        "coordinate_evidence_jsonl_sha256": digest(ledger.encode()),
    }
    if args.titles:
        require(titles, "No selected coordinate qualifies for the title review")
        return "".join(titles)
    return ledger if args.ledger else json.dumps(summary, sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[2])
    for name in ("compounds", "solutions", "detail", "edges", "selected-edges"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--coordinate", help="Inspect one original solution/recipe position")
    products = parser.add_mutually_exclusive_group()
    products.add_argument("--ledger", action="store_true", help="Emit JSONL with source locators")
    products.add_argument(
        "--titles",
        action="store_true",
        help="Emit original titles for curator review of the lowest-context group",
    )
    print(review(parser.parse_args()), end="")
