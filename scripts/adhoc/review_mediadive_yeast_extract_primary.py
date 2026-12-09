"""Record the primary 27-coordinate yeast-extract identity review for KG-Microbe #1985 (2026-12-09).

Reopen the selected originals and unsigned proposal. Optionally save a scientific
ReviewAssessment through the native record writer and read it through the candidate exporter.
"""

import argparse
import json
from pathlib import Path

from propose_mediadive_yeast_extract_coordinates import (
    EXTRA,
    PUBLIC,
    ROOT,
    SOURCES,
    WORK,
    require,
    verify,
)
from review_distilled_water_coordinates_skeptic import rr

from mediaingredientmech.export import source_bindings

REQUEST = PUBLIC + "/proposed-coordinate-request.json"
REQUEST_SHA = "11d351c5039266fe16587fcd32cc66c54d53bd7a3059c3b6eca5f51d764919b5"
TARGET_SHA = "ce251729d76f69f00991237769e7f0121c9dc160ba8541c1ed155185d5e4d0ac"


def primary(finished, target):
    refs = {**SOURCES, **EXTRA}
    details = {
        "solutions": (
            "primary_source",
            "Each listed position names yeast extract, expresses its amount by mass, and has no ingredient qualifier or condition. The separate parent is a multicomponent medium.",
        ),
        "media_detailed": (
            "primary_source",
            "Each selected row and its whole parent recur exactly once in the detailed source. The direct preparation, surrounding solution structure, medium description and reviewed titles give no evidence for a more specific supplied yeast material.",
        ),
        "compounds": (
            "database",
            "The original provider ingredient dictionary identifies source 16 as yeast extract.",
        ),
        "catalogue": (
            "database",
            "The second catalogue records the same generic material, CAS 8013-01-2, and no formula or ChEBI ID. This corroborates the mixture's name.",
        ),
        "owner": (
            "record_content",
            "The permanent MIM entry identifies yeast extract as an undefined mixture. Its commercial variants and concentration-truncated source synonym are insufficient to resolve the full provider population.",
        ),
        "registry": (
            "authority",
            "The registry records MIM:0002661 as the active permanent yeast-extract identifier.",
        ),
        "lifecycle": (
            "authority",
            "The frozen lifecycle table contains no redirect for this identifier.",
        ),
        "one_percent_stock": (
            "record_content",
            "MIM:0003270 distinguishes a source-qualified yeast-extract stock.",
        ),
        "branded_stock": (
            "record_content",
            "MIM:0003273 distinguishes a source-qualified, branded yeast-extract stock.",
        ),
        "bakers_preparation": (
            "record_content",
            "MIM:0003312 distinguishes a source-qualified preparation of baker yeast. Whole yeast biomass also differs from its extract.",
        ),
        "canonical": (
            "record_content",
            "The original full assertion at 2976 proposes an exact relationship to FOODON:03315426.",
        ),
        "mapping_review": (
            "prior_review",
            "The final review withholds the full assertion because of unresolved preparation aliases and role scope.",
        ),
        "archive": (
            "authority",
            "The archived mapping disposition keeps the FoodOn exact row in the withheld partition. This source review retains the same row and disposition.",
        ),
        "edges": (
            "record_content",
            "The source graph has one exact full source row at each of the 1,876 provider positions. Each currently emits the mechanical FoodOn endpoint.",
        ),
        "census": (
            "prior_review",
            "The complete source census attributes zero verified ingredient identities to these 1,876 positions in the selected graph.",
        ),
    }
    evidence = [
        {
            "evidence_id": key,
            "kind": kind,
            "reference": refs[key][0],
            "snapshot_sha256": refs[key][1],
            "accessed_at": finished,
            "support": "supports",
            "summary": detail,
        }
        for key, (kind, detail) in details.items()
    ]
    dimensions = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "Twenty-seven original constituent positions in the target digest.",
            ["solutions", "media_detailed"],
        ),
        (
            "source_remainder",
            "OPEN",
            "The 1,849 remaining positions retain their existing review state. They include specified stocks, source qualifications and a whole-biomass conflict.",
            ["solutions", "one_percent_stock", "branded_stock", "bakers_preparation"],
        ),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "Archive position 2976 remains WITHHOLD.",
            ["canonical", "archive", "mapping_review"],
        ),
        (
            "source_identity_disposition",
            "same_material",
            "I support the incoming plain yeast-extract mixture at these positions as MIM:0002661.",
            ["solutions", "media_detailed", "compounds", "catalogue", "owner", "registry"],
        ),
    ]
    checks = [
        (
            "source",
            "Match original constituents and their enclosing source context",
            ["solutions", "media_detailed", "compounds", "edges", "census"],
            "I examined the whole source inventory. The 27 named constituents have one concordant parent copy apiece. Seven additional simple positions have title wording I deferred.",
        ),
        (
            "material",
            "Distinguish plain extract from named preparation and supplier scope",
            [
                "catalogue",
                "owner",
                "registry",
                "lifecycle",
                "one_percent_stock",
                "branded_stock",
                "bakers_preparation",
            ],
            "The direct wording and source structure support the permanent generic extract at all selected positions. Branded products, named solutions, amount-qualified stocks and whole biomass are outside this decision.",
        ),
        (
            "external",
            "Preserve the separate external disposition",
            ["canonical", "mapping_review", "archive"],
            "The digest of the full held exact FoodOn row is unchanged. Its ontology relation, provisional role and inherited aliases receive no new authority.",
        ),
    ]
    ids = [target["target_id"]]
    return {
        "schema_version": "1.0.0",
        "review_id": finished.replace("-", "").replace(":", "") + "-yeast-extract-27-primary",
        "repository": "CultureBotAI/MediaIngredientMech",
        "kind": "batch",
        "title": "Primary identity assessment of plain yeast extract at 27 MediaDive source positions",
        "started_at": "2026-12-09T11:03:05Z",
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex /root/release_state, MediaDive yeast-extract primary reviewer",
            "kind": "agent",
            "independence": "self_review",
            "independence_basis": "I inspected the original records and wrote the cohort selector, including the seven deferred titles. I am the primary assessor of that proposal.",
        },
        "skill": "lbnl-mech-record-review, source coordinate identity",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support the permanent MIM:0002661 ingredient at the 27 listed coordinates.",
        "summary": "The complete source records support the incoming ingredient as plain yeast extract at these 27 positions. Its permanent entry represents the generic mixture; supplier equivalence, chemical composition and exact FoodOn mapping retain their individual scopes.",
        "source": rr.inspect_source(
            ROOT, [target], sorted({p for p, _ in refs.values()} | {REQUEST})
        )["source"],
        "scope": {
            "description": "Identity of the incoming constituent at the 27 enumerated original source positions.",
            "selection": target["selector"],
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": ids,
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": k,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": ids,
                "evidence_ids": ev,
                "summary": s,
            }
            for k, name, ev, s in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "identity",
                "topic": "Incoming yeast-extract material at 27 source coordinates",
                "outcome": "supported",
                "target_ids": ids,
                "evidence_ids": list(details),
                "dimensions": [
                    {"name": k, "value": v, "definition": d, "evidence_ids": ev}
                    for k, v, d, ev in dimensions
                ],
                "summary": "The supplied ingredient at each listed position has the material identity of the permanent generic yeast-extract entry.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "The decision covers the constituent. It gives no composition, molecular, nutritional-role, commercial-product, substitution, whole-medium, or production assertion.",
            "The provider label also occurs on other prepared products and on a conflicting biomass record in the open complement. FoodOn exact row 2976 remains withheld.",
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1837",
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1832",
            "https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    evidence = verify("full")
    require(
        (
            evidence["request_sha256"],
            evidence["target_sha256"],
            evidence["selected"],
            evidence["remaining_open"],
        )
        == (REQUEST_SHA, TARGET_SHA, 27, 1849),
        "Different reviewed proposal",
    )
    require(rr.file_sha256(ROOT, REQUEST) == REQUEST_SHA, "Unsigned request changed")
    inspection = json.loads((ROOT / WORK / "full-inspection.json").read_bytes())
    (target,) = inspection["targets"]
    schema = ROOT / "schema/record_review.yaml"
    report = primary("2026-12-09T11:05:24Z", target)
    path = f"reviews/structured/{report['review_id']}/review.yaml"
    original_revision = "b1c55e3a7c4f59d6e014e348a25b8880a755ecbb"
    if (ROOT / path).exists():
        require(
            rr.file_sha256(ROOT, path)
            == "4305e185ba42875c578ac4993cf073381ee0fc377574a06a4d487631094f2409",
            "Saved primary differs from the reviewed original",
        )
        # Original authorship stays at the recorded base. All source digests
        # above were independently computed from the current checkout.
        report["source"]["git_revision"] = original_revision
        require(rr.read_review(ROOT, path, schema) == report, "Saved primary changed")
    else:
        require(report["source"]["git_revision"] == original_revision, "Original base required")
    rr.validate_review(report, schema)
    if args.save:
        if not (ROOT / path).exists():
            rr.save_review(ROOT, report, schema)
        require(rr.read_review(ROOT, path, schema) == report, "Saved primary changed")
        inputs, request = source_bindings._request_inputs(ROOT, Path(REQUEST))
        payload, current = source_bindings.coordinates.prepare(
            inputs, request, source_bindings._table, source_bindings._sssom_rows
        )
        require(current == target, "Different target at native readback")
        source_bindings._require_capture().bind(inputs)
        sibling = Path(path).with_name("review.md").as_posix()
        for name in (path, sibling):
            inputs.read(name)
        ref = {"path": path, "target_id": current["target_id"], "assessment_id": "disposition"}
        vote = source_bindings._assessment(
            inputs,
            source_bindings._native(inputs),
            ref,
            payload,
            inspection["inputs"],
            coordinate_target=current,
        )
        inputs.recheck()
        require(
            vote["supported"] and vote["reviewer"]["independence"] == "self_review",
            "Primary scientific vote refused",
        )
        print(
            json.dumps(
                {
                    "path": path,
                    "sha256": rr.file_sha256(ROOT, path),
                    "markdown_sha256": rr.file_sha256(ROOT, sibling),
                    "target": TARGET_SHA,
                },
                sort_keys=True,
            )
        )
    else:
        print("Validated the unsigned target and primary review content.")


if __name__ == "__main__":
    main()
