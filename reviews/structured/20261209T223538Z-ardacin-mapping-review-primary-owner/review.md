# Primary Ardacin MappingReview assessment with explicit native owner input

- Review: 20261209T223538Z-ardacin-mapping-review-primary-owner
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T22:35:38Z
- Finished UTC: 2026-12-09T22:35:38Z
- Reviewer: Codex /root/xanthine_primary, primary material identity reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The original KG declaration and original MIM import identify the same local Ardacin B material. The frozen maintained owner retains that identifier with permanent MIM:0000376. All 13 fields are consistent with this narrow assertion. MappingReview describes the actual examination of this already specified subject-predicate-object against documentary evidence, and SSSOM 1.0 admits it. It does not claim human authorship. The empty optional confidence avoids any numerical probability assertion. Both historical release holds remain intact.

## Scope And Provenance

Complete 13-field MappingReview successor for the existing registry pair

Selection: proposed_row in reports/ardacin_registry_identity_20261209/mapping-review-proposal.json at 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| ardacin-mapping-review-full-row | reports/ardacin_registry_identity_20261209/mapping-review-proposal.json # proposed_row; all 13 fields | snapshot_row | December 9 Ardacin B MappingReview registry proposal |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Explicit native capture of the unchanged maintained owner | passed | True | ardacin-mapping-review-full-row | The new native inspection includes data/ingredients/mapped/Ardacin_B.yaml with SHA 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a alongside the exact full proposal. The first saved report and actual native refusal receipt remain unchanged. |
| Independently authenticate the full physical row and original material chain | passed | True | ardacin-mapping-review-full-row | JSON and the physical TSV agree on all 13 fields, including trailing empty columns. Original Git objects and owner match their hashes; the declaration is uniquely at line 79 and the mint entry is uniquely active. Only the method differs from the previous proposal. All December archive members match their manifest. |
| Reproduce the normal proposal outputs in read-only check mode | passed | True | ardacin-mapping-review-full-row | All five retained JSON, TSV and provenance products reproduced from actual original inputs without writes. |
| Native source and target inspection before decision | passed | True | ardacin-mapping-review-full-row | The native inspector binds the exact new JSON, maintained owner, raw evidence, authority captures, ledgers and helpers. |

## Scientific And Domain Assessments

### subject_id, subject_label, predicate_id, object_id, object_label and object_source

identity: supported. Targets: ardacin-mapping-review-full-row.

The explicitly retained local identifier denotes the same Ardacin B material in the original declaration, import and frozen permanent owner. Both labels preserve the B factor, exactMatch expresses that registry identity, and kgm:compound correctly identifies the local registry.

### mapping_justification and mapping_date

provenance: supported. Targets: ardacin-mapping-review-full-row.

This activity checks the already specified MIM:0000376 skos:exactMatch kgmicrobe.compound:ardacin_b pair against original documentation. It is not a claim of human curation or an exhaustive search for the best ontology term. MappingReview therefore fits the actual activity and is SSSOM 1.0 compatible. December 9 dates this new assertion, not the original import or an experiment.

### source and comment

grounding: supported. Targets: ardacin-mapping-review-full-row.

The two immutable URLs point directly to the original declaration and original import. The comment accurately describes declaration, import and retention. Later import-back is not counted as independent evidence.

### confidence, other and validation_method

quantity: supported. Targets: ardacin-mapping-review-full-row.

All three are physically empty. No numeric calibration, synonym payload or inherited validation stamp is asserted. Empty other introduces no ambiguous shared identifier.

### Complete exact-row primary decision

evidence: supported. Targets: ardacin-mapping-review-full-row.

