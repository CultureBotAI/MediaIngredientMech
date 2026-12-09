"""Append explicit Ardacin full-row method judgments, MIM #1954, 2026-12-09.

Inputs: immutable original and revised candidate, reopened original identity
evidence, SEMAPV and SSSOM method authority. Output: separate native pairs for
the original-row WITHHOLD and the MappingReview successor. First pair untouched.
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

from mediaingredientmech.review_claims import payload_sha256
from scripts import record_review
from scripts.adhoc.inspect_ardacin_registry_skeptic import (
    OUT, OWNER, PROPOSAL_DIR, ROOT, TARGET_SHA, git, require, sha, tsv, write,
)

NEW_COMMIT = "2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d"
NEW_SHA = "9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75"
NEW_FILE_SHA = "45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d"
FIRST = "reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.yaml"
ISSUE = "https://github.com/CultureBotAI/MediaIngredientMech/issues/1954"


def main(args):
    revised = args.decision == "mapping-review"
    original = json.loads((ROOT / PROPOSAL_DIR / "proposal.json").read_bytes())
    trace = json.loads((ROOT / OUT / "evidence.json").read_bytes())
    authority = json.loads((ROOT / OUT / "method-authority.json").read_bytes())
    # Independently recheck original authority bytes rather than transfer a prior verdict.
    for entry in trace["original_git_inputs"]:
        repo = args.kg if entry["repository"] == "Knowledge-Graph-Hub/kg-microbe" else ROOT
        require(sha(git(repo, "show", f"{entry['revision']}:{entry['path']}")) == entry["sha256"], "Original material evidence changed")
    for entry in authority["originals"]:
        require(sha(Path(entry["local_original"]).read_bytes()) == entry["sha256"], "Original method authority changed")
    require(sha((ROOT / FIRST).read_bytes()) == "30d63ca6d12d17b74679f8fe435c60e23424555b48cf6383876830d39d3d7141", "First bundle changed")
    require(sha((ROOT / OWNER).read_bytes()) == original["owner_sha256"], "Maintained owner changed")
    target_path = f"{PROPOSAL_DIR}/proposal.json"
    table_path = f"{PROPOSAL_DIR}/candidate-row.tsv"
    expected_sha = TARGET_SHA
    if revised:
        require((ROOT / OUT / "original-hold-saved.json").exists(), "Preserve the original-row hold before reviewing the successor")
        target_path = f"{PROPOSAL_DIR}/mapping-review-proposal.json"
        table_path = f"{PROPOSAL_DIR}/mapping-review-row.tsv"
        for path in (target_path, table_path):
            raw = git(ROOT, "show", f"{NEW_COMMIT}:{path}")
            destination = ROOT / path
            if destination.exists():
                require(destination.read_bytes() == raw, "Local successor differs from original commit")
            else:
                with destination.open("xb") as stream:
                    stream.write(raw)
                require(destination.read_bytes() == raw, "Successor input not persisted")
        require(sha((ROOT / target_path).read_bytes()) == NEW_FILE_SHA, "Wrong successor file")
        expected_sha = NEW_SHA
    proposal = json.loads((ROOT / target_path).read_bytes())
    row = proposal["proposed_row"]
    require(payload_sha256(row) == proposal["proposed_row_sha256"] == expected_sha, "Wrong full-row target")
    require(tsv((ROOT / table_path).read_bytes()) == [row], "Complete TSV and JSON disagree")
    if revised:
        differences = {key for key in row if row[key] != original["proposed_row"][key]}
        require(differences == {"mapping_justification"} and row["mapping_justification"] == "semapv:MappingReview", "Unexpected successor field change")
        require(proposal["supersedes_row_sha256"] == TARGET_SHA, "Wrong predecessor digest")
    else:
        require(row["mapping_justification"] == "semapv:ManualMappingCuration", "Wrong original method")
    # Check the semantic boundaries again for this row, including all empty fields.
    require(row["subject_id"] == "MIM:0000376" and row["object_id"] == "kgmicrobe.compound:ardacin_b", "Different pair")
    require(row["subject_label"] == row["object_label"] == "Ardacin B", "Component B boundary changed")
    require(row["predicate_id"] == "skos:exactMatch" and row["object_source"] == "kgm:compound", "Registry scope changed")
    require(row["mapping_date"] == "2026-12-09" and all(row[k] == "" for k in ("confidence", "other", "validation_method")), "Metadata payload changed")
    require(row["source"] == trace["full_row"]["source"] and row["comment"] == trace["full_row"]["comment"], "Provenance assertion changed")
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    slug = "ardacin-mapping-review-skeptic" if revised else "ardacin-original-method-withhold"
    review_id = now.replace("-", "").replace(":", "") + "-" + slug
    target = [{"target_id": "registry-row", "kind": "snapshot_row", "path": target_path, "selector": "proposed_row",
               "label": "Ardacin B complete registry identity row",
               "semantic_digest": {"algorithm": "sha256", "sha256": expected_sha, "description": "Native payload_sha256 over all 13 proposed_row string fields."},
               "owner_paths": [{"repository": "CultureBotAI/MediaIngredientMech", "path": OWNER, "role": "Maintained permanent material owner"}]}]
    inputs = [target_path, table_path, f"{PROPOSAL_DIR}/proposal.json", OWNER, f"{OUT}/evidence.json", f"{OUT}/method-authority.json",
              f"{OUT}/owner-strict.tsv", FIRST, str(Path(FIRST).with_suffix(".md")), "MAPPING_SEMANTICS.md",
              "data/ids/mim_id_registry.tsv", "data/ids/mim_id_lifecycle.tsv", "src/mediaingredientmech/sssom_grading.py",
              "scripts/adhoc/save_ardacin_method_successor.py", "scripts/adhoc/capture_ardacin_method_authority.py",
              "scripts/record_review.py", "schema/record_review.yaml", "docs/record-review-profile.md", "conf/record_review.yaml"]
    if revised:
        held = json.loads((ROOT / OUT / "original-hold-saved.json").read_bytes())
        inputs += [held["review"], str(Path(held["review"]).with_suffix(".md"))]
    captured = record_review.inspect_source(ROOT, target, sorted(set(inputs)))
    pins = {p["path"]: p["sha256"] for p in captured["source"]["inputs"]}

    def ev(eid, path, kind, support, summary):
        return {"evidence_id": eid, "reference": path, "kind": kind, "support": support, "summary": summary,
                "accessed_at": now, "snapshot_sha256": pins[path]}

    field_text = {
        "subject_id": "MIM:0000376 identifies the single active maintained Ardacin B owner; the original mint and lifecycle evidence were reopened.",
        "subject_label": "Ardacin B retains the specific B component in the original import and permanent record.",
        "predicate_id": "skos:exactMatch is supported at the declared local named-material scope. It does not assert exact identity to a generic complex or to a parent class.",
        "object_id": "kgmicrobe.compound:ardacin_b is the exact independently originating KG declaration and the exact imported/retained MIM identifier.",
        "object_label": "Ardacin B preserves the original declared ardacin B designation, with only initial capitalization differing.",
        "object_source": "kgm:compound is the local registry source used for this preserved compound handle.",
        "mapping_justification": ("semapv:MappingReview accurately describes independently determining whether this already-specified pair is valid. The task started from the held row and exact pair; no alternative ontology object was selected. SEMAPV defines review of an otherwise-determined candidate, and SSSOM permits this as an independent justification. The illustrative human example is not a human-only term definition."
                                  if revised else "WITHHOLD: semapv:ManualMappingCuration has a human-performed definition in SEMAPV. The new candidate and its current judgments are agent-authored, with no documented human mapping judgment. Broader SSSOM narrative wording and a repository grading convention cannot establish that provenance. My first review's contrary statement was incorrect."),
        "source": "Both exact commit locators and their original bytes were reopened. They substantiate the local declaration and explicit import; the proposal separately pins the unchanged permanent owner.",
        "mapping_date": "2026-12-09 records the present re-evaluation, without asserting that the original declaration or import occurred then.",
        "confidence": "Empty, so no calibrated probability is asserted or inherited.",
        "comment": "The narrow declaration/import/retention chain is supported by original evidence. It does not certify unrelated owner or source annotations.",
        "other": "Empty; no synonym or additional identity payload is introduced.",
        "validation_method": "Empty; no historical validation stamp is inherited. The new review remains separately attributed.",
    }
    require(set(field_text) == set(row) and len(field_text) == 13, "Not all fields assessed")
    identity = "The producer's declaration predates MIM's explicit import of the same named B-component handle. The unique permanent owner retains that exact identifier. This is an evidenced same-material registry lineage, not a label-only or generic-parent inference. These original bytes were rechecked in this assessment; no prior scientific vote determines the conclusion."
    method = field_text["mapping_justification"]
    decision = "SUPPORT" if revised else "WITHHOLD"
    review = {
        "schema_version": "1.0.0", "review_id": review_id, "kind": "record", "repository": "CultureBotAI/MediaIngredientMech",
        "title": "Independent Ardacin B MappingReview successor assessment" if revised else "Correction: withhold the original Ardacin B row's mapping method",
        "started_at": now, "finished_at": now,
        "reviewer": {"identity": "Codex independent skeptical material-identity reviewer", "kind": "agent", "model": "GPT-Rosalind",
                     "independence": "independent", "independence_basis": "Did not author either candidate. Independently read original material and method authorities. This is the same skeptic correcting an earlier own method assessment, not an additional independent reviewer; no primary or historical vote is used as evidence of correctness."},
        "skill": ".claude/skills/review-sssom-output/SKILL.md", "completion": "completed",
        "verdict": "pass_with_limitations" if revised else "needs_curation",
        "native_verdict": f"{decision} complete proposed row {expected_sha}; SUPPORT named-material registry identity only",
        "scientific_review": True,
        "summary": ("SUPPORT the independently inspected complete MappingReview successor. The retained chemical/material identity chain is supported, and its revised method accurately records review of the specified existing pair. The old candidate and historical release holds remain withheld."
                    if revised else "WITHHOLD the complete original row because its human-performed mapping-method provenance is not established. The named-material registry identity remains supported. This append-only correction retracts my first full-row SUPPORT and its incorrect claim that ManualMappingCuration does not imply human-only provenance; the first pair remains immutable."),
        "source": captured["source"], "targets": captured["targets"],
        "scope": {"description": "Full 13-field candidate, including exact material identity and method provenance.",
                  "selection": f"{target_path}#proposed_row; {expected_sha}" + (f"; original candidate commit {NEW_COMMIT}" if revised else ""),
                  "coverage": "full", "population_size": 1, "reviewed_target_ids": ["registry-row"],
                  "exclusions": [{"target": "Historical release decisions and old candidate admissions", "reason": "Preserved. A new judgment does not enroll or publish a row."},
                                 {"target": "Parent, structure, purity, roles, organisms, occurrences, preparations and conditions", "reason": "Outside the local material-identity assertion and its row provenance."}]},
        "checks": [{"check_id": "original-material-and-method-recheck", "name": "Original immutable evidence and full-row recheck", "status": "passed", "required": True,
                    "summary": "Reopened every recorded original Git blob, checked original authority bytes, exact candidate TSV/JSON and full-row digest, unchanged owner and empty ancillary fields.",
                    "command": f"PYTHONPATH=src:. python scripts/adhoc/save_ardacin_method_successor.py --decision {args.decision} --kg <pinned KG checkout>",
                    "exit_code": 0, "target_ids": ["registry-row"], "evidence_ids": ["candidate", "identity", "method", "owner"]},
                   {"check_id": "release-admission", "name": "Release admission", "status": "not_applicable", "required": False,
                    "summary": "No release enrollment, graph write or source binding.", "target_ids": ["registry-row"]}],
        "evidence": [ev("candidate", target_path, "record_content", "supports", "Complete native target, not a digest-only record; all 13 fields are explicitly assessed."),
                     ev("identity", f"{OUT}/evidence.json", "primary_source", "supports", "Independent original KG declarations and MIM import/current owner with exact file digests; scientific votes are not identity evidence."),
                     ev("method", f"{OUT}/method-authority.json", "authority", "supports" if revised else "refutes", "Pinned original SEMAPV and SSSOM definitions distinguish human-performed manual curation from reviewing an existing specified mapping. The conflicting broader narrative wording is explicitly retained."),
                     ev("owner", OWNER, "record_content", "supports", "The frozen permanent owner still carries the same specific name and local identifier."),
                     ev("earlier-error", FIRST, "prior_review", "context_only", "Retained erroneous first full-row SUPPORT; used only to identify this review correction, never to establish scientific identity or method correctness."),
                     ev("repository-convention", "src/mediaingredientmech/sssom_grading.py", "record_content", "context_only", "The writer maps nonlexical judgment grades to ManualMappingCuration; this implementation convention does not prove a human performed the new mapping review.")],
        "assessments": [
            {"assessment_id": "material-identity", "area": "identity", "topic": "Declared local named-material identity", "outcome": "supported", "summary": identity,
             "target_ids": ["registry-row"], "evidence_ids": ["candidate", "identity", "owner"]},
            {"assessment_id": "disposition", "area": "provenance", "topic": "Complete-row disposition including method", "outcome": "supported" if revised else "concern",
             "summary": f"{decision} the complete exact candidate. {method}", "target_ids": ["registry-row"],
             "evidence_ids": ["candidate", "identity", "method", "owner"],
             "dimensions": [{"name": "candidate_disposition", "value": decision, "definition": "Applies to this complete 13-field digest only; no release permission is implied.", "evidence_ids": ["candidate", "method"]},
                            {"name": "predicate_semantics", "value": "skos", "definition": "Same named material at the preserved B-component/local-registry scope.", "evidence_ids": ["identity", "candidate"]}]},
            {"assessment_id": "all-fields", "area": "provenance", "topic": "Individual assessment of all 13 fields", "outcome": "supported" if revised else "concern",
             "summary": "All identifiers, labels, predicate, method, provenance, date, confidence, comment and empty ancillary fields were reassessed for the selected bytes.",
             "details": "\n".join(f"{k}: {v}" for k, v in field_text.items()), "target_ids": ["registry-row"], "evidence_ids": ["candidate", "identity", "method", "owner"]}],
        "findings": [], "actions": [],
        "related_reviews": [{"repository": "CultureBotAI/MediaIngredientMech", "review_id": "20261209T221913Z-ardacin-registry-skeptic",
                             "relationship": "Corrects the earlier complete-row method judgment; original pair is retained. Chemical identity rests on independently reopened originals."}],
        "limitations": ["This is the same independent skeptic, not a second reviewer independent of the first skeptic pair.",
                        "Only the named local material identity and complete row metadata are assessed; unrelated chemical-parent or source claims are not recertified.",
                        "Method choice describes the actual specified-pair review. It does not assert human curation, a calibrated confidence, or selection of the best ontology target among alternatives.",
                        "Original candidate, first review and historical release holds remain unchanged. No release or source admission is performed."],
        "links": [ISSUE, "https://github.com/CultureBotAI/MediaIngredientMech/pull/1949", "https://github.com/CultureBotAI/MediaIngredientMech/pull/1951"],
        "tags": ["ardacin-b", "independent-skeptic", "mapping-method", "material-only", "append-only-correction"]}
    if not revised:
        review["findings"] = [{"finding_id": "human-method-not-established", "issue_key": "ardacin-manual-method-1954", "category": "provenance",
                               "severity": "major", "status": "open", "certainty": "confirmed", "title": "Original candidate overstates human mapping-method provenance",
                               "description": "ManualMappingCuration has a human-performed term definition, while this new assertion is agent-authored. My initial review incorrectly discounted that definition. The material identity itself is still supported.",
                               "target_ids": ["registry-row"], "field_paths": ["proposed_row.mapping_justification"], "evidence_ids": ["method", "candidate", "earlier-error"],
                               "ownership_note": "The candidate author owns new method metadata; this skeptic owns correcting the first review. Historical rows and immutable pairs are preserved.", "external_issues": [ISSUE]}]
        review["actions"] = [{"action_id": "review-honest-method-successor", "description": "Retain this exact full-row hold and independently assess any separately authored method successor.",
                              "finding_ids": ["human-method-not-established"], "target_ids": ["registry-row"], "ownership_note": "Candidate author and independent reviewer; no release mutation here.",
                              "acceptance_checks": ["Select a method whose definition matches the actual agent process.", "Give the successor its own complete-row digest and independent full-row assessments.", "Retain the original candidate, first pair and historical release holds."]}]
    else:
        review["related_reviews"].append({"repository": "CultureBotAI/MediaIngredientMech", "review_id": held["review_id"],
                                          "relationship": "Assesses a different full-row successor digest; does not close or override the original-row method hold."})
    record_review.validate_review(review, ROOT / "schema/record_review.yaml")
    write(ROOT / ".temp" / f"{slug}-authored.json", review)
    saved = record_review.save_review(ROOT, review, ROOT / "schema/record_review.yaml")
    receipt = {"review": str(saved.relative_to(ROOT)), "review_id": review_id, "target_sha256": expected_sha,
               "yaml_sha256": sha(saved.read_bytes()), "markdown_sha256": sha(saved.with_suffix(".md").read_bytes()), "decision": decision}
    write(ROOT / OUT / ("mapping-review-saved.json" if revised else "original-hold-saved.json"), receipt)
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--decision", choices=("original-hold", "mapping-review"), required=True)
    parser.add_argument("--kg", type=Path, required=True)
    main(parser.parse_args())
