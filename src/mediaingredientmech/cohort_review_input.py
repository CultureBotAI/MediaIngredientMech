"""Closed factual review-input domain for changed or unresolved owners (#1431).

This module adds no scientific decision or filesystem writer. Its functions are
called only by the explicitly named review-input contracts in cohort_packet.
Original source/native hash domains and the restrictive legacy APIs stay intact.
"""

import re
from pathlib import Path
from typing import Any

from mediaingredientmech import cohort_packet as p

CM_ACQUIRE = "culturemech-v3-review-input-acquisition/v1"
KG_ACQUIRE = "kg-source-review-input-acquisition/v1"
CM_SELECTED = "culturemech-v3-review-input/v1"
KG_SELECTED = "kg-source-review-input/v1"
ACQUIRE = {CM_ACQUIRE, KG_ACQUIRE}
SELECTED = {CM_SELECTED, KG_SELECTED}
SELECTED_ROLES = {"review_inputs", "acquisition_manifest", "acquisition_source_manifest"}
POLICY = "explicit-whole-source-review-input/v1"
SCHEMA = "mim-source-review-inputs/v1"
CANDIDATE_SCHEMA = "mim-review-owner-candidate/v1"
SCOPE = {
    "historical_disposition_preserved": True,
    "historical_approval_inherited": False,
    "current_verdict": None,
    "requires_current_review": True,
    "current_owner_selection": None,
}
CANDIDATE_FIELDS = {
    "schema",
    "kind",
    "candidate_index",
    "reference",
    "historical_owner_ref",
    "historical_owner_raw",
    "current_owner_ref",
    "current_owner_raw",
    "owner_pair",
    "typed_delta",
    *SCOPE,
}
COUNTS = {
    "historical_records",
    "owner_candidate_links",
    "bound_owner_pairs",
    "current_records",
    "unbound_candidates",
    "zero_candidate_cases",
}


def scope(value):
    for key, expected in SCOPE.items():
        p.require(key in value and p.same(value[key], expected), "Review input invents a decision")


def relative_owner(value):
    p.text(value, "owner path")
    path = Path(value)
    p.require(not path.is_absolute() and ".." not in path.parts, "Invalid owner route")
    return path


def owner_delta(before, after):
    """Full reversible typed values, including absent keys and ordering."""
    changed = [
        key
        for key in sorted(before.keys() | after.keys())
        if (key in before) != (key in after) or p.typed(before.get(key)) != p.typed(after.get(key))
    ]
    return {
        "domain": "mim-complete-typed-yaml-delta/v1",
        "before": p.typed(before),
        "after": p.typed(after),
        "changed_fields": changed,
    }


def validate_candidates(candidates, references):
    p.require(type(candidates) is list and type(references) is list, "Candidate array required")
    p.require(
        p.same([c["reference"] for c in candidates], references),
        "Candidate order/multiplicity differs",
    )
    for index, c in enumerate(candidates):
        p.closed(c, CANDIDATE_FIELDS, "review owner candidate")
        scope(c)
        p.integer(c["candidate_index"], "candidate index")
        p.require(
            c["schema"] == CANDIDATE_SCHEMA and c["candidate_index"] == index,
            "Candidate schema/index differs",
        )
        ref = c["reference"]
        p.require(ref["selected_current_owner"] is False, "Historical candidate was selected")
        relative_owner(ref["historical_owner_path"])
        oldref = c["historical_owner_ref"]
        p.reference(oldref)
        oldraw = c["historical_owner_raw"].encode("utf-8")
        p.require(
            len(oldraw) == oldref["bytes"]
            and p.content_sha256(oldraw) == oldref["sha256"] == ref["historical_owner_sha256"],
            "Historical owner bytes differ",
        )
        old = p.yaml_value(oldraw)
        if c["kind"] == "UNBOUND_CURRENT_ROUTE":
            p.require(
                ref["current_owner"] is None
                and all(
                    c[k] is None
                    for k in ("current_owner_ref", "current_owner_raw", "owner_pair", "typed_delta")
                ),
                "Unbound route invented a current owner",
            )
        else:
            p.require(
                c["kind"] == "BOUND_CURRENT_OWNER" and type(ref["current_owner"]) is dict,
                "Unknown candidate kind",
            )
            current = ref["current_owner"]
            relative_owner(current["path"])
            newref, pair = c["current_owner_ref"], c["owner_pair"]
            p.reference(newref)
            newraw = c["current_owner_raw"].encode("utf-8")
            p.require(
                len(newraw) == newref["bytes"]
                and p.content_sha256(newraw) == newref["sha256"] == current["sha256"],
                "Current owner bytes differ",
            )
            p.require(
                p.same(p.content_pin(pair["before"]), oldref)
                and p.same(p.content_pin(pair["after"]), newref)
                and pair["historical_owner_path"] == ref["historical_owner_path"],
                "Bound owner delta route differs",
            )
            p.text(pair["pair_id"], "owner pair ID")
            new = p.yaml_value(newraw)
            p.require(
                p.same(c["typed_delta"], owner_delta(old, new)),
                "Complete typed owner delta differs",
            )
    return candidates