Support is limited to all 13 fields of 9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75 in the exact new JSON at 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d. This decision does not repair the earlier ManualMappingCuration rows, change their saved reviews, or clear either original release hold.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| physical | reports/ardacin_mapping_primary_1954/inspection.json | supports | Exact JSON SHA 45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d; complete row SHA 9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75; only mapping_justification changes from 03d04010. |
| declaration | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L79; Line 79, chemical_name, ontology_id, ontology_name and category | supports | The original April 14 KG declaration names ardacin B under kgmicrobe.compound:ardacin_b. Only the material fields are used. |
| original-import | https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml; identifier, preferred_term and CREATED_FROM_KGM_PLACEHOLDER history | supports | The original April 25 import retains the exact local identifier and Ardacin B material name. The separate low-confidence ontology search is not a probability for this local identity. |
| owner | data/ingredients/mapped/Ardacin_B.yaml; Explicit identifier, preferred_term, permanent MIM ID and preserved identity history; unique active mint in data/ids/mim_id_registry.tsv | supports | The frozen maintained owner retains the same B-factor concept and local identifier. The active permanent MIM:0000376 comes from the owner and registry, not label inference. |
| method-definition | https://mapping-commons.github.io/semantic-mapping-vocabulary/; ManualMappingCuration and MappingReview class definitions; retained .temp/ardacin-mapping-primary/semapv.html | supports | ManualMappingCuration requires human performance. MappingReview concerns judging an already determined candidate; its definition has no human-only condition. Its illustrative human example does not impose such a restriction. |
| method-guidance | https://mapping-commons.github.io/sssom/1.0/mapping-justifications/; Mapping review section; retained .temp/ardacin-mapping-primary/sssom-guidance.html | supports | MappingReview may independently justify evaluation of a fixed mapping. It does not require selection of alternatives or proof of optimality, and the guide allows an agent while describing human use as usual. |
| sssom-schema | https://mapping-commons.github.io/sssom/1.0/mapping_justification/; Version 1.0 slot regex and any_of values; retained .temp/ardacin-mapping-primary/sssom-slot.html | supports | semapv:MappingReview is explicitly admitted by the 1.0 mapping_justification constraint. The native generation binds semapv to https://w3id.org/semapv/vocab/. |
| semantics | MAPPING_SEMANTICS.md | supports | A documented retained registry identifier supports exact identity separately from an asymmetric generic ontology parent. Registry syntax alone supplies no source-occurrence or graph authorization. |
| historical | reports/ardacin_registry_identity_20261209/provenance.json and original December archive; Original generated row 448 and held registry row 429 and parent row 428 | context_only | The normal preparer checks original held-row digests 1133bb7a and fad8d62d and generated row c2b7d2c9. Both historical dispositions and source bytes remain unchanged. |

## Limits And Additional Notes

- This is an agent-authored primary review of the exact new row; independent skeptical review and native release qualification remain separate requirements.
- The method definition corrects my earlier mistaken claim that ManualMappingCuration need not imply human performance. The prior reports remain immutable and must not be enrolled on that claim.
- No CAS, purity, supplied preparation, full stereostructure, generic-complex equivalence or ontology-parent judgment is transferred from the registry identity.
- No source occurrence, organism, recipe, graph or production approval is granted; original held rows remain held.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T223538Z-ardacin-mapping-review-primary-owner
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary Ardacin MappingReview assessment with explicit native owner input
started_at: '2026-12-09T22:35:38Z'
finished_at: '2026-12-09T22:35:38Z'
reviewer:
  identity: Codex /root/xanthine_primary, primary material identity reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author this proposal, its owner or either original
    declaration. I was informed of issue 1954 after my earlier review and independently
    opened the authoritative definitions, the new complete JSON/TSV and original Git
    objects. This is a new assessment of the fixed proposed pair, not a reused vote.
    I have not used a skeptical vote on this successor as evidence. This mechanical
    successor preserves that assessment and explicitly captures the same physically
    checked owner in source.inputs after issue 1956.
skill: lbnl-mech-record-review with native MIM review-sssom-output
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORTED for complete row 9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75
  at source 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d. Documentary material registry
  identity only; no source occurrence, graph or production approval.
summary: The original KG declaration and original MIM import identify the same local
  Ardacin B material. The frozen maintained owner retains that identifier with permanent
  MIM:0000376. All 13 fields are consistent with this narrow assertion. MappingReview
  describes the actual examination of this already specified subject-predicate-object
  against documentary evidence, and SSSOM 1.0 admits it. It does not claim human authorship.
  The empty optional confidence avoids any numerical probability assertion. Both historical
  release holds remain intact.
