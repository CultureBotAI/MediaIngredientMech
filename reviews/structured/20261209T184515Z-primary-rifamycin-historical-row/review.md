# Primary scientific review of the proposed historical Rifamycin family row

- Review: 20261209T184515Z-primary-rifamycin-historical-row
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T18:36:00Z
- Finished UTC: 2026-12-09T18:45:15Z
- Reviewer: Codex release-state, Rifamycin historical row primary reviewer (self_review)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

The MIM record was deliberately scoped to the family. ChEBI lists rifamycin SV as a member and the original KG chemical dictionary distinguishes the two. The listed source credits and historical mapping date can be reconstructed. Claw assigned 0.9 by mapping method alone. The original review did not assess that numeric confidence for this assertion.

## Scope And Provenance

All thirteen SSSOM fields in the exact proposed historical row for MIM:0002202 and CHEBI:26580.

Selection: Candidate in the tracked JSON and TSV; original generated position 2769, archived canonical position 2459.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 8f57323607c98b8b5dc6b2e16cf5657e93489d80.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| rifamycin-historical | reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json # proposed_row | snapshot_row | Complete proposed historical family identity |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare the two ontology entities and the original source wording | passed | True | rifamycin-historical | The family and SV are distinct ChEBI entities. All three retained original chemical tokens are bare rifamycin. The source dictionary distinguishes the family from the specifically qualified member. |
| Reconstruct complete physical rows and source credits | passed | True | rifamycin-historical | The JSON and one-row TSV agree. The November generated row has all twelve other fields unchanged. Three MIM tokens and three KG tokens are reproducible. |
| Verify the meaning and scientific basis of 0.9 for this match | failed | True | rifamycin-historical | The software assigns the number by method. The owner describes the number as method provenance. The selected scientific sources give no row-specific rationale for assigning nine tenths confidence to this match. |

## Scientific And Domain Assessments

### Owner, labels, family relationship and chemical comment

identity: supported. Targets: rifamycin-historical.

MIM:0002202 / Rifamycin denotes an intentionally unspecified family. CHEBI:26580 / rifamycins is its own primary reference in obo:chebi.owl. The curated equivalence supports skos:exactMatch at family scope. The comment distinguishes SV and introduces no new link to a member or CAS. The empty other field carries no resolving aliases.

### Manual method, original mapping date, source fields and blank validation status

provenance: supported. Targets: rifamycin-historical.

The chemical re-grounding supports semapv:ManualMappingCuration. The MIM source terms credit the MicrobeDecoder origin, the chemical-scope review and curator codex_postadoption_source_proposal. The final recorded mapping event dates to 2026-11-12. The three KG terms are historical source credits, including the earlier MIM-derived credit. The blank validation_method accurately asserts no validation stamp.

### Scientific interpretation of the numerical confidence

provenance: concern. Targets: rifamycin-historical.

The emitted 0.9 is reproducible as the software's method grade. The available source decision expressly restricts that grade to method provenance. A row-specific numerical judgment could justify a score within SSSOM; the method default alone cannot justify this value here.

## Findings

### numeric-score: The row carries a method-derived 0.9 without a match-specific confidence judgment

major / open / confirmed; issue key: rifamycin-historical-confidence.

The generator's deterministic grade is placed in a field denoting confidence in the match. The original owner documents the narrower meaning. I cannot support the exact proposed full row with this score.

## Recommended Actions And Acceptance Checks

### confidence-review

Prepare a distinct full-row candidate with an empty optional confidence, or provide an explicit justification for a row-specific value. Preserve the historical payloads and use both scientific review roles on the exact new target.

