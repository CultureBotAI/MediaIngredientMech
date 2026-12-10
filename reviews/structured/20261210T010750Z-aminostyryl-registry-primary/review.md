# Primary assessment of the local registry cross-reference for (E)-4-Aminostyryl acetate

- Review: 20261210T010750Z-aminostyryl-registry-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-10T00:54:00Z
- Finished UTC: 2026-12-10T01:07:50Z
- Reviewer: Codex primary assessor, pytest_release task (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The original KG compound record uses the E-isomer spelling in both typed name fields. MIM imported the exact KG identifier with a flattened display name and later restored the original spelling on its permanent record. The unchanged identifier directly supports the local record-to-record cross-reference.

## Scope And Provenance

Identity of two local material records and provenance of their exact cross-reference.

Selection: All 13 cells of the proposed_row object and its native TSV representation.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 101aea03e16bcf34d2bdfcf7e1786ac89071bc1d.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| registry-1118 | reports/successor_sssom_20261208/aminostyryl-registry-1118/proposal.json # proposed_row | snapshot_row | Local registry cross-reference for MIM:0000998 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare the typed identifier and material fields across original records | passed | True | registry-1118 | The one matching KG declaration names (E)-4-Aminostyryl acetate in both typed fields. The MIM creation event attributes its matching identifier to the KG placeholder. The permanent owner documents restoration of the E-isomer spelling. |
| Verify every cell and both prior assertions | passed | True | registry-1118 | I checked the 13-cell TSV round trip, all selected and generated cells, and the original physical supported and withheld tables. The permanent owner has only one historical row. Its WITHHOLD disposition remains recorded at 1118. |

## Scientific And Domain Assessments

### Registry identity and names

identity: supported. Targets: registry-1118.

The April declaration supplies the exact material spelling. MIM expressly imported the same fully typed handle, retained it throughout the label correction, and now has the two declared KG names. The predicate and the registered identifiers correctly express this specific pair.

### Matching justification, confidence and remaining fields

provenance: supported. Targets: registry-1118.

MappingReview describes the direct re-examination of a pre-existing registry pair. The blank score avoids assigning unmeasured probability to that decision. The date is the local date of this review, the two immutable sources support the comment, and all eight remaining fields agree with the selected native identity payload.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| kg | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L186; Line 186, ontology_id, chemical_name and ontology_name | supports | The April 14 declaration supplies the handle and its explicit E-isomer spelling. |
| mint | https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml; identifier, ontology_id, preferred_term and creation event | supports | The original import already has the same typed local handle. Its preferred label flattens the punctuation of the KG label. |
| owner | data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml; Permanent identifier, preferred term, FALLBACK_REGISTRY ontology mapping and curation history | supports | The permanent MIM record retains the KG identifier. Its agent-assisted correction restores the E-isomer spelling. A later correction marks the pertinent agent-authored judgment as LLM_SUGGESTION. |
| candidate | reports/successor_sssom_20261208/aminostyryl-registry-1118/proposal.json; Complete proposed_row and TSV | supports | I checked both identifiers, predicate, two corrected labels, object-source namespace, two evidence URLs, reviewer date, method, empty confidence, comment and empty ancillary fields. |
| history | reports/successor_sssom_20261208/aminostyryl-registry-1118/provenance.json; Frozen December position 1118, November position 1215, and existing | supports | Both native partitions and all 9,620 original decisions were reopened. Position 1118 remains withheld. The earlier selected replacement still carried ManualMappingCuration and 0.9. |

## Limits And Additional Notes

- This is one primary scientific assessment of the new candidate. The previous historical and selected full rows preserve their separate dispositions and counts.
- The registered source authority at 2a4a57947 rejects the flat original display label. Issue 1989 tracks the precise supported historical correction. This review supplies zero source-occurrence or production release approvals.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261210T010750Z-aminostyryl-registry-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary assessment of the local registry cross-reference for (E)-4-Aminostyryl
  acetate
started_at: '2026-12-10T00:54:00Z'
finished_at: '2026-12-10T01:07:50Z'
reviewer:
  identity: Codex primary assessor, pytest_release task
  kind: agent
  independence: self_review
  independence_basis: I prepared this prospective row and examined its original declaration,
    import, frozen owner and historical SSSOM assertions. My assessment is the primary
    role for this proposal.
skill: SSSOM full-row and registry-provenance assessment
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORT the exact 13-field registry cross-reference 72dfa77490deeea3cb4f42f66f488d19c28805eccd00c151c9a03e93afb51149,
  subject to the independent review and ordinary publication gates.
summary: The original KG compound record uses the E-isomer spelling in both typed
  name fields. MIM imported the exact KG identifier with a flattened display name
  and later restored the original spelling on its permanent record. The unchanged
  identifier directly supports the local record-to-record cross-reference.
source:
  state: git_commit
  git_revision: 101aea03e16bcf34d2bdfcf7e1786ac89071bc1d
  inputs:
  - path: data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml
    role: context
    sha256: d8a2278df599dbbb3b252785b72ccb913a04b8e6883708f337b575f652f4f1cd
  - path: reports/successor_sssom_20261208/aminostyryl-registry-1118/proposal.json
    role: target
    sha256: 54a8cc5186c297d5e8b18275d5c222e6feac9377d4602769bbb53d8a2efb970d
  - path: reports/successor_sssom_20261208/aminostyryl-registry-1118/proposal.tsv
    role: context
    sha256: 8718b651e99f0525c7d89c4acb770da659ffc24c2323eb10a8721d09ed2401d7
  - path: reports/successor_sssom_20261208/aminostyryl-registry-1118/provenance.json
    role: context
    sha256: cc2b769e72bff0d28661b3c190d3f70876f8a6ca0de17ab94cb4003e2d799041
scope:
  description: Identity of two local material records and provenance of their exact
    cross-reference.
  selection: All 13 cells of the proposed_row object and its native TSV representation.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - registry-1118
  exclusions:
  - target: External chemistry and source occurrences
    reason: The source authority here is KG-Microbe's own compound declaration. This
      assessment covers its link to the permanent MIM record.
targets:
- target_id: registry-1118
  kind: snapshot_row
  path: reports/successor_sssom_20261208/aminostyryl-registry-1118/proposal.json
  selector: proposed_row
  label: Local registry cross-reference for MIM:0000998
  semantic_digest:
    algorithm: sha256
    description: UTF-8 compact JSON over all proposed_row fields with sorted keys
      and ensure_ascii=False
    sha256: 72dfa77490deeea3cb4f42f66f488d19c28805eccd00c151c9a03e93afb51149
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml
    role: Permanent material owner
checks:
- check_id: original-chain
  name: Compare the typed identifier and material fields across original records
  summary: The one matching KG declaration names (E)-4-Aminostyryl acetate in both
    typed fields. The MIM creation event attributes its matching identifier to the
    KG placeholder. The permanent owner documents restoration of the E-isomer spelling.
  status: passed
  required: true
  target_ids:
  - registry-1118
  evidence_ids:
  - kg
  - mint
  - owner
- check_id: full-row
  name: Verify every cell and both prior assertions
  summary: I checked the 13-cell TSV round trip, all selected and generated cells,
    and the original physical supported and withheld tables. The permanent owner has
    only one historical row. Its WITHHOLD disposition remains recorded at 1118.
  status: passed
  required: true
  target_ids:
  - registry-1118
  evidence_ids:
  - candidate
  - history
evidence:
- evidence_id: kg
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L186
  locator: Line 186, ontology_id, chemical_name and ontology_name
  summary: The April 14 declaration supplies the handle and its explicit E-isomer
    spelling.
  snapshot_sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
  accessed_at: '2026-12-10T00:57:24Z'
  support: supports
- evidence_id: mint
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml
  locator: identifier, ontology_id, preferred_term and creation event
  summary: The original import already has the same typed local handle. Its preferred
    label flattens the punctuation of the KG label.
  snapshot_sha256: 826f4ebd869cb09a330121cac5dcdf93d8a187c7c6e5a78021c0272633ae631b
  accessed_at: '2026-12-10T00:57:24Z'
  support: supports
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml
  locator: Permanent identifier, preferred term, FALLBACK_REGISTRY ontology mapping
    and curation history
  summary: The permanent MIM record retains the KG identifier. Its agent-assisted
    correction restores the E-isomer spelling. A later correction marks the pertinent
    agent-authored judgment as LLM_SUGGESTION.
  snapshot_sha256: d8a2278df599dbbb3b252785b72ccb913a04b8e6883708f337b575f652f4f1cd
  accessed_at: '2026-12-10T00:57:24Z'
  support: supports
- evidence_id: candidate
  kind: record_content
  reference: reports/successor_sssom_20261208/aminostyryl-registry-1118/proposal.json
  locator: Complete proposed_row and TSV
  summary: I checked both identifiers, predicate, two corrected labels, object-source
    namespace, two evidence URLs, reviewer date, method, empty confidence, comment
    and empty ancillary fields.
  snapshot_sha256: 54a8cc5186c297d5e8b18275d5c222e6feac9377d4602769bbb53d8a2efb970d
  accessed_at: '2026-12-10T01:04:00Z'
  support: supports
- evidence_id: history
  kind: prior_review
  reference: reports/successor_sssom_20261208/aminostyryl-registry-1118/provenance.json
  locator: Frozen December position 1118, November position 1215, and existing
  summary: Both native partitions and all 9,620 original decisions were reopened.
    Position 1118 remains withheld. The earlier selected replacement still carried
    ManualMappingCuration and 0.9.
  snapshot_sha256: cc2b769e72bff0d28661b3c190d3f70876f8a6ca0de17ab94cb4003e2d799041
  accessed_at: '2026-12-10T01:04:00Z'
  support: supports
assessments:
- assessment_id: identity
  area: identity
  topic: Registry identity and names
  summary: The April declaration supplies the exact material spelling. MIM expressly
    imported the same fully typed handle, retained it throughout the label correction,
    and now has the two declared KG names. The predicate and the registered identifiers
    correctly express this specific pair.
  evidence_ids:
  - kg
  - mint
  - owner
  - candidate
  outcome: supported
  target_ids:
  - registry-1118
- assessment_id: provenance
  area: provenance
  topic: Matching justification, confidence and remaining fields
  summary: MappingReview describes the direct re-examination of a pre-existing registry
    pair. The blank score avoids assigning unmeasured probability to that decision.
    The date is the local date of this review, the two immutable sources support the
    comment, and all eight remaining fields agree with the selected native identity
    payload.
  evidence_ids:
  - kg
  - mint
  - owner
  - candidate
  - history
  outcome: supported
  target_ids:
  - registry-1118
findings: []
actions: []
limitations:
- This is one primary scientific assessment of the new candidate. The previous historical
  and selected full rows preserve their separate dispositions and counts.
- The registered source authority at 2a4a57947 rejects the flat original display label.
  Issue 1989 tracks the precise supported historical correction. This review supplies
  zero source-occurrence or production release approvals.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1884
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1989
```
