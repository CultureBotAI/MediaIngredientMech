"""Save an independently authored Ardacin B full-row assessment, #1949, 2026-12-09.

Inputs: independently reopened original material evidence and frozen 13-field
proposal. Output: native immutable YAML/Markdown pair. No release enrollment.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone

from scripts import record_review
from scripts.adhoc.inspect_ardacin_registry_skeptic import (
    BASE, MIM, OUT, OWNER, PROPOSAL_DIR, ROOT, TARGET_SHA, require, sha, write,
)


def main():
    initial = json.loads((ROOT / OUT / "input-inspection.json").read_bytes())
    record_review.assert_current_source(ROOT, initial)
    trace = json.loads((ROOT / OUT / "evidence.json").read_bytes())
    require(trace["proposal_commit"] == BASE and trace["full_row_sha256"] == TARGET_SHA, "Different review target")
    require(trace["historical_votes_used_for_new_judgment"] is False, "Historical vote inheritance")
    require((ROOT / OUT / "owner-strict.tsv").read_text() == "file\tlayer\tcategory\tdetail\tpath\tmessage\n", "Owner validation errors")
    inputs = [p["path"] for p in initial["source"]["inputs"]]
    inputs += [f"{OUT}/input-inspection.json", f"{OUT}/owner-strict.tsv", "scripts/adhoc/save_ardacin_registry_skeptic.py",
               "schema/record_review.yaml", "scripts/record_review.py", "docs/record-review-profile.md", "conf/record_review.yaml"]
    captured = record_review.inspect_source(ROOT, initial["targets"], inputs)
    pins = {p["path"]: p["sha256"] for p in captured["source"]["inputs"]}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    review_id = now.replace("-", "").replace(":", "") + "-ardacin-registry-skeptic"
    target = ["registry-row"]

    def evidence(eid, path, kind, locator, summary):
        return {"evidence_id": eid, "reference": path, "kind": kind, "support": "supports", "locator": locator,
                "summary": summary, "accessed_at": now, "snapshot_sha256": pins[path]}

    fields = {
        "subject_id": "MIM:0000376 resolves uniquely to the pinned Ardacin B owner, has one active mint row and no terminal lifecycle event.",
        "subject_label": "Ardacin B equals the import and permanent-owner preferred term and preserves the B component boundary.",
        "predicate_id": "skos:exactMatch is warranted for the explicitly declared local material identifier retained by this owner. It does not map the component to a generic complex or chemical parent.",
        "object_id": "kgmicrobe.compound:ardacin_b is an original KG declaration, preceded by KGM:ardacin_b and preserved by the typed namespace migration. The MIM import explicitly records that same handle.",
        "object_label": "Ardacin B differs from the original declared ardacin B only in initial capitalization; the distinguishing B component designation is unchanged.",
        "object_source": "kgm:compound identifies the local compound registry in the repository's established SSSOM convention. It is not presented as ChEBI or NCIT authority.",
        "mapping_justification": "semapv:ManualMappingCuration describes the new explicitly authored mapping decision and its selected original evidence. The helper assembles the reviewed fields; this value does not imply human-only review, independent chemical structure determination or a lookup into an external ontology.",
        "source": "Both commit-pinned locators were reopened: the original KG table's exact line 79 and the first MIM owner import. They independently support the declaration and import steps of the comment. The frozen current owner is additionally pinned by the proposal and this assessment.",
        "mapping_date": "2026-12-09 is the date of this newly prepared assertion, consistent with the proposal commit. It is not claimed to be the original declaration or import date.",
        "confidence": "Empty: no numerical calibration or probability is supplied by the original identifier chain, and none is asserted by this candidate.",
        "comment": "Each clause is supported: KG declared the local identifier; MIM imported it; the exact permanent owner still retains it. It makes no parent, role, source-occurrence, purity or validation claim.",
        "other": "Empty: no additional synonym or auxiliary payload requires identity authorization.",
        "validation_method": "Empty: no prior validation stamp or historical review is inherited. This new native review is a separate artifact.",
    }
    require(set(fields) == set(trace["full_row"]) and len(fields) == 13, "Incomplete full-row assessment")
    review = {
        "schema_version": "1.0.0", "review_id": review_id, "kind": "record", "repository": "CultureBotAI/MediaIngredientMech",
        "title": "Independent skeptical assessment of the Ardacin B local-registry identity row",
        "started_at": trace["accessed_at"], "finished_at": now,
        "reviewer": {"identity": "Codex independent skeptical material-identity reviewer", "kind": "agent", "model": "GPT-Rosalind",
                     "independence": "independent", "independence_basis": "Did not author the candidate. Independently reopened original KG declarations, namespace entries and consumer code, original MIM import, frozen owner and permanent-ID ledgers. Authored this judgment without using a primary assessment or historical vote as its scientific basis."},
        "skill": ".claude/skills/review-sssom-output/SKILL.md", "completion": "completed", "verdict": "pass_with_limitations",
        "native_verdict": "SUPPORT exact complete proposed registry-identity row; preserve historical holds",
        "scientific_review": True,
        "summary": "SUPPORT the complete 13-field proposal connecting MIM:0000376 to kgmicrobe.compound:ardacin_b. "
                   "The original KG producer explicitly assigned the named Ardacin B material that handle before MIM imported it. "
                   "The import, retained local identifier and unique permanent owner form an evidenced identity chain. "
                   "Both sides preserve the specific B component; this row does not assert identity to a generic Ardacin complex. "
                   "The new provenance, date, empty confidence and narrow comment are supported at this scope. Historical holds remain unchanged.",
        "source": captured["source"], "targets": captured["targets"],
        "scope": {"description": "One complete 13-field local-registry identity proposal and the evidence needed to assess it.",
                  "selection": f"{BASE}:{PROPOSAL_DIR}/proposal.json#proposed_row; complete native payload digest {TARGET_SHA}",
                  "coverage": "full", "population_size": 1, "reviewed_target_ids": target,
                  "exclusions": [{"target": "Historical canonical rows 428 and 429 and their existing release decisions", "reason": "Preserved as historical WITHHOLD inputs; this is a new content-bound candidate assessment, not a replacement release decision."},
                                 {"target": "Chemical parent mappings, structures, formula, purity, roles and whole-owner approval", "reason": "These independent assertions are not carried by this registry row and are not recertified."},
                                 {"target": "Organism associations, source coordinates, observations, preparations and conditions", "reason": "Outside material-identity and row-provenance scope."}]},
        "checks": [
            {"check_id": "independent-originals", "name": "Independent original declaration and import readback", "status": "passed", "required": True,
             "summary": "Reopened original Git blobs, confirmed one declaration at line 79, inspected native declaration consumption and namespace migration, checked unique permanent owner/mint, and compared all candidate fields.",
             "command": "PYTHONPATH=src:. python scripts/adhoc/inspect_ardacin_registry_skeptic.py --kg <pinned KG checkout> --generation <original native candidate> --withheld <original withheld table>",
             "exit_code": 0, "target_ids": target, "evidence_ids": ["originals", "candidate", "owner", "mint", "lifecycle"]},
            {"check_id": "owner-schema", "name": "Strict validation of the frozen owner", "status": "passed", "required": True,
             "summary": "One maintained owner, zero strict errors. This is structural validation, not scientific approval of its unrelated claims.",
             "command": f"PYTHONPATH=src:. python scripts/validate_strict.py {OWNER} --out {OUT}/owner-strict.tsv",
             "exit_code": 0, "target_ids": target, "evidence_ids": ["strict"]},
            {"check_id": "release-admission", "name": "Release admission", "status": "not_applicable", "required": False,
             "summary": "Assessment only; no enrollment, replacement release input or graph output is authored.", "target_ids": target}],
        "evidence": [
            evidence("candidate", f"{PROPOSAL_DIR}/proposal.json", "record_content", "proposed_row", "Exact complete row; independently parsed TSV and structured JSON agree in all 13 fields and match the requested semantic digest."),
            evidence("originals", f"{OUT}/evidence.json", "primary_source", "original_git_inputs; material_declaration; imported_material; chronology", "Original KG declaration and native namespace/consumer establish the local named material before the MIM import. The trace retains immutable Git pins, full-file digests and material-only projections; no historical vote supplies this identity judgment."),
            evidence("owner", OWNER, "record_content", "mim_id; identifier; preferred_term; retained import history", "The frozen permanent owner has the same named B component and the exact identifier it explicitly imported; proposal and current review-base bytes are identical."),
            evidence("mint", "data/ids/mim_id_registry.tsv", "record_content", MIM, "The permanent identifier has one active mint row labeled Ardacin B. Minting alone is not scientific identity evidence; it resolves the subject of the separately evidenced chain."),
            evidence("lifecycle", "data/ids/mim_id_lifecycle.tsv", "record_content", MIM, "The complete pinned lifecycle ledger contains no terminal event for this permanent subject."),
            evidence("semantics", "MAPPING_SEMANTICS.md", "authority", "Sections 1 and 2, own-identifier and registry-row contract", "An independently evidenced retained local primary has its own exact registry row; the permanent identity and any asymmetric ontology assertion remain separate claims."),
            evidence("strict", f"{OUT}/owner-strict.tsv", "validation", "IngredientRecord", "Persisted header-only strict-validation output: no errors for the one owner.")],
        "assessments": [
            {"assessment_id": "disposition", "area": "identity", "topic": "Named-material identity and exact local-registry predicate", "outcome": "supported",
             "summary": "SUPPORT. The independent producer declaration is stronger than a shared label or a downstream copy of MIM: KG assigned the exact handle to Ardacin B, and MIM explicitly imported and retained that handle. The permanent subject resolves uniquely to that imported owner. The selected predicate expresses the same named local material at the preserved B-component scope. The absence of an independently recertified molecular structure does not turn this particular registry-lineage assertion into a generic-parent or mixture assertion.",
             "target_ids": target, "evidence_ids": ["candidate", "originals", "owner", "mint", "lifecycle", "semantics"],
             "dimensions": [{"name": "candidate_disposition", "value": "SUPPORT", "definition": "Scientific judgment applies only to the exact complete proposed row digest, without release admission.", "evidence_ids": ["candidate", "originals"]},
                            {"name": "predicate_semantics", "value": "skos", "definition": "Reviewed named-material equivalence between the permanent subject and its explicitly declared local registry object.", "evidence_ids": ["semantics", "originals"]}]},
            {"assessment_id": "full-row-provenance", "area": "provenance", "topic": "All 13 proposed SSSOM fields", "outcome": "supported",
             "summary": "The complete row has been assessed: identifiers, labels, predicate, object source, method, original evidence, new curation date, empty confidence, narrow comment and empty ancillary payloads are coherent.",
             "details": "\n".join(f"{k}: {v}" for k, v in fields.items()), "target_ids": target,
             "evidence_ids": ["candidate", "originals", "owner", "mint", "lifecycle", "semantics"]}],
        "findings": [], "actions": [],
        "limitations": [
            "Support is scoped to the declared named material and retained local identifier. It does not validate unrelated contextual annotations in the original KG record or the whole MIM owner.",
            "No molecular structure, empirical formula, parent relation, supplier purity or biological activity is inferred from the local handle.",
            "The original import record explicitly records its source and identifier, but this review does not rerun the 2026 import or certify any original occurrence.",
            "Historical generated and withheld rows were read only to identify preserved history. Their scientific votes were not reused, superseded or closed.",
            "This native bundle does not enroll or publish the new candidate. The ordinary independent-pair and release machinery remains necessary for any later use."],
        "links": ["https://github.com/CultureBotAI/MediaIngredientMech/pull/1949"],
        "tags": ["ardacin-b", "independent-skeptic", "registry-identity", "complete-sssom-row", "material-only"],
    }
    record_review.validate_review(review, ROOT / "schema/record_review.yaml")
    write(ROOT / ".temp/ardacin-registry-skeptic-authored.json", review)
    saved = record_review.save_review(ROOT, review, ROOT / "schema/record_review.yaml")
    receipt = {"review": str(saved.relative_to(ROOT)), "review_id": review_id, "target_sha256": TARGET_SHA,
               "yaml_sha256": sha(saved.read_bytes()), "markdown_sha256": sha(saved.with_suffix(".md").read_bytes())}
    write(ROOT / OUT / "saved.json", receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