- Reopen the full generated input, complete new row, owner and archive hold.
- Demonstrate an explicit match-specific basis for any numeric confidence retained; an omitted value needs no invented estimate.
- Bind both authentic scientific assessments to the exact final proposed row.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| candidate | reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json; Complete proposed_row; physical TSV in the adjacent rifamycin.tsv; generated and proposed semantic digests. | supports | The candidate changes only the empty comment. It adds the family scope, distinguishes SV and states that an individual member and a single CAS are unspecified. |
| owner | data/ingredients/mapped/Rifamycin.yaml; Registered MIM ID, identifier, preferred term, ontology_mapping, evidence and final curation history. | supports | The record maps its own identifier to CHEBI:26580 through manual curation. It has an empty synonym list. Its method correction preserved the historic source scope and describes the numerical grade as method provenance. |
| ontology | reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json; Statements for CHEBI:26580 and CHEBI:29673 from the retained ontology selection. | supports | CHEBI:26580 has label rifamycins. CHEBI:29673 has label rifamycin SV and is a subclass of CHEBI:26580. Bare rifamycin occurs among the related names of both, so that spelling alone cannot identify the specific member. |
| observations | reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json; Chemical tokens only in the three retained original source fields. | supports | Each of the three extracted fields contains the unqualified token rifamycin. None supplies an SV or CAS qualification for that token. |
| scope-review | reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md; Rifamycin row and scope decision. | supports | The curator re-grounded the generic material at the family level and distinguished the SV chemical. The identity is intentionally scoped. |
| dictionary | Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/kg_microbe/transform_utils/bacdive/metabolite_mapping.json; Exact keys CHEBI:26580 and CHEBI:29673 in the original Git object. | supports | The dictionary assigns rifamycin to the family and rifamycin sv to the specific member. It establishes the source of the lexical credit in the unified table. |
| unified | Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz; Three original rows with object CHEBI:26580, including MIM:Rifamycin, kgm.name:rifamycin and kgm.name:rifamycins. | supports | The object-side credits are independent:metabolite_json:metabolite_mapping.json, mediaingredientmech_reviewed at manifest b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703, and native_ontology:chebi. The middle credit points to earlier MIM data and is circular as independent chemical evidence. |
| history | November 27 original Claw generation manifest; Archived SSSOM product SHA a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670, data position 2769 and frozen source input roster. | supports | I reopened the complete physical historical row with SHA d744a88fcbf09463eb4bc4f7c085051cd7760e1dff5287dc6f3ce94216d6ac36. The manifest identifies the exact original producer and KG input used in the reconstruction. |
| operator | CultureBotAI/culturebotai-claw@7070392fcb5e31282499a599f7147b56b96e5aca/scripts/build_mim_ingredient_sssom.py; Original bytes authenticated to the November manifest; EXACT_QUALITIES, _row_from_yaml, _join_sources and own-identifier predicate override. | supports | MANUAL_CURATION falls outside EXACT_MATCH and SYNONYM_MATCH. The code therefore assigns 0.9. The own-identifier rule selects skos:exactMatch and the curated grounding yields ManualMappingCuration. |
| schema | sssom-schema 1.0.0, schema/sssom_schema.yaml; slots.confidence, range double, lower and upper bounds. | supports | The numerical field conveys confidence or probability that the particular match is correct. A qualitative mapping review may support a method without assigning a specific confidence value. |
| archive | reports/successor_sssom_20261208/mapping-review.json; Source position 2459; archived row digest 89f3855653136871b8c583c5eddcfd50b7fbbec9dd857da5b760640d96fc0905. | context_only | The existing WITHHOLD cites excess source-observation claims in the earlier comment. The new comment addresses that issue. This assessment evaluates only the separately proposed historical row. |

## Limits And Additional Notes

- This is one primary decision on historical inputs. A future build can have different source or row bytes.
- The prior MIM credit in the KG table documents lineage. It supplies no independent replication.
- Release votes, graph admissions and changes to archived decisions from this review: zero.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T184515Z-primary-rifamycin-historical-row
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary scientific review of the proposed historical Rifamycin family row
started_at: '2026-12-09T18:36:00Z'
finished_at: '2026-12-09T18:45:15Z'
reviewer:
  identity: Codex release-state, Rifamycin historical row primary reviewer
  kind: agent
  independence: self_review
  independence_basis: I implemented the chemical-comment proposal reader and produced
    the candidate bytes. I checked the complete candidate and its original evidence
    as its primary reviewer.
