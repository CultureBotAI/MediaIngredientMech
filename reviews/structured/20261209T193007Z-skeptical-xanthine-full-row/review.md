# Independent skeptical full-row review of the historical Xanthine JSON proposal

- Review: 20261209T193007Z-skeptical-xanthine-full-row
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T19:22:34Z
- Finished UTC: 2026-12-09T19:30:07Z
- Reviewer: Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic, Xanthine assignment (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

WITHHOLD the exact full historical row 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991 at 8f57323607c98b8b5dc6b2e16cf5657e93489d80. The chemical comment, bounded 9H ingredient representation, manual method, provenance and ontology-attested aliases are supported within their declared scope. The retained confidence 0.9 is a method-category default whose numerical correctness-confidence meaning is not supported by the inspected evidence. This is one major finding, recorded in issue 1922. It is not a ruling against deterministic estimators in general, a demand for empirical calibration, or permission to select a new tautomer.

## Scope And Provenance

One complete historical SSSOM proposal and its maintained owner, limited to chemical identity, claim semantics, provenance and aliases.

Selection: Exact proposal JSON at 8f57323607c98b8b5dc6b2e16cf5657e93489d80, $.proposed_row, MIM:0002647 skos:exactMatch CHEBI:17712, with physical TSV equality and complete row digest.
Coverage: full; 2 reviewed / 2 in the declared population.
Source: git_commit at Git base 8f57323607c98b8b5dc6b2e16cf5657e93489d80.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| xanthine-full-row | reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json # $.proposed_row; subject_id=MIM:0002647; predicate_id=skos:exactMatch; object_id=CHEBI:17712 | snapshot_row | Exact 13-field historical Xanthine JSON proposal |
| xanthine-owner | data/ingredients/mapped/Xanthine.yaml # mim_id=MIM:0002647 | maintained | Chemical identity and provenance of the Xanthine owner |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Native historical input inspection | passed | True | xanthine-full-row, xanthine-owner | Exact owner, proposal JSON, physical TSV and context hashes captured. |
| Independent 13-field and original-source trace | passed | True | xanthine-full-row, xanthine-owner | All mechanical identities and artifact pins verified; the numerical-confidence concern is a scientific finding, not a failed trace. |
| Native strict owner validation | passed | True | xanthine-owner | One selected owner, zero ERROR rows. |
| Direct chemical ontology and pinned consumer inspection | passed | True | xanthine-full-row, xanthine-owner | Three concepts, tautomer and subclass relations, seven annotations and generic/specific policy routes examined. |

## Scientific And Domain Assessments

### Retained 9H representation versus generic xanthine and physical tautomer identity

identity: supported. Targets: xanthine-full-row, xanthine-owner.

The exact owner and aggregate agree and the permanent registry identifies MIM:0002647 as Xanthine. The declared owner representation is CHEBI:17712, whose label is 9H-xanthine. ChEBI distinguishes CHEBI:48517 7H-xanthine and the generic parent CHEBI:15318. Both tautomers have CAS 69-89-6 and the same standard InChI. Those shared values do not independently identify a supplied tautomer. The reviewed exact predicate is supportable for this explicitly retained representation, with the new comment's scope limits. It does not assert generic-parent equivalence, physical purity or 9H specificity for an unqualified source occurrence. The source-labelled PubChem lookup survives as historical provenance and is not treated as a unique current CAS selector.

### All seven other tokens and the generic preferred label

representation: supported. Targets: xanthine-full-row, xanthine-owner.

Every other token is present as a CHEBI:17712 name or CAS annotation: 2,6-dihydroxypurine; 2,6-dioxo-1,2,3,6-tetrahydropurine; 3,9-dihydro-1H-purine-2,6-dione; 9H-purine-2,6-(1H,3H)-dione; Xan; purine-2(3H),6(1H)-dione; CAS:69-89-6. They are supported as inherited nomenclature/registry annotations, not proof that each string uniquely identifies a physical 9H tautomer. MIM's contract makes uppercase CAS a display synonym rather than a CURIE. Inspected KG 5adb47dc8 code consumes other as synonyms, but its explicit scope table routes bare Xanthine to CHEBI:15318 and 9H-xanthine to CHEBI:17712, and documents the CAS route as a retained ingredient representation without purity or parent identity. No separate alias defect was established in this bounded review. Using these names without those limits would be a different unsupported claim.

### Exact payload, actual owner, six source tokens, method and date

provenance: supported. Targets: xanthine-full-row, xanthine-owner.

JSON and physical TSV agree across all 13 fields and reproduce the selected digest. The original generated row differs only in comment. The four MIM credits reproduce the owner's PubChem history, chemical-scope decision, issue-1258 method proposal and latest stable_id_adoption actor. The two KG credits reproduce the original object-ID source union: the earlier b02a9244 MIM import and native ChEBI enrichment. The original CI package and later withheld archive were independently hash-checked. The MIM import credit is dependent feedback provenance, not an independent chemical confirmation. ManualMappingCuration describes contextual agent curation and does not claim human approval. The 2026-11-10 date is the latest owner history date from stable-ID adoption, not a new experimental observation. Empty validation_method carries no renewed validation stamp.

Exact full row: {"comment": "This ingredient record uses the 9H-xanthine representation (CHEBI:17712). CAS 69-89-6 and the name xanthine are shared with 7H-xanthine (CHEBI:48517). Unqualified xanthine is represented by the parent CHEBI:15318. The source name, CAS and standard InChI do not establish the tautomer supplied.", "confidence": "0.9", "mapping_date": "2026-11-10", "mapping_justification": "semapv:ManualMappingCuration", "object_id": "CHEBI:17712", "object_label": "9H-xanthine", "object_source": "obo:chebi.owl", "other": "2,6-dihydroxypurine&#124;2,6-dioxo-1,2,3,6-tetrahydropurine&#124;3,9-dihydro-1H-purine-2,6-dione&#124;9H-purine-2,6-(1H,3H)-dione&#124;Xan&#124;purine-2(3H),6(1H)-dione&#124;CAS:69-89-6", "predicate_id": "skos:exactMatch", "source": "MIM:PubChem&#124;MIM:reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md&#124;MIM:https://github.com/CultureBotAI/MediaIngredientMech/issues/1258&#124;MIM:curator=stable_id_adoption&#124;kgm:mediaingredientmech_reviewed[manifest=b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703]&#124;kgm:native_ontology:chebi", "subject_id": "MIM:0002647", "subject_label": "Xanthine", "validation_method": ""}

### Scientific meaning of the retained SSSOM confidence 0.9

evidence: concern. Targets: xanthine-full-row.

The retained 0.9 is schema-valid and mechanically reproducible, but the published SSSOM definition concerns confidence or probability that the mapping is correct. Here the inspected producer assigns 0.9 whenever the quality is outside EXACT_QUALITIES, including MANUAL_CURATION. The owner and original source packet contain no mapping-specific numerical judgment or scoring rationale tying this grade to correctness. I therefore cannot support this value as part of the complete scientific assertion. Merely calling it a deterministic grade would reinterpret the published slot. SSSOM does not require empirical calibration; the finding is the missing defensible correctness-confidence interpretation for this particular row. The older 0.8 is not endorsed or proposed as a substitute.

## Findings

### XANTHINE-CONFIDENCE-001: Full historical row retains a numerical confidence unsupported as correctness confidence

major / open / confirmed; issue key: xanthine-historical-confidence-unsupported-20261209.

Confidence 0.9 comes from a blanket method-category default. That proves generation provenance, but the reviewed evidence does not support its numerical interpretation as confidence in this mapping's correctness. The proposed chemical comment does not alter this field. This prevents SUPPORT of the exact full row while leaving the separately assessed bounded chemistry, aliases and provenance intact.

## Recommended Actions And Acceptance Checks

### distinct-confidence-disposition

Preserve this historical candidate. Supply a defensible scoring interpretation or prepare a distinct candidate with optional confidence unasserted, then obtain fresh full-row review.

- Preserve the original JSON, TSV, row digest, original producer and this review.
- Recompute and pin all 13 candidate fields, the physical TSV and the unchanged or explicitly changed maintained owner.
- Establish an explicit interpretation of any retained score under SSSOM semantics, or leave the optional field unasserted without substituting an unexplained number.
- Obtain independent full-row reviews without automatic enrollment, release or promotion.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| candidate | reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json#proposed_row | supports | All 13 fields compared with physical TSV SHA256 4c6bfb897bb280f963701e986e2c1a4007cdfe82ebe84eaf0b752f7b43f95bd6; canonical row SHA256 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991 |
| owner | data/ingredients/mapped/Xanthine.yaml | supports | Entire owner read; aggregate entry equal, registry active. Manual contextual representation, explicit caveats and complete history inspected. |
| ontology | KG-Microbe/data/transformed/ontologies/chebi_nodes.tsv and chebi_edges.tsv | supports | Selected 9H, 7H and generic nodes, seven alias annotations, both subclass edges and tautomer relation inspected. Nodes SHA256 c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152; edges SHA256 9a74dd1a3d92a5f82fd7361c58d1ba971abde1f8ebb5c8f2ed0c77990544e1e1 |
| live-chebi | https://www.ebi.ac.uk/chebi/CHEBI:17712 ; https://www.ebi.ac.uk/chebi/CHEBI:48517 ; https://www.ebi.ac.uk/chebi/CHEBI:15318 | supports | Authoritative pages agree on labels, generic parent, tautomer relationship, shared CAS and standard InChI. No uniqueness or purity inference follows. |
| semantics | MAPPING_SEMANTICS.md sections 0, 1 and CAS synonym contract | supports | Method, scoped predicate and display-synonym meanings were assessed independently. |
| producer | CultureBotAI/culturebotai-claw scripts/build_mim_ingredient_sssom.py | supports | Original producer verified against its physical manifest. Source union, date, manual method, own-identifier exact predicate, other and confidence default inspected. The confidence expression is "0.99" if quality in EXACT_QUALITIES else "0.9". Source-index SHA256 bdcec27470bf7d9ce52ec969fa6cddd35eec966ac7bd9f30def86fa91c36db24 |
| kg-input | Original KG unified SSSOM consumed by the historical generator | supports | All CHEBI:17712 object rows read. Their object-wise source union exactly reconstructs the two KG credits in the candidate. |
| packages | Original CI artifact 13355994910 of run 41900248437; later paired mim-reviewed-sssom.tar.gz | supports | Original manifest b02a9244 and all three file hashes verified. Legacy Xanthine row equals the numeric-subject original row except subject_id. Original confidence was 0.8. Later archive SHA256 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9 withholds row f411fced45a95702d0d844dc45bb02f766f03284054d634acaf3e1c2ffa71b9e |
| issue1258 | https://github.com/CultureBotAI/MediaIngredientMech/issues/1258 | supports | The cited issue documents the shared-CAS method defect, retained representation and no purity claim. It substantiates the historical method-proposal credit, not a fresh full-row approval. |
| consumer | KG 5adb47dc8cd1f711c1c25d43c77affe19e4fe024: ingredient_identity.py, chemical_mapping_utils.py, consolidate_chemical_mappings.py and ingredient_name_scopes.tsv | supports | Pinned code and tables preserve explicit generic/9H routes and consume other as aliases. Exact hashes: {"kg_microbe/utils/chemical_mapping_utils.py": "3ec59d6123da19eae19e997c63dd455ab25e3bbcc867ddabc82352a5c1a12c19", "kg_microbe/utils/ingredient_identity.py": "c637cc181b68984ddc15014b61acc0c6f7731b47381fb3bb3dc24552bb786c1a", "mappings/ingredient_identity_exclusions.tsv": "adee54d81504734c1c6c164346c3c4db600da6840a7ed3908325ca712a528499", "mappings/ingredient_name_scopes.tsv": "683c5410418f2d33a41985a1d168c8f86e47b7fa2a91ea8c97bc9f029f4d3f8a", "scripts/consolidate_chemical_mappings.py": "d31267afccaf3a12689600775a3b10d42d8828c00264b29fc67aca185273efbb"} |
| confidence-schema | https://mapping-commons.github.io/sssom/1.0/confidence/ and installed sssom_schema/schema/sssom_schema.yaml | supports | Both inspected definitions describe a value for confidence/probability that the match is correct. No empirical-calibration requirement is inferred. The field is optional. |
| trace | reports/xanthine_skeptic_20261209/trace.json | supports | Independent mechanical trace passed and persisted the full row, source and alias checks, consumer hashes and the literal score definition. This is not a scientific approval. |

## Limits And Additional Notes

- This review addresses chemical identity and identifier metadata, not organism behavior, recipes, supplied material characterization or tautomer purity.
- The original PubChem response underlying the April import was not reacquired. Its literal source credit is verified against the owner history; no claim of unique CAS-to-tautomer resolution is accepted from that credit.
- Local ChEBI graph files are independently hashed corroboration, not claimed as original generator inputs. Live ChEBI pages are current corroboration and expose equal standard InChI for the two tautomers.
- KG consumer behavior was inspected in pinned source and policy tables, not exercised by a new whole-dataset build. The assertion is confined to those code paths and declared scope rules.
- A score of 0.9 is not proven numerically false. It is unsupported by this bounded evidence packet as a scientific correctness-confidence claim. Deterministic and subjective estimates are not rejected in principle.
- No corpus mutation, source binding, production validation, release vote, promotion or automatic enrollment occurred. No full-row primary Xanthine review was used.
- All scientific conclusions were independently reached from the named evidence. The reference to an older review in source issue 1258 was read as historical provenance only.
- No CAS Common Chemistry or licensed publisher content was copied, and no paid research was invoked.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Independent skeptical full-row review of the historical Xanthine JSON proposal
started_at: '2026-12-09T19:22:34Z'
reviewer:
  identity: Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic,
    Xanthine assignment
  kind: agent
  model: GPT-Rosalind (runtime-declared identity); user-requested xhigh reasoning;
    deployment SKU not exposed
  independence: independent
  independence_basis: This distinct reviewer read the immutable proposal, complete
    owner, original generator and SSSOM inputs, chemical ontology records, and KG
    code at 5adb47dc8. No full-row Xanthine primary review was read, nor was its result
    requested. The source-cited issue 1258 was read solely for historical method provenance;
    its summary of an older review was not used as an independent scientific verdict.
    The older chemical-scope decision was tested against ontology and consumer scope
    evidence.
skill: lbnl-mech-record-review with the native audit-only curate-yaml-record and structured
  record-review contract
completion: completed
verdict: needs_curation
native_verdict: WITHHOLD
scientific_review: true
summary: WITHHOLD the exact full historical row 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991
  at 8f57323607c98b8b5dc6b2e16cf5657e93489d80. The chemical comment, bounded 9H ingredient
  representation, manual method, provenance and ontology-attested aliases are supported
  within their declared scope. The retained confidence 0.9 is a method-category default
  whose numerical correctness-confidence meaning is not supported by the inspected
  evidence. This is one major finding, recorded in issue 1922. It is not a ruling
  against deterministic estimators in general, a demand for empirical calibration,
  or permission to select a new tautomer.
scope:
  description: One complete historical SSSOM proposal and its maintained owner, limited
    to chemical identity, claim semantics, provenance and aliases.
  selection: Exact proposal JSON at 8f57323607c98b8b5dc6b2e16cf5657e93489d80, $.proposed_row,
    MIM:0002647 skos:exactMatch CHEBI:17712, with physical TSV equality and complete
    row digest.
  coverage: full
  population_size: 2
  reviewed_target_ids:
  - xanthine-full-row
  - xanthine-owner
  exclusions:
  - target: Organism or cultivation claims and recipe occurrences
    reason: Only chemical identity and metadata scope were requested.
  - target: Full-row Xanthine primary reviews
    reason: Excluded to preserve independent judgment.
  - target: Release, promotion, automatic enrollment, source binding and corpus corrections
    reason: This review records a historical scientific observation and proposed follow-up
      only.
checks:
- check_id: native-inspection
  name: Native historical input inspection
  status: passed
  required: true
  summary: Exact owner, proposal JSON, physical TSV and context hashes captured.
  target_ids:
  - xanthine-full-row
  - xanthine-owner
  command: python scripts/record_review.py inspect --targets .temp/xanthine-skeptic/targets.yaml
    with recorded context inputs
  exit_code: 0
  evidence_ids:
  - candidate
  - owner
- check_id: independent-trace
  name: Independent 13-field and original-source trace
  status: passed
  required: true
  summary: All mechanical identities and artifact pins verified; the numerical-confidence
    concern is a scientific finding, not a failed trace.
  target_ids:
  - xanthine-full-row
  - xanthine-owner
  command: python scripts/adhoc/trace_xanthine_skeptical_row.py with original evidence
    paths recorded in records/xanthine-skeptic-2026-12-09.md
  exit_code: 0
  evidence_ids:
  - trace
- check_id: strict-owner
  name: Native strict owner validation
  status: passed
  required: true
  summary: One selected owner, zero ERROR rows.
  target_ids:
  - xanthine-owner
  command: python scripts/validate_strict.py data/ingredients/mapped/Xanthine.yaml
    --out .temp/xanthine-skeptic/strict.tsv
  exit_code: 0
  evidence_ids:
  - owner
- check_id: ontology-and-consumer
  name: Direct chemical ontology and pinned consumer inspection
  status: passed
  required: true
  summary: Three concepts, tautomer and subclass relations, seven annotations and
    generic/specific policy routes examined.
  target_ids:
  - xanthine-full-row
  - xanthine-owner
  evidence_ids:
  - ontology
  - live-chebi
  - consumer
evidence:
- evidence_id: candidate
  kind: record_content
  reference: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json#proposed_row
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: All 13 fields compared with physical TSV SHA256 4c6bfb897bb280f963701e986e2c1a4007cdfe82ebe84eaf0b752f7b43f95bd6;
    canonical row SHA256 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991
  snapshot_sha256: 9bcd0673169f585529047a5e5ee03a35afa176d5012cc7834a4b196c446c3d22
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Xanthine.yaml
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Entire owner read; aggregate entry equal, registry active. Manual contextual
    representation, explicit caveats and complete history inspected.
  snapshot_sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
- evidence_id: ontology
  kind: database
  reference: KG-Microbe/data/transformed/ontologies/chebi_nodes.tsv and chebi_edges.tsv
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Selected 9H, 7H and generic nodes, seven alias annotations, both subclass
    edges and tautomer relation inspected. Nodes SHA256 c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152;
    edges SHA256 9a74dd1a3d92a5f82fd7361c58d1ba971abde1f8ebb5c8f2ed0c77990544e1e1
  snapshot_sha256: c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152
- evidence_id: live-chebi
  kind: database
  reference: https://www.ebi.ac.uk/chebi/CHEBI:17712 ; https://www.ebi.ac.uk/chebi/CHEBI:48517
    ; https://www.ebi.ac.uk/chebi/CHEBI:15318
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Authoritative pages agree on labels, generic parent, tautomer relationship,
    shared CAS and standard InChI. No uniqueness or purity inference follows.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md sections 0, 1 and CAS synonym contract
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Method, scoped predicate and display-synonym meanings were assessed independently.
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
- evidence_id: producer
  kind: record_content
  reference: CultureBotAI/culturebotai-claw scripts/build_mim_ingredient_sssom.py
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Original producer verified against its physical manifest. Source union,
    date, manual method, own-identifier exact predicate, other and confidence default
    inspected. The confidence expression is "0.99" if quality in EXACT_QUALITIES else
    "0.9". Source-index SHA256 bdcec27470bf7d9ce52ec969fa6cddd35eec966ac7bd9f30def86fa91c36db24
  snapshot_sha256: 5ffb658e85089d90fe5108385e755b1722a6a4b23d85266ed7193795bfa545c0
- evidence_id: kg-input
  kind: record_content
  reference: Original KG unified SSSOM consumed by the historical generator
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: All CHEBI:17712 object rows read. Their object-wise source union exactly
    reconstructs the two KG credits in the candidate.
  snapshot_sha256: f1314a41ede9b143c595399ada5178e52306364e69b467810cf71e7cdc4be23d
- evidence_id: packages
  kind: record_content
  reference: Original CI artifact 13355994910 of run 41900248437; later paired mim-reviewed-sssom.tar.gz
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Original manifest b02a9244 and all three file hashes verified. Legacy Xanthine
    row equals the numeric-subject original row except subject_id. Original confidence
    was 0.8. Later archive SHA256 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
    withholds row f411fced45a95702d0d844dc45bb02f766f03284054d634acaf3e1c2ffa71b9e
  snapshot_sha256: b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703
- evidence_id: issue1258
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/issues/1258
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: The cited issue documents the shared-CAS method defect, retained representation
    and no purity claim. It substantiates the historical method-proposal credit, not
    a fresh full-row approval.
- evidence_id: consumer
  kind: record_content
  reference: 'KG 5adb47dc8cd1f711c1c25d43c77affe19e4fe024: ingredient_identity.py,
    chemical_mapping_utils.py, consolidate_chemical_mappings.py and ingredient_name_scopes.tsv'
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: 'Pinned code and tables preserve explicit generic/9H routes and consume
    other as aliases. Exact hashes: {"kg_microbe/utils/chemical_mapping_utils.py":
    "3ec59d6123da19eae19e997c63dd455ab25e3bbcc867ddabc82352a5c1a12c19", "kg_microbe/utils/ingredient_identity.py":
    "c637cc181b68984ddc15014b61acc0c6f7731b47381fb3bb3dc24552bb786c1a", "mappings/ingredient_identity_exclusions.tsv":
    "adee54d81504734c1c6c164346c3c4db600da6840a7ed3908325ca712a528499", "mappings/ingredient_name_scopes.tsv":
    "683c5410418f2d33a41985a1d168c8f86e47b7fa2a91ea8c97bc9f029f4d3f8a", "scripts/consolidate_chemical_mappings.py":
    "d31267afccaf3a12689600775a3b10d42d8828c00264b29fc67aca185273efbb"}'
  snapshot_sha256: 683c5410418f2d33a41985a1d168c8f86e47b7fa2a91ea8c97bc9f029f4d3f8a
- evidence_id: confidence-schema
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/confidence/ and installed
    sssom_schema/schema/sssom_schema.yaml
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Both inspected definitions describe a value for confidence/probability
    that the match is correct. No empirical-calibration requirement is inferred. The
    field is optional.
  snapshot_sha256: dde9bd0aa706715859999685d58634cf26893f499523326f7e28fb3e11252ae1
- evidence_id: trace
  kind: validation
  reference: reports/xanthine_skeptic_20261209/trace.json
  accessed_at: '2026-12-09T19:30:07Z'
  support: supports
  summary: Independent mechanical trace passed and persisted the full row, source
    and alias checks, consumer hashes and the literal score definition. This is not
    a scientific approval.
  snapshot_sha256: 5186d858edfe7e813a332aab978f67f84a079f2cbf9585600abe3737ac2268f2
assessments:
- assessment_id: bounded-chemical-identity
  area: identity
  topic: Retained 9H representation versus generic xanthine and physical tautomer
    identity
  outcome: supported
  summary: The exact owner and aggregate agree and the permanent registry identifies
    MIM:0002647 as Xanthine. The declared owner representation is CHEBI:17712, whose
    label is 9H-xanthine. ChEBI distinguishes CHEBI:48517 7H-xanthine and the generic
    parent CHEBI:15318. Both tautomers have CAS 69-89-6 and the same standard InChI.
    Those shared values do not independently identify a supplied tautomer. The reviewed
    exact predicate is supportable for this explicitly retained representation, with
    the new comment's scope limits. It does not assert generic-parent equivalence,
    physical purity or 9H specificity for an unqualified source occurrence. The source-labelled
    PubChem lookup survives as historical provenance and is not treated as a unique
    current CAS selector.
  target_ids:
  - xanthine-full-row
  - xanthine-owner
  evidence_ids:
  - owner
  - ontology
  - live-chebi
  - semantics
  - consumer
  dimensions:
  - name: predicate_semantics
    value: skos
    definition: Exact agreement of the explicit MIM ingredient representation with
      the 9H ontology concept, preserving the distinct generic parent and 7H tautomer.
    evidence_ids:
    - owner
    - ontology
    - semantics
    - consumer
  - name: chemical_triage_status
    value: TAUTOMERS_SHARE_CAS_AND_STANDARD_INCHI
    definition: Equal standardized identifiers do not supply evidence of tautomer-specific
      material identity.
    evidence_ids:
    - ontology
    - live-chebi
- assessment_id: alias-scope
  area: representation
  topic: All seven other tokens and the generic preferred label
  outcome: supported
  summary: 'Every other token is present as a CHEBI:17712 name or CAS annotation:
    2,6-dihydroxypurine; 2,6-dioxo-1,2,3,6-tetrahydropurine; 3,9-dihydro-1H-purine-2,6-dione;
    9H-purine-2,6-(1H,3H)-dione; Xan; purine-2(3H),6(1H)-dione; CAS:69-89-6. They
    are supported as inherited nomenclature/registry annotations, not proof that each
    string uniquely identifies a physical 9H tautomer. MIM''s contract makes uppercase
    CAS a display synonym rather than a CURIE. Inspected KG 5adb47dc8 code consumes
    other as synonyms, but its explicit scope table routes bare Xanthine to CHEBI:15318
    and 9H-xanthine to CHEBI:17712, and documents the CAS route as a retained ingredient
    representation without purity or parent identity. No separate alias defect was
    established in this bounded review. Using these names without those limits would
    be a different unsupported claim.'
  target_ids:
  - xanthine-full-row
  - xanthine-owner
  evidence_ids:
  - candidate
  - ontology
  - live-chebi
  - semantics
  - consumer
- assessment_id: field-provenance
  area: provenance
  topic: Exact payload, actual owner, six source tokens, method and date
  outcome: supported
  summary: 'JSON and physical TSV agree across all 13 fields and reproduce the selected
    digest. The original generated row differs only in comment. The four MIM credits
    reproduce the owner''s PubChem history, chemical-scope decision, issue-1258 method
    proposal and latest stable_id_adoption actor. The two KG credits reproduce the
    original object-ID source union: the earlier b02a9244 MIM import and native ChEBI
    enrichment. The original CI package and later withheld archive were independently
    hash-checked. The MIM import credit is dependent feedback provenance, not an independent
    chemical confirmation. ManualMappingCuration describes contextual agent curation
    and does not claim human approval. The 2026-11-10 date is the latest owner history
    date from stable-ID adoption, not a new experimental observation. Empty validation_method
    carries no renewed validation stamp.'
  target_ids:
  - xanthine-full-row
  - xanthine-owner
  evidence_ids:
  - candidate
  - owner
  - producer
  - kg-input
  - packages
  - issue1258
  details: 'Exact full row: {"comment": "This ingredient record uses the 9H-xanthine
    representation (CHEBI:17712). CAS 69-89-6 and the name xanthine are shared with
    7H-xanthine (CHEBI:48517). Unqualified xanthine is represented by the parent CHEBI:15318.
    The source name, CAS and standard InChI do not establish the tautomer supplied.",
    "confidence": "0.9", "mapping_date": "2026-11-10", "mapping_justification": "semapv:ManualMappingCuration",
    "object_id": "CHEBI:17712", "object_label": "9H-xanthine", "object_source": "obo:chebi.owl",
    "other": "2,6-dihydroxypurine|2,6-dioxo-1,2,3,6-tetrahydropurine|3,9-dihydro-1H-purine-2,6-dione|9H-purine-2,6-(1H,3H)-dione|Xan|purine-2(3H),6(1H)-dione|CAS:69-89-6",
    "predicate_id": "skos:exactMatch", "source": "MIM:PubChem|MIM:reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md|MIM:https://github.com/CultureBotAI/MediaIngredientMech/issues/1258|MIM:curator=stable_id_adoption|kgm:mediaingredientmech_reviewed[manifest=b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703]|kgm:native_ontology:chebi",
    "subject_id": "MIM:0002647", "subject_label": "Xanthine", "validation_method":
    ""}'
