# Primary review of the Rifamycin family assertion with optional confidence empty

- Review: 20261209T185031Z-primary-rifamycin-empty-confidence
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T18:47:00Z
- Finished UTC: 2026-12-09T18:50:31Z
- Reviewer: Codex release-state, Rifamycin historical row primary reviewer (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

MIM:0002202 denotes unspecified members of the rifamycins family indexed at CHEBI:26580. The wording correctly separates rifamycin SV. The manual grounding and historical provenance are documented, and the revised row leaves the optional numerical confidence empty. The ordinary MIM reader and the three SSSOM validations accepted the exact change.

## Scope And Provenance

Chemical identity and provenance of all thirteen literal SSSOM fields in one proposed historical replacement.

Selection: Exactly proposed_row in rifamycin-no-confidence.json and its matching TSV.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| rifamycin-no-confidence | reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json # proposed_row | snapshot_row | MIM:0002202 exact CHEBI:26580 family assertion with blank confidence |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Review family scope and counterexample | passed | True | rifamycin-no-confidence | The specific SV entry is a subclass of rifamycins. The bare source term is underspecified and is a related synonym on both. The owner and source-specific correction choose family indexing and preserve the separate SV case. |
| Verify the complete historical source trail and revised field | passed | True | rifamycin-no-confidence | The six credits, method, original date, comment and blank lexical and validation fields agree with the previously traced inputs. The sole change from the held proposal is an empty confidence value. |
| Check native SSSOM canary and complete historical trial | passed | True | rifamycin-no-confidence | The native MIM parser retained the exact thirteen fields. SSSOM JsonSchema, PrefixMapCompleteness and StrictCurieFormat passed first on the single row, then on the full 3,543-row historical trial with just data position 2769 replaced. |

## Scientific And Domain Assessments

### Chemical specificity, target and resolving labels

identity: supported. Targets: rifamycin-no-confidence.

The numeric MIM subject MIM:0002202 and its preferred term Rifamycin refer to the curated family material. The reviewed evidence supports skos:exactMatch to CHEBI:26580, labelled rifamycins, from obo:chebi.owl. Bare rifamycin alone cannot distinguish the family from SV. The family-limited wording is appropriate, and the empty other field adds no CAS or lexical route.

### Method, original date, all source credits, optional score and absence of a validation stamp

provenance: supported. Targets: rifamycin-no-confidence.

The curated choice supports semapv:ManualMappingCuration. The MIM credits name MicrobeDecoder, the chemical scope report and curator codex_postadoption_source_proposal. The three KG credits respectively document the independent chemical dictionary, a prior MIM-derived product and the native ontology. The mapping date 2026-11-12 records the historical correction. Empty confidence and validation_method convey exactly the evidence available. I support this payload within the stated standalone mapping scope.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| candidate | reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json; Exact durable proposed_row and its corresponding TSV. | supports | I compared all thirteen fields with the authentic historical generated row and previous candidate. Relative to the original, only the complete chemical comment and the optional confidence differ. The prior 0.9 candidate and its native hold remain addressable. |
| owner | data/ingredients/mapped/Rifamycin.yaml; mim_id, preferred_term, identifier, ontology_mapping, synonyms and curation history. | supports | This record deliberately indexes an unspecified family. Reviewers replaced the original lexical over-specificity with manual family-level grounding and retained its historical provenance. |
| ontology | reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json; Frozen labels, related names and subclass relationship for CHEBI:26580 and CHEBI:29673. | supports | Both identifiers have a related bare rifamycin name. The preferred family label is rifamycins. The separate SV member has its own preferred label and a subclass statement to that family. |
| origin | reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json; Retained chemical labels in the three original observation fields. | supports | The original bare token lacks a member or CAS qualifier. Only the chemical form wording was inspected. |
| original-review | reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md; Rifamycin family-level correction. | supports | The earlier scope determination selected family-level indexing and retained the distinct SV case. |
| dictionary | Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/kg_microbe/transform_utils/bacdive/metabolite_mapping.json; Values at CHEBI:26580 and CHEBI:29673. | supports | The historical chemical dictionary explicitly distinguishes rifamycin and rifamycin sv. |
| prior | reviews/structured/20261209T184515Z-primary-rifamycin-historical-row/review.yaml; Exact previous score-bearing candidate, numerical-score finding and history/operator checks. | supports | The earlier full row failed one required scientific check because the operator assigned 0.9 from the mapping grade. That objection applies to the earlier scored payload. The new row leaves the optional field empty. |
| unified | Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz; The three rows pointing at CHEBI:26580 and their recorded source terms. | supports | The original provider dictionary and native ChEBI appear alongside a prior MIM-derived product at b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703. That last credit describes lineage and is circular as independent support. |
| sssom | sssom-schema 1.0.0, schema/sssom_schema.yaml; Definition and optional cardinality of confidence. | supports | The optional field represents a numerical confidence in the mapping. Omitting the value preserves the supported manual method without asserting a number. |
| validation | M1 private canary, one.sssom.tsv; Validated one candidate through the native MIM reader and all three original SSSOM validation modes. | supports | The canary retained the manual method and blank confidence with complete source and chemical wording. The CLI exited zero and reported only the project’s existing extension diagnostics. |
| whole | M1 private complete trial, all.sssom.tsv; Original 3,543 generated rows, exactly one physical target replacement. | supports | The candidate was compared in place at data position 2769. All other physical source lines were retained. The native parser reconstructed every row and SSSOM validation exited zero with the same extension warning classes. |

## Limits And Additional Notes

- One proposing scientist assessed this particular row. Its active enrollment and any future release need separate review.
- The full trial uses the original November generation solely to check a local replacement. Existing SSSOM extension warnings originated with the historical profile.
- No source-ingredient bindings, organism claims or graph assertions follow from this chemical decision. The original archived canonical and previously reviewed historical payloads retain their own decisions.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T185031Z-primary-rifamycin-empty-confidence
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Primary review of the Rifamycin family assertion with optional confidence empty
started_at: '2026-12-09T18:47:00Z'
finished_at: '2026-12-09T18:50:31Z'
reviewer:
  identity: Codex release-state, Rifamycin historical row primary reviewer
  kind: agent
  independence: self_review
  independence_basis: I identified the historical score problem, prepared these corrected
    bytes and re-examined every field as the proposing scientist.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORT the standalone historical candidate cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
  as a complete thirteen-field assertion. The prior 0.9 candidate retains my WITHHOLD
  decision.
summary: MIM:0002202 denotes unspecified members of the rifamycins family indexed
  at CHEBI:26580. The wording correctly separates rifamycin SV. The manual grounding
  and historical provenance are documented, and the revised row leaves the optional
  numerical confidence empty. The ordinary MIM reader and the three SSSOM validations
  accepted the exact change.
source:
  git_revision: 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b
  state: git_commit
  inputs:
  - path: data/ingredients/mapped/Rifamycin.yaml
    sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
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
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json
    sha256: b6069404e39d8003856e501c7fff7f52a89311475b535ab41d994d016f77bb23
    role: target
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.tsv
    sha256: 7766aa427c09a5d1d25cb5992ac3924dabb844a7b91e3e14ed9201f75837e785
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: reviews/structured/20261209T184515Z-primary-rifamycin-historical-row/review.yaml
    sha256: a6c637ab2b03de0a0c7f0ba8407ab68fe50d6cae5a263f4082f8518c343825a4
    role: context
  - path: scripts/adhoc/prepare_rifamycin_no_confidence.py
    sha256: 58d42e98fb9706a18f45667418f2af0b8fbdce5464144331669a5ced225c9384
    role: context
scope:
  description: Chemical identity and provenance of all thirteen literal SSSOM fields
    in one proposed historical replacement.
  selection: Exactly proposed_row in rifamycin-no-confidence.json and its matching
    TSV.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - rifamycin-no-confidence
  exclusions:
  - target: Older rows, source observations, release, graph and represented production
      build
    reason: The prior canonical hold covers different bytes. No additional material,
      occurrence, production row or graph edge was assessed.
targets:
- target_id: rifamycin-no-confidence
  kind: snapshot_row
  path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json
  selector: proposed_row
  label: MIM:0002202 exact CHEBI:26580 family assertion with blank confidence
  semantic_digest:
    algorithm: sha256
    sha256: cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
    description: Entire thirteen-field sorted compact UTF-8 JSON mapping.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Rifamycin.yaml
    role: Active family-scoped MIM chemical record.
checks:
- check_id: family
  name: Review family scope and counterexample
  summary: The specific SV entry is a subclass of rifamycins. The bare source term
    is underspecified and is a related synonym on both. The owner and source-specific
    correction choose family indexing and preserve the separate SV case.
  status: passed
  required: true
  target_ids:
  - rifamycin-no-confidence
  evidence_ids:
  - owner
  - ontology
  - origin
  - dictionary
  - original-review
- check_id: metadata
  name: Verify the complete historical source trail and revised field
  summary: The six credits, method, original date, comment and blank lexical and validation
    fields agree with the previously traced inputs. The sole change from the held
    proposal is an empty confidence value.
  status: passed
  required: true
  target_ids:
  - rifamycin-no-confidence
  evidence_ids:
  - candidate
  - prior
  - unified
  - sssom
- check_id: physical
  name: Check native SSSOM canary and complete historical trial
  summary: The native MIM parser retained the exact thirteen fields. SSSOM JsonSchema,
    PrefixMapCompleteness and StrictCurieFormat passed first on the single row, then
    on the full 3,543-row historical trial with just data position 2769 replaced.
  status: passed
  required: true
  target_ids:
  - rifamycin-no-confidence
  evidence_ids:
  - candidate
  - validation
  - whole
evidence:
- evidence_id: candidate
  kind: record_content
  reference: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json
  locator: Exact durable proposed_row and its corresponding TSV.
  summary: I compared all thirteen fields with the authentic historical generated
    row and previous candidate. Relative to the original, only the complete chemical
    comment and the optional confidence differ. The prior 0.9 candidate and its native
    hold remain addressable.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: b6069404e39d8003856e501c7fff7f52a89311475b535ab41d994d016f77bb23
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Rifamycin.yaml
  locator: mim_id, preferred_term, identifier, ontology_mapping, synonyms and curation
    history.
  summary: This record deliberately indexes an unspecified family. Reviewers replaced
    the original lexical over-specificity with manual family-level grounding and retained
    its historical provenance.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
- evidence_id: ontology
  kind: authority
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
  locator: Frozen labels, related names and subclass relationship for CHEBI:26580
    and CHEBI:29673.
  summary: Both identifiers have a related bare rifamycin name. The preferred family
    label is rifamycins. The separate SV member has its own preferred label and a
    subclass statement to that family.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
- evidence_id: origin
  kind: primary_source
  reference: reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json
  locator: Retained chemical labels in the three original observation fields.
  summary: The original bare token lacks a member or CAS qualifier. Only the chemical
    form wording was inspected.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 9fb5e074cc0f093922be16555ff427fc7b59ef1a7f29f001fc20e7fd823b8cbd
- evidence_id: original-review
  kind: prior_review
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
  locator: Rifamycin family-level correction.
  summary: The earlier scope determination selected family-level indexing and retained
    the distinct SV case.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
- evidence_id: dictionary
  kind: database
  reference: Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/kg_microbe/transform_utils/bacdive/metabolite_mapping.json
  locator: Values at CHEBI:26580 and CHEBI:29673.
  summary: The historical chemical dictionary explicitly distinguishes rifamycin and
    rifamycin sv.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 8eba07ebf75c6b4019992df77c5a40842dbfe710d8e1e68b7ea7e838cd61bc10
- evidence_id: prior
  kind: prior_review
  reference: reviews/structured/20261209T184515Z-primary-rifamycin-historical-row/review.yaml
  locator: Exact previous score-bearing candidate, numerical-score finding and history/operator
    checks.
  summary: The earlier full row failed one required scientific check because the operator
    assigned 0.9 from the mapping grade. That objection applies to the earlier scored
    payload. The new row leaves the optional field empty.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: a6c637ab2b03de0a0c7f0ba8407ab68fe50d6cae5a263f4082f8518c343825a4
- evidence_id: unified
  kind: database
  reference: Knowledge-Graph-Hub/kg-microbe@f10fb3909ed32898a54176ca77e509a950d16b84/mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz
  locator: The three rows pointing at CHEBI:26580 and their recorded source terms.
  summary: The original provider dictionary and native ChEBI appear alongside a prior
    MIM-derived product at b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703.
    That last credit describes lineage and is circular as independent support.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: f1314a41ede9b143c595399ada5178e52306364e69b467810cf71e7cdc4be23d
- evidence_id: sssom
  kind: authority
  reference: sssom-schema 1.0.0, schema/sssom_schema.yaml
  locator: Definition and optional cardinality of confidence.
  summary: The optional field represents a numerical confidence in the mapping. Omitting
    the value preserves the supported manual method without asserting a number.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: dde9bd0aa706715859999685d58634cf26893f499523326f7e28fb3e11252ae1
- evidence_id: validation
  kind: validation
  reference: M1 private canary, one.sssom.tsv
  locator: Validated one candidate through the native MIM reader and all three original
    SSSOM validation modes.
  summary: The canary retained the manual method and blank confidence with complete
    source and chemical wording. The CLI exited zero and reported only the project’s
    existing extension diagnostics.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 5e0a7fa70b09f0b2f6df31135cf99e641bdd48bfe7641b04f4b7f86f9920f61a
- evidence_id: whole
  kind: validation
  reference: M1 private complete trial, all.sssom.tsv
  locator: Original 3,543 generated rows, exactly one physical target replacement.
  summary: The candidate was compared in place at data position 2769. All other physical
    source lines were retained. The native parser reconstructed every row and SSSOM
    validation exited zero with the same extension warning classes.
  accessed_at: '2026-12-09T18:50:31Z'
  support: supports
  snapshot_sha256: 5125bf6fc7e10c93785ffffcf441e71f0349bae7bff5f0573a7c0fc6e93f8b35
assessments:
- assessment_id: family
  area: identity
  topic: Chemical specificity, target and resolving labels
  summary: The numeric MIM subject MIM:0002202 and its preferred term Rifamycin refer
    to the curated family material. The reviewed evidence supports skos:exactMatch
    to CHEBI:26580, labelled rifamycins, from obo:chebi.owl. Bare rifamycin alone
    cannot distinguish the family from SV. The family-limited wording is appropriate,
    and the empty other field adds no CAS or lexical route.
  outcome: supported
  target_ids:
  - rifamycin-no-confidence
  evidence_ids:
  - owner
  - ontology
  - dictionary
  - origin
  - original-review
  - candidate
- assessment_id: provenance
  area: provenance
  topic: Method, original date, all source credits, optional score and absence of
    a validation stamp
  summary: The curated choice supports semapv:ManualMappingCuration. The MIM credits
    name MicrobeDecoder, the chemical scope report and curator codex_postadoption_source_proposal.
    The three KG credits respectively document the independent chemical dictionary,
    a prior MIM-derived product and the native ontology. The mapping date 2026-11-12
    records the historical correction. Empty confidence and validation_method convey
    exactly the evidence available. I support this payload within the stated standalone
    mapping scope.
  outcome: supported
  target_ids:
  - rifamycin-no-confidence
  evidence_ids:
  - owner
  - prior
  - unified
  - sssom
  - candidate
  - validation
  - whole
findings: []
actions: []
limitations:
- One proposing scientist assessed this particular row. Its active enrollment and
  any future release need separate review.
- The full trial uses the original November generation solely to check a local replacement.
  Existing SSSOM extension warnings originated with the historical profile.
- No source-ingredient bindings, organism claims or graph assertions follow from this
  chemical decision. The original archived canonical and previously reviewed historical
  payloads retain their own decisions.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1910
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1911
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1903
```