def capture_candidates(row, deltas, owner_refs, captured, root, routes):
    """Use declared routes only. A null route is not an exhaustive absence claim."""
    result, used = [], set()
    for index, ref in enumerate(row["historical_owner_candidates"]):
        relative_owner(ref["historical_owner_path"])
        current = ref["current_owner"]
        pair = None
        qualified = [
            r
            for r in routes
            if r["historical_owner_path"] == ref["historical_owner_path"]
            and r["historical_owner_sha256"] == ref["historical_owner_sha256"]
        ]
        p.require(len(qualified) == 1, "Historical owner route absent/ambiguous")
        original_pin = qualified[0]["source"]
        if current is None:
            matches = [r for r in owner_refs.values() if p.same(r, original_pin)]
            p.require(len(matches) == 1, "Historical unbound owner route absent/ambiguous")
            oldref, newref = matches[0], None
        else:
            path = str(root / relative_owner(current["path"]))
            matches = [
                d
                for d in deltas
                if d["historical_owner_path"] == ref["historical_owner_path"]
                and d["before"]["sha256"] == ref["historical_owner_sha256"]
                and d["after"]["sha256"] == current["sha256"]
                and d["after"]["path"] == path
            ]
            p.require(len(matches) == 1, "Bound review owner delta absent/ambiguous")
            pair = matches[0]
            oldref, newref = p.content_pin(pair["before"]), p.content_pin(pair["after"])
            p.require(p.same(oldref, original_pin), "Historical route/delta differs")
        raw: dict[str, Any] = {}
        for name, pin in (("historical", oldref), ("current", newref)):
            if pin is None:
                raw[name] = None
                continue
            p.require(p.same(owner_refs.get(pin["path"]), pin), "Unbound owner content pin")
            body = captured[pin["path"]]
            p.require(
                len(body) == pin["bytes"] and p.content_sha256(body) == pin["sha256"],
                "Captured owner bytes differ",
            )
            raw[name] = body.decode("utf-8")
            used.add(pin["path"])
        delta = (
            None
            if newref is None
            else owner_delta(
                p.yaml_value(raw["historical"].encode()), p.yaml_value(raw["current"].encode())
            )
        )
        result.append(
            {
                "schema": CANDIDATE_SCHEMA,
                "kind": "UNBOUND_CURRENT_ROUTE" if current is None else "BOUND_CURRENT_OWNER",
                "candidate_index": index,
                "reference": ref,
                "historical_owner_ref": oldref,
                "historical_owner_raw": raw["historical"],
                "current_owner_ref": newref,
                "current_owner_raw": raw["current"],
                "owner_pair": pair,
                "typed_delta": delta,
                **SCOPE,
            }
        )
    validate_candidates(result, row["historical_owner_candidates"])
    # No selected owner, even for a single candidate.
    return result, None, used


