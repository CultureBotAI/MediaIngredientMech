# Independent skeptical assessment of the Ristocetin B registry cross-reference

- Review: 20261209T230428Z-ristocetin-b-registry-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T23:00:00Z
- Finished UTC: 2026-12-09T23:04:28Z
- Reviewer: Codex independent reviewer, pytest_release task (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

KG-Microbe assigned its own Ristocetin B handle before MIM imported that handle. The frozen permanent owner preserves it. This documents identity between the two registry records and supports review of their exact cross-reference.

## Scope And Provenance

Identity and provenance of the proposed exact cross-reference from MIM:0002208 to kgmicrobe.compound:ristocetin_b.

Selection: Complete proposed_row object and the physical TSV, original December position 2466.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base bca2d50df926ba95be2161402dea5434dcc3c6dd.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| ristocetin-b-registry | reports/ristocetin_registry_identity_20261209/proposal.json # proposed_row | snapshot_row | Complete Ristocetin B registry mapping for the permanent MIM owner |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Verify the original declaration and import | passed | True | ristocetin-b-registry | I read line 72 in the April 14 KG table and the April 25 CREATED_FROM_KGM_PLACEHOLDER event. I compared both original identifiers and labels to the December record. An exact search of frozen owner identifier and primary-ontology-ID fields found only this owner. |
| Read the proposed JSON and native TSV | passed | True | ristocetin-b-registry | I verified that the 13 fields round-trip byte-for-byte through the native proposal checker. The same handle occurs in exactly one target assertion across the two December tables. |
| Check both original dispositions and the scope of corrected owner evidence | passed | True | ristocetin-b-registry | I inspected the December dispositions, the FALLBACK_REGISTRY owner and its CORRECTED and CORRECTED_AGENT_MAPPING_EVIDENCE_PROVENANCE history events. |

## Scientific And Domain Assessments

### Exact registry equivalence

identity: supported. Targets: ristocetin-b-registry.

The KG record predates its MIM import. The import and permanent owner preserve the exact typed handle. This supports skos:exactMatch for the two registry records. No molecular structure, salt/species or broader chemical identity is needed to verify this pair.

### Method, numerical confidence, evidence and date

provenance: supported. Targets: ristocetin-b-registry.

MappingReview truthfully describes this December 9 check of a specified pair. The two source URLs and comment describe the original KG declaration and MIM import. The separate agent suggestion retained on the owner does not establish expert manual mapping or a calibrated numerical score. The empty confidence is appropriate.

### Names, object source, optional aliases and validation

representation: supported. Targets: ristocetin-b-registry.

Both labels correctly give Ristocetin B. The target belongs to the KG compound namespace. The empty other and validation_method fields avoid transporting earlier labels or an unevidenced verification procedure. The revised row contains no parent-derived chemistry or process citation.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| kg | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L72; Original TSV line 72 and typed registry identifier | supports | The declaring row names ristocetin B in both name fields, assigns the typed compound handle and classifies it as a chemical entity. |
| import | https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ristocetin_B.yaml; identifier, preferred_term and original creation event | supports | The original MIM record identifies the same Ristocetin B handle and explicitly attributes creation to the KG placeholder. |
| owner | data/ingredients/mapped/Ristocetin_B.yaml; 783620bbf, identifier, ontology_mapping, curation_history and mim_id | supports | The permanent owner retains the typed handle. It records removal of parent-derived structure and correction of the mapping evidence provenance. Its sole primary mapping evidence type is LLM_SUGGESTION. |
| candidate | reports/ristocetin_registry_identity_20261209/proposal.json; Every field of proposed_row and the companion TSV | supports | The two identifiers and both display labels identify the same registry material. The two source citations and scope comment can be checked directly against their original files. |
| prior | reports/ristocetin_registry_identity_20261209/provenance.json; Physical December archive 1e535716…, mapping-dispositions.tsv, positions 2465 and 2466 | supports | The historical broad parent row for CHEBI:85129 has digest 6d5ea5b4c8a0ab9f664ef3218c5da2c283ce946e066ef6ee6c1a11c43ca39387. The historical local exact assertion has digest 45bf121ef3b2eed2ba0eb5fcb5c468aeae542cc7d91adab5a0d52da1d20157e4. Both are withheld. The distinct November complete local row is 35156ec2264ee1f3bd594ac2c89d66d6303f3093f86877e1944f716535be1dcd. |
| method | https://mapping-commons.github.io/sssom/1.0/mapping-justifications/#mapping-review; Mapping review as an independent justification | supports | The cited SSSOM guidance permits documenting an independent assessment of the validity of an existing pair as MappingReview. |

## Limits And Additional Notes

- This assessment is one scientific vote on a prospective registry row. Disposition changes require the release procedure.
- The parent assertion at 2465, the previous registry assertion at 2466, provider occurrence bindings and final KG release admission remain outside this vote.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T230428Z-ristocetin-b-registry-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent skeptical assessment of the Ristocetin B registry cross-reference
started_at: '2026-12-09T23:00:00Z'
finished_at: '2026-12-09T23:04:28Z'
reviewer:
  identity: Codex independent reviewer, pytest_release task
  kind: agent
  independence: independent
  independence_basis: I did not author the proposal or its source records. I independently
    read the original KG declaration, MIM import, maintained owner, archive dispositions
    and all fields of the proposed row before recording this judgment.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORT the proposed 13-field registry mapping with SHA-256 ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0.
  The historical assertions retain their WITHHOLD dispositions.
summary: KG-Microbe assigned its own Ristocetin B handle before MIM imported that
  handle. The frozen permanent owner preserves it. This documents identity between
  the two registry records and supports review of their exact cross-reference.
source:
  state: git_commit
  git_revision: bca2d50df926ba95be2161402dea5434dcc3c6dd
  inputs:
  - path: data/ingredients/mapped/Ristocetin_B.yaml
    sha256: cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c
    role: context
  - path: reports/ristocetin_registry_identity_20261209/proposal.json
    sha256: ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee
    role: target
  - path: reports/ristocetin_registry_identity_20261209/proposal.tsv
    sha256: 35641d21a960b1d61513a9b7077a3164c7804375fc0fae8eb49b0eaa9e8ecb9d
    role: context
  - path: reports/ristocetin_registry_identity_20261209/provenance.json
    sha256: ca868f0e7a7791110d1d2629b03f86e4e2ba3b7e54da1fb10f9b1b44cae8bcb0
    role: context
scope:
  description: Identity and provenance of the proposed exact cross-reference from
    MIM:0002208 to kgmicrobe.compound:ristocetin_b.
  selection: Complete proposed_row object and the physical TSV, original December
    position 2466.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - ristocetin-b-registry
  exclusions:
  - target: Original parent and registry assertions, positions 2465 and 2466
    reason: Each has a different complete row digest and its existing WITHHOLD decision.
  - target: Chemical structure, source occurrences and graph build
    reason: The registry declaration supplies evidence only for the named KG handle
      and MIM record.
targets:
- target_id: ristocetin-b-registry
  kind: snapshot_row
  path: reports/ristocetin_registry_identity_20261209/proposal.json
  selector: proposed_row
  label: Complete Ristocetin B registry mapping for the permanent MIM owner
  semantic_digest:
    algorithm: sha256
    description: UTF-8 compact JSON over every proposed_row cell, with sorted keys
      and ensure_ascii=False
    sha256: ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Ristocetin_B.yaml
    role: Registered permanent owner
checks:
- check_id: original-identity
  name: Verify the original declaration and import
  summary: I read line 72 in the April 14 KG table and the April 25 CREATED_FROM_KGM_PLACEHOLDER
    event. I compared both original identifiers and labels to the December record.
    An exact search of frozen owner identifier and primary-ontology-ID fields found
    only this owner.
  evidence_ids:
  - kg
  - import
  - owner
  status: passed
  required: true
  target_ids:
  - ristocetin-b-registry
- check_id: full-row
  name: Read the proposed JSON and native TSV
  summary: I verified that the 13 fields round-trip byte-for-byte through the native
    proposal checker. The same handle occurs in exactly one target assertion across
    the two December tables.
  evidence_ids:
  - candidate
  - prior
  - method
  status: passed
  required: true
  target_ids:
  - ristocetin-b-registry
- check_id: historical-scope
  name: Check both original dispositions and the scope of corrected owner evidence
  summary: I inspected the December dispositions, the FALLBACK_REGISTRY owner and
    its CORRECTED and CORRECTED_AGENT_MAPPING_EVIDENCE_PROVENANCE history events.
  evidence_ids:
  - owner
  - prior
  status: passed
  required: true
  target_ids:
  - ristocetin-b-registry
evidence:
- evidence_id: kg
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L72
  locator: Original TSV line 72 and typed registry identifier
  summary: The declaring row names ristocetin B in both name fields, assigns the typed
    compound handle and classifies it as a chemical entity.
  accessed_at: '2026-12-09T23:04:28Z'
  support: supports
  snapshot_sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
- evidence_id: import
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ristocetin_B.yaml
  locator: identifier, preferred_term and original creation event
  summary: The original MIM record identifies the same Ristocetin B handle and explicitly
    attributes creation to the KG placeholder.
  accessed_at: '2026-12-09T23:04:28Z'
  support: supports
  snapshot_sha256: 6daaeb6340a6f3a329c1d4e31d28e389d5a6f4d7ce83b811b79513c32806812f
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Ristocetin_B.yaml
  locator: 783620bbf, identifier, ontology_mapping, curation_history and mim_id
  summary: The permanent owner retains the typed handle. It records removal of parent-derived
    structure and correction of the mapping evidence provenance. Its sole primary
    mapping evidence type is LLM_SUGGESTION.
  accessed_at: '2026-12-09T23:04:28Z'
  support: supports
  snapshot_sha256: cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c
- evidence_id: candidate
  kind: record_content
  reference: reports/ristocetin_registry_identity_20261209/proposal.json
  locator: Every field of proposed_row and the companion TSV
  summary: The two identifiers and both display labels identify the same registry
    material. The two source citations and scope comment can be checked directly against
    their original files.
  accessed_at: '2026-12-09T23:04:28Z'
  support: supports
  snapshot_sha256: ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee
- evidence_id: prior
  kind: prior_review
  reference: reports/ristocetin_registry_identity_20261209/provenance.json
  locator: Physical December archive 1e535716…, mapping-dispositions.tsv, positions
    2465 and 2466
  summary: The historical broad parent row for CHEBI:85129 has digest 6d5ea5b4c8a0ab9f664ef3218c5da2c283ce946e066ef6ee6c1a11c43ca39387.
    The historical local exact assertion has digest 45bf121ef3b2eed2ba0eb5fcb5c468aeae542cc7d91adab5a0d52da1d20157e4.
    Both are withheld. The distinct November complete local row is 35156ec2264ee1f3bd594ac2c89d66d6303f3093f86877e1944f716535be1dcd.
  accessed_at: '2026-12-09T23:04:28Z'
  support: supports
  snapshot_sha256: ca868f0e7a7791110d1d2629b03f86e4e2ba3b7e54da1fb10f9b1b44cae8bcb0
- evidence_id: method
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/mapping-justifications/#mapping-review
  locator: Mapping review as an independent justification
  summary: The cited SSSOM guidance permits documenting an independent assessment
    of the validity of an existing pair as MappingReview.
  accessed_at: '2026-12-09T23:04:28Z'
  support: supports
assessments:
- assessment_id: registry
  area: identity
  topic: Exact registry equivalence
  summary: The KG record predates its MIM import. The import and permanent owner preserve
    the exact typed handle. This supports skos:exactMatch for the two registry records.
    No molecular structure, salt/species or broader chemical identity is needed to
    verify this pair.
  evidence_ids:
  - kg
  - import
  - owner
  outcome: supported
  target_ids:
  - ristocetin-b-registry
- assessment_id: row-method
  area: provenance
  topic: Method, numerical confidence, evidence and date
  summary: MappingReview truthfully describes this December 9 check of a specified
    pair. The two source URLs and comment describe the original KG declaration and
    MIM import. The separate agent suggestion retained on the owner does not establish
    expert manual mapping or a calibrated numerical score. The empty confidence is
    appropriate.
  evidence_ids:
  - kg
  - import
  - owner
  - candidate
  - method
  outcome: supported
  target_ids:
  - ristocetin-b-registry
- assessment_id: fields
  area: representation
  topic: Names, object source, optional aliases and validation
  summary: Both labels correctly give Ristocetin B. The target belongs to the KG compound
    namespace. The empty other and validation_method fields avoid transporting earlier
    labels or an unevidenced verification procedure. The revised row contains no parent-derived
    chemistry or process citation.
  evidence_ids:
  - candidate
  - kg
  - prior
  outcome: supported
  target_ids:
  - ristocetin-b-registry
findings: []
actions: []
limitations:
- This assessment is one scientific vote on a prospective registry row. Disposition
  changes require the release procedure.
- The parent assertion at 2465, the previous registry assertion at 2466, provider
  occurrence bindings and final KG release admission remain outside this vote.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1963
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1960
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1188
```