scope:
  description: Complete 13-field MappingReview successor for the existing registry
    pair
  selection: proposed_row in reports/ardacin_registry_identity_20261209/mapping-review-proposal.json
    at 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - ardacin-mapping-review-full-row
  exclusions:
  - target: Earlier rows 78029d1a and 03d04010, and their historical review votes
    reason: Retained unchanged; their method-label defect is not repaired by reinterpreting
      their bytes.
  - target: Generic parents or complexes, CAS, supplied preparation, purity and complete
      stereostructure
    reason: The documentary registry assertion does not establish those separate chemical
      claims.
  - target: Organism associations, recipes, production attribution, source occurrences
      and graph admission
    reason: No such assertion is evaluated or authorized here.
checks:
- check_id: owner-input-capture
  name: Explicit native capture of the unchanged maintained owner
  status: passed
  required: true
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - owner
  - physical
  summary: The new native inspection includes data/ingredients/mapped/Ardacin_B.yaml
    with SHA 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a alongside
    the exact full proposal. The first saved report and actual native refusal receipt
    remain unchanged.
- check_id: physical-inputs
  name: Independently authenticate the full physical row and original material chain
  status: passed
  required: true
  target_ids:
  - ardacin-mapping-review-full-row
  command: python scripts/adhoc/inspect_ardacin_mapping_primary.py --kg-root ../kgm-nacl-open-coverage-20261209
    --generation ../claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated/candidate.sssom.tsv
    --archive ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
  exit_code: 0
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - method-definition
  - sssom-schema
  summary: JSON and the physical TSV agree on all 13 fields, including trailing empty
    columns. Original Git objects and owner match their hashes; the declaration is
    uniquely at line 79 and the mint entry is uniquely active. Only the method differs
    from the previous proposal. All December archive members match their manifest.
- check_id: ordinary-preparer
  name: Reproduce the normal proposal outputs in read-only check mode
  status: passed
  required: true
  target_ids:
  - ardacin-mapping-review-full-row
  command: python scripts/adhoc/prepare_ardacin_registry_row.py . ../kgm-nacl-open-coverage-20261209
    .temp/ardacin-mapping-primary/native-generation.tsv .temp/ardacin-mapping-primary/withheld_mappings.sssom.tsv
    reports/ardacin_registry_identity_20261209 --check
  exit_code: 0
  evidence_ids:
  - physical
  - historical
  summary: All five retained JSON, TSV and provenance products reproduced from actual
    original inputs without writes.
- check_id: native-inspection
  name: Native source and target inspection before decision
  status: passed
  required: true
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - physical
  summary: The native inspector binds the exact new JSON, maintained owner, raw evidence,
    authority captures, ledgers and helpers.
evidence:
- evidence_id: physical
  kind: validation
  reference: reports/ardacin_mapping_primary_1954/inspection.json
  snapshot_sha256: 56f0b8365d0e6b48a61fa348b171ce222ccd878c53091f9022a132c18579aac2
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: Exact JSON SHA 45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d;
    complete row SHA 9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75;
    only mapping_justification changes from 03d04010.
- evidence_id: declaration
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L79
  snapshot_sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
  locator: Line 79, chemical_name, ontology_id, ontology_name and category
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: The original April 14 KG declaration names ardacin B under kgmicrobe.compound:ardacin_b.
    Only the material fields are used.
- evidence_id: original-import
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml
  snapshot_sha256: 5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c
  locator: identifier, preferred_term and CREATED_FROM_KGM_PLACEHOLDER history
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: The original April 25 import retains the exact local identifier and Ardacin
    B material name. The separate low-confidence ontology search is not a probability
    for this local identity.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Ardacin_B.yaml
  snapshot_sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
  locator: Explicit identifier, preferred_term, permanent MIM ID and preserved identity
    history; unique active mint in data/ids/mim_id_registry.tsv
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: The frozen maintained owner retains the same B-factor concept and local
    identifier. The active permanent MIM:0000376 comes from the owner and registry,
    not label inference.
- evidence_id: method-definition
  kind: authority
  reference: https://mapping-commons.github.io/semantic-mapping-vocabulary/
  snapshot_sha256: 7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d
  locator: ManualMappingCuration and MappingReview class definitions; retained .temp/ardacin-mapping-primary/semapv.html
  accessed_at: '2026-12-09T22:27:56Z'
  support: supports
  summary: ManualMappingCuration requires human performance. MappingReview concerns
    judging an already determined candidate; its definition has no human-only condition.
    Its illustrative human example does not impose such a restriction.
