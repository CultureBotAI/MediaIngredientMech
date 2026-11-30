"""Lossless preparatory cohort packets. Never a native source/release approval.

One runner acquires finite CM v3 payloads or prepares audited CM/KG selections.
It never infers chemistry or invokes a native exporter. Acquisition requires a
separate actual conservation audit before scientific use. See docs/cohort-packets.md.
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
import tarfile
import types
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import yaml  # type: ignore[import-untyped]  # Native intake uses the same locked safe loader.

from mediaingredientmech import cohort_review_input as ri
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
ACQUIRE_CONTRACT = "culturemech-v3-acquisition/v1"
KG_ACQUIRE_CONTRACT = "kg-source-acquisition/v1"
KG_ACQUIRE_POLICY = "explicit-whole-kg-source-selection/v1"
KG_ACQUIRE_INPUTS = {
    "readiness",
    "owner_deltas",
    "provider_cases",
    "context",
    "origins",
    "position_map",
    "source_manifest",
    "review_coverage",
}
ACQUIRE_INPUTS = {
    "readiness",
    "delta_index",
    "pair_index",
    "coverage",
    "case_packet",
    "recipe_manifest",
    "owner_deltas",
    "routes",
    "binding_package",
    "binding_manifest",
    "dispositions",
    "supported",
    "withheld",
}
ACQUIRE_POLICY = "historical-supported-single-owner-id-history-only/v1"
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
BINDING_COLUMNS = """
case_id payload_sha256 source_label change_action change_stage descriptor_role
positive_occurrences context_only_mentions held_source_mentions held_fields_json
owner_record owner_record_sha256 mim_identifier canonical_row_sha256 disposition
review_reason review_evidence evidence_key
""".split()
BINDING_FIELDS = set(BINDING_COLUMNS)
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
    return _assemble_selected(data, positions, expected, review=False)


def _assemble_selected(data, positions, expected, *, review):
    """Pure, lossless joins. This verifies selected bytes, not the original archive."""
    from mediaingredientmech import cohort_review_input as ri

    closed(
        data,
        (INPUTS - {"owners"}) | {"review_candidates", "publication_routes"} if review else INPUTS,
        "selected input roles",
    )
    require(
        type(positions) is list and positions and len(set(positions)) == len(positions),
        "Positions must be unique/nonempty",
    )
    for p in positions:
        integer(p, "source position", 1)
    closed(expected, COUNTS | ri.COUNTS if review else COUNTS, "expected counts")
    for count in expected.values():
        integer(count, "expected count")
    roster, cases = data["roster"], data["cases"]
    require(same([r["source_position"] for r in roster], positions), "Frozen positions differ")
    require(len(cases) == len(roster), "Case/roster count differs")
    owners = {} if review else owner_payloads(data["owners"])
    review_groups = {}
    if review:
        ri.validate_cm_roster(roster)
        for group in data["review_candidates"]:
            closed(group, {"source_position", "candidates"}, "candidate group")
            integer(group["source_position"], "review candidate source position", 1)
        review_groups = unique(
            data["review_candidates"], lambda x: x["source_position"], "review candidate group"
        )
        require(set(review_groups) == set(positions), "Review candidate scope differs")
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
        if review:
            candidates = review_groups[position]["candidates"]
            ri.validate_candidates(candidates, r["historical_owner_candidates"])
            for c in candidates:
                if c["current_owner_ref"] is not None:
                    required_routes.add(
                        (c["reference"]["current_owner"]["path"], c["current_owner_ref"]["sha256"])
                    )
        else:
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
        if review:
            ri.cm_candidate_lineage(case, r, candidates, row)
        else:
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
                **(
                    ri.case_scope(candidates, "cm")
                    if review
                    else {
                        "owner_pair": pairs[0]["pair_id"],
                        "current_owner_sha256": newref["sha256"],
                    }
                ),
            }
        )
    require(
        used == set(rows) and used_recipes == set(recipes) and used_pairs == set(owners),
        "Unused or missing selected payload",
    )
    if review:
        ri.validate_cm_publication_routes(
            data["publication_routes"],
            [g["candidates"] for g in data["review_candidates"]],
            data["routes"],
        )
    else:
        require(required_routes == route_owners, "Current owner route coverage differs")
    actual = dict(
        counts,
        cases=len(cases),
        descriptors=sum(len(c["descriptors"]) for c in cases),
        occurrences=len(contexts),
        recipes=len(recipes),
        owner_pairs=(
            ri.candidate_counts([g["candidates"] for g in review_groups.values()])[
                "bound_owner_pairs"
            ]
            if review
            else len(owners)
        ),
        historical_decisions=len(data["decisions"]),
        routes=len(data["routes"]),
    )
    if review:
        actual.update(ri.candidate_counts([g["candidates"] for g in review_groups.values()]))
    require(same(actual, expected), "Observed conservation counts differ")
    return {
        "cases": case_records,
        "counts": actual,
        "contexts": contexts,
        "owner_changes": {k: v["changed_fields"] for k, v in owners.items()},
    }


def tsv_rows(raw):
    """Native literal TSV domain: keep every cell a string, including empty cells."""
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t")
    require(
        reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
        "Invalid TSV header",
    )
    rows = list(reader)
    require(
        all(None not in row and all(type(v) is str for v in row.values()) for row in rows),
        "Malformed TSV row",
    )
    return rows


def acquisition_roster(data, positions, spec, exclusions):
    """The declared historical eligibility stratum is metadata, never current support."""
    require(spec["policy"] == ACQUIRE_POLICY, "Unsupported acquisition selection policy")
    integer(spec["lower_bound_exclusive"], "lower bound")
    require(
        type(positions) is list and positions and positions == sorted(set(positions)),
        "Acquisition positions must be ordered and unique",
    )
    for pos in positions:
        integer(pos, "source position", 1)
    prior = set()
    for roster in exclusions:
        require(type(roster) is list, "Prior roster must be a complete list")
        for row in roster:
            integer(row["source_position"], "prior position", 1)
            prior.add(row["source_position"])
    require(spec["lower_bound_exclusive"] in prior, "Unbound prior frontier")
    readiness = data["readiness"]
    unique(readiness, lambda x: x["source_position"], "readiness position")
    deltas = unique(data["delta_index"], lambda x: x["source_position"], "delta position")
    pairs = unique(data["pair_index"], lambda x: x["pair_id"], "pair ID")
    coverage = unique(data["coverage"], lambda x: x["case_id"], "coverage case")
    result = []
    for index, row in enumerate(readiness):
        pos = row["source_position"]
        if row["family"] != "cm" or pos <= spec["lower_bound_exclusive"]:
            continue
        delta = deltas[pos]
        require(
            delta["source_id"] == row["source_id"]
            and delta["readiness_index_pointer"] == "/" + str(index),
            "Readiness/delta join differs",
        )
        if (
            pos in prior
            or row.get("historical_CM_decision", {}).get("decision", {}).get("disposition")
            != "SUPPORTED"
        ):
            continue
        candidates = row["historical_owner_candidates"]
        if len(candidates) != 1 or not candidates[0].get("current_owner"):
            continue
        candidate = candidates[0]
        current = candidate["current_owner"]
        joined = []
        for pid in delta["owner_pair_ids"]:
            pair = pairs.get(pid)
            if pair is not None and (
                pair["historical_owner_path"]
                == candidate["historical_owner_path"]
                == current["path"]
                and pair["before_sha256"] == candidate["historical_owner_sha256"]
                and pair["after_sha256"] == current["sha256"]
                and pair["only_id_legacy_history_value_changes"] == "True"
                and pair["old_history_prefix_preserved"] == "True"
                and pair["additional_changed_fields"] == ""
            ):
                joined.append(
                    {
                        "pair_id": pid,
                        "literal_pair_index": pair,
                        "historical_current_reference": candidate,
                    }
                )
        cv = coverage.get(row["original_case_id"])
        if (
            len(joined) != 1
            or cv is None
            or not (
                cv["exact_reconstruction"] is True
                and cv["full_case_sha256"] == row["accepted_case_sha256"]
                and same(cv["occurrence_count"], row["occurrence_count"])
                and same(cv["lanes"], row["expected_lanes"])
            )
        ):
            continue
        integer(pos, "selected source position", 1)
        integer(row["occurrence_count"], "selected occurrence count")
        closed(
            row["expected_lanes"], {"positive_inventory", "context_only", "held"}, "selected lanes"
        )
        for value in row["expected_lanes"].values():
            integer(value, "selected lane count")
        result.append(
            {
                **{
                    key: row[key]
                    for key in (
                        "source_position",
                        "source_label",
                        "source_id",
                        "original_case_id",
                        "accepted_case_sha256",
                        "occurrence_count",
                        "expected_lanes",
                    )
                },
                "readiness_index_pointer": "/" + str(index),
                "eligible_same_path_pairs": joined,
                "native_selector_reference_only": row["native_selector"],
                "source_provenance": {
                    "historical_decision_input": row["historical_CM_decision"],
                    "historical_author_decisions": row["historical_author_decisions"],
                    "complete_reconstruction": row["accepted_complete_case_reconstruction"],
                    "accepted_payload_preserved": row[
                        "accepted_case_and_occurrence_payloads_preserved"
                    ],
                },
                "current_owner_selected": False,
                "current_verdict": None,
                "scientific_assessed_at_selection": False,
            }
        )
        if len(result) == len(positions):
            break
    require(
        same([r["source_position"] for r in result], positions),
        "Requested positions differ from the eligible unreserved prefix",
    )
    unique(result, lambda x: x["original_case_id"], "selected case")
    return result


def acquire_binding_rows(roster, raw, data, expected):
    return _acquire_binding_rows(roster, raw, data, expected, review=False)


def _acquire_binding_rows(roster, raw, data, expected, *, review):
    """Complete accepted partition first, then a lossless 18-string projection."""
    closed(expected, {"cases", "bindings", "supported", "withheld"}, "acquisition counts")
    for value in expected.values():
        integer(value, "acquisition count")
    require(expected["cases"] == len(roster), "Acquisition case count differs")
    package, reviewed = data["binding_package"], data["binding_manifest"]
    bindings, full_ordinals, partitions = {}, {}, {}
    full = []
    for role, basename in (
        ("dispositions", "binding-dispositions.tsv"),
        ("supported", "supported-bindings.tsv"),
        ("withheld", "withheld-bindings.tsv"),
    ):
        contents = raw[role]
        pin = {"bytes": len(contents), "sha256": content_sha256(contents)}
        require(
            pin
            == reviewed["files"][basename]
            == package["files"]["consumer/" + package["reviewed_path"] + "/" + basename],
            "Accepted binding package member differs",
        )
        rows = tsv_rows(contents)
        for row in rows:
            closed(row, BINDING_FIELDS, "historical 18-string row")
            require(list(row) == BINDING_COLUMNS, "Historical column order differs")
        if role == "dispositions":
            full = rows
            full_ordinals = unique(
                [{"case_id": r["case_id"], "ordinal": n} for n, r in enumerate(rows, 1)],
                lambda x: x["case_id"],
                "disposition case",
            )
        else:
            status = "SUPPORTED" if role == "supported" else "WITHHOLD"
            partitions[role] = len(rows)
            for n, row in enumerate(rows, 1):
                require(
                    row["disposition"] == status and row["case_id"] not in bindings,
                    "Duplicate/misplaced historical partition",
                )
                bindings[row["case_id"]] = (row, status, n)
    require(
        Counter(digest(r) for r in full) == Counter(digest(r[0]) for r in bindings.values()),
        "Complete historical partition multiset differs",
    )
    require(
        len(full) == expected["bindings"]
        and partitions == {"supported": expected["supported"], "withheld": expected["withheld"]}
        and same(
            reviewed["counts"],
            {"SUPPORTED": expected["supported"], "WITHHOLD": expected["withheld"]},
        ),
        "Complete historical counts differ",
    )
    selected = []
    for r in roster:
        row, status, ordinal = bindings[r["original_case_id"]]
        if review:
            decision = r["source_provenance"]["historical_decision_input"]["decision"]
            require(
                row["payload_sha256"] == r["accepted_case_sha256"]
                and status == decision["disposition"]
                and row["owner_record"] == decision["owner_record"],
                "Original historical binding differs",
            )
        else:
            require(status == "SUPPORTED", "Historical partition violates acquisition policy")
            link = r["eligible_same_path_pairs"][0]["historical_current_reference"]
            require(
                row["payload_sha256"] == r["accepted_case_sha256"]
                and row["owner_record"] == link["historical_owner_path"]
                and row["owner_record_sha256"] == link["historical_owner_sha256"],
                "Historical selected owner/payload differs",
            )
        for lane, field in (
            ("positive_inventory", "positive_occurrences"),
            ("context_only", "context_only_mentions"),
            ("held", "held_source_mentions"),
        ):
            require(
                row[field] == str(r["expected_lanes"][lane]), "Historical selected lane differs"
            )
        selected.append(
            {
                "source_position": r["source_position"],
                "source_id": r["source_id"],
                "case_id": r["original_case_id"],
                "binding_row": row,
                "binding_row_sha256": digest(row),
                "canonical_json_utf8": canonical_json(row).decode(),
                "disposition_row_ordinal_1based": full_ordinals[row["case_id"]]["ordinal"],
                "partition": status,
                "partition_row_ordinal_1based": ordinal,
            }
        )
    return {
        "scope": "exact_historical_binding_rows_only",
        "rows": selected,
        "current_R": None,
        "current_owner_selected": None,
        "native_after_payload_sha256": None,
        "native_transition_entry_sha256": None,
        "science_approval": False,
        "source_approval": False,
    }


def acquire_occurrences(stream, cases, *, held=False):
    """Keep every selected augmented row; final assembly checks each native domain."""
    ids = {c["case_id"] for c in cases}
    mentions = unique(
        [
            dict(m, case_id=c["case_id"])
            for c in cases
            for m in c["source_mentions"]
            if (m["product"] == "variant_ingredient_holds.tsv") == held
        ],
        lambda m: (m["case_id"], m["product"], str(m["row"])),
        "source mention",
    )
    reader = csv.DictReader(stream, delimiter="\t")
    require(
        reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
        "Invalid occurrence header",
    )
    rows, seen = [], set()
    for ordinal, row in enumerate(reader, 1):
        require(
            None not in row and all(type(v) is str for v in row.values()), "Malformed occurrence"
        )
        if row["case_id"] not in ids:
            continue
        key = (row["case_id"], row["source_product"], row["source_row"])
        require(key in mentions and key not in seen, "Extra/duplicate selected occurrence")
        mention = mentions[key]
        coordinates: tuple[str, ...] = ("recipe_id", "source_path", "descriptor_path")
        if not held:
            coordinates += ("component_field", "component_index")
        require(
            all(row[k] == mention[k] for k in coordinates),
            "Selected occurrence attribution differs",
        )
        seen.add(key)
        rows.append(
            {
                "physical_source_mentions_row": ordinal,
                "row": row,
                "original_row_sha256": mention["row_sha256"],
            }
        )
    require(seen == set(mentions), "Missing selected occurrences")
    return {"header": reader.fieldnames, "rows": rows}


def acquire_recipes(stream, cases, producer_manifest, prefix):
    require(prefix == "producer/", "Unsupported archive member prefix")
    wanted = {
        "data/normalized_yaml/" + m["source_path"] for c in cases for m in c["source_mentions"]
    }
    require(
        all(not Path(p).is_absolute() and ".." not in Path(p).parts for p in wanted),
        "Unsafe recipe source path",
    )
    recipes = {}
    with tarfile.open(fileobj=stream, mode="r|gz") as archive:
        for member in archive:
            if not member.name.startswith(prefix) or member.name[len(prefix) :] not in wanted:
                continue
            name = member.name[len(prefix) :]
            require(
                member.isfile()
                and not member.issym()
                and not member.islnk()
                and name not in recipes,
                "Unsafe/duplicate selected archive member",
            )
            pin = producer_manifest["inputs"][name.removeprefix("data/normalized_yaml/")]
            integer(pin["bytes"], "recipe byte count")
            require(member.size == pin["bytes"], "Recipe archive length differs")
            source = archive.extractfile(member)
            if source is None:
                raise ValueError("Unreadable selected archive member")
            raw = source.read()
            require(
                len(raw) == pin["bytes"] and content_sha256(raw) == pin["sha256"],
                "Complete recipe hash differs",
            )
            recipes[name] = {**pin, "raw_utf8": raw.decode("utf-8"), "tar_member": member.name}
    require(set(recipes) == wanted, "Missing complete selected recipes")
    return recipes


def assemble_kg(data, positions, expected):
    return _assemble_kg(data, positions, expected, review=False)


def _assemble_kg(data, positions, expected, *, review):
    """Adapter for audited KG owner-payload v2; not a native R inspection.

    All provider cases, raw node/occurrence cells, decisions, origins and
    conflicting owner candidates stay in the packet. KG rows do not acquire
    CM positive/context lane semantics.
    """
    from mediaingredientmech import cohort_review_input as ri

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
        }
        | (ri.COUNTS if review else set()),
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
        and result["owner_payload_schema_version"] == (3 if review else 2)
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
    groups = []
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
        if review:
            ri.scope(source)
            ri.validate_candidates(candidates, r["historical_owner_candidates"])
            groups.append(candidates)
            for c in candidates:
                if c["owner_pair"] is not None:
                    pair = c["owner_pair"]
                    item = {
                        "pair_id": pair["pair_id"],
                        "complete_delta": pair,
                        "before_raw_utf8": c["historical_owner_raw"],
                        "after_raw_utf8": c["current_owner_raw"],
                    }
                    require(
                        pair["pair_id"] not in pairs or same(pairs[pair["pair_id"]], item),
                        "Conflicting KG owner pair",
                    )
                    pairs[pair["pair_id"]] = item
            require(
                all(
                    source[k] is None
                    for k in (
                        "owner_pair",
                        "historical_owner_raw",
                        "current_owner_raw",
                        "historical_owner_ref",
                        "current_owner_ref",
                    )
                ),
                "Review input created a singular owner projection",
            )
        else:
            local_pairs = {}
            for i, candidate in enumerate(candidates):
                require(
                    type(candidate["candidate_index"]) is int and candidate["candidate_index"] == i,
                    "KG candidate order differs",
                )
                pair, reference = candidate["owner_pair"], candidate["reference"]
                require(
                    reference["selected_current_owner"] is False, "KG candidate claimed selected"
                )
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
                **(
                    ri.case_scope(candidates, "kg")
                    if review
                    else {
                        "current_owner_sha256": (
                            singular["current_owner_ref"]["sha256"] if singular else None
                        ),
                        "owner_candidates": list(local_pairs),
                    }
                ),
                "historical_decision_sha256": [
                    digest(x["payload"]) for x in source["original_decisions"]
                ],
                "historical_origin_sha256": [digest(x) for x in source["original_origins"]],
            }
        )
    counts["owner_pairs"] = len(pairs)
    if review:
        for key, count in ri.candidate_counts(groups).items():
            counts[key] = count
        closed(
            result,
            {
                "state",
                "source_positions",
                "owner_payload_schema_version",
                "scientific_assessment",
                "native_call",
                "occurrences",
                "provider_cases",
                "original_decisions",
                "origin_proposals",
                "owner_pairs",
                "owner_candidate_links",
                "review_input_schema",
                *ri.SCOPE,
            },
            "KG review result",
        )
        require(
            result["state"] == "COMPLETE_KG_REVIEW_INPUT_PREPARATION_EXTRACTION_ONLY",
            "KG review result state differs",
        )
        require(result["review_input_schema"] == ri.SCHEMA, "KG review result domain differs")
        ri.scope(result)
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
        ri.owners_for_authority(groups) if review else owner_payloads(list(pairs.values())),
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
    if manifest["contract"] in {ACQUIRE_CONTRACT, KG_ACQUIRE_CONTRACT} | ri.ACQUIRE:
        spec = manifest["acquisition"]
        refs += spec["historical_documents"] + spec["historical_owners"]
        refs += spec["exclusions"]["rosters"]
        refs += [r for item in spec["exclusions"]["acquired"] for r in item.values()]
    return refs


def acquisition_contract(manifest):
    spec = manifest["acquisition"]
    review = manifest["contract"] in ri.ACQUIRE
    kg = manifest["contract"] in {KG_ACQUIRE_CONTRACT, ri.KG_ACQUIRE}
    closed(
        spec,
        {
            "policy",
            "exclusions",
            "carriers",
            "historical_documents",
            "historical_owners",
        }
        | ({"occurrence_table"} if kg else {"archive_prefix"})
        | ({"family", "owner_routes"} if review else (set() if kg else {"lower_bound_exclusive"})),
        "acquisition",
    )
    closed(spec["exclusions"], {"root", "rosters", "acquired"}, "acquisition exclusions")
    closed(
        spec["carriers"],
        {"nodes", "occurrences"} if kg else {"occurrences", "held_occurrences", "recipes"},
        "acquisition carriers",
    )
    for item in spec["exclusions"]["acquired"]:
        closed(item, {"manifest", "roster"}, "prior acquisition")
    require(
        same(manifest["authority"], {"declarations": [], "documents": [], "tables": []}),
        "Acquisition does not select authority or make scientific decisions",
    )
    for role in (("nodes", "occurrences") if kg else ("occurrences", "recipes")):
        reference(spec["carriers"][role])
    if review:
        require(
            spec["policy"] == ri.POLICY and spec["family"] == ("kg" if kg else "cm"),
            "Review acquisition family/policy differs",
        )
    if kg:
        if not review:
            require(spec["policy"] == KG_ACQUIRE_POLICY, "Unsupported KG acquisition policy")
        text(spec["occurrence_table"], "KG original occurrence table")
    elif spec["carriers"]["held_occurrences"] is not None:
        reference(spec["carriers"]["held_occurrences"])
    root = Path(spec["exclusions"]["root"])
    require(
        root.is_absolute() and ".." not in root.parts and not root.is_symlink(),
        "Invalid exclusion namespace",
    )
    return [r for r in spec["carriers"].values() if r is not None]


def check_acquisition_namespace(spec, output):
    """Finite ignored-inclusive legacy and parameterized reservation inventories."""
    root = Path(spec["exclusions"]["root"])
    if spec.get("policy") == KG_ACQUIRE_POLICY or spec.get("policy") == ri.POLICY:
        # Direct legacy assignments are reservations; nested diagnostic fixtures
        # are not. Cross-family actual reviews have a separate coverage input.
        observed = {
            str(d / "ROSTER.json")
            for d in root.glob(
                "current-kg*" if spec.get("family", "kg") == "kg" else "current-cm-source-science*"
            )
            if d.is_dir() and os.path.lexists(d / "ROSTER.json")
        }
    else:
        observed = {
            str(p)
            for d in root.glob("current-cm-source-science*")
            if d.is_dir()
            for p in d.rglob("ROSTER.json")
        }
    require(
        observed == {r["path"] for r in spec["exclusions"]["rosters"]},
        "Prior roster namespace changed",
    )
    observed = {
        str(p)
        for d in root.glob("current-cohort-acquisition*")
        if d.is_dir()
        for p in d.rglob("MANIFEST.json")
        if p != Path(output) / "MANIFEST.json"
    }
    require(
        observed == {r["manifest"]["path"] for r in spec["exclusions"]["acquired"]},
        "Prior acquisition namespace changed",
    )


@contextmanager
def bound_inputs(manifest_path, manifest_sha256, *, capture=True, streams=None):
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
    acquisition = manifest.get("contract") in {ACQUIRE_CONTRACT, KG_ACQUIRE_CONTRACT} | ri.ACQUIRE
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
        }
        | ({"acquisition"} if acquisition else set()),
        "cohort manifest",
    )
    require(
        manifest["schema"] == SCHEMA
        and manifest["contract"]
        in (
            {CONTRACT, KG_CONTRACT, ACQUIRE_CONTRACT, KG_ACQUIRE_CONTRACT}
            | ri.ACQUIRE
            | ri.SELECTED
        ),
        "Unsupported preparatory contract",
    )
    text(manifest["cohort_id"], "cohort ID")
    closed(
        manifest["inputs"],
        (
            ri.SELECTED_ROLES
            if manifest["contract"] in ri.SELECTED
            else (
                (
                    KG_ACQUIRE_INPUTS
                    if manifest["contract"] in {KG_ACQUIRE_CONTRACT, ri.KG_ACQUIRE}
                    else ACQUIRE_INPUTS
                    | ({"review_coverage"} if manifest["contract"] == ri.CM_ACQUIRE else set())
                )
                if acquisition
                else (
                    ri.SELECTED_ROLES
                    if manifest["contract"] in ri.SELECTED
                    else INPUTS if manifest["contract"] == CONTRACT else KG_INPUTS
                )
            )
        ),
        "input roles",
    )
    f = manifest["freshness"]
    closed(f, {"writer", "git", "runtime", "metadata"}, "freshness contract")
    writer = load_writer(f["writer"])
    refs = all_content_refs(manifest) + [f["writer"]]
    carriers = acquisition_contract(manifest) if acquisition else []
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
    for ref in refs + context_refs + carriers:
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
            if acquisition:
                check_acquisition_namespace(manifest["acquisition"], manifest["output"])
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
        if acquisition:
            require(type(streams) is dict and not streams, "Acquisition stream handles required")
            streams.update({r["path"]: held[r["path"]] for r in carriers})
        code_paths = {r["path"] for r in manifest["code"]}
        loaded = {
            str(Path(str(m.__file__)).absolute())
            for name, m in sys.modules.copy().items()
            if name.startswith("mediaingredientmech") and getattr(m, "__file__", None)
        }
        require(loaded <= code_paths, "Manifest omits loaded native implementation")
        yield manifest, raw, captured, guard, state_guard, writer, refs + carriers + [manifest_ref]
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
            if role in {"conservation", "authority", "comparison", "review_inputs", "review_roster"}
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


@contextmanager
def acquisition_stream(source, *, text_mode=False):
    """Authenticate the carrier without retaining it, then parse from its held fd.

    The second sequential read retains only selected rows/members. The existing
    Source state/ancestry checks cover both reads and the final publication tail;
    no second path-based file open or new filesystem wrapper is introduced.
    """
    source.read(retain=False)
    os.lseek(source.fd, 0, os.SEEK_SET)
    with os.fdopen(os.dup(source.fd), "rb") as raw:
        if text_mode:
            with io.TextIOWrapper(raw, encoding="utf-8", newline="") as stream:
                yield stream
        else:
            yield raw
    source.check()


def acquisition_exclusions(spec, captured):
    exclusions = [read_json(captured[r["path"]]) for r in spec["exclusions"]["rosters"]]
    for item in spec["exclusions"]["acquired"]:
        packet = read_json(captured[item["manifest"]["path"]])
        require(
            packet["schema"] == "mim-cohort-packet-manifest/v2"
            and all(same(packet[k], value) for k, value in GATES.items()),
            "Invalid prior acquisition packet",
        )
        require(
            ("review_roster" in packet["objects"]) != ("roster" in packet["objects"]),
            "Ambiguous prior acquisition roster domain",
        )
        role = "review_roster" if "review_roster" in packet["objects"] else "roster"
        if role == "review_roster":
            require(
                packet["private_object_encoding"].get(role) == PRIVATE_JSON_DOMAIN,
                "Review roster encoding differs",
            )
        old = packet["objects"][role]
        require(
            old["path"] == old["sha256"] + ".blob"
            and item["roster"]
            == dict(old, path=str(Path(item["manifest"]["path"]).parent / old["path"])),
            "Prior acquired roster content binding differs",
        )
        decode = read_private_json if role == "review_roster" else read_json
        exclusions.append(decode(captured[item["roster"]["path"]]))
    return exclusions


def content_pin(value):
    """Project a richer retained reference without dropping its original payload."""
    return {key: value[key] for key in ("path", "sha256", "bytes")}


def kg_origin(oid, obligation, context, documents, captured):
    """Resolve an operation or the native complete deferred-origin universe."""
    worker, proposal_id = oid.split("::", 1)
    accounting = unique(
        context["original_origin_accounting"], lambda x: x["origin_id"], "original origin"
    )[oid]
    deferred = {}
    if obligation["operation_id"] is None:
        require(
            digest(accounting) == obligation["original_origin_sha256"]
            and accounting["status"] == obligation["historical_status"] == "deferred"
            and "operation_id" not in accounting
            and type(accounting["evidence_refs"]) is list
            and bool(accounting["evidence_refs"]),
            "KG deferred origin accounting differs",
        )
        proof = context["original_origin_proof"]
        require(
            proof["structurally_complete"] is True
            and proof["scientific_approval"] is False
            and proof["application_authorized"] is False
            and all(
                type(ref["path"]) is str
                and bool(ref["path"])
                and type(ref["sha256"]) is str
                and re.fullmatch(r"[0-9a-f]{64}", ref["sha256"]) is not None
                and proof["evidence_sha256"].get(ref["path"]) == ref["sha256"]
                for ref in accounting["evidence_refs"]
            ),
            "KG deferred origin evidence differs",
        )
        bindings = unique(
            context["legacy_plan"]["bindings"], lambda x: x["binding_id"], "legacy binding"
        )
        # This is the native stable_id_adoption original-universe rule, including
        # supplemental proposal cores. A worker prefix alone is not a binding.
        matches = [
            (bid, i)
            for bid in bindings
            if re.fullmatch(r"w[0-9]{2}(?:-gyps)?-proposals", bid)
            for i, proposal in enumerate(context["origin_cores"][bid]["proposals"])
            if bid[:3] + "::" + proposal["proposal_id"] == oid
        ]
        require(len(matches) == 1, "KG deferred proposal lineage absent/ambiguous")
        binding_id, _ = matches[0]
        binding = bindings[binding_id]
        slot = "worker-" + worker[1:]
        require(
            binding["role"] == "proposal"
            and re.fullmatch(r"[0-9a-f]{40}", binding["published_head"]) is not None
            and binding["published_head"] == context["legacy_plan"]["intake_heads"][slot]
            and not any(
                origin["worker_slot"] == slot and origin["proposal_id"] == proposal_id
                for record in context["legacy_plan"]["records"]
                for origin in record["origins"]
            ),
            "KG deferred origin binding or operation differs",
        )
        deferred = {
            "original_accounting": accounting,
            "proposal_binding": binding,
            "operation_id": None,
            "current_owner_selection": None,
            **GATES,
        }
    else:
        require(
            digest(accounting) == obligation["original_origin_sha256"]
            and accounting["operation_id"] == obligation["operation_id"]
            and accounting["status"] == obligation["historical_status"],
            "KG original origin accounting differs",
        )
        operation = unique(
            context["legacy_plan"]["records"], lambda x: x["operation_id"], "legacy operation"
        )[obligation["operation_id"]]
        origin = unique(operation["origins"], lambda x: x["proposal_id"], "operation proposal")[
            proposal_id
        ]
        require(
            re.fullmatch(r"w[0-9]+", worker) is not None
            and origin["worker_slot"] == "worker-" + worker[1:],
            "KG origin worker attribution differs",
        )
        binding_id = origin["proposal_binding"]
        binding = unique(
            context["legacy_plan"]["bindings"], lambda x: x["binding_id"], "legacy binding"
        )[binding_id]
        require(
            binding["role"] == "proposal" and binding["published_head"] == origin["head_sha"],
            "KG original proposal binding differs",
        )
    doc = documents[binding["sha256"]]
    raw = captured[doc["path"]]
    require(content_sha256(raw) == binding["sha256"], "KG proposal core hash differs")
    core = read_json(raw)
    require(same(core, context["origin_cores"][binding_id]), "KG proposal core differs")
    matches = [(i, x) for i, x in enumerate(core["proposals"]) if x["proposal_id"] == proposal_id]
    require(len(matches) == 1, "KG original proposal absent/repeated")
    i, proposal = matches[0]
    return (
        {
            "origin_id": oid,
            "historical_obligation": obligation,
            "proposal": proposal,
            "proposal_pointer": f"/origin_cores/{binding_id}/proposals/{i}",
            **deferred,
        },
        doc["path"],
    )


def kg_owner_candidates(row, deltas, owner_refs, captured, root):
    candidates, used = [], set()
    pairs: dict[str, Any] = {}
    for i, original in enumerate(row["historical_owner_candidates"]):
        current = original["current_owner"]
        relative = Path(current["path"])
        require(
            not relative.is_absolute() and ".." not in relative.parts,
            "Invalid KG current owner path",
        )
        matches = [
            x
            for x in deltas
            if x["historical_owner_path"] == original["historical_owner_path"]
            and x["before"]["sha256"] == original["historical_owner_sha256"]
            and x["after"]["sha256"] == current["sha256"]
            and x["after"]["path"] == str(root / relative)
        ]
        require(len(matches) == 1, "KG owner delta absent/ambiguous")
        pair = matches[0]
        value = {"candidate_index": i, "reference": original, "owner_pair": pair}
        for label, side in (("historical", "before"), ("current", "after")):
            pin = content_pin(pair[side])
            require(owner_refs.get(pin["path"]) == pin, "KG owner content pin differs")
            raw = captured[pin["path"]]
            require(
                len(raw) == pin["bytes"] and content_sha256(raw) == pin["sha256"],
                "KG owner bytes differ",
            )
            value[label + "_owner_raw"] = raw.decode()
            value[label + "_owner_ref"] = pin
            used.add(pin["path"])
        candidates.append(value)
        require(
            pair["pair_id"] not in pairs or same(pairs[pair["pair_id"]]["owner_pair"], pair),
            "KG owner pair ID conflicts",
        )
        pairs[pair["pair_id"]] = value
    return candidates, next(iter(pairs.values())) if len(pairs) == 1 else None, used


def kg_stream_rows(stream):
    reader = csv.DictReader(stream, delimiter="\t", strict=True)
    require(
        reader.fieldnames and len(set(reader.fieldnames)) == len(reader.fieldnames),
        "Invalid KG TSV header",
    )
    for n, row in enumerate(reader, 1):
        require(
            None not in row and all(type(v) is str for v in row.values()), "Malformed KG TSV row"
        )
        yield n, row


def acquire_kg_selected(manifest, captured, streams):
    return _acquire_kg_selected(manifest, captured, streams, review=False)


def _acquire_kg_selected(manifest, captured, streams, *, review):
    """Finite native source reconstruction; all candidates and original holds survive."""
    limit = csv.field_size_limit()
    require(limit == 131072, "CSV field limit changed")
    from mediaingredientmech import cohort_review_input as ri

    spec, pins = manifest["acquisition"], manifest["inputs"]
    require(
        spec["policy"] == (ri.POLICY if review else KG_ACQUIRE_POLICY),
        "Unsupported KG acquisition policy",
    )
    data = {k: read_json(captured[r["path"]]) for k, r in pins.items()}
    positions = manifest["positions"]
    require(
        type(positions) is list and positions and len(set(positions)) == len(positions),
        "KG positions must be unique",
    )
    for position in positions:
        integer(position, "KG position", 1)
    excluded = set()
    for prior in acquisition_exclusions(spec, captured):
        require(type(prior) is list, "Invalid KG prior roster")
        for previous in prior:
            require(type(previous) is dict, "Invalid KG prior roster row")
            position = previous.get("source_position")
            integer(position, "KG prior position", 1)
            excluded.add(position)
    require(not excluded.intersection(positions), "KG case already reserved")
    indexed = unique(data["readiness"], lambda x: x["source_position"], "readiness position")
    coverage = data["review_coverage"]["cases"]
    require(type(coverage) is list, "Invalid prior review coverage")
    kg_coverage = []
    for previous in coverage:
        require(previous["family"] in {"cm", "kg"}, "Unknown prior review family")
        position = previous["source_position"]
        integer(position, "Prior review position", 1)
        require(
            position in indexed
            and indexed[position]["family"] == previous["family"]
            and indexed[position]["source_id"] == previous["source_id"],
            "Prior review source/position differs",
        )
        if previous["family"] == "kg":
            kg_coverage.append(previous)
    unique(kg_coverage, lambda x: x["source_position"], "prior KG review case")
    require(
        not {x["source_position"] for x in kg_coverage}.intersection(positions),
        "KG case already has a recorded review",
    )
    roster = (
        ri.selected_roster(data, positions, spec, acquisition_exclusions(spec, captured), "kg")
        if review
        else [indexed[n] for n in positions]
    )
    require(
        all(
            r["family"] == "kg"
            and r["current_R"] is None
            and r["current_owner_selection"] is None
            and r["current_scientific_assessment"] is False
            for r in roster
        ),
        "KG readiness includes another family or current approval",
    )
    by_sid = unique(roster, lambda x: x["source_id"], "selected KG identity")
    carriers = spec["carriers"]
    for role, filename in (
        ("provider_cases", "kg-provider-cases.json"),
        ("position_map", "combined-position-map.json"),
    ):
        require(
            all(
                pins[role][k] == data["source_manifest"]["files"][filename][k]
                for k in ("sha256", "bytes")
            ),
            "KG assembled source manifest differs",
        )
    require(
        all(
            carriers["nodes"][k] == data["source_manifest"]["files"]["source-nodes.tsv"][k]
            for k in ("sha256", "bytes")
        ),
        "KG source node manifest differs",
    )
    nodes = {}
    with acquisition_stream(streams[carriers["nodes"]["path"]], text_mode=True) as stream:
        for n, node in kg_stream_rows(stream):
            if n in positions:
                nodes[n] = node
    require(set(nodes) == set(positions), "KG source node position absent")
    unique(
        [x for x in data["position_map"] if x["kind"] == "occurrences"],
        lambda x: x["native_position"],
        "global combined occurrence",
    )
    joins = [
        x
        for x in data["position_map"]
        if x["kind"] == "occurrences" and x["original_table"] == spec["occurrence_table"]
    ]
    by_original = unique(joins, lambda x: x["original_position"], "KG original occurrence")
    unique(joins, lambda x: x["native_position"], "KG combined occurrence")
    for join in joins:
        integer(join["original_position"], "KG original position", 1)
        integer(join["native_position"], "KG combined position", 1)
        require(
            join["original_sha256"] == carriers["occurrences"]["sha256"],
            "KG occurrence carrier pin differs",
        )
    occurrences: dict[str, list[dict[str, Any]]] = {sid: [] for sid in by_sid}
    total = 0
    with acquisition_stream(streams[carriers["occurrences"]["path"]], text_mode=True) as stream:
        for n, row in kg_stream_rows(stream):
            total = n
            require(n in by_original, "Missing KG occurrence join")
            if row["source_id"] in occurrences:
                join = by_original[n]
                occurrences[row["source_id"]].append(
                    {
                        "original_kg_position": n,
                        "combined_position": join["native_position"],
                        "position_join": join,
                        "whole_row": row,
                        "context": read_json(row["context_json"].encode()),
                    }
                )
    require(set(by_original) == set(range(1, total + 1)), "Foreign KG occurrence join")
    require(csv.field_size_limit() == limit, "CSV field limit changed during acquisition")
    provider_index = unique(data["provider_cases"], lambda x: x["case_id"], "KG provider case")
    owner_refs = unique(
        spec["historical_owners"] + manifest["current_owners"],
        lambda x: x["path"],
        "KG owner content path",
    )
    documents = unique(spec["historical_documents"], lambda x: x["sha256"], "KG proposal bytes")
    selected, used_owners, used_documents = [], set(), set()
    if review:
        ri.validate_owner_routes(spec["owner_routes"], spec["historical_owners"], roster)
    for r in roster:
        sid, node = r["source_id"], nodes[r["source_position"]]
        require(
            node["source_id"] == sid
            and digest(node) == r["source_row_canonical_sha256"]
            and content_pin(r["source_table"]) == carriers["nodes"],
            "KG complete source node differs",
        )
        expected_provider_ids = [
            x["case_id"] for x in data["provider_cases"] if x["source_case_id"] == sid
        ]
        node_cases = read_json(node["original_case_ids_json"].encode())
        node_providers = read_json(node["providers_json"].encode())
        for inventory in (
            node_cases,
            node_providers,
            r["original_provider_case_ids"],
            r["providers"],
        ):
            require(
                type(inventory) is list
                and inventory
                and all(type(x) is str for x in inventory)
                and len(inventory) == len(set(inventory)),
                "KG node/readiness inventory is not unique",
            )
        require(
            len(expected_provider_ids) == len(set(expected_provider_ids))
            and set(node_cases)
            == set(expected_provider_ids)
            == set(r["original_provider_case_ids"]),
            "KG complete provider-case coverage differs",
        )
        providers = []
        for item in r["historical_KG_provider_context"]:
            require(
                content_pin(item["input"]) == pins["provider_cases"],
                "KG provider input binding differs",
            )
            payload, _ = pointer(data["provider_cases"], tokens(item["pointer"]))
            require(
                same(payload, provider_index[item["case_id"]])
                and payload["source_case_id"] == sid
                and payload["source"] == item["provider"],
                "KG provider source/position differs",
            )
            providers.append({"reference": item, "payload": payload})
        require(
            Counter(x["payload"]["case_id"] for x in providers) == Counter(expected_provider_ids),
            "KG provider omitted/repeated",
        )
        require(
            Counter(x["case_id"] for x in r["original_case_obligations"])
            == Counter(expected_provider_ids),
            "KG historical decision coverage differs",
        )
        require(
            set(node_providers)
            == {x["payload"]["source"] for x in providers}
            == set(r["providers"]),
            "KG provider family coverage differs",
        )
        expected_owners = Counter(
            (x["payload"]["case_id"], o["path"], o["sha256"])
            for x in providers
            for o in x["payload"]["original_kg_entry"]["owners"]
        )
        require(
            expected_owners
            == Counter(
                (o["original_case_id"], o["historical_owner_path"], o["historical_owner_sha256"])
                for o in r["historical_owner_candidates"]
            ),
            "KG original owner candidate coverage differs",
        )
        for candidate in r["historical_owner_candidates"]:
            link = candidate["historical_native_review_rows_ref"]
            require(
                content_pin(link["input"]) == pins["provider_cases"],
                "KG owner/provider binding differs",
            )
            provider = next(
                x for x in providers if x["payload"]["case_id"] == candidate["original_case_id"]
            )
            require(
                link["pointer"] == provider["reference"]["pointer"] + "/original_kg_entry/owners",
                "KG owner/provider pointer lineage differs",
            )
            owners_at_pointer, _ = pointer(data["provider_cases"], tokens(link["pointer"]))
            require(
                any(
                    o["path"] == candidate["historical_owner_path"]
                    and o["sha256"] == candidate["historical_owner_sha256"]
                    for o in owners_at_pointer
                ),
                "KG owner provider pointer differs",
            )
        args = (
            r,
            data["owner_deltas"],
            owner_refs,
            captured,
            Path(manifest["freshness"]["git"]["root"]),
        )
        candidates, singular, used = (
            ri.capture_candidates(*args, spec["owner_routes"])
            if review
            else kg_owner_candidates(*args)
        )
        used_owners.update(used)
        decisions = []
        for item in r["original_case_obligations"]:
            require(
                content_pin(item["full_original_decision_ref"]) == pins["context"],
                "KG historical decision input differs",
            )
            value, _ = pointer(
                data["context"], tokens(item["full_original_decision_ref"]["json_pointer"])
            )
            decisions.append({"reference": item, "payload": value})
        origins = []
        origin_ids = r["original_origin_obligations"]
        require(
            type(origin_ids) is list and all(type(oid) is str and oid for oid in origin_ids),
            "Invalid KG origin obligations",
        )
        unique(origin_ids, lambda oid: oid, "KG origin obligation")
        for oid in origin_ids:
            origin, used = kg_origin(
                oid, data["origins"][oid], data["context"], documents, captured
            )
            origins.append(origin)
            used_documents.add(used)
        source = {
            "source_position": r["source_position"],
            "source_id": sid,
            "complete_source_node": node,
            "occurrences": occurrences[sid],
            "original_provider_cases": providers,
            "original_decisions": decisions,
            "original_origins": origins,
            "owner_candidates": candidates,
            "current_owner_selection": None,
        }
        for key in (
            "owner_pair",
            "historical_owner_raw",
            "current_owner_raw",
            "historical_owner_ref",
            "current_owner_ref",
        ):
            source[key] = singular[key] if singular else None
        if review:
            source.update(ri.SCOPE)
        selected.append(source)
    require(used_owners == set(owner_refs), "Extra/missing KG owner content")
    require(
        used_documents == {x["path"] for x in documents.values()},
        "Extra/missing KG original proposal document",
    )
    require(
        {x["path"] for x in manifest["current_owners"]}
        == {
            c["current_owner_ref"]["path"]
            for s in selected
            for c in s["owner_candidates"]
            if c["current_owner_ref"] is not None
        },
        "KG current owner side differs",
    )
    all_refs = [*pins.values(), *carriers.values(), *owner_refs.values(), *documents.values()]
    extraction = list({r["path"]: r for r in all_refs}.values())
    counts = {
        "cases": len(selected),
        "occurrences": sum(len(s["occurrences"]) for s in selected),
        "provider_cases": sum(len(s["original_provider_cases"]) for s in selected),
        "historical_decisions": sum(len(s["original_decisions"]) for s in selected),
        "origin_proposals": sum(len(s["original_origins"]) for s in selected),
        "owner_pairs": len(
            {
                c["owner_pair"]["pair_id"]
                for s in selected
                for c in s["owner_candidates"]
                if c["owner_pair"] is not None
            }
        ),
        "owner_candidate_links": sum(len(s["owner_candidates"]) for s in selected),
    }
    if review:
        counts.update(ri.candidate_counts([s["owner_candidates"] for s in selected]))
    require(same(counts, manifest["expected"]), "KG acquisition expected counts differ")

    def output_ref(value):
        raw = canonical_json(value) + b"\n"
        h = content_sha256(raw)
        return {
            "path": str(Path(manifest["output"]) / (h + ".blob")),
            "sha256": h,
            "bytes": len(raw),
        }

    result = {
        "state": "COMPLETE_KG_ACQUISITION_PREPARATION_EXTRACTION_ONLY",
        "source_positions": positions,
        "owner_payload_schema_version": 3 if review else 2,
        "scientific_assessment": False,
        "native_call": False,
        "current_owner_selection": None,
        "outputs": {"selected": output_ref(selected), "inputs": output_ref(extraction)},
        "occurrences": counts["occurrences"],
        "provider_cases": counts["provider_cases"],
        "original_decisions": counts["historical_decisions"],
        "origin_proposals": counts["origin_proposals"],
        "owner_pairs": counts["owner_pairs"],
        "owner_candidate_links": counts["owner_candidate_links"],
    }
    data_out = {
        "roster": roster,
        "selected": selected,
        "result": result,
        "extraction_inputs": extraction,
    }
    if review:
        result.update(review_input_schema=ri.SCHEMA, **ri.SCOPE)
        result["state"] = "COMPLETE_KG_REVIEW_INPUT_PREPARATION_EXTRACTION_ONLY"
        # These selected values live inside one named private-domain envelope;
        # do not claim legacy separately published selected/input objects.
        result.pop("outputs")
    assembled, _ = _assemble_kg(data_out, positions, counts, review=review)
    return data_out, assembled


def acquire_selected(manifest, captured, streams):
    return _acquire_selected(manifest, captured, streams, review=False)


def _acquire_selected(manifest, captured, streams, *, review):
    """Produce the same selected CM roles; final pure assembly enforces conservation."""
    from mediaingredientmech import cohort_review_input as ri

    spec = manifest["acquisition"]
    raw = {role: captured[ref["path"]] for role, ref in manifest["inputs"].items()}
    tables = {"pair_index", "dispositions", "supported", "withheld"}
    data = {
        role: (tsv_rows(value) if role in tables else read_json(value))
        for role, value in raw.items()
    }
    exclusions = acquisition_exclusions(spec, captured)
    roster = (
        ri.cm_roster(ri.selected_roster(data, manifest["positions"], spec, exclusions, "cm"))
        if review
        else acquisition_roster(data, manifest["positions"], spec, exclusions)
    )
    accepted = unique(data["case_packet"]["cases"], lambda x: x["case_id"], "accepted case")
    cases = [accepted[r["original_case_id"]] for r in roster]
    for r, case in zip(roster, cases, strict=True):
        require(
            digest(case) == r["accepted_case_sha256"]
            and len(case["source_mentions"]) == r["occurrence_count"],
            "Selected complete accepted case differs",
        )
    carriers = spec["carriers"]
    limit = csv.field_size_limit()
    require(limit == 131072, "CSV field limit changed")
    with acquisition_stream(streams[carriers["occurrences"]["path"]], text_mode=True) as stream:
        occurrences = acquire_occurrences(stream, cases)
    if carriers["held_occurrences"] is None:
        require(
            not any(c["held_source_mentions"] for c in cases), "Missing held occurrence carrier"
        )
    else:
        with acquisition_stream(
            streams[carriers["held_occurrences"]["path"]], text_mode=True
        ) as stream:
            held = acquire_occurrences(stream, cases, held=True)
        occurrences["held_header"] = held["header"]
        occurrences["rows"].extend(held["rows"])
    require(csv.field_size_limit() == limit, "CSV field limit changed during acquisition")
    with acquisition_stream(streams[carriers["recipes"]["path"]]) as stream:
        recipes = acquire_recipes(stream, cases, data["recipe_manifest"], spec["archive_prefix"])
    review_candidates = []
    if review:
        owner_refs = unique(
            spec["historical_owners"] + manifest["current_owners"],
            lambda r: r["path"],
            "review owner content path",
        )
        used = set()
        ri.validate_owner_routes(spec["owner_routes"], spec["historical_owners"], roster)
        for r in roster:
            candidates, _, paths = ri.capture_candidates(
                r,
                data["owner_deltas"],
                owner_refs,
                captured,
                Path(manifest["freshness"]["git"]["root"]),
                spec["owner_routes"],
            )
            used.update(paths)
            review_candidates.append(
                {"source_position": r["source_position"], "candidates": candidates}
            )
        require(used == set(owner_refs), "Extra/missing review owner content")
        groups = [g["candidates"] for g in review_candidates]
        require(
            {r["path"] for r in manifest["current_owners"]}
            == {
                c["current_owner_ref"]["path"]
                for g in groups
                for c in g
                if c["current_owner_ref"] is not None
            },
            "Current owner side differs",
        )
        pair_ids = {
            c["owner_pair"]["pair_id"] for g in groups for c in g if c["owner_pair"] is not None
        }
    else:
        owner_deltas = unique(data["owner_deltas"], lambda x: x["pair_id"], "owner delta")
        pair_ids = {p["pair_id"] for r in roster for p in r["eligible_same_path_pairs"]}
        owner_refs = spec["historical_owners"] + manifest["current_owners"]
        owners_by_path = unique(owner_refs, lambda r: r["path"], "owner content path")
        owners, used_owner_paths = [], set()
        for pid in sorted(pair_ids):
            delta = owner_deltas[pid]
            item = {"pair_id": pid, "complete_delta": delta}
            for side in ("before", "after"):
                ref = delta[side]
                expected = {key: ref[key] for key in ("path", "sha256", "bytes")}
                require(expected == owners_by_path.get(ref["path"]), "Unbound selected owner")
                used_owner_paths.add(ref["path"])
                item[side + "_raw_utf8"] = captured[ref["path"]].decode("utf-8")
            owners.append(item)
        require(used_owner_paths == set(owners_by_path), "Extra/missing owner content references")
        require(
            {r["path"] for r in manifest["current_owners"]}
            == {o["complete_delta"]["after"]["path"] for o in owners},
            "Current owner side differs",
        )
    documents = unique(spec["historical_documents"], lambda r: r["path"], "historical document")
    decisions, used_documents = [], set()
    for r in roster:
        provenance = r["source_provenance"]
        refs = [provenance["historical_decision_input"], *provenance["historical_author_decisions"]]
        for ordinal, item in enumerate(refs):
            pin = item["input"]
            ref = documents[pin["path"]]
            require(pin["sha256"] == ref["sha256"], "Historical document pin differs")
            original, _ = pointer(read_json(captured[ref["path"]]), tokens(item["pointer"]))
            if ordinal == 0:
                require(
                    same(original, item["decision"])
                    and (
                        original["disposition"] in {"SUPPORTED", "WITHHOLD"}
                        if review
                        else original["disposition"] == "SUPPORTED"
                    ),
                    "Original historical decision differs from acquisition eligibility",
                )
            used_documents.add(ref["path"])
            decisions.append(
                {
                    "source_position": r["source_position"],
                    "input": pin,
                    "pointer": item["pointer"],
                    "complete_original_decision": original,
                    "approval_inherited": False,
                }
            )
    require(used_documents == set(documents), "Extra/missing historical documents")
    paths = (
        {
            c["reference"]["current_owner"]["path"]
            for g in review_candidates
            for c in g["candidates"]
            if c["current_owner_ref"] is not None
        }
        if review
        else {
            r["eligible_same_path_pairs"][0]["historical_current_reference"]["current_owner"][
                "path"
            ]
            for r in roster
        }
    )
    routes = [
        {"pointer": "/rows/" + str(n), "owner": x["owner"], "evidence": x["evidence"]}
        for n, x in enumerate(data["routes"]["rows"])
        if x["owner"]["path"] in paths
    ]
    require(
        data["binding_package"]["reviewed_sha256"]
        == manifest["inputs"]["binding_manifest"]["sha256"],
        "Accepted binding manifest link differs",
    )
    bindings = _acquire_binding_rows(roster, raw, data, manifest["expected"], review=review)
    selected = {
        "roster": roster,
        "cases": cases,
        "occurrences": occurrences,
        "recipes": recipes,
        **({"review_candidates": review_candidates} if review else {"owners": owners}),
        "decisions": decisions,
        "routes": routes,
        "historical_bindings": bindings,
    }
    if review:
        selected["publication_routes"] = ri.cm_publication_routes(
            manifest["inputs"]["routes"],
            captured[manifest["inputs"]["routes"]["path"]].decode("utf-8"),
            [g["candidates"] for g in review_candidates],
        )
    counts = {
        "cases": len(cases),
        "descriptors": sum(len(c["descriptors"]) for c in cases),
        "occurrences": sum(r["occurrence_count"] for r in roster),
        "recipes": len(recipes),
        "owner_pairs": len(pair_ids),
        "historical_decisions": len(decisions),
        "routes": len(routes),
    }
    for key, lane in (
        ("positive", "positive_inventory"),
        ("context_only", "context_only"),
        ("held", "held"),
    ):
        counts[key] = sum(r["expected_lanes"][lane] for r in roster)
    if review:
        counts.update(ri.candidate_counts([g["candidates"] for g in review_candidates]))
    assembled = _assemble_selected(selected, manifest["positions"], counts, review=review)
    return selected, assembled


def run_acquire(manifest_path, manifest_sha256):
    streams: dict[str, Any] = {}
    with bound_inputs(manifest_path, manifest_sha256, streams=streams) as bound:
        manifest, raw, captured, guard, state_guard, writer, refs = bound
        require(
            manifest["contract"] in {ACQUIRE_CONTRACT, KG_ACQUIRE_CONTRACT} | ri.ACQUIRE,
            "Acquisition contract required",
        )
        output = Path(manifest["output"])
        require(
            output.is_absolute() and str(output) == manifest["output"] and ".." not in output.parts,
            "Canonical absolute output required",
        )
        require(
            output.parent.parent == Path(manifest["acquisition"]["exclusions"]["root"])
            and output.parent.name.startswith("current-cohort-acquisition"),
            "Acquisition output must participate in the reservation namespace",
        )
        output_preflight(
            output, [reference(r) for r in refs] + [Path(manifest["freshness"]["git"]["root"])]
        )
        contract = manifest["contract"]
        review = contract in ri.ACQUIRE
        kg = contract in {KG_ACQUIRE_CONTRACT, ri.KG_ACQUIRE}
        acquire = _acquire_kg_selected if kg else _acquire_selected
        selected, assembled = acquire(manifest, captured, streams, review=review)
        if review:
            objects = {
                "review_roster": private_json(selected["roster"]) + b"\n",
                "review_inputs": private_json(
                    ri.envelope("kg" if kg else "cm", selected, assembled["counts"])
                )
                + b"\n",
            }
        else:
            objects = {role: canonical_json(value) + b"\n" for role, value in selected.items()}
        objects.update(
            {
                "conservation": private_json(assembled),
                "cohort_manifest": raw,
                "acquisition_scope": canonical_json(
                    {
                        "contract": manifest["contract"],
                        "independent_actual_audit_required": True,
                        "authority_context_not_selected": True,
                        **GATES,
                    }
                ),
            }
        )
        for n, ref in enumerate(manifest["provenance"]):
            objects["provenance/" + str(n)] = captured[ref["path"]]
        return publish(
            output,
            objects,
            {
                "argv": sys.argv,
                "cwd": os.getcwd(),
                "manifest_sha256": manifest_sha256,
                "contract": manifest["contract"],
            },
            writer,
            guard,
            state_guard,
            manifest["output_parent"],
        )


def run(manifest_path, manifest_sha256):
    with bound_inputs(manifest_path, manifest_sha256) as bound:
        manifest, raw, captured, guard, state_guard, writer, refs = bound
        require(
            manifest["contract"] in {CONTRACT, KG_CONTRACT} | ri.SELECTED,
            "Prepare requires audited selected inputs",
        )
        output = Path(manifest["output"])
        require(
            output.is_absolute() and str(output) == manifest["output"] and ".." not in output.parts,
            "Canonical absolute output required",
        )
        source_root = Path(manifest["freshness"]["git"]["root"])
        output_preflight(output, [reference(r) for r in refs] + [source_root])
        review = manifest["contract"] in ri.SELECTED
        if review:
            assembled, review_owners = ri.prepare_inputs(manifest, captured)
        else:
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
        if review:
            require(set(current) == set(review_owners), "Current review owner coverage differs")
            for path, item in review_owners.items():
                require(current[path] == item["raw"].encode(), "Current review owner bytes differ")
        else:
            require(
                set(current)
                == {x["raw"]["complete_delta"]["after"]["path"] for x in owners.values()},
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
        authority = (
            ri.select_review_authorities(
                manifest["authority"], lambda r: captured[r["path"]], review_owners
            )
            if review
            else select_authorities(
                manifest["authority"], lambda r: captured[r["path"]], target_ids
            )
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
                if role
                in {"conservation", "authority", "comparison", "review_inputs", "review_roster"}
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
        if manifest["contract"] == ri.CM_SELECTED:
            ri.validate_cm_prepared_packet(manifest, objects, conservation)
        primary_raw, skeptic_raw = read_ref(primary_ref), read_ref(skeptic_ref)
        primary, skeptic = read_json(primary_raw), read_json(skeptic_raw)
        paired = (
            ri.pair_reviews(packet_ref["sha256"], conservation["cases"], primary, skeptic)
            if manifest["contract"] in ri.SELECTED
            else pair_decisions(packet_ref["sha256"], conservation["cases"], primary, skeptic)
        )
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
    return _pair_decisions(packet_digest, cases, primary, skeptic, review=False)


def _pair_decisions(packet_digest, cases, primary, skeptic, *, review):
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
            document["schema"]
            == ("mim-source-review-decisions/v1" if review else "mim-cohort-decisions/v2")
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
                }
                | ({"family", "candidate_sha256", "candidate_digest_domain"} if review else set()),
                "whole-case decision",
            )
            require(
                item["case_sha256"] == c["case_sha256"]
                and item["case_digest_domain"] == c["case_digest_domain"]
                and item["owner_sha256"] == c["current_owner_sha256"],
                "Review scope differs",
            )
            if review:
                require(
                    c["review_input_schema"] == ri.SCHEMA
                    and item["family"] == c["family"] in {"cm", "kg"}
                    and item["candidate_sha256"] == c["candidate_sha256"]
                    and item["candidate_digest_domain"]
                    == c["candidate_digest_domain"]
                    == PRIVATE_JSON_DOMAIN,
                    "Review candidate/family domain differs",
                )
                ri.scope(c)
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
        "schema": "mim-paired-source-review/v1" if review else "mim-paired-preparation/v2",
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
    acquire = commands.add_parser(
        "acquire", help="acquire one finite CM or KG selection for independent audit"
    )
    acquire.add_argument("--cohort-manifest", required=True, type=Path)
    acquire.add_argument("--sha256", required=True)
    pair = commands.add_parser("pair", help="retain two frozen reviews and conservative comparison")
    for name in ("packet", "primary", "skeptic"):
        pair.add_argument("--" + name, required=True, type=Path)
        pair.add_argument("--" + name + "-sha256", required=True)
    pair.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "acquire":
            result = run_acquire(args.cohort_manifest, args.sha256)
        elif args.command == "prepare":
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