- assessment_id: literal-confidence
  area: evidence
  topic: Scientific meaning of the retained SSSOM confidence 0.9
  outcome: concern
  summary: The retained 0.9 is schema-valid and mechanically reproducible, but the
    published SSSOM definition concerns confidence or probability that the mapping
    is correct. Here the inspected producer assigns 0.9 whenever the quality is outside
    EXACT_QUALITIES, including MANUAL_CURATION. The owner and original source packet
    contain no mapping-specific numerical judgment or scoring rationale tying this
    grade to correctness. I therefore cannot support this value as part of the complete
    scientific assertion. Merely calling it a deterministic grade would reinterpret
    the published slot. SSSOM does not require empirical calibration; the finding
    is the missing defensible correctness-confidence interpretation for this particular
    row. The older 0.8 is not endorsed or proposed as a substitute.
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - candidate
  - owner
  - producer
  - confidence-schema
  - packages
findings:
- finding_id: XANTHINE-CONFIDENCE-001
  issue_key: xanthine-historical-confidence-unsupported-20261209
  category: evidence
  severity: major
  status: open
  certainty: confirmed
  title: Full historical row retains a numerical confidence unsupported as correctness
    confidence
  description: Confidence 0.9 comes from a blanket method-category default. That proves
    generation provenance, but the reviewed evidence does not support its numerical
    interpretation as confidence in this mapping's correctness. The proposed chemical
    comment does not alter this field. This prevents SUPPORT of the exact full row
    while leaving the separately assessed bounded chemistry, aliases and provenance
    intact.
  target_ids:
  - xanthine-full-row
  field_paths:
  - proposed_row.confidence
  evidence_ids:
  - candidate
  - producer
  - confidence-schema
  - owner
  rule_id: SSSOM confidence semantics; native full-row scientific support
  native_severity: P2
  normalization_reason: Major because a complete-row scientific decision would otherwise
    endorse an unsupported numerical claim.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json
    role: Immutable proposal to preserve; any changed assertion needs a new proposal
  - repository: CultureBotAI/culturebotai-claw
    path: scripts/build_mim_ingredient_sssom.py
    role: Historical producer of the method-category default; no global code change
      authorized by this review
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1922
actions:
- action_id: distinct-confidence-disposition
  description: Preserve this historical candidate. Supply a defensible scoring interpretation
    or prepare a distinct candidate with optional confidence unasserted, then obtain
    fresh full-row review.
  finding_ids:
  - XANTHINE-CONFIDENCE-001
  target_ids:
  - xanthine-full-row
  ownership_note: A new separately scoped proposal belongs in MediaIngredientMech;
    changing a generated historical row in place would erase the reviewed assertion.
  acceptance_checks:
  - Preserve the original JSON, TSV, row digest, original producer and this review.
  - Recompute and pin all 13 candidate fields, the physical TSV and the unchanged
    or explicitly changed maintained owner.
  - Establish an explicit interpretation of any retained score under SSSOM semantics,
    or leave the optional field unasserted without substituting an unexplained number.
  - Obtain independent full-row reviews without automatic enrollment, release or promotion.
