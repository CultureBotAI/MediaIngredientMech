"""Rejoin the open water positions to both original provider inventories for #1820, 2026-12-09.

Emit source coordinates, counts, evidence fingerprints and supplied-material triage only.
The native coverage and the previous review ledger pin the exact original source population.
"""

import argparse
import hashlib
import json
import os
import tempfile
from collections import Counter
from contextlib import ExitStack
from pathlib import Path

from mediaingredientmech.export import source_coordinates as native
from mediaingredientmech.review_claims import payload_sha256

COVERAGE = "4f34c75a1c8fa92aba53da9778d2d44ba8b16f5c5765d9d3cd8aae7eaebf1f7c"
CONTEXTS = "28d193a5cccd0238fc98f72bf371a8c83737890f6ce048c1b733f4147dc9693e"
SOURCE = "mediadive.ingredient:4"
OWNER = "MIM:0000963"
HELD = "ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a"

# Findings from reading both original views. An unexamined coordinate has no finding.
MATERIAL_ASSESSMENTS = {
    "mediadive.solution:2115#recipe/16": (
        "1bd6318891f386820c3c330843fb42e2dd00af0b402b1788d7cb19a86c2ee9c4",
        "The enclosing description gives the purpose of the medium.",
    ),
    "mediadive.solution:3427#recipe/10": (
        "76b5d869377273453d667f6693e646f0d9b2c0cf56aeeb80ba33eac5d222abc5",
        "The equipment belongs to stock 2243, separately referenced by the parent.",
    ),
    "mediadive.solution:3430#recipe/7": (
        "5b744826af1d26bc89e03250a3364020e62020c8803b0ce7dac091f9a81b1187",
        "The equipment belongs to stock 2243 elsewhere in the enclosing medium.",
    ),
    "mediadive.solution:6325#recipe/5": (
        "10ac136b8838f268ae38589fb6ffd46cb19665c7a5da521ed40b7e1fa182390f",
        "The German description mentions water in subsequent processing of another "
        "listed constituent. Both original rows identify the incoming water without "
        "a treatment or alternate grade. Retain the parent preparation context.",
    ),
    "mediadive.solution:6326#recipe/9": (
        "7c1e47a92870f98e47bd33bbf5aaafc347642feae90891fc93a2bc4fb14f63c6",
        "The enclosing description gives the intended use of the medium.",
    ),
}


def require(value, message):
    if not value:
        raise ValueError(message)


def capture(path, digest):
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == digest, "changed enrolled evidence: " + str(path))
    return raw


def source_scope(flags):
    if flags["attribute"] or flags["condition"]:
        return "ingredient_row_qualifier"
    if flags["parent_steps"] or flags["parent_equipment"]:
        return "parent_solution_steps_or_equipment"
    if flags["medium_description"] or flags["other_solution_steps_or_equipment"]:
        return "other_medium_context"
    return "no_listed_context_fields"


def qualifier_scope(text):
    """Describe each pinned ingredient qualifier without serializing raw preparation records."""
    exact = {
        "MilliQ": "purification_grade",
        "autoclaved": "heat_treated",
        "degassed": "degassed",
        "freshly distilled": "freshly_distilled",
        "for liquid medium": "liquid_medium_use",
        "for solid medium": "solid_medium_use",
    }
    if text.startswith("acidified to pH ") and text.endswith(" with HCl"):
        return "acidified"
    if text.startswith("add up to ") and text.endswith(" ml"):
        return "volume_instruction"
    require(text in exact, "unclassified original water qualifier")
    return exact[text]


