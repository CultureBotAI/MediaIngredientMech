"""Explicit sibling and primary-registry roles for authenticated native rows (#1972).

The original sibling adapter remains unchanged. The primary role uses the
existing native primary reader, then admits only the same five metadata fields.
Neither role supplies a publication or release disposition.
"""

import copy
import json
import re
from datetime import date

import yaml

from mediaingredientmech import primary_mapping_methods as primary
from mediaingredientmech.curate import registry_rows as sibling

INDEX = "reports/registry_roles_publication/admissions.json"
CAPABILITY = "reviewed-registry-roles-sssom-admission-v1"
SIBLING = "registry_sibling"
PRIMARY = "primary_registry"


def _encoded(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False).encode()


def entries(raw):
    value = json.loads(raw, object_pairs_hook=primary._unique)
    sibling.require(
        isinstance(value, dict)
        and set(value) == {"schema_version", "entries"}
        and type(value["schema_version"]) is int
        and value["schema_version"] == 2
        and isinstance(value["entries"], list)
        and value["entries"],
        "explicit role index version 2 required",
    )
    reduced = []
    for item in value["entries"]:
        sibling.require(
            isinstance(item, dict) and item.get("registry_role") in {SIBLING, PRIMARY},
            "explicit supported registry role required",
        )
        reduced.append({k: v for k, v in item.items() if k != "registry_role"})
    # Preserve the existing strict field/path/digest and unique-subject checks.
    sibling.entries(_encoded({"schema_version": 1, "entries": reduced}))
    return value["entries"]


def _primary(item, entry, *, read, parse_review_bundle, source_provenance):
    require = sibling.require
    require(
        sibling.digest(entry) == item["input_sha256"], "complete native selection preimage differs"
    )
    require(
        entry["disposition"] is None and entry["reason"] is None,
        "registry metadata admission cannot inherit a publication vote",
    )
    generated = entry["candidate_row"]
    require(
        isinstance(generated, dict) and sibling.digest(generated) == item["generated_row_sha256"],
        "generated row differs",
    )
    require(
        any(
            sibling.digest(h["row"]) == item["historical_row_sha256"] for h in entry["before_rows"]
        ),
        "held historical row absent",
    )
    owner_ref, proposal_ref = item["owner"], item["proposal"]
    owner = yaml.safe_load(read(owner_ref["path"], owner_ref["sha256"]))
    proposal = json.loads(
        read(proposal_ref["path"], proposal_ref["sha256"]), object_pairs_hook=primary._unique
    )
    require(
        proposal["owner_path"] == entry["owner"] == owner_ref["path"]
        and proposal["owner_sha256"] == entry["owner_sha256"] == owner_ref["sha256"]
        and proposal["historical_held_registry_sha256"] == item["historical_row_sha256"],
        "proposal or exact native owner binding differs",
    )
    native_item = {k: v for k, v in item.items() if k not in sibling.EXTRA | {"registry_role"}}
    index = _encoded({"schema_version": 1, "entries": [native_item]})
    captured = {primary.SCHEMA: read(primary.SCHEMA, None)}
    for role in primary.ROLES:
        ref = item[role]
        captured[ref["path"]] = read(ref["path"], ref["sha256"])
        if role in {"primary", "skeptic"}:
            path = primary._markdown(ref)
            captured[path] = read(path, ref["markdown_sha256"])
    reports = {}

    def parse(path, raw, markdown, schema):
        report = parse_review_bundle(path, raw, markdown, schema)
        require(
            source_provenance(report)["status"] not in {"invalid", "unverified"},
            "invalid native review provenance",
        )
        for ref in report["source"]["inputs"]:
            read(ref["path"], ref["sha256"])
        reports[path] = report
        return report

    # This genuine native reader enforces the primary ontology target, full row,
    # generated preimage, owner, native pair, target scope and independent skeptic.
    accepted = primary.load_reviewed(index, captured, parse_review_bundle=parse)[item["subject_id"]]
    row = accepted.reviewed_row
    require(
        row["object_id"] == owner["identifier"] == owner["ontology_mapping"]["ontology_id"]
        and re.fullmatch(r"kgmicrobe\.compound:[A-Za-z0-9_]+", row["object_id"])
        and row["predicate_id"] == "skos:exactMatch"
        and row["object_source"] == "kgm:compound"
        and row["subject_label"] == row["object_label"] == owner["preferred_term"],
        "reviewed row is not the exact primary registry identifier",
    )
    require(
        all(row[k] == generated[k] for k in primary.FIELDS - sibling.METADATA),
        "review would change identity or unreviewed ancillary fields",
    )
    require(
        row["mapping_justification"] == "semapv:MappingReview" and row["confidence"] == "",
        "this admission requires MappingReview without inherited confidence",
    )
    require(
        date.fromisoformat(row["mapping_date"]).isoformat() == row["mapping_date"],
        "invalid review date",
    )
    sibling._authority(item, row, read)
    before = copy.deepcopy(entry)
    entry["proposed_row"] = row
    entry["registry_row_admission"] = {
        "index_entry_sha256": sibling.digest(item),
        "input_sha256": item["input_sha256"],
        "prior_selection": before,
        "reviewed_row_sha256": sibling.digest(row),
        "reviewers": [
            reports[item[role]["path"]]["reviewer"]["identity"] for role in ("primary", "skeptic")
        ],
        "scope": "metadata of the exact generated primary registry identifier; no publication or release disposition",
    }


def apply(index_raw, selection, *, read, parse_review_bundle, schema, source_provenance):
    """Apply only explicitly selected and independently proven registry roles."""
    result, pins = copy.deepcopy(selection), {}
    sibling.require(
        len({entry["entry_id"] for entry in result["rows"]}) == len(result["rows"]),
        "duplicate native selection entry",
    )

    def checked(path, expected):
        raw = read(path, expected)
        sibling.require(isinstance(raw, bytes), "missing captured input: " + path)
        actual = primary._digest(raw)
        sibling.require(expected is None or actual == expected, "missing or changed input: " + path)
        sibling.require(
            path not in pins or pins[path] == actual, "conflicting captured input digests"
        )
        pins[path] = actual
        return raw

    for item in entries(index_raw):
        found = [e for e in result["rows"] if e["entry_id"] == item["entry_id"]]
        sibling.require(len(found) == 1, "missing or duplicated native selection entry")
        owner_ref = item["owner"]
        owner = yaml.safe_load(checked(owner_ref["path"], owner_ref["sha256"]))
        equal = owner["identifier"] == owner["ontology_mapping"]["ontology_id"]
        sibling.require(
            equal == (item["registry_role"] == PRIMARY),
            "selected registry role contradicts the frozen owner",
        )
        if item["registry_role"] == SIBLING:
            legacy = {k: v for k, v in item.items() if k != "registry_role"}
            result, _ = sibling.apply(
                _encoded({"schema_version": 1, "entries": [legacy]}),
                result,
                read=checked,
                parse_review_bundle=parse_review_bundle,
                schema=schema,
                source_provenance=source_provenance,
            )
        else:
            _primary(
                item,
                found[0],
                read=checked,
                parse_review_bundle=parse_review_bundle,
                source_provenance=source_provenance,
            )
        admitted = next(e for e in result["rows"] if e["entry_id"] == item["entry_id"])
        admitted["registry_row_admission"]["registry_role"] = item["registry_role"]
        admitted["registry_row_admission"]["role_index_entry_sha256"] = sibling.digest(item)
    return result, pins