def candidate_counts(groups):
    flat = [c for group in groups for c in group]
    pairs: dict[str, Any] = {}
    records: dict[str, Any] = {}
    for c in flat:
        for key in ("historical_owner_ref", "current_owner_ref"):
            ref = c[key]
            if ref is not None:
                p.require(
                    ref["path"] not in records or p.same(records[ref["path"]], ref),
                    "Conflicting owner content at one path",
                )
                records[ref["path"]] = ref
        if c["owner_pair"] is not None:
            pair = c["owner_pair"]
            p.require(
                pair["pair_id"] not in pairs or p.same(pairs[pair["pair_id"]], pair),
                "Conflicting review owner pair",
            )
            pairs[pair["pair_id"]] = pair
    return {
        "historical_records": len(
            {
                (c["reference"]["historical_owner_path"], c["historical_owner_ref"]["sha256"])
                for c in flat
            }
        ),
        "owner_candidate_links": len(flat),
        "bound_owner_pairs": len(pairs),
        "current_records": len(
            {
                (c["current_owner_ref"]["path"], c["current_owner_ref"]["sha256"])
                for c in flat
                if c["current_owner_ref"] is not None
            }
        ),
        "unbound_candidates": sum(c["kind"] == "UNBOUND_CURRENT_ROUTE" for c in flat),
        "zero_candidate_cases": sum(not group for group in groups),
    }


def case_scope(candidates, family):
    bound = {
        c["current_owner_ref"]["sha256"] for c in candidates if c["current_owner_ref"] is not None
    }
    # Multiple historical records never become a singleton merely because bytes
    # happen to coincide. Repeated links to the same complete pair are preserved.
    pairs = {c["owner_pair"]["pair_id"] for c in candidates if c["owner_pair"] is not None}
    resolvable = (
        bool(candidates)
        and len(pairs) == 1
        and len(bound) == 1
        and all(c["kind"] == "BOUND_CURRENT_OWNER" for c in candidates)
    )
    return {
        **SCOPE,
        "review_input_schema": SCHEMA,
        "family": family,
        "candidate_digest_domain": p.PRIVATE_JSON_DOMAIN,
        "candidate_sha256": p.private_digest(candidates),
        "current_owner_sha256": next(iter(bound)) if resolvable else None,
        "owner_candidates": candidates,
    }


def selected_roster(data, positions, spec, exclusions, family):
    p.require(spec["policy"] == POLICY and spec["family"] == family, "Review family/policy differs")
    p.require(
        type(positions) is list and positions and positions == sorted(set(positions)),
        "Review positions must be ordered/unique",
    )
    for pos in positions:
        p.integer(pos, "review position", 1)
    indexed = p.unique(data["readiness"], lambda r: r["source_position"], "readiness position")
    excluded = set()
    for roster in exclusions:
        p.require(type(roster) is list, "Invalid prior roster")
        for r in roster:
            p.integer(r["source_position"], "prior source position", 1)
            excluded.add(r["source_position"])
    coverage = data["review_coverage"]["cases"]
    p.require(type(coverage) is list, "Invalid prior review coverage")
    seen = set()
    for r in coverage:
        pos = r["source_position"]
        p.integer(pos, "reviewed position", 1)
        p.require(
            pos not in seen
            and r["family"] in {"cm", "kg"}
            and indexed[pos]["family"] == r["family"]
            and indexed[pos]["source_id"] == r["source_id"],
            "Prior review lineage differs",
        )
        seen.add(pos)
    p.require(not (excluded | seen).intersection(positions), "Review case already assigned")
    result = []
    for pos in positions:
        r = indexed[pos]
        p.require(
            r["family"] == family
            and r["current_R"] is None
            and r["current_owner_selection"] is None
            and r["current_scientific_assessment"] is False,
            "Readiness claims current approval",
        )
        result.append(r)
    p.unique(result, lambda r: r["source_id"], "review source identity")
    if family == "cm":
        coverage = p.unique(data["coverage"], lambda r: r["case_id"], "case reconstruction")
        for r in result:
            cv = coverage[r["original_case_id"]]
            p.require(
                cv["exact_reconstruction"] is True
                and cv["full_case_sha256"] == r["accepted_case_sha256"]
                and p.same(cv["occurrence_count"], r["occurrence_count"])
                and p.same(cv["lanes"], r["expected_lanes"]),
                "CM reconstruction differs",
            )
    return result