- evidence_id: method-guidance
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/mapping-justifications/
  snapshot_sha256: c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4
  locator: Mapping review section; retained .temp/ardacin-mapping-primary/sssom-guidance.html
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: MappingReview may independently justify evaluation of a fixed mapping.
    It does not require selection of alternatives or proof of optimality, and the
    guide allows an agent while describing human use as usual.
- evidence_id: sssom-schema
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/mapping_justification/
  snapshot_sha256: 7d25fff24e21b49c31855e40b64043e6afaeb8bc2400c563e50bd7f8a71cf69d
  locator: Version 1.0 slot regex and any_of values; retained .temp/ardacin-mapping-primary/sssom-slot.html
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: semapv:MappingReview is explicitly admitted by the 1.0 mapping_justification
    constraint. The native generation binds semapv to https://w3id.org/semapv/vocab/.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  accessed_at: '2026-12-09T22:29:14Z'
  support: supports
  summary: A documented retained registry identifier supports exact identity separately
    from an asymmetric generic ontology parent. Registry syntax alone supplies no
    source-occurrence or graph authorization.
- evidence_id: historical
  kind: prior_review
  reference: reports/ardacin_registry_identity_20261209/provenance.json and original
    December archive
  locator: Original generated row 448 and held registry row 429 and parent row 428
  accessed_at: '2026-12-09T22:29:14Z'
  support: context_only
  summary: The normal preparer checks original held-row digests 1133bb7a and fad8d62d
    and generated row c2b7d2c9. Both historical dispositions and source bytes remain
    unchanged.
assessments:
- assessment_id: material-identity
  area: identity
  topic: subject_id, subject_label, predicate_id, object_id, object_label and object_source
  outcome: supported
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  - semantics
  summary: The explicitly retained local identifier denotes the same Ardacin B material
    in the original declaration, import and frozen permanent owner. Both labels preserve
    the B factor, exactMatch expresses that registry identity, and kgm:compound correctly
    identifies the local registry.
- assessment_id: method-and-date
  area: provenance
  topic: mapping_justification and mapping_date
  outcome: supported
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - physical
  - method-definition
  - method-guidance
  - sssom-schema
  summary: This activity checks the already specified MIM:0000376 skos:exactMatch
    kgmicrobe.compound:ardacin_b pair against original documentation. It is not a
    claim of human curation or an exhaustive search for the best ontology term. MappingReview
    therefore fits the actual activity and is SSSOM 1.0 compatible. December 9 dates
    this new assertion, not the original import or an experiment.
- assessment_id: source-and-comment
  area: grounding
  topic: source and comment
  outcome: supported
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  summary: The two immutable URLs point directly to the original declaration and original
    import. The comment accurately describes declaration, import and retention. Later
    import-back is not counted as independent evidence.
- assessment_id: optional-fields
  area: quantity
  topic: confidence, other and validation_method
  outcome: supported
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - physical
  - semantics
  summary: All three are physically empty. No numeric calibration, synonym payload
    or inherited validation stamp is asserted. Empty other introduces no ambiguous
    shared identifier.
- assessment_id: disposition
  area: evidence
  topic: Complete exact-row primary decision
  outcome: supported
  target_ids:
  - ardacin-mapping-review-full-row
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - method-definition
  - method-guidance
  - sssom-schema
  - semantics
  - historical
  summary: Support is limited to all 13 fields of 9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75
    in the exact new JSON at 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d. This decision
    does not repair the earlier ManualMappingCuration rows, change their saved reviews,
    or clear either original release hold.
findings: []
actions: []
limitations:
- This is an agent-authored primary review of the exact new row; independent skeptical
  review and native release qualification remain separate requirements.
- The method definition corrects my earlier mistaken claim that ManualMappingCuration
  need not imply human performance. The prior reports remain immutable and must not
  be enrolled on that claim.
- No CAS, purity, supplied preparation, full stereostructure, generic-complex equivalence
  or ontology-parent judgment is transferred from the registry identity.
- No source occurrence, organism, recipe, graph or production approval is granted;
  original held rows remain held.
