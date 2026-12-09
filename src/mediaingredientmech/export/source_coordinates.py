"""Coordinate-scoped ingredient identity evidence for the ordinary source exporter (#1798)."""

from __future__ import annotations

import hashlib
import io
import json
import re
import tarfile
from collections import Counter, defaultdict

from mediaingredientmech.export import reviewed_sssom as external
from mediaingredientmech.mapping_scope import _load_yaml
from mediaingredientmech.review_claims import payload_sha256
from mediaingredientmech.stable_ids import LIFECYCLE_PATH, REGISTRY_PATH, parse_registry

CAPABILITY = "reviewed-source-coordinate-bindings-v1"
ALGORITHM = "mim-source-coordinate-cohort-sha256-v1"
DESCRIPTION = "Original ingredient coordinates and context, open remainder, current owner and frozen external package"
ROLES = {
    "compounds",
    "solutions",
    "media_detailed",
    "archive",
    "canonical",
    "mapping_review",
    "owner",
    "registry",
    "lifecycle",
}
PACKAGE = {
    "README.md",
    "LICENSE-DATA",
    "SHA256SUMS",
    "manifest.json",
    "mapping-dispositions.tsv",
    "ingredient_mappings.sssom.tsv",
    "withheld_mappings.sssom.tsv",
    "subject-id-migration.tsv",
}