def cm_roster(readiness):
    """Retain full readiness as provenance, with only literal source projections."""
    result = []
    for r in readiness:
        p.integer(r["occurrence_count"], "CM occurrence count")
        p.closed(r["expected_lanes"], {"positive_inventory", "context_only", "held"}, "CM lanes")
        for count in r["expected_lanes"].values():
            p.integer(count, "CM lane count")
        result.append(
            {
                **{
                    k: r[k]
                    for k in (
                        "source_position",
                        "source_label",
                        "source_id",
                        "original_case_id",
                        "accepted_case_sha256",
                        "occurrence_count",
                        "expected_lanes",
                    )
                },
                "historical_owner_candidates": r["historical_owner_candidates"],
                "complete_readiness": r,
                "source_provenance": {
                    "historical_decision_input": r["historical_CM_decision"],
                    "historical_author_decisions": r["historical_author_decisions"],
                },
                **SCOPE,
            }
        )
    return result


def cm_candidate_lineage(case, roster, candidates, historical_row):
    """The native candidate set and historical binding row are different units."""
    validate_candidates(candidates, roster["historical_owner_candidates"])
    native = case["candidate"]
    paths = [c["reference"]["historical_owner_path"] for c in candidates]
    p.require(paths == native["owners"], "CM native candidate membership/order differs")
    # NO_ACTIVE/AMBIGUOUS uses the original source manifest sentinel; never
    # fabricate a selected owner from the first candidate.
    if "owner_record" in native:
        p.require(
            len(candidates) == 1
            and native["owner_record"] == paths[0]
            and native["owner_record_sha256"] == candidates[0]["historical_owner_ref"]["sha256"],
            "CM native unique owner differs",
        )
    decision = roster["source_provenance"]["historical_decision_input"]["decision"]
    p.require(
        historical_row["owner_record"] == decision["owner_record"]
        and historical_row["disposition"] == decision["disposition"],
        "Historical row/decision differs",
    )
    for key in ("owner_record", "owner_record_sha256"):
        if key in native:
            p.require(historical_row[key] == native[key], "Historical binding owner differs")
    p.require(
        historical_row["payload_sha256"] == roster["accepted_case_sha256"],
        "Historical source payload differs",
    )


def envelope(family, selected, counts):
    return {"schema": SCHEMA, "family": family, "selected": selected, "counts": counts, **SCOPE}


def cm_publication_routes(source, raw_utf8, groups):
    """Derive coverage from the complete pinned table, never an absence assertion."""
    p.reference(source)
    p.require(type(raw_utf8) is str, "Publication route table text required")
    raw = raw_utf8.encode("utf-8")
    p.require(
        len(raw) == source["bytes"] and p.content_sha256(raw) == source["sha256"],
        "Publication route table bytes differ",
    )
    table = p.read_json(raw)
    p.require(type(table) is dict and type(table.get("rows")) is list, "Route table rows required")
    by_path: dict[str, list[dict[str, Any]]] = {}
    for index, row in enumerate(table["rows"]):
        p.require(type(row) is dict and type(row.get("owner")) is dict, "Route row owner required")
        owner = row["owner"]
        relative_owner(owner["path"])
        p.require(
            type(owner.get("sha256")) is str
            and re.fullmatch("[0-9a-f]{64}", owner["sha256"])
            and type(row.get("evidence")) is list,
            "Invalid captured route row",
        )
        by_path.setdefault(owner["path"], []).append(
            {"pointer": "/rows/" + str(index), "complete_row": row}
        )
    current: dict[str, Any] = {}
    for candidates in groups:
        for candidate in candidates:
            pin = candidate["current_owner_ref"]
            if pin is None:
                continue
            p.reference(pin)
            path = candidate["reference"]["current_owner"]["path"]
            relative_owner(path)
            p.require(
                candidate["reference"]["current_owner"]["sha256"] == pin["sha256"]
                and (path not in current or p.same(current[path], pin)),
                "Conflicting publication route owner",
            )
            current[path] = pin
    coverage = []
    for path, pin in sorted(current.items()):
        matches = by_path.get(path, [])
        p.require(
            all(item["complete_row"]["owner"]["sha256"] == pin["sha256"] for item in matches),
            "Stale captured publication route owner",
        )
        coverage.append(
            {
                "owner_path": path,
                "owner": pin,
                "status": (
                    "PRESENT_IN_CAPTURED_ROUTE_TABLE"
                    if matches
                    else "ABSENT_FROM_CAPTURED_ROUTE_TABLE"
                ),
                "routes": matches,
                "scope": "EXACT_CAPTURED_TABLE_ONLY",
                "scientific_support": False,
                "current_owner_selection": None,
            }
        )
    return {
        "schema": "mim-cm-publication-route-coverage/v1",
        "source": source,
        "raw_utf8": raw_utf8,
        "coverage": coverage,
    }