related_reviews:
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T222914Z-ardacin-mapping-review-primary
  relationship: Mechanical successor adds the explicitly required owner source input;
    the exact scientific assessments and original saved bytes are retained.
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T222004Z-ardacin-identity-full-row-primary
  relationship: Distinct changed row; prior method interpretation is explicitly corrected,
    and prior review bytes remain unchanged.
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T221202Z-ardacin-existing-full-row-primary
  relationship: Earlier historical row is outside this new positive vote; its mistaken
    nonhuman method interpretation is not carried forward.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1956
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1954
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1949
tags:
- ardacin-b
- primary-review
- full-row
- registry-identity
- mapping-review
- independent-review
source:
  git_revision: 2909ce6dd0c17d6fc3f1012bbc681ec13a83ba2d
  state: working_tree
  inputs:
  - path: .temp/ardacin-mapping-primary/kg-declaration.tsv
    sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
    role: context
  - path: .temp/ardacin-mapping-primary/native-generation.tsv
    sha256: a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670
    role: context
  - path: .temp/ardacin-mapping-primary/original-mim-owner.yaml
    sha256: 5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c
    role: context
  - path: .temp/ardacin-mapping-primary/semapv.html
    sha256: 7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d
    role: context
  - path: .temp/ardacin-mapping-primary/sssom-guidance.html
    sha256: c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4
    role: context
  - path: .temp/ardacin-mapping-primary/sssom-slot.html
    sha256: 7d25fff24e21b49c31855e40b64043e6afaeb8bc2400c563e50bd7f8a71cf69d
    role: context
  - path: .temp/ardacin-mapping-primary/withheld_mappings.sssom.tsv
    sha256: 7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e
    role: context
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Ardacin_B.yaml
    sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
    role: context
  - path: reports/ardacin_mapping_primary_1954/inspection.json
    sha256: 56f0b8365d0e6b48a61fa348b171ce222ccd878c53091f9022a132c18579aac2
    role: context
  - path: reports/ardacin_mapping_primary_1954/native-first-refusal.json
    sha256: b0bbe8d31ee89a9ed16aaf323c48447282b682db7b6f7be18c161b6ac3cf42d5
    role: context
  - path: reports/ardacin_registry_identity_20261209/mapping-review-proposal.json
    sha256: 45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d
    role: target
  - path: reports/ardacin_registry_identity_20261209/mapping-review-row.tsv
    sha256: 431d2afa0d0c373bfd22b414f7c4bd9920c9a673a7595a005ae6e305966555d1
    role: context
  - path: reports/ardacin_registry_identity_20261209/proposal.json
    sha256: efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d
    role: context
  - path: reports/ardacin_registry_identity_20261209/provenance.json
    sha256: 0c29afbbcd5c17c2855a821ca5e3119b9e4717c72216285f7c2c11c5b8746618
    role: context
  - path: reviews/structured/20261209T222914Z-ardacin-mapping-review-primary/review.md
    sha256: 53a1d48efb82d1986ba965715422479723afd37c621d23338540eac8a927e4d4
    role: context
  - path: reviews/structured/20261209T222914Z-ardacin-mapping-review-primary/review.yaml
    sha256: c1c6499f3baa60a95ab9dcaf3cde43332c0a476c2a2270cb38825befaed375cb
    role: context
  - path: scripts/adhoc/check_ardacin_primary_admission.py
    sha256: 16d833f40ea7265d66ee6f83f2463f446615a4fa929071c680b92d74d8e4034f
    role: context
  - path: scripts/adhoc/inspect_ardacin_mapping_primary.py
    sha256: 883728b26863d5e33865b3b4be2657b8b667010e06ee175b6587568a09c00e7e
    role: context
  - path: scripts/adhoc/prepare_ardacin_registry_row.py
    sha256: acd62b026e8eeb2c1e9d604dc44e4e670e38e2f9dc5cf09aa741b13af739f65e
    role: context
targets:
- target_id: ardacin-mapping-review-full-row
  kind: snapshot_row
  path: reports/ardacin_registry_identity_20261209/mapping-review-proposal.json
  label: December 9 Ardacin B MappingReview registry proposal
  selector: proposed_row; all 13 fields
  semantic_digest:
    algorithm: sha256
    sha256: 9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75
    description: Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Ardacin_B.yaml
    role: Maintained material identity owner
```