limitations:
- This review addresses chemical identity and identifier metadata, not organism behavior,
  recipes, supplied material characterization or tautomer purity.
- The original PubChem response underlying the April import was not reacquired. Its
  literal source credit is verified against the owner history; no claim of unique
  CAS-to-tautomer resolution is accepted from that credit.
- Local ChEBI graph files are independently hashed corroboration, not claimed as original
  generator inputs. Live ChEBI pages are current corroboration and expose equal standard
  InChI for the two tautomers.
- KG consumer behavior was inspected in pinned source and policy tables, not exercised
  by a new whole-dataset build. The assertion is confined to those code paths and
  declared scope rules.
- A score of 0.9 is not proven numerically false. It is unsupported by this bounded
  evidence packet as a scientific correctness-confidence claim. Deterministic and
  subjective estimates are not rejected in principle.
- No corpus mutation, source binding, production validation, release vote, promotion
  or automatic enrollment occurred. No full-row primary Xanthine review was used.
notes:
- All scientific conclusions were independently reached from the named evidence. The
  reference to an older review in source issue 1258 was read as historical provenance
  only.
- No CAS Common Chemistry or licensed publisher content was copied, and no paid research
  was invoked.
tags:
- chemical-identity
- xanthine
- tautomer-scope
- independent-skeptic
- confidence
- withhold
review_id: 20261209T193007Z-skeptical-xanthine-full-row
finished_at: '2026-12-09T19:30:07Z'
source:
  git_revision: 8f57323607c98b8b5dc6b2e16cf5657e93489d80
  state: git_commit
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/curated/mapped_ingredients.yaml
    sha256: 8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Xanthine.yaml
    sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
    role: target
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
    sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
    role: context
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json
    sha256: 9bcd0673169f585529047a5e5ee03a35afa176d5012cc7834a4b196c446c3d22
    role: target
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.tsv
    sha256: 4c6bfb897bb280f963701e986e2c1a4007cdfe82ebe84eaf0b752f7b43f95bd6
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: src/mediaingredientmech/schema/mediaingredientmech.yaml
    sha256: 5d23a1fe91588652321f36317c8894b6699e002e122915e9d1e59d7f3c3e2cfb
    role: context