def validate_cm_publication_routes(value, groups, routes):
    p.closed(value, {"schema", "source", "raw_utf8", "coverage"}, "CM publication route coverage")
    expected = cm_publication_routes(value["source"], value["raw_utf8"], groups)
    p.require(p.same(value, expected), "CM publication route coverage differs")
    table = p.read_json(value["raw_utf8"].encode("utf-8"))
    paths = {item["owner_path"] for item in expected["coverage"]}
    projected = [
        {"pointer": "/rows/" + str(index), "owner": row["owner"], "evidence": row["evidence"]}
        for index, row in enumerate(table["rows"])
        if row["owner"]["path"] in paths
    ]
    p.require(p.same(routes, projected), "Complete captured publication routes differ")


def unpack(value, family):
    p.closed(value, {"schema", "family", "selected", "counts", *SCOPE}, "review input envelope")
    scope(value)
    p.require(
        value["schema"] == SCHEMA and value["family"] == family, "Review input family differs"
    )
    return value["selected"], value["counts"]


def prepare_inputs(manifest, captured):
    """Bind the actual acquisition objects and its original current-input guards."""
    refs = manifest["inputs"]
    packet = p.read_json(captured[refs["acquisition_manifest"]["path"]])
    original = p.read_json(captured[refs["acquisition_source_manifest"]["path"]])
    p.require(
        packet["schema"] == "mim-cohort-packet-manifest/v2"
        and all(p.same(packet[k], v) for k, v in p.GATES.items()),
        "Review acquisition claims approval",
    )
    for key, role in (
        ("review_inputs", "review_inputs"),
        ("acquisition_source_manifest", "cohort_manifest"),
    ):
        pin = packet["objects"][role]
        p.require(
            pin["path"] == pin["sha256"] + ".blob"
            and p.same(
                refs[key],
                dict(
                    pin, path=str(Path(refs["acquisition_manifest"]["path"]).parent / pin["path"])
                ),
            ),
            "Actual review acquisition object differs",
        )
    p.require(
        packet["private_object_encoding"].get("review_inputs") == p.PRIVATE_JSON_DOMAIN,
        "Review acquisition encoding differs",
    )
    family = "cm" if manifest["contract"] == CM_SELECTED else "kg"
    p.require(
        original["contract"] == (CM_ACQUIRE if family == "cm" else KG_ACQUIRE)
        and p.same(original["positions"], manifest["positions"]),
        "Review acquisition family/positions differ",
    )
    before = original["freshness"]
    now = manifest["freshness"]
    for key in ("git", "runtime", "writer"):
        p.require(p.same(before[key], now[key]), "Original review input boundary differs")
    metadata = p.unique(now["metadata"], lambda r: r["path"], "review metadata path")
    for ref in before["metadata"]:
        p.require(p.same(metadata.get(ref["path"]), ref), "Original review input state omitted")
    p.require(
        p.same(original["current_owners"], manifest["current_owners"]),
        "Original review owner route set differs",
    )
    p.require(manifest["provenance"], "Independent actual-audit provenance required")
    data, counts = unpack(p.read_private_json(captured[refs["review_inputs"]["path"]]), family)
    p.require(p.same(counts, manifest["expected"]), "Review acquisition counts differ")
    if family == "cm":
        p.require(
            p.same(data["publication_routes"]["source"], original["inputs"]["routes"]),
            "Original publication route source differs",
        )
        assembled = p._assemble_selected(data, manifest["positions"], counts, review=True)
        groups = [g["candidates"] for g in data["review_candidates"]]
    else:
        assembled, _ = p._assemble_kg(data, manifest["positions"], counts, review=True)
        groups = [s["owner_candidates"] for s in data["selected"]]
    return assembled, owners_for_authority(groups)


