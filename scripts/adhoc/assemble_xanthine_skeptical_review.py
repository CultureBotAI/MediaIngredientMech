#!/usr/bin/env python3
"""Assemble the independent Xanthine skeptical review for MIM #1903/#1922.

2026-12-09. Inputs: retained native inspection and trace JSON. Output: staged
native YAML; the scientific assessment is explicitly authored below. No corpus,
release ledger, prior review or enrollment state is changed.
"""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports/xanthine_skeptic_20261209"
STAGE = ROOT / ".temp/xanthine-skeptic"
STAGE.mkdir(parents=True, exist_ok=True)
inspection = json.loads((REPORT / "input-inspection.json").read_text())
trace = json.loads((REPORT / "trace.json").read_text())
now = datetime.now(timezone.utc).replace(microsecond=0)
stamp = now.isoformat().replace("+00:00", "Z")
review = yaml.safe_load("""
schema_version: 1.0.0
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Independent skeptical full-row review of the historical Xanthine JSON proposal
started_at: '2026-12-09T19:22:34Z'
reviewer:
  identity: Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic, Xanthine assignment
  kind: agent
  model: GPT-Rosalind (runtime-declared identity); user-requested xhigh reasoning; deployment SKU not exposed
  independence: independent
  independence_basis: >-
    This distinct reviewer read the immutable proposal, complete owner, original
    generator and SSSOM inputs, chemical ontology records, and KG code at 5adb47dc8.
    No full-row Xanthine primary review was read, nor was its result requested.
    The source-cited issue 1258 was read solely for historical method provenance;
    its summary of an older review was not used as an independent scientific verdict.
    The older chemical-scope decision was tested against ontology and consumer scope evidence.
skill: lbnl-mech-record-review with the native audit-only curate-yaml-record and structured record-review contract
completion: completed
verdict: needs_curation
native_verdict: WITHHOLD
scientific_review: true
summary: >-
  WITHHOLD the exact full historical row 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991
  at 8f57323607c98b8b5dc6b2e16cf5657e93489d80. The chemical comment, bounded
  9H ingredient representation, manual method, provenance and ontology-attested
  aliases are supported within their declared scope. The retained confidence 0.9
  is a method-category default whose numerical correctness-confidence meaning is
  not supported by the inspected evidence. This is one major finding, recorded
  in issue 1922. It is not a ruling against deterministic estimators in general,
  a demand for empirical calibration, or permission to select a new tautomer.
scope:
  description: One complete historical SSSOM proposal and its maintained owner, limited to chemical identity, claim semantics, provenance and aliases.
  selection: Exact proposal JSON at 8f57323607c98b8b5dc6b2e16cf5657e93489d80, $.proposed_row, MIM:0002647 skos:exactMatch CHEBI:17712, with physical TSV equality and complete row digest.
  coverage: full
  population_size: 2
  reviewed_target_ids: [xanthine-full-row, xanthine-owner]
  exclusions:
  - target: Organism or cultivation claims and recipe occurrences
    reason: Only chemical identity and metadata scope were requested.
  - target: Full-row Xanthine primary reviews
    reason: Excluded to preserve independent judgment.
  - target: Release, promotion, automatic enrollment, source binding and corpus corrections
    reason: This review records a historical scientific observation and proposed follow-up only.
checks: []
evidence: []
assessments:
- assessment_id: bounded-chemical-identity
  area: identity
  topic: Retained 9H representation versus generic xanthine and physical tautomer identity
  outcome: supported
  summary: >-
    The exact owner and aggregate agree and the permanent registry identifies
    MIM:0002647 as Xanthine. The declared owner representation is CHEBI:17712,
    whose label is 9H-xanthine. ChEBI distinguishes CHEBI:48517 7H-xanthine and
    the generic parent CHEBI:15318. Both tautomers have CAS 69-89-6 and the same
    standard InChI. Those shared values do not independently identify a supplied
    tautomer. The reviewed exact predicate is supportable for this explicitly
    retained representation, with the new comment's scope limits. It does not
    assert generic-parent equivalence, physical purity or 9H specificity for an
    unqualified source occurrence. The source-labelled PubChem lookup survives
    as historical provenance and is not treated as a unique current CAS selector.
  target_ids: [xanthine-full-row, xanthine-owner]
  evidence_ids: [owner, ontology, live-chebi, semantics, consumer]
  dimensions:
  - name: predicate_semantics
    value: skos
    definition: Exact agreement of the explicit MIM ingredient representation with the 9H ontology concept, preserving the distinct generic parent and 7H tautomer.
    evidence_ids: [owner, ontology, semantics, consumer]
  - name: chemical_triage_status
    value: TAUTOMERS_SHARE_CAS_AND_STANDARD_INCHI
    definition: Equal standardized identifiers do not supply evidence of tautomer-specific material identity.
    evidence_ids: [ontology, live-chebi]
- assessment_id: alias-scope
  area: representation
  topic: All seven other tokens and the generic preferred label
  outcome: supported
  summary: >-
    Every other token is present as a CHEBI:17712 name or CAS annotation:
    2,6-dihydroxypurine; 2,6-dioxo-1,2,3,6-tetrahydropurine;
    3,9-dihydro-1H-purine-2,6-dione; 9H-purine-2,6-(1H,3H)-dione;
    Xan; purine-2(3H),6(1H)-dione; CAS:69-89-6. They are supported as inherited
    nomenclature/registry annotations, not proof that each string uniquely
    identifies a physical 9H tautomer. MIM's contract makes uppercase CAS a
    display synonym rather than a CURIE. Inspected KG 5adb47dc8 code consumes
    other as synonyms, but its explicit scope table routes bare Xanthine to
    CHEBI:15318 and 9H-xanthine to CHEBI:17712, and documents the CAS route as
    a retained ingredient representation without purity or parent identity.
    No separate alias defect was established in this bounded review. Using
    these names without those limits would be a different unsupported claim.
  target_ids: [xanthine-full-row, xanthine-owner]
  evidence_ids: [candidate, ontology, live-chebi, semantics, consumer]
- assessment_id: field-provenance
  area: provenance
  topic: Exact payload, actual owner, six source tokens, method and date
  outcome: supported
  summary: >-
    JSON and physical TSV agree across all 13 fields and reproduce the selected
    digest. The original generated row differs only in comment. The four MIM
    credits reproduce the owner's PubChem history, chemical-scope decision,
    issue-1258 method proposal and latest stable_id_adoption actor. The two KG
    credits reproduce the original object-ID source union: the earlier b02a9244
    MIM import and native ChEBI enrichment. The original CI package and later
    withheld archive were independently hash-checked. The MIM import credit is
    dependent feedback provenance, not an independent chemical confirmation.
    ManualMappingCuration describes contextual agent curation and does not
    claim human approval. The 2026-11-10 date is the latest owner history date
    from stable-ID adoption, not a new experimental observation. Empty
    validation_method carries no renewed validation stamp.
  target_ids: [xanthine-full-row, xanthine-owner]
  evidence_ids: [candidate, owner, producer, kg-input, packages, issue1258]
- assessment_id: literal-confidence
  area: evidence
  topic: Scientific meaning of the retained SSSOM confidence 0.9
  outcome: concern
  summary: >-
    The retained 0.9 is schema-valid and mechanically reproducible, but the
    published SSSOM definition concerns confidence or probability that the
    mapping is correct. Here the inspected producer assigns 0.9 whenever the
    quality is outside EXACT_QUALITIES, including MANUAL_CURATION. The owner
    and original source packet contain no mapping-specific numerical judgment
    or scoring rationale tying this grade to correctness. I therefore cannot
    support this value as part of the complete scientific assertion. Merely
    calling it a deterministic grade would reinterpret the published slot.
    SSSOM does not require empirical calibration; the finding is the missing
    defensible correctness-confidence interpretation for this particular row.
    The older 0.8 is not endorsed or proposed as a substitute.
  target_ids: [xanthine-full-row]
  evidence_ids: [candidate, owner, producer, confidence-schema, packages]
findings:
- finding_id: XANTHINE-CONFIDENCE-001
  issue_key: xanthine-historical-confidence-unsupported-20261209
  category: evidence
  severity: major
  status: open
  certainty: confirmed
  title: Full historical row retains a numerical confidence unsupported as correctness confidence
  description: >-
    Confidence 0.9 comes from a blanket method-category default. That proves
    generation provenance, but the reviewed evidence does not support its
    numerical interpretation as confidence in this mapping's correctness.
    The proposed chemical comment does not alter this field. This prevents
    SUPPORT of the exact full row while leaving the separately assessed
    bounded chemistry, aliases and provenance intact.
  target_ids: [xanthine-full-row]
  field_paths: [proposed_row.confidence]
  evidence_ids: [candidate, producer, confidence-schema, owner]
  rule_id: SSSOM confidence semantics; native full-row scientific support
  native_severity: P2
  normalization_reason: Major because a complete-row scientific decision would otherwise endorse an unsupported numerical claim.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json
    role: Immutable proposal to preserve; any changed assertion needs a new proposal
  - repository: CultureBotAI/culturebotai-claw
    path: scripts/build_mim_ingredient_sssom.py
    role: Historical producer of the method-category default; no global code change authorized by this review
  external_issues: [https://github.com/CultureBotAI/MediaIngredientMech/issues/1922]
actions:
- action_id: distinct-confidence-disposition
  description: Preserve this historical candidate. Supply a defensible scoring interpretation or prepare a distinct candidate with optional confidence unasserted, then obtain fresh full-row review.
  finding_ids: [XANTHINE-CONFIDENCE-001]
  target_ids: [xanthine-full-row]
  ownership_note: A new separately scoped proposal belongs in MediaIngredientMech; changing a generated historical row in place would erase the reviewed assertion.
  acceptance_checks:
  - Preserve the original JSON, TSV, row digest, original producer and this review.
  - Recompute and pin all 13 candidate fields, the physical TSV and the unchanged or explicitly changed maintained owner.
  - Establish an explicit interpretation of any retained score under SSSOM semantics, or leave the optional field unasserted without substituting an unexplained number.
  - Obtain independent full-row reviews without automatic enrollment, release or promotion.
limitations:
- This review addresses chemical identity and identifier metadata, not organism behavior, recipes, supplied material characterization or tautomer purity.
- The original PubChem response underlying the April import was not reacquired. Its literal source credit is verified against the owner history; no claim of unique CAS-to-tautomer resolution is accepted from that credit.
- Local ChEBI graph files are independently hashed corroboration, not claimed as original generator inputs. Live ChEBI pages are current corroboration and expose equal standard InChI for the two tautomers.
- KG consumer behavior was inspected in pinned source and policy tables, not exercised by a new whole-dataset build. The assertion is confined to those code paths and declared scope rules.
- A score of 0.9 is not proven numerically false. It is unsupported by this bounded evidence packet as a scientific correctness-confidence claim. Deterministic and subjective estimates are not rejected in principle.
- No corpus mutation, source binding, production validation, release vote, promotion or automatic enrollment occurred. No full-row primary Xanthine review was used.
notes:
- All scientific conclusions were independently reached from the named evidence. The reference to an older review in source issue 1258 was read as historical provenance only.
- No CAS Common Chemistry or licensed publisher content was copied, and no paid research was invoked.
tags: [chemical-identity, xanthine, tautomer-scope, independent-skeptic, confidence, withhold]
""")
review.update(review_id=now.strftime("%Y%m%dT%H%M%SZ") + "-skeptical-xanthine-full-row",
              finished_at=stamp, source=inspection["source"], targets=inspection["targets"])
