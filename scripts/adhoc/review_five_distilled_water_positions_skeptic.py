"""Independently review five MediaDive water constituents for #1823, 2026-12-09.

Read both original provider inventories, the original 118-position product and
the nine inputs to the five-position native request. Only review counts, pins
and interpretations of supplied material are written. Recipe texts stay local.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

from review_distilled_water_coordinates_skeptic import (
    OWNER,
    ROOT,
    digest,
    owner_scope,
    require,
    rr,
    sha,
)

from mediaingredientmech.export import source_bindings

REQUEST = "reports/successor_sssom_20261208/mediadive-distilled-water/open-context-review/proposed-coordinate-request.json"
REQUEST_SHA = "1c1d67f3ecef7fbdba73eaf9f8b0a4d496c9f7f24e552d6d8e62dfe9fed02fe9"
TARGET = "ef19ebd8d16010ed291d9611e0277653469dde1a1ad1519650b543fd9df3e379"
PRIOR_SHA = "4f34c75a1c8fa92aba53da9778d2d44ba8b16f5c5765d9d3cd8aae7eaebf1f7c"
# (solution, one-based position): enclosing medium and the complete context I examined.
CASES = {
    (2115, 16): ("1047", "1bd6318891f386820c3c330843fb42e2dd00af0b402b1788d7cb19a86c2ee9c4"),
    (3427, 10): ("1653", "76b5d869377273453d667f6693e646f0d9b2c0cf56aeeb80ba33eac5d222abc5"),
    (3430, 7): ("1653", "5b744826af1d26bc89e03250a3364020e62020c8803b0ce7dac091f9a81b1187"),
    (6325, 5): ("1815", "10ac136b8838f268ae38589fb6ffd46cb19665c7a5da521ed40b7e1fa182390f"),
    (6326, 9): ("1816", "7c1e47a92870f98e47bd33bbf5aaafc347642feae90891fc93a2bc4fb14f63c6"),
}


def inspect():
    request_raw = rr.read_bytes(ROOT, REQUEST)
    require(sha(request_raw) == REQUEST_SHA, "different proposed coordinates")
    request = json.loads(request_raw)
    got = source_bindings.inspect_candidates(ROOT, Path(REQUEST))
    (payload,) = got["payloads"]
    (target,) = got["targets"]
    refs = request["sources"]
    raw = {role: rr.read_bytes(ROOT, ref["path"]) for role, ref in refs.items()}
    require(
        sha(rr.read_bytes(ROOT, ".temp/water-open/full-inspection.json"))
        == "4974d27877f745714bff47981225e94eff0525609f18ef6b04a8386e8c989238"
        and got == json.loads(rr.read_bytes(ROOT, ".temp/water-open/full-inspection.json"))
        and target["semantic_digest"]["sha256"] == digest(payload) == TARGET
        and payload["sources"] == refs
        and all(sha(raw[k]) == refs[k]["sha256"] for k in raw),
        "changed native review target or inputs",
    )
    prior_raw = rr.read_bytes(ROOT, ".temp/water-open/prior-coverage.json")
    require(sha(prior_raw) == PRIOR_SHA, "different original coordinate product")
    prior = {r["coordinate"]: r for r in json.loads(prior_raw)["coverage"]}
    catalog_row = json.loads(raw["compounds"])["4"]
    require(
        catalog_row["compound_id"] == 4
        and catalog_row["compound"] == "Distilled water"
        and digest(catalog_row) == payload["catalogue_row_sha256"]
        and payload["source_id"] == "mediadive.ingredient:4"
        and payload["owner_id"] == OWNER,
        "changed source material or owner",
    )
    owner_scope(raw, payload, refs)
    originals = {}
    for sid, parent in json.loads(raw["solutions"]).items():
        require(sid == str(parent["id"]), "inconsistent solution key")
        for index, row in enumerate(parent.get("recipe", []), 1):
            if row.get("compound_id") == 4:
                originals[(parent["id"], index)] = parent, row
    copies = defaultdict(list)
    for mid, medium in json.loads(raw["media_detailed"]).items():
        members = medium.get("solutions", [])
        medium_digest = None
        for slot, embedded in enumerate(members):
            for index, row in enumerate(embedded.get("recipe", []), 1):
                coord = (embedded["id"], index)
                if row.get("compound_id") != 4 and coord not in originals:
                    continue
                parent, original = originals[coord]
                require(original == row, "standalone and embedded ingredient rows differ")
                if medium_digest is None:
                    medium_digest = digest(medium)
                copies[coord].append([mid, slot, medium_digest])
                if coord in CASES:
                    require(
                        mid == CASES[coord][0]
                        and digest(embedded) == digest(parent)
                        and row["compound"] == "Distilled water"
                        and row["optional"] == 0
                        and not any(row.get(k) for k in ("attribute", "condition"))
                        and not any(parent.get(k) for k in ("steps", "equipment"))
                        and any(r.get("compound_id") not in (4, None) for r in parent["recipe"]),
                        "selected ingredient or its enclosing preparation changed",
                    )
                    peers = [
                        s
                        for j, s in enumerate(members)
                        if j != slot and (s.get("steps") or s.get("equipment"))
                    ]
                    if mid == "1653":
                        require(
                            not medium["medium"].get("description")
                            and len(peers) == 1
                            and peers[0]["id"] == 2243
                            and not peers[0].get("steps")
                            and peers[0].get("equipment")
                            and any(r.get("solution_id") == 2243 for r in parent["recipe"])
                            == (coord[0] == 3427),
                            "other-stock context or separately listed constituent changed",
                        )
                    else:
                        require(
                            medium["medium"]["description"] and not peers,
                            "different enclosing qualification",
                        )

    require(set(copies) == set(originals), "provider inventories cover different coordinates")
    records = []
    chosen = set()
    for coord, (parent, row) in originals.items():
        key = f"mediadive.solution:{coord[0]}#recipe/{coord[1]}"
        context = digest(
            {"original_solution_sha256": digest(parent), "medium_copies": sorted(copies[coord])}
        )
        evidence = {
            "coordinate": key,
            "source_context_sha256": context,
            "source_row_sha256": digest(row),
            "medium_detail_copies": len(copies[coord]),
        }
        require(
            all(prior[key][k] == v for k, v in evidence.items()),
            "changed original source population",
        )
        if coord in CASES:
            require(
                CASES[coord][1] == context
                and len(copies[coord]) == 1
                and prior[key]["disposition"] == "OPEN",
                "selected coordinate was previously resolved or its context changed",
            )
            chosen.add(key)
        records.append({**evidence, "scope": "SELECTED" if coord in CASES else "OPEN"})
    old_supported = {k for k, row in prior.items() if row["disposition"] == "SUPPORTED"}
    require(
        len(records) == len(prior) == 3958
        and len(old_supported) == 118
        and len(chosen) == 5
        and len(old_supported | chosen) == 123
        and len(copies) == 3958
        and sum(map(len, copies.values())) == 6779
        and sorted(records, key=lambda r: r["coordinate"]) == payload["coverage"]
        and sorted(chosen) == request["selected_coordinates"],
        "different native scope, prior population or complement",
    )
    return got, refs


def make_report(got, refs, finished):
    (target,) = got["targets"]
    tid = target["target_id"]
    source = rr.inspect_source(ROOT, [target], got["inputs"])["source"]
    require(
        {item["path"]: item["sha256"] for item in source["inputs"]} == got["inputs"],
        "different review source",
    )
    citations = {
        "solutions": (
            "primary_source",
            "Five specified constituent rows in original solutions",
            "Each direct, nonoptional row explicitly identifies provider compound 4 and the distilled preparation. Each parent contains other identified ingredients.",
        ),
        "media_detailed": (
            "primary_source",
            "Four enclosing media and all five embedded solution copies",
            "I compared every complete embedded parent to the standalone original. The descriptions in media 1047 and 1816 concern intended use. In 1815 the German text refers to processing a separate, source-listed cereal constituent with water. In 1653 the equipment belongs to stock 2243. Only parent 3427 lists that stock as a separate constituent.",
        ),
        "compounds": (
            "database",
            "Catalogue record 4",
            "The provider's record labels this material Distilled water.",
        ),
        "owner": (
            "record_content",
            "Permanent record MIM:0000963",
            "The native owner denotes the distilled preparation and has distinct rejected labels for alternative grades.",
        ),
        "registry": (
            "record_content",
            "Minting record for MIM:0000963",
            "The source registry retains this active permanent ID.",
        ),
        "lifecycle": (
            "record_content",
            "Events for the selected permanent ID",
            "There is no replacement or lifecycle redirection for this owner.",
        ),
        "canonical": (
            "record_content",
            "Position 1078",
            "The original full row proposes exact identity with CHEBI:15377.",
        ),
        "mapping_review": (
            "record_content",
            "Final decision for original position 1078",
            "The matching full-row decision is WITHHOLD.",
        ),
        "archive": (
            "record_content",
            "Disposition ledger and both published mapping partitions",
            "The same exact claim is withheld in the archived ledger and withheld table. The supported partition omits that claim.",
        ),
    }
    evidence = [
        {
            "evidence_id": role,
            "kind": kind,
            "reference": refs[role]["path"],
            "locator": locator,
            "snapshot_sha256": refs[role]["sha256"],
            "support": "supports",
            "accessed_at": finished,
            "summary": detail,
        }
        for role, (kind, locator, detail) in citations.items()
    ]
    checks = [
        (
            "originals",
            "Reopen the original provider evidence",
            ["solutions", "media_detailed", "compounds"],
            "All 3,958 source positions and 6,779 embedded copies agree with the frozen population. Each selected position has one embedded copy and was open in the earlier product.",
        ),
        (
            "scope",
            "Distinguish the incoming constituent from its enclosing preparation",
            ["solutions", "media_detailed", "owner", "registry", "lifecycle"],
            "The supplied water grade is explicit at all five positions. The intended-use notes, separate stock equipment and later processing of a mixture do not specify another input water grade.",
        ),
        (
            "hold",
            "Preserve the final archived chemical disposition",
            ["canonical", "mapping_review", "archive"],
            "The full canonical row, current final decision, and both archived partitions preserve the external exact-match hold.",
        ),
    ]
    dims = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "Only the five source coordinates in the reviewed digest.",
        ),
        (
            "source_remainder",
            "OPEN",
            "No claim for the remaining 3,953 positions in this standalone request.",
        ),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "Retain the archived exact-water hold.",
        ),
        (
            "source_identity_disposition",
            "same_material",
            "The supplied constituent matches the active distilled-water owner.",
        ),
    ]
    return {
        "schema_version": "1.0.0",
        "review_id": finished.replace("-", "").replace(":", "") + "-five-water-context-skeptic",
        "repository": "CultureBotAI/MediaIngredientMech",
        "kind": "record",
        "title": "Independent review of supplied water at five previously open MediaDive positions",
        "started_at": "2026-12-09T09:37:00Z",
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex /root/release_state, coordinate material skeptic",
            "kind": "agent",
            "independence": "independent",
            "independence_basis": "I assessed the original source documents independently before the five-position proposal was committed and previously assessed the separate 118-position cohort. The other reviewer selected these five positions and authored the proposal. I did not author the proposal or its primary review.",
        },
        "skill": "lbnl-mech-record-review, source-specific ingredient identity",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support MIM:0000963 for the supplied ingredient at the five listed positions.",
        "summary": "Both provider views designate the same incoming distilled water. The surviving contextual qualifications refer to medium purpose, another stock, or the preparation made using the incoming water.",
        "source": source,
        "scope": {
            "description": "Incoming material at five enumerated MediaDive water positions.",
            "selection": target["selector"],
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [tid],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": k,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ids,
                "summary": why,
            }
            for k, name, ids, why in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "identity",
                "topic": "Preparation-specific supplied ingredient",
                "outcome": "supported",
                "target_ids": [tid],
                "evidence_ids": list(citations),
                "dimensions": [
                    {
                        "name": k,
                        "value": value,
                        "definition": definition,
                        "evidence_ids": list(citations),
                    }
                    for k, value, definition in dims
                ],
                "summary": "Use the permanent owner at the five selected positions. The prior 118 have separate evidence. This review grants no source-wide or native-to-ChEBI equivalence.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "The original provider establishes a supplied grade by name. This review does not measure chemical purity, assign the parent mixtures or the other 3,953 positions, combine or supersede a previous approval, or authorize publication."
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1823",
            "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1988",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--finished-at", help="save and reopen this assessment at its actual UTC completion time"
    )
    args = parser.parse_args()
    inspection, references = inspect()
    print(
        "Five coordinates and five embedded copies independently verified. Standalone open complement: 3953."
    )
    if args.finished_at:
        report = make_report(inspection, references, args.finished_at)
        schema = ROOT / "schema/record_review.yaml"
        path = f"{rr.REPORT_ROOT}/{report['review_id']}/review.yaml"
        if not (ROOT / path).exists():
            rr.save_review(ROOT, report, schema)
        require(rr.read_review(ROOT, path, schema) == report, "saved skeptical assessment differs")
        inputs, request = source_bindings._request_inputs(ROOT, Path(REQUEST))
        payload, target = source_bindings.coordinates.prepare(
            inputs, request, source_bindings._table, source_bindings._sssom_rows
        )
        source_bindings._require_capture().bind(inputs)
        reader = source_bindings._native(inputs)
        inputs.read(path)
        inputs.read(str(Path(path).with_name("review.md")))
        vote = source_bindings._assessment(
            inputs,
            reader,
            {"path": path, "target_id": target["target_id"], "assessment_id": "disposition"},
            payload,
            inspection["inputs"],
            coordinate_target=target,
        )
        inputs.recheck()
        require(
            vote["supported"] and vote["reviewer"]["independence"] == "independent",
            "coordinate consumer rejected the saved skeptical decision",
        )
        print(
            path,
            rr.file_sha256(ROOT, path),
            rr.file_sha256(ROOT, str(Path(path).with_name("review.md"))),
        )