def validate_cm_prepared_packet(manifest, objects, conservation):
    """Pair validation reconstructs the captured review inputs, including absence."""
    captured = {}
    for role, ref in manifest["inputs"].items():
        raw = objects[role]
        p.require(
            len(raw) == ref["bytes"] and p.content_sha256(raw) == ref["sha256"],
            "Prepared CM review input bytes differ",
        )
        captured[ref["path"]] = raw
    assembled, _ = prepare_inputs(manifest, captured)
    p.require(p.same(assembled, conservation), "Prepared CM conservation differs")


def validate_cm_roster(roster):
    for r in roster:
        scope(r)
        p.require(p.same(cm_roster([r["complete_readiness"]])[0], r), "CM full readiness differs")


def validate_owner_routes(routes, refs, roster):
    p.require(type(routes) is list, "Owner route list required")
    keys = []
    for r in routes:
        p.closed(
            r,
            {"historical_owner_path", "historical_owner_sha256", "source"},
            "historical byte route",
        )
        relative_owner(r["historical_owner_path"])
        p.reference(r["source"])
        p.require(
            r["source"]["sha256"] == r["historical_owner_sha256"]
            and any(p.same(r["source"], ref) for ref in refs),
            "Historical route pin differs",
        )
        keys.append((r["historical_owner_path"], r["historical_owner_sha256"]))
    wanted = {
        (c["historical_owner_path"], c["historical_owner_sha256"])
        for r in roster
        for c in r["historical_owner_candidates"]
    }
    p.require(
        len(keys) == len(set(keys)) and set(keys) == wanted, "Historical route coverage differs"
    )


def pair_reviews(packet_digest, cases, primary, skeptic):
    return p._pair_decisions(packet_digest, cases, primary, skeptic, review=True)


def owners_for_authority(groups):
    """All bound current candidates; unbound historical candidates remain explicit."""
    owners: dict[str, Any] = {}
    for candidates in groups:
        for c in candidates:
            if c["current_owner_ref"] is not None:
                pin = c["current_owner_ref"]
                value = {
                    "ref": pin,
                    "raw": c["current_owner_raw"],
                    "value": p.yaml_value(c["current_owner_raw"].encode()),
                }
                p.require(
                    pin["path"] not in owners
                    or (
                        p.same(owners[pin["path"]]["ref"], pin)
                        and owners[pin["path"]]["raw"] == value["raw"]
                    ),
                    "Conflicting current owner payload",
                )
                owners[pin["path"]] = value
    return owners


def registry_self_target(value):
    """Recognize a recorded local handle, without certifying its scientific identity."""
    mapping = value.get("ontology_mapping")
    target = mapping.get("ontology_id") if type(mapping) is dict else None
    if (
        type(target) is str
        and target == value.get("identifier")
        and re.fullmatch(r"kgmicrobe\.(?:ingredient|compound):[A-Za-z0-9_][A-Za-z0-9_.-]*", target)
    ):
        return target
    return None


