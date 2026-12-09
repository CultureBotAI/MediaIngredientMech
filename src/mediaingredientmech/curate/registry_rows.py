"""Bind paired registry-row reviews to a complete native publication selection.

This admits only metadata of an already generated exact local-compound sibling.
It preserves every original selection entry, historical token and mandatory hold.
No installation or external release disposition is supplied here.
"""

import copy
import csv
import io
import json
import re
from datetime import date
from pathlib import PurePosixPath

import yaml

from mediaingredientmech import primary_mapping_methods as primary

INDEX = "reports/registry_publication/admissions.json"
CAPABILITY = "reviewed-registry-sibling-sssom-publication-v1"
METADATA = {"mapping_justification", "confidence", "source", "comment", "mapping_date"}
EXTRA = {"entry_id", "input_sha256", "historical_row_sha256", "declaration", "import"}


def require(value, message):
    if not value:
        raise ValueError("Reviewed registry row: " + message)


def digest(value):
    return primary._row_digest(value)


def _reference(value):
    require(
        isinstance(value, dict) and set(value) == {"path", "sha256", "source_url"},
        "invalid original authority reference",
    )
    path = value["path"]
    require(
        isinstance(path, str)
        and path
        and not PurePosixPath(path).is_absolute()
        and all(p not in {"", ".", ".."} for p in path.split("/"))
        and not any(ord(c) < 32 or c == "\\" for c in path)
        and primary._sha(value["sha256"]),
        "unsafe original authority reference",
    )


def entries(raw):
    value = json.loads(raw, object_pairs_hook=primary._unique)
    require(
        isinstance(value, dict) and set(value) == {"schema_version", "entries"}, "invalid index"
    )
    require(
        type(value["schema_version"]) is int and value["schema_version"] == 1,
        "invalid index version",
    )
    require(
        isinstance(value["entries"], list) and value["entries"], "nonempty explicit index required"
    )
    reduced, ids = [], set()
    for item in value["entries"]:
        require(
            isinstance(item, dict)
            and set(item) == {"subject_id", "generated_row_sha256", *primary.ROLES, *EXTRA},
            "invalid registry entry",
        )
        key = item["entry_id"]
        require(
            isinstance(key, str) and re.fullmatch(r"row-[0-9]{6}", key) and key not in ids,
            "invalid or repeated selection entry",
        )
        require(
            primary._sha(item["input_sha256"]) and primary._sha(item["historical_row_sha256"]),
            "invalid selection/history digest",
        )
        for role in ("declaration", "import"):
            _reference(item[role])
        reduced.append({k: v for k, v in item.items() if k not in EXTRA})
        ids.add(key)
    primary._entries(json.dumps({"schema_version": 1, "entries": reduced}).encode())
    return value["entries"]


def _authority(item, row, read):
    declaration, imported = item["declaration"], item["import"]
    durl, iurl = declaration["source_url"], imported["source_url"]
    match = re.fullmatch(
        r"https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/[a-f0-9]{40}/"
        r"kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L([1-9][0-9]*)",
        durl,
    )
    require(match is not None, "original declaration needs an immutable typed-field locator")
    require(
        re.fullmatch(
            r"https://github.com/CultureBotAI/MediaIngredientMech/blob/[a-f0-9]{40}/data/ingredients/mapped/[^/]+\.yaml",
            iurl,
        )
        is not None,
        "original import needs an immutable owner locator",
    )
    require(
        row["source"] == durl + "|" + iurl,
        "reviewed source must name exactly the selected declaration and import",
    )
    raw = read(declaration["path"], declaration["sha256"])
    lines = raw.decode().splitlines()
    line = int(match.group(1))
    require(1 < line <= len(lines), "declaration locator outside original file")
    reader = csv.DictReader(
        io.StringIO(lines[0] + "\n" + lines[line - 1] + "\n"), delimiter="\t", strict=True
    )
    declarations = list(reader)
    require(
        len(declarations) == 1
        and None not in declarations[0]
        and None not in declarations[0].values(),
        "malformed original declaration",
    )
    declared = declarations[0]
    label = row["object_label"].casefold()
    require(
        declared.get("ontology_id") == row["object_id"]
        and declared.get("chemical_name", "").casefold() == label
        and declared.get("ontology_name", "").casefold() == label,
        "original typed declaration identifies another material",
    )
    original = yaml.safe_load(read(imported["path"], imported["sha256"]))
    require(
        original["identifier"] == row["object_id"]
        and original["preferred_term"].casefold() == label,
        "original MIM import identifies another material",
    )