skill: lbnl-mech-record-review
completion: completed
verdict: needs_curation
scientific_review: true
native_verdict: WITHHOLD the full prospective historical assertion at 1c2f542ffdc69711a5adb8c2894334ab8233f750a1b312f02d72485a8d5da9ef.
  Support its family identity and chemical wording. The inherited confidence score
  requires curation.
summary: The MIM record was deliberately scoped to the family. ChEBI lists rifamycin
  SV as a member and the original KG chemical dictionary distinguishes the two. The
  listed source credits and historical mapping date can be reconstructed. Claw assigned
  0.9 by mapping method alone. The original review did not assess that numeric confidence
  for this assertion.
source:
  git_revision: 8f57323607c98b8b5dc6b2e16cf5657e93489d80
  state: git_commit
  inputs:
  - path: data/ingredients/mapped/Rifamycin.yaml
    sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
    role: context
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
    sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
    sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json
    sha256: 9fb5e074cc0f093922be16555ff427fc7b59ef1a7f29f001fc20e7fd823b8cbd
    role: context
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json
    sha256: 76d4bb5332d24ba96bd6c92f88ef880b98fa1225f0a4546b7b1e7c6a484e9fb4
    role: target
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.tsv
    sha256: b597e951544403ce32625fec09765f1d84af0ed6fc7f423c841c62309e171899
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
scope:
  description: All thirteen SSSOM fields in the exact proposed historical row for
    MIM:0002202 and CHEBI:26580.
  selection: Candidate in the tracked JSON and TSV; original generated position 2769,
    archived canonical position 2459.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - rifamycin-historical
  exclusions:
  - target: Historical canonical decision and any regenerated production row
    reason: The original row retains its own digest and disposition. Future generated
      assertions and graph use require their own review.
  - target: Source occurrences and biological interpretation
    reason: The retained source extract was inspected solely for chemical specificity.
      No source-to-owner or occurrence claim was assessed.
targets:
- target_id: rifamycin-historical
  kind: snapshot_row
  path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json
  selector: proposed_row
  label: Complete proposed historical family identity
  semantic_digest:
    algorithm: sha256
    sha256: 1c2f542ffdc69711a5adb8c2894334ab8233f750a1b312f02d72485a8d5da9ef
    description: UTF-8 sorted-key compact JSON for all 13 proposed fields.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Rifamycin.yaml
    role: Registered record used to evaluate the chemical identity and original mapping
      history.
checks:
- check_id: identity
  name: Compare the two ontology entities and the original source wording
  status: passed
  required: true
  summary: The family and SV are distinct ChEBI entities. All three retained original
    chemical tokens are bare rifamycin. The source dictionary distinguishes the family
    from the specifically qualified member.
  target_ids:
  - rifamycin-historical
  evidence_ids:
  - ontology
  - owner
  - observations
  - dictionary
- check_id: full-row
  name: Reconstruct complete physical rows and source credits
  status: passed
  required: true
  summary: The JSON and one-row TSV agree. The November generated row has all twelve
    other fields unchanged. Three MIM tokens and three KG tokens are reproducible.
  target_ids:
  - rifamycin-historical
  evidence_ids:
  - candidate
  - history
  - unified
  - owner
- check_id: numeric-confidence
  name: Verify the meaning and scientific basis of 0.9 for this match
  status: failed
  required: true
  summary: The software assigns the number by method. The owner describes the number
    as method provenance. The selected scientific sources give no row-specific rationale
    for assigning nine tenths confidence to this match.
  target_ids:
  - rifamycin-historical
  evidence_ids:
  - owner
  - operator
  - schema
evidence:
- evidence_id: candidate
  kind: record_content
  reference: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json
  locator: Complete proposed_row; physical TSV in the adjacent rifamycin.tsv; generated
    and proposed semantic digests.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: The candidate changes only the empty comment. It adds the family scope,
    distinguishes SV and states that an individual member and a single CAS are unspecified.
  snapshot_sha256: 76d4bb5332d24ba96bd6c92f88ef880b98fa1225f0a4546b7b1e7c6a484e9fb4
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Rifamycin.yaml
  locator: Registered MIM ID, identifier, preferred term, ontology_mapping, evidence
    and final curation history.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: The record maps its own identifier to CHEBI:26580 through manual curation.
    It has an empty synonym list. Its method correction preserved the historic source
    scope and describes the numerical grade as method provenance.
  snapshot_sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
