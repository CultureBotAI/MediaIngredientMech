"""Verify the native registry, aggregate and historical CAS invariants of intake evidence.

This module reads evidence; it does not create a completed curation endpoint.
"""

import hashlib
import json

import yaml  # type: ignore[import-untyped]

from mediaingredientmech.curate import stable_sssom_publication as publication
from mediaingredientmech.mapping_scope import _unique_mapping
from mediaingredientmech.stable_ids import build_record_index, parse_registry, validate_records
from mediaingredientmech.validation.semantic_owner_transition import check_aggregate_members

try:
    from yaml import CSafeLoader as _YamlBase
except ImportError:
    from yaml import SafeLoader as _YamlBase


class UniqueLoader(_YamlBase):
    """Use native duplicate-key rejection while streaming historical data through libyaml."""


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)


def load_record(raw):
    return yaml.load(raw, Loader=UniqueLoader)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def inventory_digest(pins):
    raw = json.dumps(pins, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return sha(raw)


def check_live_owner_inventory(files, expected):
    require(
        publication.native().hashes(files) == expected,
        "live owner paths or bytes differ from the complete acquisition",
    )


def validate_registry_and_aggregates(records, ledger, lifecycle, collections, excluded):
    registry = parse_registry(ledger, lifecycle)
    validate_records(registry, records)
    build_record_index(records)
    for category, collection in collections.items():
        check_aggregate_members(collection, records, category, excluded)


def verify_cas_withdrawals(claims, endpoint_ref, manifest, request, receipt, read):
    """Run publication's withdrawal proof against the archived original owner bytes."""
    require(
        claims["source_correction"] == endpoint_ref,
        "historical claims selected a different endpoint",
    )
    before = {}
    for op in request["operations"]:
        name = op["before"]["path"]
        ref = receipt["beforeimages"][name]
        raw = read(ref["path"])
        require(
            sha(raw)
            == ref["sha256"]
            == op["before"]["sha256"]
            == manifest["before_inventory"][name],
            "native archived owner beforeimage differs: " + name,
        )
        before[op["mim_id"]] = raw
    publication._cas_source_withdrawals(
        claims,
        [
            {
                "operations": request["operations"],
                "before": manifest["before_inventory"],
                "after": manifest["after_inventory"],
                "selected_before": before,
            }
        ],
    )


def validate_current_scope_review(review, pin, gap, revision):
    """Keep today's validated field assessment distinct from an original application."""
    (target,) = review["targets"]
    assessments = [
        a
        for a in review["assessments"]
        if a["target_ids"] == [target["target_id"]] and a["outcome"] == "supported"
    ]
    evidence = {e["evidence_id"]: e for e in review["evidence"]}
    checks = [
        c for c in review["checks"] if c["required"] and target["target_id"] in c["target_ids"]
    ]
    require(
        review["source"]["git_revision"] == revision
        and review["source"]["state"] == "git_commit"
        and review["scientific_review"] is True
        and review["completion"] == "completed"
        and review["verdict"] == "pass_with_limitations"
        and target["path"] == gap["path"]
        and target["selector"] == "components[component_id=CHEBI:16133].reference_scope"
        and len(assessments) == 1
        and checks
        and all(c["status"] == "passed" for c in checks)
        and any(
            evidence[i]["reference"] == gap["path"]
            and evidence[i]["snapshot_sha256"] == gap["postimage_sha256"]
            for i in assessments[0]["evidence_ids"]
        ),
        "current scope review does not bind this candidate owner and field",
    )
    return {
        "owner": gap["owner"],
        "path": gap["path"],
        "candidate_owner_sha256": gap["postimage_sha256"],
        "current_native_review_sha256": pin,
        "historical_application_receipt": None,
    }
