"""Save and verify the independent material review for PR 1933; 2026-12-09.

Inputs: exact frozen proposal, original files, canary/cohort audit receipts.
Outputs: native review pair and private verification receipt. No enrollment.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from mediaingredientmech.export import source_bindings
from scripts import record_review
from scripts.adhoc.review_nacl_successor_skeptic_1933 import (
    BASE,
    CATALOG,
    CATALOG_SHA,
    EXPECTED,
    OUT,
    PROPOSAL,
    ROOT,
    now,
    read,
    require,
    sha,
    write,
)

SELF = "scripts/adhoc/save_nacl_successor_skeptic_1933.py"
SCHEMA = ROOT / "schema/record_review.yaml"


def material_readback():
    request = read(PROPOSAL / "successor-request.json")
    source = request["sources"]["solutions"]
    solutions = read(source["path"], source["sha256"])
    selected = []
    for coordinate in request["selected_coordinates"]:
        parent, position = coordinate.removeprefix("mediadive.solution:").split("#recipe/")
        selected.append(solutions[parent]["recipe"][int(position) - 1])
    conditions = {json.dumps(row["condition"]) for row in selected if "condition" in row}
    attributes = {json.dumps(row["attribute"]) for row in selected if "attribute" in row}
    require(
        conditions <= {'""', "null"} and attributes <= {'""', "null"},
        "nonempty or nontext material qualifier requires reassessment",
    )
    ref = request["sources"]["owner"]
    raw = (ROOT / ref["path"]).read_bytes()
    require(sha(raw) == ref["sha256"], "owner bytes differ")
    owner = record_review.load_document(raw)
    require(
        owner["mim_id"] == "MIM:0001837"
        and owner["preferred_term"] == "NaCl"
        and owner["ingredient_type"] == "SINGLE_INGREDIENT",
        "owner identity differs",
    )
    chemical = owner["chemical_properties"]
    require(
        chemical["cas_rn"] == "7647-14-5"
        and chemical["molecular_formula"] == "Cl.Na"
        and chemical["smiles"] == "[Cl-].[Na+]",
        "owner chemistry differs",
    )
    read(CATALOG, CATALOG_SHA)
    result = {
        "status": "passed",
        "accessed_at": now(),
        "selected_count": len(selected),
        "explicit_empty_condition_rows": sum("condition" in row for row in selected),
        "explicit_empty_attribute_rows": sum("attribute" in row for row in selected),
        "owner_identity": {
            "mim_id": owner["mim_id"],
            "preferred_term": owner["preferred_term"],
            "ingredient_type": owner["ingredient_type"],
            "cas_rn": chemical["cas_rn"],
            "molecular_formula": chemical["molecular_formula"],
            "smiles": chemical["smiles"],
        },
        "external_assertions": "WITHHOLD remains; this is not a new ontology identity assessment",
    }
    write(OUT / "material-readback.json", result)
    print(json.dumps(result, indent=2))


def author():
    audit = read(OUT / "cohort-audit.json")
    canary = read(OUT / "canary-audit.json")
    material = read(OUT / "material-readback.json")
    require(audit["status"] == canary["status"] == material["status"] == "passed", "audit failed")
    require(audit["target_digest"] == EXPECTED and audit["source_commit"] == BASE, "scope drift")
    require(
        (ROOT / OUT / "owner-strict.tsv").read_text().splitlines()
        == ["file\tlayer\tcategory\tdetail\tpath\tmessage"],
        "owner validation errors",
    )
    capture = read(OUT / "cohort-capture.json")
    record_review.assert_current_source(ROOT, capture)
    extras = [item["path"] for item in capture["source"]["inputs"]]
    extras += [
        SELF,
        str(OUT / "canary-audit.json"),
        str(OUT / "cohort-audit.json"),
        str(OUT / "material-readback.json"),
        str(OUT / "owner-strict.tsv"),
    ]
    captured = record_review.inspect_source(ROOT, capture["targets"], extras)
    pins = {item["path"]: item["sha256"] for item in captured["source"]["inputs"]}
    finished = now()
    stamp = finished.replace("-", "").replace(":", "")
    review_id = stamp + "-nacl-successor-skeptic"
    target_ids = ["coordinate-cohort"]

    def evidence(eid, path, kind, support, locator, summary):
        return {
            "evidence_id": eid,
            "kind": kind,
            "reference": path,
            "locator": locator,
            "accessed_at": finished,
            "support": support,
            "summary": summary,
            "snapshot_sha256": pins[path],
        }

    evidence_rows = [
        evidence(
            "original-rows",
            ".temp/mediadive-release-inputs/solutions.json",
            "primary_source",
            "supports",
            capture["targets"][0]["selector"],
            "Reopened each selected original ingredient row. All 1582 identify compound 43 as NaCl, "
            "with no material qualifier; source row metadata is retained in the frozen hashes.",
        ),
        evidence(
            "embedded-copies",
            ".temp/mediadive-release-inputs/media_detailed.json",
            "primary_source",
            "supports",
            "Selected ingredient-43 rows and exact embedded parent payloads",
            "All 2096 embedded copies of selected rows and their parent payloads agree with the originals. "
            "Context hashes were independently reconstructed without interpreting surrounding biological content.",
        ),
        evidence(
            "provider-catalog",
            CATALOG,
            "database",
            "supports",
            "data item id=43",
            "The frozen provider catalogue independently calls ingredient 43 NaCl and records CAS 7647-14-5. "
            "The catalogue ChEBI identifier is corroborative context only, not an external approval vote.",
        ),
        evidence(
            "owner",
            "data/ingredients/mapped/Nacl.yaml",
            "record_content",
            "supports",
            "MIM:0001837",
            "The current permanent owner identifies a single NaCl ingredient with formula Cl.Na and "
            "[Cl-].[Na+] structure. Its concentration-qualified RAW_TEXT alias remains outside this claim.",
        ),
        evidence(
            "native-proposal",
            str(PROPOSAL / "successor-inspection.json"),
            "validation",
            "supports",
            EXPECTED,
            "The maintained native inspector reproduces the exact selected-cohort digest, "
            "complete source inventory and original external hold.",
        ),
        evidence(
            "external-hold",
            "reports/successor_sssom_20261208/mapping-review.json",
            "record_content",
            "context_only",
            "Canonical position 2048; row SHA-256 0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1",
            "The separate MIM-to-CHEBI exact assertion is WITHHOLD and is not reconsidered here.",
        ),
        evidence(
            "cohort-audit",
            str(OUT / "cohort-audit.json"),
            "validation",
            "supports",
            "All selected coordinates; complete original inventory",
            "Independent enumeration verifies "
            "1654 original coordinates, exactly 1582 selected and 72 open, and 2096 matching embedded copies.",
        ),
        evidence(
            "canary",
            str(OUT / "canary-audit.json"),
            "validation",
            "supports",
            "mediadive.solution:1004#recipe/8",
            "One same-path native canary completed, persisted and "
            "was read back before the cohort run; it reproduced the pinned one-coordinate digest.",
        ),
        evidence(
            "material-readback",
            str(OUT / "material-readback.json"),
            "validation",
            "supports",
            "Selected literal qualifiers and complete owner record",
            "Selected explicit qualifier fields "
            "were checked as empty text or null, rather than relying only on their truth value.",
        ),
        evidence(
            "strict-owner",
            str(OUT / "owner-strict.tsv"),
            "validation",
            "supports",
            "IngredientRecord",
            "The documented strict validator scanned the owner with zero errors.",
        ),
    ]
    check_prefix = f"PYTHONPATH=src:. {sys.executable} "
    checks = []
    for cid, command, summary, eids in [
        (
            "canary",
            "scripts/adhoc/review_nacl_successor_skeptic_1933.py canary",
            "Passed one-coordinate audit and persisted receipt before cohort execution.",
            ["canary"],
        ),
        (
            "cohort",
            "scripts/adhoc/review_nacl_successor_skeptic_1933.py cohort",
            "Reproduced exact native target and independently reconciled complete source inventory.",
            ["cohort-audit"],
        ),
        (
            "material-readback",
            SELF + " material-readback",
            "Literal qualifier and permanent-owner identity checks passed.",
            ["material-readback"],
        ),
        (
            "owner-schema",
            "scripts/validate_strict.py data/ingredients/mapped/Nacl.yaml --out .temp/nacl-successor-skeptic/owner-strict.tsv",
            "One owner record, zero strict schema errors.",
            ["strict-owner"],
        ),
    ]:
        checks.append(
            {
                "check_id": cid,
                "name": cid,
                "status": "passed",
                "required": True,
                "summary": summary,
                "command": check_prefix + command,
                "exit_code": 0,
                "target_ids": target_ids,
                "evidence_ids": eids,
            }
        )
    checks.append(
        {
            "check_id": "external-grounding",
            "name": "External mapping and full corpus gates",
            "status": "not_applicable",
            "required": False,
            "target_ids": target_ids,
            "summary": "No external assertion, corpus record or generated data product changes. "
            "Ontology term, publisher-literature and full-corpus release validation are outside this "
            "source-only decision; the frozen external hold stays in force.",
        }
    )
    dims = [
        (
            "source_identity_scope",
            "listed_source_coordinates",
            "Only the explicit coordinate selector is assessed.",
        ),
        (
            "source_identity_disposition",
            "same_material",
            "The selected source entries denote the owner's permanent NaCl material.",
        ),
        (
            "source_remainder",
            "OPEN",
            "The other 72 coordinates receive no scientific identity decision.",
        ),
        (
            "external_mapping_effect",
            "preserve_selected_archive",
            "All original external assertions and holds remain unchanged.",
        ),
        (
            "literature_channel",
            "frozen_provider_originals",
            "Provider catalogue and physical source snapshots, not literature inference.",
        ),
        (
            "license_guard",
            "no_new_external_chemical_data",
            "No CAS service content or new chemical structure is copied into corpus records.",
        ),
    ]
    review = {
        "schema_version": "1.0.0",
        "review_id": review_id,
        "kind": "category",
        "repository": "CultureBotAI/MediaIngredientMech",
        "title": "Independent skeptical NaCl successor material-identity review",
        "started_at": canary["started_at"],
        "finished_at": finished,
        "reviewer": {
            "identity": "Codex independent NaCl successor skeptic",
            "kind": "agent",
            "model": "GPT-Rosalind",
            "independence": "independent",
            "independence_basis": "Separate task and branch at e242e99c; no successor primary "
            "assessment or conclusion was read. Frozen originals, owner and native code were reopened independently.",
        },
        "skill": ".claude/skills/review-yaml-category/SKILL.md",
        "completion": "completed",
        "verdict": "pass_with_limitations",
        "native_verdict": "SUPPORT listed NaCl source coordinates; preserve external WITHHOLD",
        "scientific_review": True,
        "summary": "SUPPORT the exact 1582 selected ingredient-43 coordinates as the permanent NaCl "
        "material MIM:0001837. Each original selected row and embedded copy is consistent with "
        "that material; 72 other coordinates remain OPEN. The separate external exact assertion remains WITHHOLD.",
        "source": captured["source"],
        "scope": {
            "description": "One native coordinate-cohort target encompassing all 1582 explicitly "
            "selected source coordinates, including the control and 1581 further coordinates.",
            "selection": "Exact successor-request.json at e242e99c; coordinates digest "
            "5e3ccf4c702129fb68519f6922ba3edff7f24a966a018ca582bf9f1cd7c4ef89. "
            "Population_size counts native cohort targets; coordinate denominators are reported in metrics.",
            "coverage": "full",
            "population_size": 1,
            "reviewed_target_ids": target_ids,
            "exclusions": [
                {
                    "target": "72 unselected ingredient-43 coordinates",
                    "reason": "Remain OPEN; no identity inferred.",
                },
                {
                    "target": "MIM:0001837 external mappings and broader record claims",
                    "reason": "Existing holds persist; no new decision.",
                },
            ],
        },
        "targets": captured["targets"],
        "checks": checks,
        "evidence": evidence_rows,
        "assessments": [
            {
                "assessment_id": "source-identity",
                "area": "identity",
                "topic": "Exact selected coordinate material identity",
                "outcome": "supported",
                "target_ids": target_ids,
                "evidence_ids": [item["evidence_id"] for item in evidence_rows],
                "summary": "The selected entries identify the same 1:1 sodium chloride material as the permanent "
                "owner. No selected row asserts a distinct hydrate, salt, mixture or concentration-qualified "
                "material. Independent catalogue identity and original row/copy consistency support this "
                "bounded decision; neither a shared alias nor the held ontology row supplies the decision.",
                "dimensions": [
                    {
                        "name": name,
                        "value": value,
                        "definition": definition,
                        "evidence_ids": ["original-rows", "provider-catalog", "native-proposal"],
                    }
                    for name, value, definition in dims
                ],
                "metrics": [
                    {
                        "name": "selected source coordinates",
                        "value": 1582,
                        "unit": "coordinates",
                        "denominator": 1654,
                        "definition": "Original selected coordinates out of complete source inventory.",
                    },
                    {
                        "name": "selected embedded copies",
                        "value": 2096,
                        "unit": "copies",
                        "definition": "Exact embedded copies of selected ingredient rows in the frozen source.",
                    },
                    {
                        "name": "open remainder",
                        "value": 72,
                        "unit": "coordinates",
                        "denominator": 1654,
                        "definition": "Explicitly unselected coordinates; no adverse or positive material judgment.",
                    },
                ],
            }
        ],
        "findings": [],
        "actions": [],
        "boundary_decisions": [
            {
                "action": "retain",
                "target_ids": target_ids,
                "rationale": "Retain exactly this selected NaCl coordinate cohort and permanent owner; "
                "do not extend to the unselected remainder or to source-wide or external identity.",
                "evidence_ids": [
                    "original-rows",
                    "provider-catalog",
                    "native-proposal",
                    "external-hold",
                ],
            }
        ],
        "limitations": [
            "The decision is bounded to frozen bytes and the exact selected coordinate target; "
            "it is not a source-wide identity vote or permission to enroll, merge or publish.",
            "Owner aliases and external grounding are not repaired or approved. The concentration-qualified "
            "raw alias remains present and the original external exact assertion remains WITHHOLD.",
            "No new provider or CAS/ChEBI lookup was used; the pinned original sources govern this historical claim.",
            "The canary verifies the same audit path and persistence, not independent biological validity. "
            "All selected rows were read programmatically and checked in their identity-bearing field strata; "
            "surrounding organism, preparation and condition claims were not assessed.",
        ],
        "links": ["https://github.com/CultureBotAI/MediaIngredientMech/pull/1933"],
        "tags": ["nacl", "source-identity", "independent-skeptic", "material-only"],
    }
    record_review.validate_review(review, SCHEMA)
    draft_path = OUT / "completed-review.json"
    write(draft_path, review)
    saved = record_review.save_review(ROOT, review, SCHEMA)
    result = {
        "review": str(saved.relative_to(ROOT)),
        "review_id": review_id,
        "draft": str(draft_path),
        "source_commit": BASE,
        "target_digest": EXPECTED,
    }
    write(OUT / "saved.json", result)
    print(json.dumps(result, indent=2))


def verify():
    saved = read(OUT / "saved.json")
    relative = saved["review"]
    report = record_review.read_review(ROOT, relative, SCHEMA)
    inputs, request = source_bindings._request_inputs(ROOT, PROPOSAL / "successor-request.json")
    payload, target = source_bindings.coordinates.prepare(
        inputs, request, source_bindings._table, source_bindings._sssom_rows
    )
    for path in (relative, str(Path(relative).with_name("review.md"))):
        inputs.read(path)
    native = source_bindings._native(inputs)
    ref = {"path": relative, "target_id": "coordinate-cohort", "assessment_id": "source-identity"}
    required = {ref["path"]: ref["sha256"] for ref in request["sources"].values()}
    decision = source_bindings._assessment(
        inputs, native, ref, payload, required, coordinate_target=target
    )
    require(decision["supported"] is True, "native vote did not verify")
    inputs.recheck()
    result = {
        "status": "verified",
        "supported": True,
        "review": relative,
        "review_yaml_sha256": inputs.hashes[relative],
        "review_markdown_sha256": inputs.hashes[str(Path(relative).with_name("review.md"))],
        "source_commit": report["source"]["git_revision"],
        "target_digest": target["semantic_digest"]["sha256"],
        "native_reference": ref,
        "provenance": decision["provenance"],
        "checked_inputs": len(inputs.hashes),
        "checked_at": now(),
    }
    write(OUT / "native-verification.json", result)
    print(json.dumps(result, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("material-readback", "author", "verify"))
    mode = parser.parse_args().mode
    {"material-readback": material_readback, "author": author, "verify": verify}[mode]()


if __name__ == "__main__":
    main()
