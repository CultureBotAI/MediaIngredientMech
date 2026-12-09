"""Save the independent prospective catalog-scope review for MIM #1734, 2026-12-09.

Read the frozen M5 candidate and already inspected prospective payload. Verify
the material identities, scope and held SSSOM row, then persist one native review.
"""

import argparse
import csv
import io
from pathlib import Path

from mediaingredientmech.curate import prospective_component_scope as scope

PAYLOAD_SHA = "faf608c8ce1b59395569a5604b1d51e8ac4d02023d6b61abfa443d94803c0c0c"
SSSOM = "mappings/ingredient_mappings.sssom.tsv"
SSSOM_SHA = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
REGISTRY = "data/ids/mim_id_registry.tsv"
LIFECYCLE = "data/ids/mim_id_lifecycle.tsv"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def tsv(raw):
    lines = (line for line in io.StringIO(raw.decode()) if not line.startswith("#"))
    return csv.DictReader(lines, delimiter="\t")


def assess(acquisition):
    raw = acquisition.inputs.read
    chemical_owners = []
    for name in scope.api.AGGREGATES:
        records = scope.transition.load_record(raw(name))["ingredients"]
        chemical_owners.extend(r["mim_id"] for r in records if r.get("identifier") == "CHEBI:16133")
    require(chemical_owners == ["MIM:0003370"], "chemical primary identifier is not unique")
    subjects = {"MIM:0000794", "MIM:0003370"}
    entries = [r for r in tsv(raw(REGISTRY)) if r["mim_id"] in subjects]
    require(
        len(entries) == 2
        and {r["mim_id"] for r in entries} == subjects
        and all(r["status"] == "active" and not r["replaced_by"] for r in entries),
        "a material is inactive, missing, duplicated or redirected",
    )
    require(
        not any(r["mim_id"] in subjects for r in tsv(raw(LIFECYCLE))), "lifecycle event differs"
    )
    material = scope.transition.load_record(raw(scope.OWNER))
    component = scope.transition.load_record(raw(scope.PART))
    require(
        material["identifier"] == "kgmicrobe.ingredient:cyclopentanol_co2"
        and component["ontology_mapping"]["mapping_quality"] == "EXACT_MATCH"
        and component["ontology_mapping"]["ontology_id"] == "CHEBI:16133",
        "composite/standalone identity differs",
    )
    positions = [
        (i, row)
        for i, row in enumerate(tsv(raw(SSSOM, SSSOM_SHA)), 1)
        if row["subject_id"] == "MIM:0000794"
    ]
    require(
        len(positions) == 1
        and positions[0][0] == 868
        and positions[0][1]["predicate_id"] == "skos:exactMatch"
        and positions[0][1]["object_id"] == material["identifier"],
        "denotation of the held composite mapping differs",
    )
    payload = acquisition.payload
    require(
        payload["approval_effective"] == "present_only"
        and not payload["maintained_writes"]
        and payload["original_assessed_application"] is None
        and not payload["release_approval"]
        and not payload["whole_intake_admission"]
        and payload["held_mapping"]["disposition"] == "WITHHOLD",
        "the scope or authority of the selected action changed",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--finished-at", required=True)
    args = parser.parse_args()
    a = scope.Acquisition(args.root)
    a.saved(scope.PAYLOAD, a.payload)
    a.inputs.read(scope.PAYLOAD, PAYLOAD_SHA)
    assess(a)
    a.check()
    target = a.target(False)
    tid = target["target_id"]
    rr = scope.rr
    source = rr.inspect_source(a.root, [target], [*a.scientific_inputs, SSSOM])["source"]
    pins = {item["path"]: item["sha256"] for item in source["inputs"]}
    observations = [
        (
            "payload",
            scope.PAYLOAD,
            "MIM:0000794",
            "The action is present-only and applies to one reference scope.",
        ),
        (
            "owner",
            scope.OWNER,
            "components[component_id=CHEBI:16133]",
            "The selected ingredient is the cyclopentanol component of the composite, which also names carbon dioxide.",
        ),
        (
            "standalone",
            scope.PART,
            "mim_id,identifier,ontology_mapping",
            "The separate cyclopentanol owner is MIM:0003370, with CHEBI:16133 as its primary and exact mapped identifier.",
        ),
        (
            "registry",
            REGISTRY,
            "MIM:0000794 and MIM:0003370",
            "Both permanent owners are active and have distinct identifiers.",
        ),
        (
            "lifecycle",
            LIFECYCLE,
            "MIM:0000794 and MIM:0003370",
            "Neither permanent owner has a redirect or retirement entry.",
        ),
        (
            "mapped",
            "data/curated/mapped_ingredients.yaml",
            "identifier=CHEBI:16133",
            "The mapped aggregate has one material with the selected chemical identifier.",
        ),
        (
            "unmapped",
            "data/curated/unmapped_ingredients.yaml",
            "identifier=CHEBI:16133",
            "The remaining aggregate contributes no competing primary owner.",
        ),
        (
            "sssom",
            SSSOM,
            "source_position=868",
            "The composite's only canonical assertion is its KG-local whole-material exactMatch.",
        ),
        (
            "hold",
            scope.ROWS,
            "entries.868",
            "The complete assessment of that separate assertion retains WITHHOLD because of stale record notes.",
        ),
        (
            "observation",
            scope.OBSERVATION,
            "original_change",
            "The original field and owner afterimage were observed. An assessed historical application remains unverified.",
        ),
    ]
    evidence = [
        {
            "evidence_id": key,
            "kind": "record_content",
            "reference": name,
            "locator": locator,
            "snapshot_sha256": pins[name],
            "accessed_at": args.finished_at,
            "support": "supports",
            "summary": summary,
        }
        for key, name, locator, summary in observations
    ]
    checks = [
        (
            "identity",
            "Independent resolution of the chemical identifier",
            ["owner", "standalone", "mapped", "unmapped", "registry", "lifecycle"],
            "The current catalog has exactly one primary owner for CHEBI:16133. The active composite and standalone records represent different materials.",
        ),
        (
            "reach",
            "Test the proposed action against held external use and historical authority",
            ["payload", "sssom", "hold", "observation"],
            "The canonical claim and reviewed hold agree at position 868. Applying this catalog-scope decision cannot settle the stale composite record notes or authorize its KGM equivalence.",
        ),
    ]
    dims = {
        "action": "adopt_present_component_catalog_scope",
        "owner": "MIM:0000794",
        "selection": "MIM:0000794",
        "held_mapping": "868:WITHHOLD",
        "original_assessed_application": "absent",
        "effective": "present_only",
    }
    keys = [e["evidence_id"] for e in evidence]
    rid = (
        args.finished_at.replace("-", "").replace(":", "") + "-prospective-component-scope-skeptic"
    )
    report = {
        "schema_version": "1.0.0",
        "review_id": rid,
        "kind": "record",
        "repository": scope.successor.REPOSITORY,
        "title": "Independent review of the current catalog scope for the cyclopentanol component",
        "started_at": "2026-12-09T05:37:00Z",
        "finished_at": args.finished_at,
        "reviewer": {
            "identity": "Codex, KG-Microbe ingredient integration skeptical assessor",
            "kind": "agent",
            "independence": "independent",
            "independence_basis": "I did not author the prospective operation, its payload, the December material edit or its primary review. I previously recovered the historical observations. I independently checked the current registry, both aggregates and the separate held mapping for this decision.",
        },
        "skill": "Independent current material catalog and identifier assessment",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "scientific_review": True,
        "native_verdict": "Support the present scope MIM_CATALOG for the CHEBI:16133 component only.",
        "summary": "The current registry and aggregate records identify one standalone cyclopentanol owner. The scope is correct for that component reference inside MIM:0000794.",
        "source": source,
        "scope": {
            "description": "The selected reference_scope on one component of MIM:0000794.",
            "selection": scope.SCOPE,
            "population_size": 1,
            "coverage": "full",
            "reviewed_target_ids": [tid],
        },
        "targets": [target],
        "evidence": evidence,
        "checks": [
            {
                "check_id": key,
                "name": name,
                "required": True,
                "status": "passed",
                "target_ids": [tid],
                "evidence_ids": ids,
                "summary": summary,
            }
            for key, name, ids, summary in checks
        ],
        "assessments": [
            {
                "assessment_id": "disposition",
                "area": "scope",
                "topic": "Present component membership",
                "outcome": "supported",
                "target_ids": [tid],
                "evidence_ids": keys,
                "dimensions": [
                    {
                        "name": k,
                        "value": v,
                        "definition": {
                            "action": "The current catalog membership decision.",
                            "owner": "The composite that contains the reviewed component.",
                            "selection": "The stable record identified by the scoped operation.",
                            "held_mapping": "The independently checked composite assertion and its disposition.",
                            "original_assessed_application": "Availability of reviewed application evidence for the historical edit.",
                            "effective": "The time scope of this assessment's authority.",
                        }[k],
                        "evidence_ids": keys,
                    }
                    for k, v in dims.items()
                ],
                "summary": "Keep CHEBI:16133 as the component identifier and acknowledge its active standalone MIM owner. Preserve the held composite assertion and the gap in original assessed application evidence.",
            }
        ],
        "findings": [],
        "actions": [],
        "limitations": [
            "This assessment is specific to the selected current source field. It establishes no new source-to-external mapping or release approval. The reviewed input retains the original scope edit as an observed historical change."
        ],
        "links": [
            "https://github.com/CultureBotAI/MediaIngredientMech/issues/1734",
            "https://github.com/CultureBotAI/MediaIngredientMech/pull/1742",
        ],
    }
    schema = a.root / "schema/record_review.yaml"
    relative = f"{rr.REPORT_ROOT}/{rid}/review.yaml"
    if not (a.root / relative).exists():
        rr.save_review(a.root, report, schema)
    require(
        rr.read_review(a.root, relative, schema) == report, "saved report differs from assessment"
    )
    reference, _, _ = a.review(relative)
    a.check()
    print(relative, reference["sha256"], reference["markdown_sha256"])


if __name__ == "__main__":
    main()