def require(condition, message):
    if not condition:
        raise ValueError("Coordinate source identity: " + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def archive_members(raw):
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        listed = archive.getmembers()
        require(
            len(listed) == len(PACKAGE)
            and {m.name for m in listed} == PACKAGE
            and all(m.isfile() for m in listed),
            "different mapping archive inventory",
        )
        members = {}
        for member in listed:
            stream = archive.extractfile(member)
            if stream is None:
                raise ValueError("Mapping archive member has no payload")
            members[member.name] = stream.read()
    sums = "".join(f"{sha(members[n])}  {n}\n" for n in sorted(PACKAGE - {"SHA256SUMS"})).encode()
    require(sums == members["SHA256SUMS"], "mapping archive checksums differ")
    return members


def archive_scope(raw, owner, refs, table, sssom):
    members = archive_members(raw["archive"])
    manifest = external._json_bytes(members["manifest.json"], "final archive manifest")
    ledger = external._json_bytes(raw["mapping_review"], "current mapping review")
    selection = manifest["successor_selection"]
    require(
        manifest["source_sssom"] == ledger["source_sssom"] == refs["canonical"]["path"]
        and selection["mapping_review"] == refs["mapping_review"]["path"]
        and manifest["source_sha256"] == ledger["source_sha256"] == sha(raw["canonical"])
        and manifest["review_sha256"]
        == selection["mapping_review_sha256"]
        == sha(raw["mapping_review"])
        and manifest["semantic_status"] == "PASS_SUPPORTED_SUBSET",
        "archive does not select the declared current canonical source and review",
    )
    stored = {
        name: sha(members[name])
        for name in (
            "mapping-dispositions.tsv",
            "ingredient_mappings.sssom.tsv",
            "withheld_mappings.sssom.tsv",
        )
    }
    require(stored == manifest["files"], "final archive product hashes differ")
    by_status: dict[str, list[str]] = {"SUPPORTED": [], "WITHHOLD": []}
    external_rows = []
    verdicts = table(
        members["mapping-dispositions.tsv"],
        ("source_position", "row_sha256", "owner_record_sha256", "disposition"),
    )
    canonical = sssom(raw["canonical"])
    for i, (row, decision, published) in enumerate(
        zip(canonical, ledger["decisions"], verdicts, strict=True), 1
    ):
        row_digest = external.row_sha256(row)
        status = published["disposition"]
        require(
            str(i) == published["source_position"]
            and i == decision["source_position"]
            and row_digest == decision["row_sha256"] == published["row_sha256"]
            and status == decision["disposition"]
            and status in by_status
            and published["owner_record_sha256"]
            == ledger["record_inputs"][decision["owner_record"]]
            and all(
                published[key] == decision[key]
                for key in ("owner_record", "review_reason", "review_evidence", "evidence_key")
            )
            and all(
                published[key] == row[key] for key in ("subject_id", "predicate_id", "object_id")
            ),
            "archive disposition differs from the current original row",
        )
        by_status[status].append(row_digest)
        if row["subject_id"] == owner:
            require(
                decision["owner_record"] == refs["owner"]["path"]
                and published["owner_record_sha256"] == sha(raw["owner"]),
                "external assertion owner differs",
            )
            external_rows.append(
                {
                    "position": i,
                    "sha256": row_digest,
                    "predicate": row["predicate_id"],
                    "object": row["object_id"],
                    "disposition": status,
                }
            )
    for status, name in (
        ("SUPPORTED", "ingredient_mappings.sssom.tsv"),
        ("WITHHOLD", "withheld_mappings.sssom.tsv"),
    ):
        require(
            Counter(external.row_sha256(row) for row in sssom(members[name]))
            == Counter(by_status[status]),
            "archive partition differs from canonical rows",
        )
    require(
        manifest["counts"]
        == {
            "source": len(canonical),
            "supported": len(by_status["SUPPORTED"]),
            "withhold": len(by_status["WITHHOLD"]),
        },
        "archive totals differ",
    )
    # The native review pins owners without a canonical assertion in its
    # broader input inventory. They are also eligible as permanent owners.
    owner_path = refs["owner"]["path"]
    require(
        {
            group[owner_path]
            for group in (ledger["record_inputs"], ledger["inputs"])
            if owner_path in group
        }
        == {sha(raw["owner"])},
        "mapping review has a different current owner",
    )
    return {
        "archive_sha256": sha(raw["archive"]),
        "manifest_sha256": sha(members["manifest.json"]),
        "owner_assertions": external_rows,
    }


def occurrence_inventory(raw, number):
    compounds = external._json_bytes(raw["compounds"], "original compound catalogue")
    solutions = external._json_bytes(raw["solutions"], "original solutions")
    media = external._json_bytes(raw["media_detailed"], "original medium details")
    compound = compounds[str(number)]
    require(
        type(compound["compound_id"]) is int and compound["compound_id"] == number,
        "catalogue ID differs",
    )
    originals = {}
    for solution_key, solution in solutions.items():
        require(
            type(solution["id"]) is int and str(solution["id"]) == solution_key,
            "original solution ID differs",
        )
        positions = [
            (i, row)
            for i, row in enumerate(solution.get("recipe", []), 1)
            if row.get("compound_id") == number
        ]
        if not positions:
            continue
        parent_digest = payload_sha256(solution)
        for i, row in positions:
            require(type(row["compound_id"]) is int, "invalid original compound identifier")
            key = f"mediadive.solution:{solution_key}#recipe/{i}"
            originals[key] = (payload_sha256(row), parent_digest)
    require(originals, "no original occurrences for the declared source")
    copies = defaultdict(list)
    for medium_key, medium in media.items():
        medium_digest = None
        for index, embedded in enumerate(medium.get("solutions", [])):
            for i, row in enumerate(embedded.get("recipe", []), 1):
                key = f"mediadive.solution:{embedded['id']}#recipe/{i}"
                if key not in originals and row.get("compound_id") != number:
                    continue
                require(
                    key in originals
                    and type(row.get("compound_id")) is int
                    and row["compound_id"] == number
                    and payload_sha256(row) == originals[key][0],
                    "missing, extra or changed source ingredient in medium detail",
                )
                if medium_digest is None:
                    medium_digest = payload_sha256(medium)
                copies[key].append([medium_key, index, medium_digest])
    require(copies.keys() == originals.keys(), "an original occurrence has no medium detail copy")
    coverage = []
    for key, (row_hash, parent_hash) in sorted(originals.items()):
        context = {"original_solution_sha256": parent_hash, "medium_copies": sorted(copies[key])}
        coverage.append(
            {
                "coordinate": key,
                "source_row_sha256": row_hash,
                "source_context_sha256": payload_sha256(context),
                "medium_detail_copies": len(copies[key]),
            }
        )
    return compound, coverage


def prepare(inputs, request, table, sssom):
    require(
        set(request)
        == {
            "schema_version",
            "capability",
            "source_id",
            "owner_id",
            "sources",
            "selected_coordinates",
            "remainder",
            "primary",
            "skeptic",
        }
        and request["schema_version"] == 1
        and request["capability"] == CAPABILITY,
        "different coordinate review contract",
    )
    match = re.fullmatch(r"mediadive\.ingredient:([1-9][0-9]*)", request["source_id"])
    if match is None:
        raise ValueError("Coordinate source identity requires a MediaDive ingredient identifier")
    require(
        request["remainder"] == "OPEN",
        "coordinate resolution requires a MediaDive source and an explicitly open remainder",
    )
    refs = request["sources"]
    require(
        set(refs) == ROLES
        and all(
            set(ref) == {"path", "sha256"} and re.fullmatch("[a-f0-9]{64}", ref["sha256"])
            for ref in refs.values()
        )
        and len({ref["path"] for ref in refs.values()}) == len(ROLES),
        "incomplete or overlapping input inventory",
    )
    for role, path in (
        ("canonical", "mappings/ingredient_mappings.sssom.tsv"),
        ("registry", str(REGISTRY_PATH)),
        ("lifecycle", str(LIFECYCLE_PATH)),
    ):
        require(refs[role]["path"] == path, "different maintained " + role)
    require(
        re.fullmatch(r"data/ingredients/(mapped|unmapped)/[^/]+\.yaml", refs["owner"]["path"]),
        "invalid current owner path",
    )
    raw = {role: inputs.read(ref["path"], ref["sha256"]) for role, ref in refs.items()}
    owner = _load_yaml(raw["owner"].decode())
    mid = request["owner_id"]
    require(
        owner["mim_id"] == mid
        and owner["mapping_status"] in {"MAPPED", "UNMAPPED"}
        and parse_registry(raw["registry"], raw["lifecycle"]).states.get(mid) == ("active", ""),
        "different or inactive permanent owner",
    )
    final = archive_scope(raw, mid, refs, table, sssom)
    compound, inventory = occurrence_inventory(raw, int(match.group(1)))
    selected = request["selected_coordinates"]
    available = {row["coordinate"] for row in inventory}
    require(
        isinstance(selected, list)
        and all(isinstance(k, str) for k in selected)
        and selected == sorted(set(selected))
        and set(selected) < available
        and selected,
        "select a nonempty unique sorted proper subset of the original coordinates",
    )
    keys = set(selected)
    for item in inventory:
        item["scope"] = "SELECTED" if item["coordinate"] in keys else "OPEN"
    payload = {
        "source_id": request["source_id"],
        "catalogue_row_sha256": payload_sha256(compound),
        "owner_id": mid,
        "sources": refs,
        "final_mapping": final,
        "coverage": inventory,
    }
    target = {
        "target_id": "coordinate-cohort",
        "kind": "snapshot_row",
        "path": refs["solutions"]["path"],
        "selector": json.dumps(
            {
                "source_id": request["source_id"],
                "coordinates_sha256": payload_sha256({"selected": selected}),
            },
            sort_keys=True,
            separators=(",", ":"),
        ),
        "semantic_digest": {
            "algorithm": ALGORITHM,
            "sha256": payload_sha256(payload),
            "description": DESCRIPTION,
        },
        "label": request["source_id"],
        "owner_paths": [
            {
                "repository": "CultureBotAI/MediaIngredientMech",
                "path": refs["owner"]["path"],
                "role": "proposed material owner for selected ingredient coordinates",
            }
        ],
    }
    return payload, target
