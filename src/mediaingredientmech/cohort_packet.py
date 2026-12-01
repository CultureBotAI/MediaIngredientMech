"""Lossless preparatory cohort packets. Never a native source/release approval.

One parameterized runner consumes already selected, audited CM v3 or KG v2 payloads.
It does not select cases, extract original archives, infer chemistry or invoke
a native exporter. See docs/cohort-packets.md for the trust boundary.
"""

from __future__ import annotations

import argparse
import csv
import importlib.metadata
import io
import json
import os
import platform
import re
import subprocess
import sys
import types
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]  # Native intake uses the same locked safe loader.

from mediaingredientmech.ingredient_bundle_contract import (
    canonical_json,
    content_sha256,
    read_json,
)
from mediaingredientmech.intake.culturemech import (
    UniqueOwnerLoader,
    fingerprint,
    output_preflight,
    require,
)

SCHEMA = "mim-preparatory-cohort/v2"
PRIVATE_JSON_DOMAIN = "mim-preparatory-unicode-escape-json/v1"
NATIVE_JSON_DOMAIN = "ingredient_bundle_contract.canonical_json"
CONTRACT = "culturemech-v3-selected/v1"
KG_CONTRACT = "kg-selected-owner-payload-v2"
KG_INPUTS = {"roster", "selected", "result", "extraction_inputs"}
WRITER_SHA256 = "2a7233a6144e4d0eb1df1fdd35d21139b51e8bae78cc5caaf238728b113efdf9"
INPUTS = {
    "roster",
    "cases",
    "occurrences",
    "recipes",
    "owners",
    "decisions",
    "routes",
    "historical_bindings",
}
BINDING_FIELDS = set("""
case_id payload_sha256 source_label change_action change_stage descriptor_role
positive_occurrences context_only_mentions held_source_mentions held_fields_json
owner_record owner_record_sha256 mim_identifier canonical_row_sha256 disposition
review_reason review_evidence evidence_key
""".split())
GATES = {
    "scientific_approval": False,
    "source_approval": False,
    "native_operation": False,
    "native_R": None,
    "native_after_payload_sha256": None,
    "native_transition_entry_sha256": None,
}
COUNTS = {
    "cases",
    "descriptors",
    "occurrences",
    "recipes",
    "owner_pairs",
    "historical_decisions",
    "routes",
    "positive",
    "context_only",
    "held",
}


def closed(value, keys, label):
    require(type(value) is dict and set(value) == set(keys), f"{label}: fields differ")


def same(left, right):
    """JSON type-sensitive equality: false, zero and null are distinct."""
    return private_json(left) == private_json(right)


def digest(value):
    return content_sha256(canonical_json(value))


def private_strings(value, *, decode=False):
    """Reversible private string domain, including individual surrogate code points.

    Native UTF-8 canonical/source hashes are deliberately not changed. Ordinary
    ensure_ascii JSON alone merges a surrogate pair and a non-BMP scalar on read.
    This domain escapes every string's backslashes before JSON serialization.
    """
    if type(value) is str:
        return (
            value.encode("ascii").decode("unicode_escape")
            if decode
            else value.encode("unicode_escape").decode("ascii")
        )
    if type(value) is list:
        return [private_strings(v, decode=decode) for v in value]
    if type(value) is dict:
        result = {}
        for key, item in value.items():
            require(type(key) is str, "Private JSON object keys must be strings")
            new_key = private_strings(key, decode=decode)
            require(new_key not in result, "Private JSON key collision")
            result[new_key] = private_strings(item, decode=decode)
        return result
    require(value is None or type(value) in (bool, int, float), "Non-JSON private value")
    return value