def apply(index_raw, selection, *, read, parse_review_bundle, schema, source_provenance):
    """Return an independent selection and complete input pins; leave caller inputs untouched."""
    result = copy.deepcopy(selection)
    selected = {e["entry_id"]: e for e in result["rows"]}
    require(len(selected) == len(result["rows"]), "duplicate native selection entry")
    pins = {}

    def checked(path, expected):
        require(path not in pins or pins[path] == expected, "conflicting captured input digests")
        raw = read(path, expected)
        require(
            isinstance(raw, bytes) and primary._digest(raw) == expected,
            "missing or changed input: " + path,
        )
        pins[path] = expected
        return raw

    for item in entries(index_raw):
        require(item["entry_id"] in selected, "unknown native selection entry")
        entry = selected[item["entry_id"]]
        require(digest(entry) == item["input_sha256"], "complete native selection preimage differs")
        require(
            entry["disposition"] is None and entry["reason"] is None,
            "registry metadata admission cannot inherit a publication vote",
        )
        before = copy.deepcopy(entry)
        generated = entry["candidate_row"]
        require(
            isinstance(generated, dict) and digest(generated) == item["generated_row_sha256"],
            "generated row differs",
        )
        require(
            any(digest(h["row"]) == item["historical_row_sha256"] for h in entry["before_rows"]),
            "held historical row absent",
        )
        owner_ref, proposal_ref = item["owner"], item["proposal"]
        owner = yaml.safe_load(checked(owner_ref["path"], owner_ref["sha256"]))
        proposal = json.loads(
            checked(proposal_ref["path"], proposal_ref["sha256"]), object_pairs_hook=primary._unique
        )
        row = proposal["proposed_row"]
        require(
            isinstance(row, dict)
            and set(row) == primary.FIELDS
            and all(isinstance(v, str) for v in row.values()),
            "complete 13-field string row required",
        )
        row_hash = digest(row)
        require(
            row_hash == proposal["proposed_row_sha256"]
            and proposal["historical_replacement_sha256"] == item["generated_row_sha256"]
            and proposal["historical_held_registry_sha256"] == item["historical_row_sha256"]
            and proposal["owner_path"] == entry["owner"] == owner_ref["path"]
            and proposal["owner_sha256"] == entry["owner_sha256"] == owner_ref["sha256"],
            "proposal or exact native owner binding differs",
        )
        require(
            row["subject_id"] == item["subject_id"] == owner["mim_id"]
            and owner["mapping_status"] == "MAPPED"
            and row["object_id"] == owner["identifier"]
            and row["object_id"] != owner["ontology_mapping"]["ontology_id"]
            and re.fullmatch(r"kgmicrobe\.compound:[A-Za-z0-9_]+", row["object_id"])
            and row["predicate_id"] == "skos:exactMatch"
            and row["object_source"] == "kgm:compound"
            and row["subject_label"] == row["object_label"] == owner["preferred_term"],
            "reviewed row is not the generated local registry sibling",
        )
        require(
            all(row[k] == generated[k] for k in primary.FIELDS - METADATA),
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
        _authority(item, row, checked)
        identities = []
        for role in ("primary", "skeptic"):
            ref = item[role]
            report = parse_review_bundle(
                ref["path"],
                checked(ref["path"], ref["sha256"]),
                checked(primary._markdown(ref), ref["markdown_sha256"]),
                schema,
            )
            require(
                source_provenance(report)["status"] not in {"invalid", "unverified"},
                "invalid native review provenance",
            )
            for ref in report["source"]["inputs"]:
                checked(ref["path"], ref["sha256"])
            identities.append(primary._reviewer(report, role, item, row_hash))
        require(identities[0] != identities[1], "both assessments have the same reviewer")
        entry["proposed_row"] = dict(row)
        entry["registry_row_admission"] = {
            "index_entry_sha256": digest(item),
            "input_sha256": item["input_sha256"],
            "prior_selection": before,
            "reviewed_row_sha256": row_hash,
            "reviewers": identities,
            "scope": "metadata of the exact generated registry sibling; no publication or release disposition",
        }
    return result, pins