- evidence_id: ontology
  kind: authority
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
  locator: Statements for CHEBI:26580 and CHEBI:29673 from the retained ontology selection.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: CHEBI:26580 has label rifamycins. CHEBI:29673 has label rifamycin SV and
    is a subclass of CHEBI:26580. Bare rifamycin occurs among the related names of
    both, so that spelling alone cannot identify the specific member.
  snapshot_sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
- evidence_id: observations
  kind: primary_source
  reference: reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json
  locator: Chemical tokens only in the three retained original source fields.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: Each of the three extracted fields contains the unqualified token rifamycin.
    None supplies an SV or CAS qualification for that token.
  snapshot_sha256: 9fb5e074cc0f093922be16555ff427fc7b59ef1a7f29f001fc20e7fd823b8cbd
- evidence_id: scope-review
  kind: prior_review
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
  locator: Rifamycin row and scope decision.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: The curator re-grounded the generic material at the family level and distinguished
    the SV chemical. The identity is intentionally scoped.
  snapshot_sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
- evidence_id: dictionary
  kind: database
  reference: Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/kg_microbe/transform_utils/bacdive/metabolite_mapping.json
  locator: Exact keys CHEBI:26580 and CHEBI:29673 in the original Git object.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: The dictionary assigns rifamycin to the family and rifamycin sv to the
    specific member. It establishes the source of the lexical credit in the unified
    table.
  snapshot_sha256: 8eba07ebf75c6b4019992df77c5a40842dbfe710d8e1e68b7ea7e838cd61bc10
- evidence_id: unified
  kind: database
  reference: Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz
  locator: Three original rows with object CHEBI:26580, including MIM:Rifamycin, kgm.name:rifamycin
    and kgm.name:rifamycins.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: The object-side credits are independent:metabolite_json:metabolite_mapping.json,
    mediaingredientmech_reviewed at manifest b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703,
    and native_ontology:chebi. The middle credit points to earlier MIM data and is
    circular as independent chemical evidence.
  snapshot_sha256: f1314a41ede9b143c595399ada5178e52306364e69b467810cf71e7cdc4be23d
- evidence_id: history
  kind: validation
  reference: November 27 original Claw generation manifest
  locator: Archived SSSOM product SHA a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670,
    data position 2769 and frozen source input roster.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: I reopened the complete physical historical row with SHA d744a88fcbf09463eb4bc4f7c085051cd7760e1dff5287dc6f3ce94216d6ac36.
    The manifest identifies the exact original producer and KG input used in the reconstruction.
  snapshot_sha256: 98039a72d330009ce2de60b2562720d0f4d70b06c28dcf99426e15f4c5f05963
- evidence_id: operator
  kind: record_content
  reference: CultureBotAI/culturebotai-claw@7070392fcb5e31282499a599f7147b56b96e5aca/scripts/build_mim_ingredient_sssom.py
  locator: Original bytes authenticated to the November manifest; EXACT_QUALITIES,
    _row_from_yaml, _join_sources and own-identifier predicate override.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: MANUAL_CURATION falls outside EXACT_MATCH and SYNONYM_MATCH. The code therefore
    assigns 0.9. The own-identifier rule selects skos:exactMatch and the curated grounding
    yields ManualMappingCuration.
  snapshot_sha256: e80cc0911eb17ff21577bc133f0ccaebb928b6b32de133ed5473458f44bdd2ea
- evidence_id: schema
  kind: authority
  reference: sssom-schema 1.0.0, schema/sssom_schema.yaml
  locator: slots.confidence, range double, lower and upper bounds.
  accessed_at: '2026-12-09T18:45:15Z'
  support: supports
  summary: The numerical field conveys confidence or probability that the particular
    match is correct. A qualitative mapping review may support a method without assigning
    a specific confidence value.
  snapshot_sha256: dde9bd0aa706715859999685d58634cf26893f499523326f7e28fb3e11252ae1