def private_json(value):
    return json.dumps(
        private_strings(value),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("ascii")


def read_private_json(raw):
    value = private_strings(read_json(raw), decode=True)
    require(private_json(value) == raw.removesuffix(b"\n"), "Noncanonical private JSON")
    return value


def private_digest(value):
    return content_sha256(PRIVATE_JSON_DOMAIN.encode() + b"\0" + private_json(value))


def text(value, label):
    require(type(value) is str and bool(value.strip()), f"{label}: empty/nontext")


def integer(value, label, minimum=0):
    require(type(value) is int and value >= minimum, f"{label}: invalid integer")


def reference(ref):
    closed(ref, {"path", "sha256", "bytes"}, "content reference")
    p = Path(ref["path"])
    require(
        p.is_absolute() and str(p) == ref["path"] and ".." not in p.parts,
        "Reference must be a canonical absolute path",
    )
    require(
        type(ref["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", ref["sha256"]),
        "Invalid content digest",
    )
    integer(ref["bytes"], "reference bytes")
    return p


def read_ref(ref):
    path = reference(ref)
    require(not any(p.is_symlink() for p in (path, *path.parents)), "Symlink input path")
    require(fingerprint(path) == {k: ref[k] for k in ("sha256", "bytes")}, "Input differs")
    raw = path.read_bytes()
    require(
        len(raw) == ref["bytes"] and content_sha256(raw) == ref["sha256"],
        "Input changed during capture",
    )
    return raw


def pointer(value, tokens):
    ancestors = []
    for token in tokens:
        if type(value) is dict:
            ancestors.append(value)
            value = value[token]
        elif type(value) is list:
            require(
                type(token) is str and re.fullmatch("0|[1-9][0-9]*", token),
                "Invalid array coordinate",
            )
            value = value[int(token)]
        else:
            raise ValueError("Descriptor path traverses a scalar")
    return value, ancestors


def tokens(path):
    require(type(path) is str and path.startswith("/"), "Expected JSON pointer")
    require(re.search(r"~(?![01])", path) is None, "Malformed JSON pointer escape")
    return [p.replace("~1", "/").replace("~0", "~") for p in path[1:].split("/")]


def unique(rows, key, label):
    result = {}
    for row in rows:
        k = key(row)
        require(k not in result, f"Duplicate {label}")
        result[k] = row
    return result


def yaml_value(raw):
    value = yaml.load(raw, Loader=UniqueOwnerLoader)
    require(type(value) is dict, "Expected complete YAML object")
    return value


def typed(value):
    """Preserve YAML scalar types for comparison; original raw bytes are retained."""
    if isinstance(value, dict):
        return ["dict", [[typed(k), typed(v)] for k, v in value.items()]]
    if isinstance(value, list):
        return ["list", [typed(v) for v in value]]
    return [type(value).__name__, str(value)]


def owner_payloads(owners):
    result = {}
    for item in owners:
        pid = item["pair_id"]
        require(pid not in result, "Duplicate owner pair")
        before: list[dict[str, Any]] = []
        after: list[dict[str, Any]] = []
        for side, target in (("before", before), ("after", after)):
            raw = item[side + "_raw_utf8"].encode("utf-8")
            ref = item["complete_delta"][side]
            require(
                len(raw) == ref["bytes"] and content_sha256(raw) == ref["sha256"],
                "Owner raw bytes differ",
            )
            target.append(yaml_value(raw))
        old, new = before[0], after[0]
        changed = [
            k
            for k in sorted(old.keys() | new.keys())
            if (k in old) != (k in new) or typed(old.get(k)) != typed(new.get(k))
        ]
        require(
            set(changed) <= {"curation_history", "mim_id", "legacy_identifiers"},
            "Selected owner contract excludes substantive owner edits",
        )
        history = old.get("curation_history", [])
        require(
            type(history) is list and type(new.get("curation_history", [])) is list,
            "Invalid history",
        )
        require(
            typed(history) == typed(new.get("curation_history", [])[: len(history)]),
            "Original owner history changed",
        )
        result[pid] = {"before": old, "after": new, "raw": item, "changed_fields": changed}
    return result


def assemble_selected(data, positions, expected):
    """Pure, lossless joins. This verifies selected bytes, not the original archive."""
    closed(data, INPUTS, "selected input roles")
    require(
        type(positions) is list and positions and len(set(positions)) == len(positions),
        "Positions must be unique/nonempty",
    )
    for p in positions:
        integer(p, "source position", 1)
    closed(expected, COUNTS, "expected counts")
    for count in expected.values():
        integer(count, "expected count")
    roster, cases = data["roster"], data["cases"]
    require(same([r["source_position"] for r in roster], positions), "Frozen positions differ")
    require(len(cases) == len(roster), "Case/roster count differs")
    owners = owner_payloads(data["owners"])
    recipes = data["recipes"]
    parsed = {}
    for path, item in recipes.items():
        raw = item["raw_utf8"].encode("utf-8")
        require(
            len(raw) == item["bytes"] and content_sha256(raw) == item["sha256"],
            "Recipe raw bytes differ",
        )
        parsed[path] = yaml_value(raw)
    rows = unique(
        data["occurrences"]["rows"],
        lambda x: (x["row"]["case_id"], x["row"]["source_product"], x["row"]["source_row"]),
        "occurrence coordinate",
    )
    used, used_recipes, used_pairs = set(), set(), set()
    contexts, case_records = [], []
    counts = Counter(positive=0, context_only=0, held=0)
    historical = data["historical_bindings"]
    require(historical["scope"] == "exact_historical_binding_rows_only", "Wrong historical domain")
    for key in (
        "current_R",
        "current_owner_selected",
        "native_after_payload_sha256",
        "native_transition_entry_sha256",
    ):
        require(historical[key] is None, "Historical input invents current native claims")
    for key in ("science_approval", "source_approval"):
        require(historical[key] is False, "Historical approval cannot transfer")
    bindings = unique(historical["rows"], lambda x: x["source_position"], "historical position")
    require(set(bindings) == set(positions), "Historical scope differs")
    decision_groups: dict[int, list[dict[str, Any]]] = {p: [] for p in positions}
    for item in data["decisions"]:
        require(item["approval_inherited"] is False, "Inherited scientific approval")
        require(item["source_position"] in decision_groups, "Foreign historical decision")
        decision_groups[item["source_position"]].append(item)
    route_owners = {(x["owner"]["path"], x["owner"]["sha256"]) for x in data["routes"]}
    required_routes = set()
    for r, case in zip(roster, cases, strict=True):
        position, cid = r["source_position"], case["case_id"]
        require(
            cid == r["original_case_id"] and digest(case) == r["accepted_case_sha256"],
            "Complete accepted case differs",
        )
        pairs = r["eligible_same_path_pairs"]
        require(len(pairs) == 1, "Owner ambiguity is unresolved")
        pair = owners[pairs[0]["pair_id"]]
        used_pairs.add(pairs[0]["pair_id"])
        link = pairs[0]["historical_current_reference"]
        oldref, newref = (pair["raw"]["complete_delta"][k] for k in ("before", "after"))
        require(
            link["historical_owner_sha256"] == oldref["sha256"]
            and link["current_owner"]["sha256"] == newref["sha256"],
            "Owner reference hash differs",
        )
        require(
            case["candidate"]["owner_record"] == link["historical_owner_path"]
            and case["candidate"]["owner_record_sha256"] == oldref["sha256"],
            "Accepted owner differs",
        )
        required_routes.add((link["current_owner"]["path"], newref["sha256"]))
        b = bindings[position]
        row = b["binding_row"]
        closed(row, BINDING_FIELDS, "historical 18-string row")
        require(all(type(v) is str for v in row.values()), "Historical cells must stay strings")
        require(
            b["case_id"] == cid == row["case_id"] and b["source_id"] == r["source_id"],
            "Historical identity differs",
        )
        require(
            row["payload_sha256"] == digest(case)
            and row["owner_record"] == link["historical_owner_path"]
            and row["owner_record_sha256"] == oldref["sha256"],
            "Historical row owner/payload differs",
        )
        require(
            b["binding_row_sha256"] == digest(row)
            and b["canonical_json_utf8"].encode() == canonical_json(row),
            "Historical full-row digest differs",
        )
        require(
            b["partition"] == row["disposition"] in {"SUPPORTED", "WITHHOLD"},
            "Historical partition differs",
        )
        decisions = decision_groups[position]
        require(decisions, "Missing whole historical decisions")
        for d in decisions:
            whole = d["complete_original_decision"]
            require(
                whole["case_id"] == cid and whole["row_sha256"] == digest(case),
                "Whole historical decision joins differ",
            )
        lane = Counter(positive=0, context_only=0, held=0)
        descriptor_hashes, change_hashes, held_hashes = set(), set(), set()
        for mention in case["source_mentions"]:
            integer(mention["row"], "source row", 1)
            coordinate = (cid, mention["product"], str(mention["row"]))
            require(coordinate not in used and coordinate in rows, "Missing/repeated occurrence")
            used.add(coordinate)
            occurrence = rows[coordinate]
            source_row = occurrence["row"]
            require(
                all(type(v) is str for v in source_row.values()),
                "Occurrence cells must remain strings",
            )
            removed = {"source_product", "source_row", "case_id"}
            if mention["product"] != "variant_ingredient_holds.tsv":
                removed.add("counts_as_presence")
            native_row = {k: v for k, v in source_row.items() if k not in removed}
            # Intake hashes the original row before appending attribution fields.
            # A held row already contains counts_as_presence in its native payload.
            require(
                digest(native_row) == occurrence["original_row_sha256"] == mention["row_sha256"],
                "Native original row digest differs",
            )
            path = "data/normalized_yaml/" + mention["source_path"]
            recipe = parsed[path]
            used_recipes.add(path)
            require(
                recipe["id"] == mention["recipe_id"] == source_row["recipe_id"],
                "Recipe identity differs",
            )
            loc = (
                tokens(mention["descriptor_path"])
                if mention.get("descriptor_path")
                else mention["component_field"].split("/") + [mention["component_index"]]
            )
            component, ancestors = pointer(recipe, loc)
            held = mention["product"] == "variant_ingredient_holds.tsv"
            field = "held_payloads" if held else "descriptors"
            require(
                digest(component) in case[field]
                and same(component, case[field][digest(component)]),
                "Complete descriptor/held payload differs",
            )
            if held:
                held_hashes.add(digest(component))
                require(
                    same(component, read_json(source_row["mention_json"].encode())),
                    "Held mention source projection differs",
                )
                require(source_row["review_status"] == "WITHHELD", "Held assertion was promoted")
                lane["held"] += 1
            else:
                descriptor_hashes.add(digest(component))
                require(
                    same(component, read_json(source_row["ingredient_json"].encode())),
                    "Source ingredient differs",
                )
                require(
                    source_row["counts_as_presence"] in {"true", "false"},
                    "Unknown presence inventory value",
                )
                lane[
                    "positive" if source_row["counts_as_presence"] == "true" else "context_only"
                ] += 1
            if source_row.get("change_json"):
                change = read_json(source_row["change_json"].encode())
                h = digest(change)
                require(
                    h in case["change_payloads"] and same(change, case["change_payloads"][h]),
                    "Complete change payload differs",
                )
                require(
                    any(same(change, a) for a in ancestors),
                    "Change is not the complete enclosing source object",
                )
                change_hashes.add(h)
            contexts.append(
                {
                    "source_position": position,
                    "case_id": cid,
                    "mention": mention,
                    "full_occurrence": occurrence,
                    "complete_component": component,
                    "complete_enclosing_components": ancestors[1:],
                    "recipe_path": path,
                    "recipe_sha256": recipes[path]["sha256"],
                }
            )
        require(
            descriptor_hashes == set(case["descriptors"])
            and change_hashes == set(case["change_payloads"])
            and held_hashes == set(case.get("held_payloads", {})),
            "Unused/missing descriptor/change/held payload",
        )
        for name, countkey, rosterkey in (
            ("positive", "positive_occurrences", "positive_inventory"),
            ("context_only", "context_only_mentions", "context_only"),
            ("held", "held_source_mentions", "held"),
        ):
            integer(case[countkey], countkey)
            require(
                lane[name] == case[countkey] == r["expected_lanes"][rosterkey]
                and row[countkey] == str(lane[name]),
                "Lane count differs",
            )
        require(sum(lane.values()) == r["occurrence_count"], "Occurrence count differs")
        counts.update(lane)
        case_records.append(
            {
                "source_position": position,
                "case_id": cid,
                "source_id": r["source_id"],
                "lanes": dict(lane),
                "case_sha256": digest(case),
                "case_digest_domain": NATIVE_JSON_DOMAIN,
                "historical_row_sha256": digest(row),
                "historical_decision_sha256": [
                    digest(d["complete_original_decision"]) for d in decisions
                ],
                "owner_pair": pairs[0]["pair_id"],
                "current_owner_sha256": newref["sha256"],
            }
        )
    require(
        used == set(rows) and used_recipes == set(recipes) and used_pairs == set(owners),
        "Unused or missing selected payload",
    )
    require(required_routes == route_owners, "Current owner route coverage differs")
    actual = dict(
        counts,
        cases=len(cases),
        descriptors=sum(len(c["descriptors"]) for c in cases),
        occurrences=len(contexts),
        recipes=len(recipes),
        owner_pairs=len(owners),
        historical_decisions=len(data["decisions"]),
        routes=len(data["routes"]),
    )
    require(same(actual, expected), "Observed conservation counts differ")
    return {
        "cases": case_records,
        "counts": actual,
        "contexts": contexts,
        "owner_changes": {k: v["changed_fields"] for k, v in owners.items()},
    }


def assemble_kg(data, positions, expected):
    """Adapter for audited KG owner-payload v2; not a native R inspection.

    All provider cases, raw node/occurrence cells, decisions, origins and
    conflicting owner candidates stay in the packet. KG rows do not acquire
    CM positive/context lane semantics.
    """
    closed(data, KG_INPUTS, "KG selected input roles")
    closed(
        expected,
        {
            "cases",
            "occurrences",
            "provider_cases",
            "historical_decisions",
            "origin_proposals",
            "owner_pairs",
            "owner_candidate_links",
        },
        "KG counts",
    )
    for value in expected.values():
        integer(value, "KG expected count")
    require(
        type(positions) is list and positions and len(set(positions)) == len(positions),
        "KG positions must be unique",
    )
    for value in positions:
        integer(value, "KG position", 1)
    selected, roster, result = data["selected"], data["roster"], data["result"]
    require(
        type(result["owner_payload_schema_version"]) is int
        and result["owner_payload_schema_version"] == 2
        and result["native_call"] is False
        and result["scientific_assessment"] is False
        and result["current_owner_selection"] is None
        and result["state"].startswith("COMPLETE_")
        and result["state"].endswith("_PREPARATION_EXTRACTION_ONLY"),
        "KG input is not the reviewed factual extraction contract",
    )
    require(
        same([x["source_position"] for x in selected], positions)
        and same([r["source_position"] for r in roster], positions)
        and same(result["source_positions"], positions),
        "KG frozen source order differs",
    )
    require(len({x["source_id"] for x in selected}) == len(selected), "KG source ID repeated")
    pairs: dict[str, Any] = {}
    cases, contexts = [], []
    coordinates = set()
    counts = Counter(
        cases=len(selected),
        occurrences=0,
        provider_cases=0,
        historical_decisions=0,
        origin_proposals=0,
        owner_candidate_links=0,
    )
    for source, r in zip(selected, roster, strict=True):
        node, sid = source["complete_source_node"], source["source_id"]
        require(
            type(node) is dict and all(type(v) is str for v in node.values()),
            "KG node cells must remain strings",
        )
        require(
            node["source_id"] == sid == r["source_id"]
            and digest(node) == r["source_row_canonical_sha256"],
            "KG full source node differs",
        )
        require(
            source["current_owner_selection"] is None
            and r["current_R"] is None
            and r["current_owner_selection"] is None,
            "KG current owner/R invented",
        )
        occurrences = source["occurrences"]
        require(
            len(occurrences) == r["occurrence_count"]
            and digest([x["combined_position"] for x in occurrences])
            == r["native_occurrence_positions_sha256"],
            "KG occurrence coverage differs",
        )
        for occurrence in occurrences:
            row, join = occurrence["whole_row"], occurrence["position_join"]
            for value in (
                join["native_position"],
                join["original_position"],
                occurrence["combined_position"],
                occurrence["original_kg_position"],
            ):
                integer(value, "KG occurrence position", 1)
            require(
                type(row) is dict and all(type(v) is str for v in row.values()),
                "KG occurrence cells must remain strings",
            )
            require(
                row["source_id"] == sid
                and same(read_json(row["context_json"].encode()), occurrence["context"]),
                "KG context differs",
            )
            require(
                join["kind"] == "occurrences"
                and join["native_position"] == occurrence["combined_position"]
                and join["original_position"] == occurrence["original_kg_position"],
                "KG original/combined position join differs",
            )
            coordinate = (join["original_table"], join["original_position"])
            require(coordinate not in coordinates, "Repeated KG occurrence coordinate")
            coordinates.add(coordinate)
            require(
                any(x["sha256"] == join["original_sha256"] for x in data["extraction_inputs"]),
                "KG occurrence table attribution missing",
            )
            contexts.append(
                {
                    "source_position": source["source_position"],
                    "source_id": sid,
                    "complete_occurrence": occurrence,
                }
            )
        candidates = source["owner_candidates"]
        require(
            same([x["reference"] for x in candidates], r["historical_owner_candidates"]),
            "KG candidate reference multiplicity differs",
        )
        local_pairs = {}
        for i, candidate in enumerate(candidates):
            require(
                type(candidate["candidate_index"]) is int and candidate["candidate_index"] == i,
                "KG candidate order differs",
            )
            pair, reference = candidate["owner_pair"], candidate["reference"]
            require(reference["selected_current_owner"] is False, "KG candidate claimed selected")
            for key, side in (("historical", "before"), ("current", "after")):
                ref = candidate[key + "_owner_ref"]
                raw = candidate[key + "_owner_raw"].encode()
                require(
                    content_sha256(raw) == ref["sha256"] == pair[side]["sha256"]
                    and len(raw) == ref["bytes"]
                    and ref["path"] == pair[side]["path"],
                    "KG complete owner bytes differ",
                )
            require(
                pair["before"]["sha256"] == reference["historical_owner_sha256"]
                and pair["after"]["sha256"] == reference["current_owner"]["sha256"]
                and pair["historical_owner_path"] == reference["historical_owner_path"],
                "KG owner candidate attribution differs",
            )
            item = {
                "pair_id": pair["pair_id"],
                "complete_delta": pair,
                "before_raw_utf8": candidate["historical_owner_raw"],
                "after_raw_utf8": candidate["current_owner_raw"],
            }
            require(
                pair["pair_id"] not in pairs or same(pairs[pair["pair_id"]], item),
                "Conflicting KG owner pair bytes",
            )
            pairs[pair["pair_id"]] = item
            local_pairs[pair["pair_id"]] = candidate
        singular = next(iter(local_pairs.values())) if len(local_pairs) == 1 else None
        for key in (
            "owner_pair",
            "historical_owner_raw",
            "current_owner_raw",
            "historical_owner_ref",
            "current_owner_ref",
        ):
            require(
                same(source[key], singular[key] if singular else None),
                "KG conflicting/absent owner was collapsed",
            )
        require(
            same(
                [x["reference"] for x in source["original_provider_cases"]],
                r["historical_KG_provider_context"],
            ),
            "KG provider references differ",
        )
        for item in source["original_provider_cases"]:
            require(
                item["payload"]["case_id"] == item["reference"]["case_id"]
                and item["reference"]["current_source_approval"] is False,
                "KG original provider case differs or inherits support",
            )
        require(
            same(
                [x["reference"] for x in source["original_decisions"]],
                r["original_case_obligations"],
            ),
            "KG historical obligation coverage differs",
        )
        for item in source["original_decisions"]:
            require(
                item["payload"]["case_id"] == item["reference"]["case_id"]
                and item["payload"]["case_input_sha256"] == item["reference"]["original_sha256"],
                "KG whole historical decision differs",
            )
        require(
            [x["origin_id"] for x in source["original_origins"]]
            == r["original_origin_obligations"],
            "KG original origin coverage differs",
        )
        counts.update(
            occurrences=len(occurrences),
            provider_cases=len(source["original_provider_cases"]),
            historical_decisions=len(source["original_decisions"]),
            origin_proposals=len(source["original_origins"]),
            owner_candidate_links=len(candidates),
        )
        cases.append(
            {
                "source_position": source["source_position"],
                "source_id": sid,
                "case_id": sid,
                "case_sha256": private_digest(source),
                "case_digest_domain": PRIVATE_JSON_DOMAIN,
                "lanes": None,
                "observations": len(occurrences),
                "current_owner_sha256": (
                    singular["current_owner_ref"]["sha256"] if singular else None
                ),
                "owner_candidates": list(local_pairs),
                "historical_decision_sha256": [
                    digest(x["payload"]) for x in source["original_decisions"]
                ],
                "historical_origin_sha256": [digest(x) for x in source["original_origins"]],
            }
        )
    counts["owner_pairs"] = len(pairs)
    require(same(dict(counts), expected), "KG exact conservation counts differ")
    for field, count in (
        ("occurrences", "occurrences"),
        ("provider_cases", "provider_cases"),
        ("original_decisions", "historical_decisions"),
        ("origin_proposals", "origin_proposals"),
        ("owner_pairs", "owner_pairs"),
        ("owner_candidate_links", "owner_candidate_links"),
    ):
        require(
            type(result[field]) is int and result[field] == counts[count],
            "KG actual extraction result count differs",
        )
    return (
        {
            "cases": cases,
            "counts": dict(counts),
            "contexts": contexts,
            "historical_binding_domain": "KG original provider cases, decisions and origins; no CM row invented",
        },
        owner_payloads(list(pairs.values())),
    )


def select_authorities(spec, read, target_ids):
    """Complete configured captured documents; no network or semantic matching."""
    closed(spec, {"declarations", "documents", "tables"}, "authority scope")
    selected = []
    covered: set[str] = set()
    for group in spec["declarations"]:
        closed(group, {"source", "ids"}, "declaration selection")
        ids = group["ids"]
        require(type(ids) is list and len(ids) == len(set(ids)), "Duplicate authority IDs")
        facts = read_json(read(group["source"]))
        require(not covered.intersection(ids), "Authority ID selected twice")
        selected.append(
            {"source": group["source"], "declarations": {key: facts[key] for key in ids}}
        )
        covered.update(ids)
    documents = []
    for entry in spec["documents"]:
        closed(entry, {"source", "target_ids"}, "complete authority document")
        require(not covered.intersection(entry["target_ids"]), "Duplicate authority target")
        covered.update(entry["target_ids"])
        documents.append({"source": entry["source"], "raw_utf8": read(entry["source"]).decode()})
    require(covered == target_ids, "Missing/extra authority target coverage")
    tables = []
    for entry in spec["tables"]:
        closed(entry, {"source", "columns", "pattern"}, "source table selection")
        reader = csv.DictReader(
            io.StringIO(read(entry["source"]).decode(), newline=""), strict=True
        )
        fields = reader.fieldnames
        require(
            fields and len(fields) == len(set(fields)) and set(entry["columns"]) <= set(fields),
            "Invalid authority CSV header",
        )
        pattern = re.compile(entry["pattern"], re.I)
        rows = []
        for n, row in enumerate(reader, 2):
            require(None not in row and None not in row.values(), "Malformed authority CSV")
            if pattern.search(" ".join(row[k] for k in entry["columns"])):
                rows.append({"record_ordinal_1based": n, "complete_row": row})
        tables.append(
            {"source": entry["source"], "selection": entry, "header": fields, "rows": rows}
        )
    return {
        "declarations": selected,
        "documents": documents,
        "tables": tables,
        "scope": "Captured statements only; source/material identity requires separate review.",
    }


def git_bytes(root, *args):
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", root, *args],
        capture_output=True,
        timeout=30,
        check=True,
    )
    return result.stdout


def check_git(spec):
    closed(spec, {"root", "head", "index", "stage_sha256", "status", "installed"}, "Git state")
    require(
        git_bytes(spec["root"], "rev-parse", "HEAD").decode().strip() == spec["head"],
        "HEAD changed",
    )
    require(
        git_bytes(spec["root"], "status", "--porcelain=v1", "--untracked-files=no").decode()
        == spec["status"],
        "Tracked state changed",
    )
    require(
        content_sha256(git_bytes(spec["root"], "ls-files", "--stage", "-z"))
        == spec["stage_sha256"],
        "Stage inventory changed",
    )
    index_path = Path(git_bytes(spec["root"], "rev-parse", "--git-path", "index").decode().strip())
    if not index_path.is_absolute():
        index_path = Path(spec["root"]) / index_path
    require(index_path.absolute() == Path(spec["index"]["path"]), "Git index path differs")
    read_ref(spec["index"])
    installed = spec["installed"]
    if spec["status"]:
        closed(installed, {"files", "application", "beforeimages"}, "Installed candidate context")
        require(
            spec["status"]
            == " M mappings/ingredient_mappings.sssom.tsv\n M mappings/suppressed_aliases.tsv\n",
            "Only the reviewed two-file installed state is permitted",
        )
        require(
            set(installed["files"])
            == {
                "mappings/ingredient_mappings.sssom.tsv",
                "mappings/suppressed_aliases.tsv",
                "mappings/stable_sssom_generation.json",
                "mappings/stable_sssom_publication.json",
            },
            "Installed four-file context incomplete",
        )
        application = read_json(read_ref(installed["application"]))
        require(
            type(application["schema_version"]) is int
            and application["schema_version"] == 1
            and application["capability"] == "reviewed-stable-sssom-publication-v1"
            and application["state"] == "COMPLETE"
            and application["scientific_approval_added"] is False
            and application["recovery_required"] is False,
            "Invalid installed application",
        )
        require(
            application["outputs"]
            == {path: ref["sha256"] for path, ref in installed["files"].items()},
            "Application/installed output hashes differ",
        )
        require(
            set(installed["beforeimages"])
            == set(installed["files"])
            == set(application["beforeimages"]),
            "Application beforeimage coverage differs",
        )
        for path, ref in installed["files"].items():
            require(Path(ref["path"]) == Path(spec["root"]) / path, "Installed path differs")
            read_ref(ref)
        for path, ref in installed["beforeimages"].items():
            original = application["beforeimages"][path]
            if original is None:
                require(ref is None, "Absent historical file acquired an invented beforeimage")
            else:
                require(
                    type(ref) is dict
                    and ref["sha256"] == original["sha256"]
                    and Path(ref["path"]) == Path(spec["root"]) / original["path"],
                    "Beforeimage path/hash differs",
                )
                read_ref(ref)
    else:
        require(installed is None, "Clean state must not claim installed transition")


def load_writer(ref):
    require(ref["sha256"] == WRITER_SHA256, "Unreviewed private writer")
    raw = read_ref(ref)
    module = types.ModuleType("reviewed_cohort_evidence_writer")
    exec(compile(raw, ref["path"], "exec"), module.__dict__)
    return module


def check_runtime_links(spec, writer):
    """Metadata-only runtime tail; no physical executable or package reads."""
    for ref in spec["links"]:
        closed(ref, {"path", "state", "ancestors", "link_text"}, "Runtime link")
        p = Path(ref["path"])
        require(
            p.is_symlink()
            and os.readlink(p) == ref["link_text"]
            and writer.state(p.lstat()) == ref["state"],
            "Runtime link changed",
        )
        for parent in ref["ancestors"]:
            require(
                writer.identity(Path(parent["path"]).lstat()) == parent["identity"],
                "Runtime link ancestry changed",
            )
    require(
        Path(sys.executable).resolve() == Path(spec["physical"]["path"]),
        "Runtime physical target changed",
    )


def check_runtime(spec, writer):
    closed(spec, {"literal_argv0", "physical", "links", "version", "packages"}, "Runtime")
    require(
        sys.executable == spec["literal_argv0"] and platform.python_version() == spec["version"],
        "Runtime invocation/version differs",
    )
    check_runtime_links(spec, writer)
    read_ref(spec["physical"])
    require(
        {k: importlib.metadata.version(k) for k in spec["packages"]} == spec["packages"],
        "Runtime dependencies changed",
    )
    check_runtime_links(spec, writer)


def all_content_refs(manifest):
    refs = list(manifest["inputs"].values()) + manifest["provenance"] + manifest["code"]
    a = manifest["authority"]
    refs += [x["source"] for key in ("declarations", "documents", "tables") for x in a[key]]
    refs += manifest["current_owners"]
    return refs


@contextmanager
def bound_inputs(manifest_path, manifest_sha256, *, capture=True):
    """Reuse the reviewed held-source implementation, without a new wrapper layer.

    Full reads are explicit. Other inherited source/cache references are checked
    for exact state only and are never handed to the output writer for hashing.
    """
    manifest_ref = {
        "path": str(manifest_path.absolute()),
        "sha256": manifest_sha256,
        "bytes": manifest_path.stat().st_size,
    }
    raw = read_ref(manifest_ref)
    manifest = read_json(raw)
    closed(
        manifest,
        {
            "schema",
            "contract",
            "cohort_id",
            "positions",
            "expected",
            "inputs",
            "authority",
            "provenance",
            "current_owners",
            "code",
            "freshness",
            "output",
            "output_parent",
        },
        "cohort manifest",
    )
    require(
        manifest["schema"] == SCHEMA and manifest["contract"] in {CONTRACT, KG_CONTRACT},
        "Unsupported preparatory contract",
    )
    text(manifest["cohort_id"], "cohort ID")
    closed(
        manifest["inputs"], INPUTS if manifest["contract"] == CONTRACT else KG_INPUTS, "input roles"
    )
    f = manifest["freshness"]
    closed(f, {"writer", "git", "runtime", "metadata"}, "freshness contract")
    writer = load_writer(f["writer"])
    refs = all_content_refs(manifest) + [f["writer"]]
    metadata = unique(f["metadata"], lambda r: r["path"], "metadata path")
    for ref in metadata.values():
        closed(ref, {"path", "sha256", "state", "ancestors"}, "retained metadata reference")
        require(
            type(ref["sha256"]) is str and re.fullmatch("[0-9a-f]{64}", ref["sha256"]),
            "Malformed retained content attribution",
        )
    context_refs = [f["git"]["index"], f["runtime"]["physical"]]
    if f["git"]["installed"] is not None:
        installed = f["git"]["installed"]
        context_refs += [installed["application"], *installed["files"].values()]
        context_refs += [r for r in installed["beforeimages"].values() if r is not None]
    for ref in refs + context_refs:
        reference(ref)
        require(
            ref["path"] in metadata
            and metadata[ref["path"]]["sha256"] == ref["sha256"]
            and metadata[ref["path"]]["state"][4] == ref["bytes"],
            "Full-read content reference lacks its exact held-state binding",
        )
    # The command-pinned manifest is held through the final metadata tail.
    require(manifest_ref["path"] not in metadata, "Manifest cannot bind itself")
    metadata[manifest_ref["path"]] = {
        "path": manifest_ref["path"],
        "sha256": manifest_ref["sha256"],
        "state": writer.state(manifest_path.lstat()),
        "ancestors": [
            {"path": str(p), "identity": writer.identity(p.lstat())}
            for p in reversed(manifest_path.parents)
        ],
    }
    closed(manifest["output_parent"], {"path", "identity", "ancestors"}, "Output parent")
    require(manifest["output_parent"]["identity"][2] == 0o40700, "Output parent must be private")
    require(
        Path(manifest["output"]).parent == Path(manifest["output_parent"]["path"]),
        "Output parent binding differs",
    )
    tree = writer.HeldPaths(list(metadata.values()), output_parent=manifest["output_parent"])
    held = {}
    try:
        for path, ref in metadata.items():
            held[path] = writer.Source(tree, ref)

        def state_guard():
            check_runtime_links(f["runtime"], writer)
            tree.check_dirs()
            for source in held.values():
                source.check()
            tree.check_dirs()

        def guard():
            check_git(f["git"])
            check_runtime(f["runtime"], writer)
            # The manifest is an external root of trust, never self-referenced.
            read_ref(manifest_ref)
            state_guard()

        guard()
        captured = {}
        for ref in refs:
            if capture and ref["path"] not in captured:
                captured[ref["path"]] = held[ref["path"]].read(retain=True)
        code_paths = {r["path"] for r in manifest["code"]}
        loaded = {
            str(Path(str(m.__file__)).absolute())
            for name, m in sys.modules.copy().items()
            if name.startswith("mediaingredientmech") and getattr(m, "__file__", None)
        }
        require(loaded <= code_paths, "Manifest omits loaded native implementation")
        yield manifest, raw, captured, guard, state_guard, writer, refs + [manifest_ref]
    finally:
        for source in held.values():
            source.close()
        tree.close()


def verify_outputs(directory, expected):
    require(set(os.listdir(directory)) == set(expected), "Output membership changed")
    for name, raw in expected.items():
        path = directory / name
        require(
            path.is_file() and not path.is_symlink() and path.read_bytes() == raw,
            "Final output/command digest changed",
        )
    require(set(os.listdir(directory)) == set(expected), "Output membership changed during read")


def publish(output, objects, command, writer, guard, state_guard, output_parent):
    """Held-parent creation and metadata-only final tail; issues #1566/#1334."""
    payloads: dict[str, bytes] = {}
    inventory = {}
    for role, raw in objects.items():
        name = content_sha256(raw) + ".blob"
        require(name not in payloads or payloads[name] == raw, "Digest collision")
        payloads[name] = raw
        inventory[role] = {"path": name, "sha256": content_sha256(raw), "bytes": len(raw)}
    manifest = {
        "schema": "mim-cohort-packet-manifest/v2",
        "objects": inventory,
        "private_object_encoding": {
            role: PRIVATE_JSON_DOMAIN
            for role in objects
            if role in {"conservation", "authority", "comparison"}
        },
        **GATES,
    }
    payloads["COMMAND.json"] = canonical_json(command) + b"\n"
    manifest["command_sha256"] = content_sha256(payloads["COMMAND.json"])
    payloads["MANIFEST.json"] = canonical_json(manifest) + b"\n"
    closed(output_parent, {"path", "identity", "ancestors"}, "Output parent")
    require(output_parent["identity"][2] == 0o40700, "Output parent must be private")
    require(output.parent == Path(output_parent["path"]), "Output parent binding differs")
    writer.leaf_name(output.name)
    parent_tree = writer.HeldPaths([], output_parent=output_parent)
    sink = None
    try:
        guard()
        parent_tree.check_dirs()
        parentfd = parent_tree.fds[output.parent]
        os.mkdir(output.name, mode=0o700, dir_fd=parentfd)
        child = os.stat(output.name, dir_fd=parentfd, follow_symlinks=False)
        require(child.st_mode == 0o40700, "Fresh output child must be private directory")
        parent = {
            "path": str(output),
            "identity": writer.identity(child),
            "ancestors": [
                *output_parent["ancestors"],
                {"path": str(output.parent), "identity": output_parent["identity"]},
            ],
        }
        sink = writer.EvidenceWriter(parent, list(payloads), [])
        # Bind and hold the new child before the external fsync boundary (#1566).
        os.fsync(parentfd)
        parent_tree.check_dirs()
        sink.tree.check_dirs()
        require(not os.listdir(sink.tree.fds[output]), "Fresh output child is not empty")
        for name, raw in payloads.items():
            sink.write(name, raw)
        sink.finish()
        guard()
        sink.check()
        verify_outputs(output, payloads)
        verify_outputs(output, payloads)
        # No payload read, external command or writer.finish follows this tail.
        state_guard()
        for completed in sink.outputs.values():
            completed.check_state()
        sink.tree.check_dirs()
        parent_tree.check_dirs()
        require(
            set(os.listdir(sink.tree.fds[output])) == set(payloads),
            "Final output membership changed",
        )
    finally:
        if sink is not None:
            sink.close()  # Close only; __exit__ would perform further long reads.
        parent_tree.close()
    return {
        "manifest_sha256": content_sha256(payloads["MANIFEST.json"]),
        "output": str(output),
        "status": "PREPARATORY_PACKET_ONLY",
        **GATES,
    }


def run(manifest_path, manifest_sha256):
    with bound_inputs(manifest_path, manifest_sha256) as bound:
        manifest, raw, captured, guard, state_guard, writer, refs = bound
        output = Path(manifest["output"])
        require(
            output.is_absolute() and str(output) == manifest["output"] and ".." not in output.parts,
            "Canonical absolute output required",
        )
        source_root = Path(manifest["freshness"]["git"]["root"])
        output_preflight(output, [reference(r) for r in refs] + [source_root])
        data = {k: read_json(captured[r["path"]]) for k, r in manifest["inputs"].items()}
        if manifest["contract"] == CONTRACT:
            assembled = assemble_selected(data, manifest["positions"], manifest["expected"])
            owners = owner_payloads(data["owners"])
        else:
            assembled, owners = assemble_kg(data, manifest["positions"], manifest["expected"])
            for role, key in (("selected", "selected"), ("extraction_inputs", "inputs")):
                original = data["result"]["outputs"][key]
                require(
                    all(
                        original[k] == manifest["inputs"][role][k]
                        for k in ("path", "sha256", "bytes")
                    ),
                    "KG actual selected-output lineage differs",
                )
        current = {r["path"]: captured[r["path"]] for r in manifest["current_owners"]}
        require(
            set(current) == {x["raw"]["complete_delta"]["after"]["path"] for x in owners.values()},
            "Current owner path coverage differs",
        )
        for owner in owners.values():
            require(
                current[owner["raw"]["complete_delta"]["after"]["path"]]
                == owner["raw"]["after_raw_utf8"].encode(),
                "Current owner bytes differ",
            )
        target_ids = {
            x["after"].get("ontology_mapping", {}).get("ontology_id", x["after"]["identifier"])
            for x in owners.values()
        }
        authority = select_authorities(
            manifest["authority"], lambda r: captured[r["path"]], target_ids
        )
        objects = {k: captured[r["path"]] for k, r in manifest["inputs"].items()}
        objects.update(
            {
                "cohort": raw,
                "conservation": private_json(assembled) + b"\n",
                "authority": private_json(authority) + b"\n",
            }
        )
        # Complete captured source documents and provenance remain byte-exact objects.
        for ref in manifest["provenance"]:
            objects["provenance:" + ref["sha256"]] = captured[ref["path"]]
        command = {
            "argv": list(sys.orig_argv),
            "cwd": str(Path.cwd()),
            "cohort_manifest_path": str(manifest_path.absolute()),
            "cohort_manifest_sha256": manifest_sha256,
            **GATES,
        }
        return publish(
            output, objects, command, writer, guard, state_guard, manifest["output_parent"]
        )


def packet_objects(ref):
    raw = read_ref(ref)
    packet = read_json(raw)
    closed(
        packet,
        {"schema", "objects", "command_sha256", "private_object_encoding", *GATES},
        "packet manifest",
    )
    require(
        packet["schema"] == "mim-cohort-packet-manifest/v2"
        and same(
            packet["private_object_encoding"],
            {
                role: PRIVATE_JSON_DOMAIN
                for role in packet["objects"]
                if role in {"conservation", "authority", "comparison"}
            },
        )
        and all(same(packet[k], v) for k, v in GATES.items()),
        "Packet claims approval",
    )
    parent = Path(ref["path"]).parent
    objects, refs = {}, [ref]
    for role, item in packet["objects"].items():
        closed(item, {"path", "sha256", "bytes"}, "packet object")
        require(item["path"] == item["sha256"] + ".blob", "Object is not content-addressed")
        source = dict(item, path=str(parent / item["path"]))
        objects[role] = read_ref(source)
        refs.append(source)
    command = parent / "COMMAND.json"
    command_ref = {
        "path": str(command),
        "sha256": packet["command_sha256"],
        "bytes": command.stat().st_size,
    }
    read_ref(command_ref)
    refs.append(command_ref)
    require(
        set(os.listdir(parent))
        == {"MANIFEST.json", "COMMAND.json"} | {x["path"] for x in packet["objects"].values()},
        "Packet namespace differs",
    )
    return objects, refs


def run_pair(packet_ref, primary_ref, skeptic_ref, output):
    objects, packet_refs = packet_objects(packet_ref)
    conservation = read_private_json(objects["conservation"])
    # Original manifest remains the authority for fresh original input checks.
    command = read_json(read_ref(packet_refs[-1]))
    original_manifest = Path(command["cohort_manifest_path"])
    with bound_inputs(original_manifest, command["cohort_manifest_sha256"], capture=False) as bound:
        manifest, raw, captured, guard, state_guard, writer, refs = bound
        require(raw == objects["cohort"], "Packet cohort manifest differs")
        primary_raw, skeptic_raw = read_ref(primary_ref), read_ref(skeptic_ref)
        primary, skeptic = read_json(primary_raw), read_json(skeptic_raw)
        paired = pair_decisions(packet_ref["sha256"], conservation["cases"], primary, skeptic)
        paired["primary_file"] = primary_ref
        paired["skeptic_file"] = skeptic_ref
        output_preflight(
            output,
            [Path(packet_ref["path"]).parent, reference(primary_ref), reference(skeptic_ref)]
            + [reference(r) for r in refs]
            + [Path(manifest["freshness"]["git"]["root"])],
        )

        extra_refs = []
        for ref in {r["path"]: r for r in packet_refs + [primary_ref, skeptic_ref]}.values():
            path = Path(ref["path"])
            extra_refs.append(
                {
                    "path": ref["path"],
                    "sha256": ref["sha256"],
                    "state": writer.state(path.lstat()),
                    "ancestors": [
                        {"path": str(p), "identity": writer.identity(p.lstat())}
                        for p in reversed(path.parents)
                    ],
                }
            )
        extra_tree = writer.HeldPaths(extra_refs)
        extra_sources = []
        try:
            for ref in extra_refs:
                extra_sources.append(writer.Source(extra_tree, ref))

            def pair_state_guard():
                state_guard()
                for source in extra_sources:
                    source.check()
                extra_tree.check_dirs()

            def final_guard():
                guard()
                for ref in packet_refs + [primary_ref, skeptic_ref]:
                    read_ref(ref)
                pair_state_guard()

            return publish(
                output,
                {
                    "primary": primary_raw,
                    "skeptic": skeptic_raw,
                    "comparison": private_json(paired) + b"\n",
                    "packet_manifest": read_ref(packet_ref),
                },
                {
                    "argv": list(sys.orig_argv),
                    "cwd": str(Path.cwd()),
                    "packet_sha256": packet_ref["sha256"],
                    **GATES,
                },
                writer,
                final_guard,
                pair_state_guard,
                manifest["output_parent"],
            )
        finally:
            for source in extra_sources:
                source.close()
            extra_tree.close()


def pair_decisions(packet_digest, cases, primary, skeptic):
    """Pair immutable preparatory decisions; never produce native support."""
    allowed = {"LIMITED_PREPARATION", "WITHHOLD", "CONTEXT_ONLY"}
    for document in (primary, skeptic):
        closed(
            document,
            {
                "schema",
                "packet_sha256",
                "reviewer",
                "role",
                "opposing_reasons_read_before_freeze",
                "decisions",
            },
            "frozen decisions",
        )
        require(
            document["schema"] == "mim-cohort-decisions/v2"
            and document["packet_sha256"] == packet_digest,
            "Review packet differs",
        )
        require(
            document["opposing_reasons_read_before_freeze"] is False,
            "Independent freeze attestation missing",
        )
        text(document["reviewer"], "reviewer identity")
    require(
        primary["role"] == "primary"
        and skeptic["role"] == "skeptic"
        and primary["reviewer"] != skeptic["reviewer"],
        "Reviewer separation differs",
    )
    by_case = []
    for document in (primary, skeptic):
        d = unique(document["decisions"], lambda x: x["case_id"], "review decision")
        require(set(d) == {c["case_id"] for c in cases}, "Review coverage incomplete")
        for c in cases:
            item = d[c["case_id"]]
            closed(
                item,
                {
                    "case_id",
                    "case_sha256",
                    "case_digest_domain",
                    "owner_sha256",
                    "disposition",
                    "reason",
                    "scope",
                    "limits",
                    "evidence",
                },
                "whole-case decision",
            )
            require(
                item["case_sha256"] == c["case_sha256"]
                and item["case_digest_domain"] == c["case_digest_domain"]
                and item["owner_sha256"] == c["current_owner_sha256"],
                "Review scope differs",
            )
            require(item["disposition"] in allowed, "Unknown preparation disposition")
            text(item["reason"], "whole-source rationale")
            text(item["scope"], "precise source/form preparation scope")
            require(
                type(item["limits"]) is list and type(item["evidence"]) is list and item["limits"],
                "Explicit scope limits required",
            )
            if item["disposition"] == "LIMITED_PREPARATION":
                require(item["evidence"], "Preparation requires substantive evidence locators")
                require(c["current_owner_sha256"] is not None, "Unresolved owner candidates")
                require(
                    c["lanes"] is None or (c["lanes"]["positive"] > 0 and c["lanes"]["held"] == 0),
                    "Context/held assertion cannot become positive preparation",
                )
            if item["disposition"] == "CONTEXT_ONLY":
                require(
                    c["lanes"] is not None
                    and c["lanes"]["positive"] == 0
                    and c["lanes"]["held"] == 0,
                    "Context disposition conflicts with source lanes",
                )
        by_case.append(d)
    pairs = []
    for c in cases:
        a, b = (d[c["case_id"]] for d in by_case)
        agrees = (a["disposition"], a["scope"]) == (b["disposition"], b["scope"])
        disposition = a["disposition"] if agrees else "WITHHOLD"
        pairs.append(
            {
                "case_id": c["case_id"],
                "disposition": disposition,
                "disagreement": not agrees,
                "primary": a,
                "skeptic": b,
            }
        )
    return {
        "schema": "mim-paired-preparation/v2",
        "packet_sha256": packet_digest,
        "primary_private_sha256": private_digest(primary),
        "private_digest_domain": PRIVATE_JSON_DOMAIN,
        "skeptic_private_sha256": private_digest(skeptic),
        "primary": primary,
        "skeptic": skeptic,
        "pairs": pairs,
        **GATES,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    prepare = commands.add_parser("prepare", help="assemble one preparatory packet")
    prepare.add_argument("--cohort-manifest", required=True, type=Path)
    prepare.add_argument("--sha256", required=True)
    pair = commands.add_parser("pair", help="retain two frozen reviews and conservative comparison")
    for name in ("packet", "primary", "skeptic"):
        pair.add_argument("--" + name, required=True, type=Path)
        pair.add_argument("--" + name + "-sha256", required=True)
    pair.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "prepare":
            result = run(args.cohort_manifest, args.sha256)
        else:
            refs = [
                {
                    "path": str(getattr(args, name).absolute()),
                    "sha256": getattr(args, name + "_sha256"),
                    "bytes": getattr(args, name).stat().st_size,
                }
                for name in ("packet", "primary", "skeptic")
            ]
            result = run_pair(refs[0], refs[1], refs[2], args.output.absolute())
        print(canonical_json(result).decode())
        return 0
    except (ValueError, KeyError, OSError, TypeError, subprocess.SubprocessError) as exc:
        print(f"Cohort packet refused: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
