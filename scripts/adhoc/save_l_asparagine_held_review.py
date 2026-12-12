"""Save the primary row-1571 hold assessment, MIM #1883/#1944, 2026-12-09.

Inputs: reopened original full rows, retained NCIT authority and bounded KG
handle search. Output: native immutable YAML/Markdown pair; no replacement row.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from scripts import record_review
from scripts.adhoc.inspect_l_asparagine_registry_1883 import (
    BASE,
    HANDLE,
    MIM,
    OWNER,
    ROOT,
    file_sha,
    require,
    write,
)

OUT = "reports/l_asparagine_registry_1883"
SELF = "scripts/adhoc/save_l_asparagine_held_review.py"


def main():
    initial = json.loads((ROOT / OUT / "input-inspection.json").read_bytes())
    record_review.assert_current_source(ROOT, initial)
    trace = json.loads((ROOT / OUT / "row-evidence.json").read_bytes())
    require(trace["source_revision"] == BASE, "Different native comparison")
    require(trace["new_corrected_candidate_created"] is False, "Unexpected replacement candidate")
    require(trace["native_proposal_sha256"] == "3592f9cc7482a42f6ecae5677a3af15e4d5a832981aea1906d6692d5a9714ea7",
            "Different full-row target")
    require(trace["withheld_row_sha256"] == "343ca3013b5a3bd866b1db113569e94da93ff9e2deacf2a8205baa3dfcdc23e2",
            "Different held assertion")
    for path, expected in trace["original_input_sha256"].items():
        require(file_sha(Path(path)) == expected, "Original input changed before authoring")
    for table in trace["kg_material_search"]:
        require(file_sha(Path(table["path"])) == table["sha256"], "Bounded KG table changed")
    tables = trace["kg_material_search"]
    require(len(tables) == 6 and [len(t["exact_handle_matches"]) for t in tables] == [1, 3, 0, 0, 0, 0],
            "Different observed handle evidence")
    require(all(r["mim_source_derived"] for t in tables[:2] for r in t["exact_handle_matches"]),
            "New independent handle evidence requires reassessment")
    require((ROOT / OUT / "owner-strict.tsv").read_text() == "file\tlayer\tcategory\tdetail\tpath\tmessage\n",
            "Owner strict validation errors")
    extras = [r["path"] for r in initial["source"]["inputs"]]
    extras += [SELF, f"{OUT}/owner-strict.tsv", "schema/record_review.yaml", "scripts/record_review.py",
               "docs/record-reviews.md", "docs/record-review-profile.md", "conf/record_review.yaml"]
    captured = record_review.inspect_source(ROOT, initial["targets"], extras)
    pins = {r["path"]: r["sha256"] for r in captured["source"]["inputs"]}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    review_id = now.replace("-", "").replace(":", "") + "-l-asparagine-registry-primary"
    registry, owner = ["registry-row-1571"], ["hydrate-owner"]
    both = registry + owner

    def evidence(eid, path, kind, support, locator, summary):
        return {"evidence_id": eid, "reference": path, "kind": kind, "support": support,
                "locator": locator, "summary": summary, "accessed_at": now, "snapshot_sha256": pins[path]}

    evidence_rows = [
        evidence("full-rows", f"{OUT}/row-evidence.json", "primary_source", "supports",
                 "withheld_canonical_row; historical_generated_row; native_registry_proposal; archived_sibling_holds",
                 "Reopened all 13 fields from the physical original generation and original selected release. "
                 "Canonical positions 1569, 1570 and 1571 remain WITHHOLD. The historical generation owner "
                 "has the same bytes as the prospective maintained owner."),
        evidence("owner", OWNER, "record_content", "supports", MIM,
                 "The complete owner records NCIT:C87433, CAS 5794-13-8, C4H10N2O4, water-containing "
                 "stereochemical InChI, and the L-monohydrate name. Its non-isomeric SMILES alone cannot establish L stereochemistry."),
        evidence("ncit", f"{OUT}/ncit-material-identity.json", "authority", "supports", "NCIT:C87433, version 26.11e",
                 "The retained original EVS response is active Asparagine Monohydrate, with CAS 5794-13-8, "
                 "formula C4H8N2O3.H2O and the NCI FULL_SYN L-Asparagine Monohydrate. These establish hydrate "
                 "identity at the NCIT scope; this synonym is not asserted to be an OWL exactSynonym."),
        evidence("kg-handle", f"{OUT}/row-evidence.json", "search", "unknown", "kg_material_search",
                 "Both complete pinned KG mapping tables contain the local handle only in MIM-derived material rows. "
                 "The three unified rows all cite the same reviewed-MIM manifest. The four named complete local "
                 "node tables have no exact ID row. This bounded absence does not establish that the handle never existed."),
        evidence("strict", f"{OUT}/owner-strict.tsv", "validation", "supports", "IngredientRecord",
                 "The documented strict validator checked the one maintained owner with zero errors."),
    ]
    evidence_rows[3]["search_scope"] = (
        "Exact handle ID in six complete named physical tables, including ignored inputs: two pinned KG mapping "
        "tables plus local mediadive, metatraits, microbedecoder and metatraits_gtdb nodes.tsv. "
        "Paths, hashes, row counts and matching chemical rows are retained. This is not an all-history KG search."
    )
    field_assessments = {
        "subject_id": "MIM:0001410 is the stable maintained material owner; supported.",
        "subject_label": "L-Asparagine monohydrate agrees with the owner and NCIT chemical form; supported.",
        "predicate_id": "skos:exactMatch requires the separate KG object to denote this exact substance; not established.",
        "object_id": f"{HANDLE} is observed in dependent mapping rows, without independent handle identity evidence in the inspected scope.",
        "object_label": "The matching label is lexical evidence, insufficient to authenticate the local object.",
        "object_source": "kgm:compound names the intended registry source; it is not a source declaration for this particular handle.",
        "mapping_justification": "semapv:ManualMappingCuration is inherited registry-row provenance, not proof of an authenticated local object. The owner's CAS_RN_LOOKUP concerns NCIT separately.",
        "source": "Union of historical MIM credits and current owner credits is traceable but dependent. The OLS URL concerns NCIT:C87433, not KG-local identity.",
        "mapping_date": "2026-11-10 follows stable-ID adoption; no independent KG-handle verification on that date is established.",
        "confidence": "Inherited 0.99 is not endorsed or recalibrated by this assessment; its empirical calibration is not established.",
        "comment": "The retained broadMatch-subject and parent-NCIT wording conflicts with the verified exact hydrate concept. The appended registry-preservation sentence does not repair it.",
        "other": "CAS:5794-13-8 agrees with the verified material, but cannot independently prove the separate KG handle denotes that material.",
        "validation_method": "Empty in the native proposal; supplies no validation receipt and must not be read as an independent check.",
    }
    require(set(field_assessments) == set(trace["native_registry_proposal"]), "Incomplete 13-field assessment")
    details = "\n".join(f"{key}: {text}" for key, text in field_assessments.items())
    review = {
        "schema_version": "1.0.0", "review_id": review_id, "kind": "batch",
        "repository": "CultureBotAI/MediaIngredientMech", "title": "Primary hold assessment for L-asparagine monohydrate registry row 1571",
        "started_at": trace["accessed_at"], "finished_at": now,
        "reviewer": {"identity": "Codex primary material-identity reviewer", "kind": "agent", "model": "GPT-Rosalind",
                     "independence": "self_review", "independence_basis": "Authored this primary assessment and its evidence trace. "
                     "This is not a second independent review or an approval of a self-authored corrected candidate; no candidate is created."},
        "skill": ".claude/skills/review-yaml-record/SKILL.md", "completion": "completed", "verdict": "needs_curation",
        "native_verdict": "WITHHOLD registry row 1571; SUPPORT separate NCIT hydrate identity only", "scientific_review": True,
        "summary": "Keep the original row and native registry proposal withheld. NCIT:C87433 supports the exact L-asparagine "
        "monohydrate form owned by MIM:0001410, but does not authenticate the separate KG-local handle. The inspected KG "
        "mapping evidence derives from the original MIM assertion, and the proposed full row retains stale parent wording. "
        "A corrected 13-field registry candidate is not warranted on the present evidence.",
        "source": captured["source"], "targets": captured["targets"],
        "scope": {"description": "One existing registry assertion and the chemical identity of its one maintained owner.",
                  "selection": "Canonical held row 1571 and the exact full native proposal at a61317d; owner NCIT comparison is a distinct target.",
                  "coverage": "full", "population_size": 2, "reviewed_target_ids": both,
                  "exclusions": [{"target": "Other release rows, including sibling rows 1569 and 1570", "reason": "Existing WITHHOLD decisions are preserved; no full-row admission for those siblings is assessed."},
                                 {"target": "Source occurrences, coordinates, organism associations, recipes and conditions", "reason": "Outside material-identity and row-provenance scope."}]},
        "checks": [
            {"check_id": "original-trace", "name": "Original full-row and authority readback", "status": "passed", "required": True,
             "summary": "Physical original generation, selected release, historical/current owner, authority and six named KG tables were reopened and hashed.",
             "command": "scripts/adhoc/inspect_l_asparagine_registry_1883.py (input paths and hashes in row-evidence.json)",
             "exit_code": 0, "target_ids": both, "evidence_ids": ["full-rows", "owner", "ncit", "kg-handle"]},
            {"check_id": "owner-strict", "name": "Maintained owner strict validation", "status": "passed", "required": True,
             "summary": "One owner, zero errors.", "command": f"scripts/validate_strict.py {OWNER} --out {OUT}/owner-strict.tsv",
             "exit_code": 0, "target_ids": owner, "evidence_ids": ["strict"]},
            {"check_id": "binding-admission", "name": "Native release admission", "status": "not_applicable", "required": False,
             "summary": "No corrected candidate or release input is authored; no exporter admission is attempted.", "target_ids": registry},
        ],
        "evidence": evidence_rows,
        "assessments": [
            {"assessment_id": "hydrate-identity", "area": "identity", "topic": "Chemical form at the NCIT scope", "outcome": "supported",
             "summary": "CAS 5794-13-8, the explicit NCI L-monohydrate synonym and formula identify the same hydrated material as the owner. "
             "The formula C4H8N2O3.H2O equals the owner's C4H10N2O4. The owner preserves L stereochemistry in its InChI; "
             "non-isomeric SMILES alone would be insufficient. This finding does not approve any complete NCIT SSSOM row or owner roles.",
             "target_ids": owner, "evidence_ids": ["owner", "ncit", "full-rows"]},
            {"assessment_id": "disposition", "area": "identity", "topic": "Local registry assertion", "outcome": "concern",
             "summary": "WITHHOLD. The prior MIM assertion and its KG imports cannot independently authenticate the local handle. "
             "NCIT identity evidence addresses a different object. The native proposal also retains obsolete parent wording. "
             "No replacement registry candidate is justified until the precise local handle has source identity evidence.",
             "target_ids": registry, "evidence_ids": ["full-rows", "kg-handle", "ncit"],
             "dimensions": [{"name": "predicate_semantics", "value": "skos", "definition": "Exact identity must hold for the selected local object.", "evidence_ids": ["full-rows"]},
                            {"name": "candidate_disposition", "value": "WITHHOLD", "definition": "Applies only to the exact full 13-field native registry proposal.", "evidence_ids": ["full-rows", "kg-handle"]},
                            {"name": "corrected_candidates_created", "value": "0", "definition": "No chemically under-supported replacement row is proposed.", "evidence_ids": ["kg-handle"]}]},
            {"assessment_id": "full-row-provenance", "area": "provenance", "topic": "All 13 SSSOM fields and historical method", "outcome": "concern",
             "summary": "The complete row was assessed, including identity, method, source, date, confidence, comment, CAS payload and absent validation receipt.",
             "details": details, "target_ids": registry, "evidence_ids": ["full-rows", "kg-handle", "ncit", "owner"]},
        ],
        "findings": [
            {"finding_id": "unverified-registry-handle", "issue_key": "l-asparagine-registry-handle-1944", "category": "provenance",
             "severity": "major", "status": "open", "certainty": "confirmed", "title": "Inspected KG handle evidence is MIM-dependent",
             "description": "The two KG mapping tables repeat or derive from MIM. No independently originating exact-handle identity declaration "
             "was established in this bounded evidence set. The gap, rather than a claim that the handle is false, prevents lifting the existing hold.",
             "target_ids": registry, "field_paths": ["object_id", "predicate_id", "source", "mapping_justification"],
             "ownership_note": "The maintained MIM owner is named on the target. Independent identity of this local handle belongs to the KG producer/registry contract, not the MIM-imported mappings.",
             "evidence_ids": ["kg-handle", "full-rows"], "external_issues": ["https://github.com/CultureBotAI/MediaIngredientMech/issues/1944"]},
            {"finding_id": "stale-parent-comment", "issue_key": "l-asparagine-parent-comment-1883", "category": "consistency",
             "severity": "major", "status": "open", "certainty": "confirmed", "title": "Native proposal preserves obsolete parent wording",
             "description": "The full native proposal still describes a broadMatch subject and parent NCIT:C87433, although the authoritative "
             "concept matches the exact hydrate. Appending the preservation comment does not remove the contradictory wording.",
             "target_ids": registry, "field_paths": ["comment"], "evidence_ids": ["full-rows", "ncit", "owner"],
             "ownership_note": "The native reviewed-SSSOM proposal inherits historical registry comments. Corrected comment provenance must be authored alongside any future complete candidate, while preserving the maintained owner.",
             "external_issues": ["https://github.com/CultureBotAI/MediaIngredientMech/issues/1883"]},
        ],
        "actions": [{"action_id": "authenticate-before-candidate", "description": "Retain the hold and obtain exact KG-local identity evidence before authoring a corrected full row.",
                     "finding_ids": ["unverified-registry-handle", "stale-parent-comment"], "target_ids": registry,
                     "ownership_note": "A future registry correction needs the KG producer/registry identity contract plus the maintained MIM owner; generated release rows are not edited here.",
                     "acceptance_checks": ["Pin an actual KG handle declaration or original source identity and its material semantics.",
                                           "Independently reassess all 13 fields of any new candidate, preserving the historical hold and sibling holds.",
                                           "Do not infer source-coordinate or organism claims from material identity."]}],
        "limitations": [
            "The four explicitly named local node files are a bounded observation, not coverage of all historical KG graphs or proof of nonexistence.",
            "The NCIT response is a retained 2026-12-09 original whose SHA-256 matches the shared catalog; catalog get failed, so no new shared retrieval or publication is claimed.",
            "The current pinned NCIT concept does not establish when historical curators verified it, or independently calibrate the inherited confidence value.",
            "The old and proposed full-row holds remain. No primary_mapping_methods adapter, paired review, release manifest, source binding, or graph write is produced.",
            "This is primary authorship; a separate skeptical review must not attribute independence to this author over these own findings.",
        ],
        "links": ["https://github.com/CultureBotAI/MediaIngredientMech/issues/1883", "https://github.com/CultureBotAI/MediaIngredientMech/issues/1944",
                  "https://api-evsrest.nci.nih.gov/api/v1/concept/ncit/C87433"],
        "tags": ["l-asparagine-monohydrate", "registry-row", "primary-review", "withhold", "material-only"],
    }
    record_review.validate_review(review, ROOT / "schema/record_review.yaml")
    draft = ROOT / ".temp/l-asparagine-primary-review.json"
    write(draft, review)
    saved = record_review.save_review(ROOT, review, ROOT / "schema/record_review.yaml")
    result = {"review": str(saved.relative_to(ROOT)), "review_id": review_id,
              "yaml_sha256": file_sha(saved), "markdown_sha256": file_sha(saved.with_suffix(".md"))}
    write(ROOT / OUT / "saved.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