- evidence_id: archive
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: Source position 2459; archived row digest 89f3855653136871b8c583c5eddcfd50b7fbbec9dd857da5b760640d96fc0905.
  accessed_at: '2026-12-09T18:45:15Z'
  support: context_only
  summary: The existing WITHHOLD cites excess source-observation claims in the earlier
    comment. The new comment addresses that issue. This assessment evaluates only
    the separately proposed historical row.
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
assessments:
- assessment_id: identity
  area: identity
  topic: Owner, labels, family relationship and chemical comment
  outcome: supported
  summary: MIM:0002202 / Rifamycin denotes an intentionally unspecified family. CHEBI:26580
    / rifamycins is its own primary reference in obo:chebi.owl. The curated equivalence
    supports skos:exactMatch at family scope. The comment distinguishes SV and introduces
    no new link to a member or CAS. The empty other field carries no resolving aliases.
  target_ids:
  - rifamycin-historical
  evidence_ids:
  - owner
  - ontology
  - dictionary
  - scope-review
  - candidate
- assessment_id: attribution
  area: provenance
  topic: Manual method, original mapping date, source fields and blank validation
    status
  outcome: supported
  summary: The chemical re-grounding supports semapv:ManualMappingCuration. The MIM
    source terms credit the MicrobeDecoder origin, the chemical-scope review and curator
    codex_postadoption_source_proposal. The final recorded mapping event dates to
    2026-11-12. The three KG terms are historical source credits, including the earlier
    MIM-derived credit. The blank validation_method accurately asserts no validation
    stamp.
  target_ids:
  - rifamycin-historical
  evidence_ids:
  - owner
  - scope-review
  - dictionary
  - unified
  - history
  - operator
- assessment_id: score
  area: provenance
  topic: Scientific interpretation of the numerical confidence
  outcome: concern
  summary: The emitted 0.9 is reproducible as the software's method grade. The available
    source decision expressly restricts that grade to method provenance. A row-specific
    numerical judgment could justify a score within SSSOM; the method default alone
    cannot justify this value here.
  target_ids:
  - rifamycin-historical
  evidence_ids:
  - owner
  - operator
  - schema
  - history
findings:
- finding_id: numeric-score
  issue_key: rifamycin-historical-confidence
  category: provenance
  severity: major
  status: open
  certainty: confirmed
  title: The row carries a method-derived 0.9 without a match-specific confidence
    judgment
  description: The generator's deterministic grade is placed in a field denoting confidence
    in the match. The original owner documents the narrower meaning. I cannot support
    the exact proposed full row with this score.
  target_ids:
  - rifamycin-historical
  field_paths:
  - proposed_row.confidence
  evidence_ids:
  - owner
  - operator
  - schema
  ownership_note: The reviewed candidate and deterministic Claw output contain the
    score. The maintained owner correctly records the original method limitation.
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1910
actions:
- action_id: confidence-review
  description: Prepare a distinct full-row candidate with an empty optional confidence,
    or provide an explicit justification for a row-specific value. Preserve the historical
    payloads and use both scientific review roles on the exact new target.
  finding_ids:
  - numeric-score
  target_ids:
  - rifamycin-historical
  ownership_note: Any revised candidate requires a new target digest and independent
    review before enrollment.
  acceptance_checks:
  - Reopen the full generated input, complete new row, owner and archive hold.
  - Demonstrate an explicit match-specific basis for any numeric confidence retained;
    an omitted value needs no invented estimate.
  - Bind both authentic scientific assessments to the exact final proposed row.
limitations:
- This is one primary decision on historical inputs. A future build can have different
  source or row bytes.
- The prior MIM credit in the KG table documents lineage. It supplies no independent
  replication.
- 'Release votes, graph admissions and changes to archived decisions from this review:
  zero.'
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1910
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1903
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1887
```