targets:
- target_id: xanthine-full-row
  path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json
  selector: $.proposed_row; subject_id=MIM:0002647; predicate_id=skos:exactMatch;
    object_id=CHEBI:17712
  label: Exact 13-field historical Xanthine JSON proposal
  kind: snapshot_row
  semantic_digest:
    algorithm: sha256
    sha256: 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991
    description: SHA-256 of UTF-8 JSON for all 13 row fields, sort_keys true, ensure_ascii
      false, separators comma and colon without spaces.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Xanthine.yaml
    role: Maintained ingredient identity and provenance owner
  - repository: CultureBotAI/MediaIngredientMech
    path: data/curated/mapped_ingredients.yaml
    role: Synchronized owner selected by mim_id=MIM:0002647
  - repository: CultureBotAI/culturebotai-claw
    path: scripts/build_mim_ingredient_sssom.py
    role: Actual historical SSSOM producer, whose original bytes are pinned in evidence
- target_id: xanthine-owner
  path: data/ingredients/mapped/Xanthine.yaml
  selector: mim_id=MIM:0002647
  label: Chemical identity and provenance of the Xanthine owner
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Xanthine.yaml
    role: Maintained individual record
  - repository: CultureBotAI/MediaIngredientMech
    path: data/curated/mapped_ingredients.yaml
    role: Maintained synchronized aggregate
```