def collect(args):
    document = json.loads(capture(args.coverage, COVERAGE))
    original = {
        role: capture(args.originals / (role + ".json"), document["source_inputs"][role]["sha256"])
        for role in ("compounds", "solutions", "media_detailed")
    }
    compound, rebuilt = native.occurrence_inventory(original, 4)
    native_rows = {row["coordinate"]: row for row in document["coverage"]}
    old_contexts = {
        row["coordinate"]: row
        for line in capture(args.ledger, CONTEXTS).splitlines()
        if (row := json.loads(line))
    }
    require(
        compound["compound"] == "Distilled water" and document["source_id"] == SOURCE,
        "different material",
    )
    require(
        len(rebuilt) == len(native_rows) == len(old_contexts) == 3958,
        "incomplete original population",
    )
    require(
        all(all(native_rows[r["coordinate"]][k] == v for k, v in r.items()) for r in rebuilt),
        "different native original row/context",
    )
    require(
        document["final_mapping"]["owner_assertions"]
        == [
            {
                "position": 1078,
                "disposition": "WITHHOLD",
                "object": "CHEBI:15377",
                "predicate": "skos:exactMatch",
                "sha256": HELD,
            }
        ],
        "external hold changed",
    )
    require(set(native_rows) == set(old_contexts), "different prior context inventory")
    selected = [key for key, row in sorted(native_rows.items()) if row["disposition"] == "OPEN"]
    require(len(selected) == 3840, "changed previously reviewed complement")
    if args.only:
        require(args.only in selected, "coordinate already admitted or outside original inventory")
        selected = [args.only]
    solutions, media = (json.loads(original[key]) for key in ("solutions", "media_detailed"))
    groups, flags_count, candidates, direct, kinds = Counter(), Counter(), [], [], Counter()
    equipment_only = []
    for key in selected:
        row, old = native_rows[key], old_contexts[key]
        parent, offset = key.removeprefix("mediadive.solution:").split("#recipe/")
        solution = solutions[parent]
        ingredient = solution["recipe"][int(offset) - 1]
        require(
            row["owner_id"] is None
            and old["row_sha256"] == row["source_row_sha256"] == payload_sha256(ingredient),
            "prior water identity changed",
        )
        require(
            type(ingredient["compound_id"]) is int
            and ingredient["compound_id"] == 4
            and ingredient["compound"] == compound["compound"]
            and ingredient.get("optional") in (False, 0),
            "different catalogue constituent",
        )
        multi = any(
            r.get("compound_id") not in (4, None) or r.get("solution_id") is not None
            for r in solution["recipe"]
        )
        views, has_peer_steps, has_peer_equipment = [], False, False
        descriptions = {}
        same_parent_in_all_views = True
        for medium_id, index in old["medium_copies"]:
            medium = media[medium_id]
            embedded = medium["solutions"][index]
            same_parent_in_all_views &= embedded == solution
            require(
                str(embedded["id"]) == parent
                and embedded["recipe"][int(offset) - 1] == ingredient
                and embedded.get("steps") == solution.get("steps")
                and embedded.get("equipment") == solution.get("equipment")
                and embedded["name"] == solution["name"],
                "different embedded material or parent context",
            )
            for i, peer in enumerate(medium["solutions"]):
                if i != index:
                    has_peer_steps |= bool(peer.get("steps"))
                    has_peer_equipment |= bool(peer.get("equipment"))
            description = (medium["medium"].get("description") or "").strip()
            if description:
                descriptions[medium_id] = hashlib.sha256(description.encode()).hexdigest()
            views.append([medium_id, index, payload_sha256(medium)])
        require(
            len(views) == row["medium_detail_copies"]
            and payload_sha256(
                {
                    "original_solution_sha256": payload_sha256(solution),
                    "medium_copies": sorted(views),
                }
            )
            == row["source_context_sha256"],
            "different complete source views",
        )
        flags = {
            "attribute": bool((ingredient.get("attribute") or "").strip()),
            "condition": bool((ingredient.get("condition") or "").strip()),
            "parent_steps": bool(solution.get("steps")),
            "parent_equipment": bool(solution.get("equipment")),
            "medium_description": bool(descriptions),
            "other_solution_steps_or_equipment": has_peer_steps or has_peer_equipment,
        }
        require(
            flags == old["context_flags"] and source_scope(flags) == old["scope"],
            "different prior scientific triage",
        )
        groups[old["scope"]] += 1
        active = tuple(sorted(k for k, v in flags.items() if v))
        flags_count[active] += 1
        subject = {
            "coordinate": key,
            "source_row_sha256": row["source_row_sha256"],
            "source_context_sha256": row["source_context_sha256"],
            "medium_detail_copies": len(views),
            "parent_contains_other_constituents": multi,
            "complete_embedded_parents_match_standalone": bool(views) and same_parent_in_all_views,
        }
        if flags["attribute"] or flags["condition"]:
            require(
                flags["attribute"] and not flags["condition"],
                "different kind of ingredient qualifier",
            )
            direct.append(
                {
                    **subject,
                    "qualifier_scope": qualifier_scope(ingredient["attribute"]),
                    "original_qualifier_sha256": payload_sha256(
                        {k: ingredient[k] for k in ("attribute", "condition") if k in ingredient}
                    ),
                }
            )
        if active == ("medium_description",):
            candidates.append(
                {
                    **subject,
                    "description_sha256_by_medium": descriptions,
                    "parent_title_sha256": payload_sha256(solution["name"]),
                    "medium_title_sha256_by_medium": {
                        k: payload_sha256(media[k]["medium"]["name"]) for k, _, _ in views
                    },
                }
            )
        if active == ("other_solution_steps_or_equipment",):
            kinds[(has_peer_steps, has_peer_equipment, multi)] += 1
            if not has_peer_steps:
                equipment_only.append(
                    {
                        **subject,
                        "peer_equipment_by_medium": {
                            mid: [
                                {
                                    "original_peer_id": peer["id"],
                                    "equipment_sha256": payload_sha256(peer["equipment"]),
                                    "parent_lists_peer_as_separate_constituent": any(
                                        str(item.get("solution_id")) == str(peer["id"])
                                        for item in solution["recipe"]
                                    ),
                                }
                                for i, peer in enumerate(media[mid]["solutions"])
                                if i != index and peer.get("equipment")
                            ]
                            for mid, index, _ in views
                        },
                    }
                )
    report = {
        "source": SOURCE,
        "reviewed_owner_for_prior_118": OWNER,
        "status": "triage_only",
        "persisted_bindings": 0,
        "held_external_row_sha256": HELD,
        "native_coverage_sha256": COVERAGE,
        "original_scoping_ledger_sha256": CONTEXTS,
        "original_inputs_sha256": {
            key: document["source_inputs"][key]["sha256"] for key in original
        },
        "original_position_population": 3958,
        "open_positions_selected": len(selected),
        "previously_supported": 118,
        "source_scope_counts": dict(groups),
        "active_context_fields": [
            {"fields": list(f), "positions": count} for f, count in sorted(flags_count.items())
        ],
        "other_solution_only": [
            {
                "peer_steps": steps,
                "peer_equipment": equipment,
                "parent_has_other_constituents": multi,
                "positions": count,
            }
            for (steps, equipment, multi), count in sorted(kinds.items())
        ],
        "description_only_candidates": candidates,
        "peer_equipment_only_candidates": equipment_only,
        "directly_qualified_positions": direct,
    }
    candidates = sorted(candidates + equipment_only, key=lambda item: item["coordinate"])
    require(
        {item["coordinate"] for item in candidates}
        == set(MATERIAL_ASSESSMENTS).intersection(selected),
        "structural candidates differ from the individually assessed coordinates",
    )
    for item in candidates:
        digest, interpretation = MATERIAL_ASSESSMENTS[item["coordinate"]]
        require(
            item["source_context_sha256"] == digest
            and item["complete_embedded_parents_match_standalone"]
            and item["parent_contains_other_constituents"],
            "individually assessed constituent context changed",
        )
        item["interpretation_for_incoming_material"] = interpretation
    request = None
    if args.request:
        require(bool(candidates), "selected position is outside the proposed inspection cohort")
        request = {
            "schema_version": 1,
            "capability": native.CAPABILITY,
            "source_id": SOURCE,
            "owner_id": OWNER,
            "sources": document["source_inputs"],
            "selected_coordinates": [item["coordinate"] for item in candidates],
            "remainder": "OPEN",
            "primary": None,
            "skeptic": None,
        }
    return report, request


def save_new_documents(documents):
    """Install complete staged documents at distinct, new paths without replacing old artifacts."""
    destinations = [path.resolve() for path, _ in documents]
    require(len(destinations) == len(set(destinations)), "output paths must be distinct")
    installed = []
    with ExitStack() as temps:
        staged = []
        for path, record in documents:
            path.parent.mkdir(parents=True, exist_ok=True)
            stage = temps.enter_context(tempfile.NamedTemporaryFile(dir=path.parent))
            stage.write((json.dumps(record, indent=2, sort_keys=True) + "\n").encode())
            stage.flush()
            staged.append((Path(stage.name), path))
        try:
            for stage, path in staged:
                os.link(stage, path)
                installed.append((stage, path))
        except BaseException:
            for stage, path in installed:
                try:
                    if os.path.samestat(stage.stat(), path.lstat()):
                        path.unlink()
                except FileNotFoundError:
                    pass
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("coverage", "ledger", "originals", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--only")
    parser.add_argument(
        "--request",
        type=Path,
        help="Write a separate unvoted native inspection request for the selected candidate cohort.",
    )
    args = parser.parse_args()
    report, request = collect(args)
    documents = [(args.output, report)]
    if request is not None:
        documents.append((args.request, request))
    save_new_documents(documents)