review["source"]["state"] = "git_commit"

def evidence(identifier, kind, reference, summary, digest=None):
    item = dict(evidence_id=identifier, kind=kind, reference=reference,
                accessed_at=stamp, support="supports", summary=summary)
    if digest:
        item["snapshot_sha256"] = digest
    review["evidence"].append(item)

evidence("candidate", "record_content", "reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json#proposed_row", "All 13 fields compared with physical TSV SHA256 " + trace["tsv_sha256"] + "; canonical row SHA256 " + trace["row_sha256"], trace["proposal_sha256"])
evidence("owner", "record_content", "data/ingredients/mapped/Xanthine.yaml", "Entire owner read; aggregate entry equal, registry active. Manual contextual representation, explicit caveats and complete history inspected.", trace["owner_sha256"])
evidence("ontology", "database", "KG-Microbe/data/transformed/ontologies/chebi_nodes.tsv and chebi_edges.tsv", "Selected 9H, 7H and generic nodes, seven alias annotations, both subclass edges and tautomer relation inspected. Nodes SHA256 " + trace["nodes_sha256"] + "; edges SHA256 " + trace["edges_sha256"], trace["nodes_sha256"])
evidence("live-chebi", "database", "https://www.ebi.ac.uk/chebi/CHEBI:17712 ; https://www.ebi.ac.uk/chebi/CHEBI:48517 ; https://www.ebi.ac.uk/chebi/CHEBI:15318", "Authoritative pages agree on labels, generic parent, tautomer relationship, shared CAS and standard InChI. No uniqueness or purity inference follows.")
evidence("semantics", "authority", "MAPPING_SEMANTICS.md sections 0, 1 and CAS synonym contract", "Method, scoped predicate and display-synonym meanings were assessed independently.", next(x["sha256"] for x in review["source"]["inputs"] if x["path"] == "MAPPING_SEMANTICS.md"))
evidence("producer", "record_content", "CultureBotAI/culturebotai-claw scripts/build_mim_ingredient_sssom.py", "Original producer verified against its physical manifest. Source union, date, manual method, own-identifier exact predicate, other and confidence default inspected. The confidence expression is " + trace["confidence_generator_expression"] + ". Source-index SHA256 " + trace["source_index_sha256"], trace["producer_sha256"])
evidence("kg-input", "record_content", "Original KG unified SSSOM consumed by the historical generator", "All CHEBI:17712 object rows read. Their object-wise source union exactly reconstructs the two KG credits in the candidate.", trace["kg_input_sha256"])
evidence("packages", "record_content", "Original CI artifact 13355994910 of run 41900248437; later paired mim-reviewed-sssom.tar.gz", "Original manifest b02a9244 and all three file hashes verified. Legacy Xanthine row equals the numeric-subject original row except subject_id. Original confidence was 0.8. Later archive SHA256 " + trace["archive_sha256"] + " withholds row " + trace["withheld_row_sha256"], trace["historical_manifest_sha256"])
evidence("issue1258", "record_content", "https://github.com/CultureBotAI/MediaIngredientMech/issues/1258", "The cited issue documents the shared-CAS method defect, retained representation and no purity claim. It substantiates the historical method-proposal credit, not a fresh full-row approval.")
evidence("consumer", "record_content", "KG 5adb47dc8cd1f711c1c25d43c77affe19e4fe024: ingredient_identity.py, chemical_mapping_utils.py, consolidate_chemical_mappings.py and ingredient_name_scopes.tsv", "Pinned code and tables preserve explicit generic/9H routes and consume other as aliases. Exact hashes: " + json.dumps(trace["consumer_code_sha256"], sort_keys=True), trace["consumer_code_sha256"]["mappings/ingredient_name_scopes.tsv"])
evidence("confidence-schema", "authority", "https://mapping-commons.github.io/sssom/1.0/confidence/ and installed sssom_schema/schema/sssom_schema.yaml", "Both inspected definitions describe a value for confidence/probability that the match is correct. No empirical-calibration requirement is inferred. The field is optional.", trace["sssom_schema_sha256"])
evidence("trace", "validation", "reports/xanthine_skeptic_20261209/trace.json", "Independent mechanical trace passed and persisted the full row, source and alias checks, consumer hashes and the literal score definition. This is not a scientific approval.", hashlib.sha256((REPORT / "trace.json").read_bytes()).hexdigest())
review["checks"] = [
    dict(check_id="native-inspection", name="Native historical input inspection", status="passed", required=True, summary="Exact owner, proposal JSON, physical TSV and context hashes captured.", target_ids=["xanthine-full-row", "xanthine-owner"], command="python scripts/record_review.py inspect --targets .temp/xanthine-skeptic/targets.yaml with recorded context inputs", exit_code=0, evidence_ids=["candidate", "owner"]),
    dict(check_id="independent-trace", name="Independent 13-field and original-source trace", status="passed", required=True, summary="All mechanical identities and artifact pins verified; the numerical-confidence concern is a scientific finding, not a failed trace.", target_ids=["xanthine-full-row", "xanthine-owner"], command="python scripts/adhoc/trace_xanthine_skeptical_row.py with original evidence paths recorded in records/xanthine-skeptic-2026-12-09.md", exit_code=0, evidence_ids=["trace"]),
    dict(check_id="strict-owner", name="Native strict owner validation", status="passed", required=True, summary="One selected owner, zero ERROR rows.", target_ids=["xanthine-owner"], command="python scripts/validate_strict.py data/ingredients/mapped/Xanthine.yaml --out .temp/xanthine-skeptic/strict.tsv", exit_code=0, evidence_ids=["owner"]),
    dict(check_id="ontology-and-consumer", name="Direct chemical ontology and pinned consumer inspection", status="passed", required=True, summary="Three concepts, tautomer and subclass relations, seven annotations and generic/specific policy routes examined.", target_ids=["xanthine-full-row", "xanthine-owner"], evidence_ids=["ontology", "live-chebi", "consumer"]),
]
review["assessments"][2]["details"] = "Exact full row: " + json.dumps(trace["full_row"], sort_keys=True, ensure_ascii=False)
review = json.loads(json.dumps(review))
(STAGE / "completed-review.yaml").write_text(yaml.safe_dump(review, sort_keys=False, allow_unicode=True))
print(review["review_id"])