def authority_requirements(owners):
    """Separate actual external assertions from permanent local record identity."""
    external, local = set(), {}
    for path, item in owners.items():
        p.reference(item["ref"])
        raw = item["raw"].encode()
        p.require(
            path == item["ref"]["path"]
            and len(raw) == item["ref"]["bytes"]
            and p.content_sha256(raw) == item["ref"]["sha256"]
            and p.same(p.typed(p.yaml_value(raw)), p.typed(item["value"])),
            "Current authority owner bytes differ",
        )
        value = item["value"]
        identifier = value["identifier"]
        p.text(identifier, "current owner identifier")
        additional = value.get("additional_ontology_mappings")
        if additional is not None:
            p.require(type(additional) is list, "Invalid additional ontology mappings")
            for assertion in additional:
                p.require(type(assertion) is dict, "Invalid additional ontology assertion")
                additional_target = assertion.get("ontology_id")
                p.text(additional_target, "additional ontology target")
                # This is factual capture coverage, including WITHHOLD proposals.
                # The complete owner retains each predicate, evidence and status;
                # selecting its authority does not approve the assertion.
                external.add(additional_target)
        mapping = value.get("ontology_mapping")
        p.require(mapping is None or type(mapping) is dict, "Invalid current ontology mapping")
        target = mapping.get("ontology_id") if mapping else None
        if target is not None:
            p.text(target, "current ontology target")
            if registry_self_target(value) is None:
                external.add(target)
                continue
        local_identifier = (
            re.fullmatch(r"UNMAPPED_[0-9]+", identifier) is not None
            or identifier == value.get("mim_id")
            or identifier.startswith(("kgmicrobe.ingredient:", "kgmicrobe.compound:"))
        )
        if local_identifier:
            # Literal MappingStatusEnum values; status is evidence, not approval.
            p.require(
                type(value.get("mapping_status")) is str
                and value["mapping_status"]
                in {
                    "MAPPED",
                    "UNMAPPED",
                    "PENDING_REVIEW",
                    "IN_PROGRESS",
                    "NEEDS_EXPERT",
                    "AMBIGUOUS",
                    "REJECTED",
                },
                "Invalid local-record review state",
            )
            mim = value.get("mim_id")
            p.require(
                type(mim) is str and re.fullmatch(r"MIM:[0-9]{7}", mim),
                "Local review authority requires a permanent MIM ID",
            )
            local[path] = item
        else:
            # An asserted external primary identifier still requires coverage,
            # even when no separate ontology_mapping object is populated.
            external.add(identifier)
    return external, local


def select_review_authorities(spec, read, owners):
    p.closed(
        spec, {"declarations", "documents", "tables", "local_records"}, "review authority scope"
    )
    external, local = authority_requirements(owners)
    p.require(type(spec["local_records"]) is list, "Local record authority list required")
    for entry in spec["local_records"]:
        p.require(type(entry) is dict and "owner" in entry, "Invalid local record authority")
        p.reference(entry["owner"])
    records = p.unique(spec["local_records"], lambda r: r["owner"]["path"], "local authority owner")
    p.require(set(records) == set(local), "Local authority owner coverage differs")
    selected = []
    for path, entry in records.items():
        owner = local[path]
        self_target = registry_self_target(owner["value"])
        fields = {
            "owner",
            "mim_id",
            "mapping_status",
            "scope",
            "external_target",
            "scientific_support",
        }
        if self_target is not None:
            fields.add("registry_self_target")
        p.closed(entry, fields, "local record authority")
        scope = (
            "CURRENT_LOCAL_REGISTRY_SELF_ASSERTION_ONLY"
            if self_target is not None
            else "CURRENT_LOCAL_RECORD_ONLY"
        )
        p.require(
            p.same(entry["owner"], owner["ref"])
            and entry["mim_id"] == owner["value"]["mim_id"]
            and p.same(entry["mapping_status"], owner["value"]["mapping_status"])
            and entry["scope"] == scope
            and (self_target is None or entry["registry_self_target"] == self_target)
            and entry["external_target"] is None
            and entry["scientific_support"] is False,
            "Local record authority claims an external match/support",
        )
        selected.append({**entry, "complete_raw_utf8": owner["raw"]})
    result = p.select_authorities(
        {k: spec[k] for k in ("declarations", "documents", "tables")}, read, external
    )
    result["local_records"] = selected
    return result
