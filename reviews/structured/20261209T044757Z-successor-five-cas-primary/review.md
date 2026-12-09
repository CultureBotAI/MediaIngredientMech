# Five complete held CAS assertions in the December MIM successor

- Review: 20261209T044757Z-successor-five-cas-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T04:45:29Z
- Finished UTC: 2026-12-09T04:47:57Z
- Reviewer: Codex, primary reviewer of the December five held CAS assertions (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Four rows contain invalid CAS annotations on an ontology-grounded subject. A fifth carries the invalid accession both as the mapping object and as an annotation.

## Scope And Provenance

Current validity of five diagnostic retention actions.

Selection: The five retained historical CAS claims identified in issue 1726.
Coverage: full; 5 reviewed / 5 in the declared population.
Source: working_tree at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| held-cas-0001139 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001139 | snapshot_row | MIM:0001139 to NCIT:C217928 |
| held-cas-0001389 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001389 | snapshot_row | MIM:0001389 to CHEBI:6109 |
| held-cas-0001639 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001639 | snapshot_row | MIM:0001639 to cas:89471-28-0 |
| held-cas-0001663 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001663 | snapshot_row | MIM:0001663 to CHEBI:17158 |
| held-cas-0001956 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001956 | snapshot_row | MIM:0001956 to CHEBI:16995 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Complete row, owner, disposition and invalid-token validation | passed | True | held-cas-0001139, held-cas-0001389, held-cas-0001639, held-cas-0001663, held-cas-0001956 | Checked each row and owner against the December decision and Git bytes, then ran the pin-verified Claw diagnostic selector on every complete row. |

## Scientific And Domain Assessments

### Retention of the full invalid-CAS assertion under mandatory WITHHOLD

identity: supported. Targets: held-cas-0001139.

The owner retains the invalid CAS as a chemical property of furaltadone hydrochloride. The NCIT object does not validate that annotation.

### Retention of the full invalid-CAS assertion under mandatory WITHHOLD

identity: supported. Targets: held-cas-0001389.

The sulfate owner and the emitted synonym still carry the transposed CAS. The selection cannot resolve sulfate form, names or selective-agent role.

### Retention of the full invalid-CAS assertion under mandatory WITHHOLD

identity: supported. Targets: held-cas-0001639.

The same invalid number is the owner primary, ontology grounding, chemical property and resolving legacy alias. The ambiguous imported label and checksum supply no verified replacement identity.

### Retention of the full invalid-CAS assertion under mandatory WITHHOLD

identity: supported. Targets: held-cas-0001663.

The methylglyoxal owner retains the invalid chemical property, which the complete row repeats as a synonym. Its independent ChEBI grounding does not support the erroneous number.

### Retention of the full invalid-CAS assertion under mandatory WITHHOLD

identity: supported. Targets: held-cas-0001956.

The oxalic acid chemical property and emitted synonym both carry the invalid number. The ChEBI object does not establish this CAS annotation.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| owner-1266 | data/ingredients/mapped/Furaltadone_Hydrochloride.yaml; Permanent owner, active identifiers and chemical property; complete SSSOM position 1266 | supports | The owner retains the invalid CAS as a chemical property of furaltadone hydrochloride. The NCIT object does not validate that annotation. |
| owner-1548 | data/ingredients/mapped/Kanamycin_Sulfate.yaml; Permanent owner, active identifiers and chemical property; complete SSSOM position 1548 | supports | The sulfate owner and the emitted synonym still carry the transposed CAS. The selection cannot resolve sulfate form, names or selective-agent role. |
| owner-1841 | data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml; Permanent owner, active identifiers and chemical property; complete SSSOM position 1841 | supports | The same invalid number is the owner primary, ontology grounding, chemical property and resolving legacy alias. The ambiguous imported label and checksum supply no verified replacement identity. |
| owner-1868 | data/ingredients/mapped/Methylglyoxal.yaml; Permanent owner, active identifiers and chemical property; complete SSSOM position 1868 | supports | The methylglyoxal owner retains the invalid chemical property, which the complete row repeats as a synonym. Its independent ChEBI grounding does not support the erroneous number. |
| owner-2173 | data/ingredients/mapped/Oxalic_Acid.yaml; Permanent owner, active identifiers and chemical property; complete SSSOM position 2173 | supports | The oxalic acid chemical property and emitted synonym both carry the invalid number. The ChEBI object does not establish this CAS annotation. |

## Limits And Additional Notes

- These assessments authorize only complete-row diagnostic retention at the acquired candidate. They cannot authorize replacement CAS numbers or a supported contribution to KG-Microbe.
- The full seven-entry diagnostic set requires its own exact native review pair and current source endpoint. This scoped report cannot be extended by appending two entries.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T044757Z-successor-five-cas-primary
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Five complete held CAS assertions in the December MIM successor
started_at: '2026-12-09T04:45:29Z'
finished_at: '2026-12-09T04:47:57Z'
reviewer:
  identity: Codex, primary reviewer of the December five held CAS assertions
  kind: agent
  independence: self_review
  independence_basis: Authored the scoped claims and assessed their current owner
    and row evidence.
skill: review-sssom-output
completion: completed
verdict: pass_with_limitations
native_verdict: Retain all five exact historical rows under mandatory WITHHOLD.
scientific_review: true
summary: Four rows contain invalid CAS annotations on an ontology-grounded subject.
  A fifth carries the invalid accession both as the mapping object and as an annotation.
source:
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/Furaltadone_Hydrochloride.yaml
    sha256: 7be5ca1c837dc8003680e81d72df056fbf2e69bf8c44e0208c682abef747d0e1
    role: context
  - path: data/ingredients/mapped/Kanamycin_Sulfate.yaml
    sha256: 445218d5336935d0186a08073985d850b2864dfe36d0ac0a334fbe0fbe089351
    role: context
  - path: data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml
    sha256: 25cbb95675ee8660b42cafbc1bfc8759e77c4e1444e78726f08e9e4aa8946d2e
    role: context
  - path: data/ingredients/mapped/Methylglyoxal.yaml
    sha256: 500cc73f11811daf04ee8b806bb3b5f23ac2ad078f9f44705dc36bbe2ab4723f
    role: context
  - path: data/ingredients/mapped/Oxalic_Acid.yaml
    sha256: 427316df263ab014e9caa79523272728d39884dcb7ac5e842acd87cb42b34f25
    role: context
  - path: docs/REVIEWED_INVALID_CAS_DIAGNOSTICS.md
    sha256: d6c0fa2df8abdd3f56bb74a683d2760096536ff0936ff7af1ba45e7a3f0ac564
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/cas-check-digit-evidence.json
    sha256: c7cd8f0d9b36cc11ae19ea129a1e9a9e4d828a938af41e27612695254b1003fb
    role: context
  - path: reports/successor_sssom_20261208/december-dispositions.tsv
    sha256: f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c
    role: context
  - path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
    sha256: 4e0fee5876fc13c9fc14e3e722303d8216a7b29ca3ca10461da36e0da31e6fcd
    role: target
  - path: reports/yaml_record_review/Furaltadone_Hydrochloride.md
    sha256: 4fe409820f79b03a7a779764bc8adf1fd3af60ccd368bf1e5e9f48efd8367241
    role: context
  - path: reports/yaml_record_review/Kanamycin_Sulfate.md
    sha256: 6ccd007af05634cdb0484f80410162e4043176dc9fd7996aba3b610d4348afd7
    role: context
  - path: reports/yaml_record_review/Methyl-2-Hydroxy-Phenylproprionate.md
    sha256: 100969056a1f92ac8ad1b06e4203be534223601c08dbc108953758f05c4f7890
    role: context
  - path: reports/yaml_record_review/Methylglyoxal.md
    sha256: b575cd7e152c9b91f4ce3e055396c7129b9df081e428fe569cec2f9270eda231
    role: context
  - path: reports/yaml_record_review/Oxalic_Acid.md
    sha256: 5fea0e87d5d2e8d6689f4c94c4d68f7a4c7f166ea3fd8696f91ab278825e4e78
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
scope:
  description: Current validity of five diagnostic retention actions.
  selection: The five retained historical CAS claims identified in issue 1726.
  coverage: full
  population_size: 5
  reviewed_target_ids:
  - held-cas-0001139
  - held-cas-0001389
  - held-cas-0001639
  - held-cas-0001663
  - held-cas-0001956
  exclusions:
  - target: Two CAS withdrawals and all other mappings
    reason: The withdrawals require a genuine selected correction endpoint covering
      the candidate and a separate full-set assessment.
targets:
- target_id: held-cas-0001139
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001139
  label: MIM:0001139 to NCIT:C217928
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Furaltadone_Hydrochloride.yaml
    role: Current native ingredient owner
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 56e35b8cd5aa8956d4850c85631fa4dce5524316153793195f132777d477b63f
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001389
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001389
  label: MIM:0001389 to CHEBI:6109
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Kanamycin_Sulfate.yaml
    role: Current native ingredient owner
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 63ba1145d80e211db659173795dbb84ace8d303cc620c63b222cb672d13161a3
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001639
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001639
  label: MIM:0001639 to cas:89471-28-0
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml
    role: Current native ingredient owner
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 88dd3537115b783fd6b3bbfd8b7b16f637f736d43c8194ff2d7ea8685e75ca00
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001663
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001663
  label: MIM:0001663 to CHEBI:17158
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Methylglyoxal.yaml
    role: Current native ingredient owner
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: b14e95052f28e48b2fa371bdbad10a225d88ab4871757a290bbd72eb33d8b763
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001956
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001956
  label: MIM:0001956 to CHEBI:16995
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Oxalic_Acid.yaml
    role: Current native ingredient owner
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 035d96ce7aa026af72818cd1fada6c3f13976fd7f77b6b87a89bfc988761ede7
    description: Complete diagnostic CAS disposition
evidence:
- evidence_id: owner-1266
  kind: record_content
  reference: data/ingredients/mapped/Furaltadone_Hydrochloride.yaml
  snapshot_sha256: 7be5ca1c837dc8003680e81d72df056fbf2e69bf8c44e0208c682abef747d0e1
  accessed_at: '2026-12-09T04:47:57Z'
  locator: Permanent owner, active identifiers and chemical property; complete SSSOM
    position 1266
  support: supports
  summary: The owner retains the invalid CAS as a chemical property of furaltadone
    hydrochloride. The NCIT object does not validate that annotation.
- evidence_id: owner-1548
  kind: record_content
  reference: data/ingredients/mapped/Kanamycin_Sulfate.yaml
  snapshot_sha256: 445218d5336935d0186a08073985d850b2864dfe36d0ac0a334fbe0fbe089351
  accessed_at: '2026-12-09T04:47:57Z'
  locator: Permanent owner, active identifiers and chemical property; complete SSSOM
    position 1548
  support: supports
  summary: The sulfate owner and the emitted synonym still carry the transposed CAS.
    The selection cannot resolve sulfate form, names or selective-agent role.
- evidence_id: owner-1841
  kind: record_content
  reference: data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml
  snapshot_sha256: 25cbb95675ee8660b42cafbc1bfc8759e77c4e1444e78726f08e9e4aa8946d2e
  accessed_at: '2026-12-09T04:47:57Z'
  locator: Permanent owner, active identifiers and chemical property; complete SSSOM
    position 1841
  support: supports
  summary: The same invalid number is the owner primary, ontology grounding, chemical
    property and resolving legacy alias. The ambiguous imported label and checksum
    supply no verified replacement identity.
- evidence_id: owner-1868
  kind: record_content
  reference: data/ingredients/mapped/Methylglyoxal.yaml
  snapshot_sha256: 500cc73f11811daf04ee8b806bb3b5f23ac2ad078f9f44705dc36bbe2ab4723f
  accessed_at: '2026-12-09T04:47:57Z'
  locator: Permanent owner, active identifiers and chemical property; complete SSSOM
    position 1868
  support: supports
  summary: The methylglyoxal owner retains the invalid chemical property, which the
    complete row repeats as a synonym. Its independent ChEBI grounding does not support
    the erroneous number.
- evidence_id: owner-2173
  kind: record_content
  reference: data/ingredients/mapped/Oxalic_Acid.yaml
  snapshot_sha256: 427316df263ab014e9caa79523272728d39884dcb7ac5e842acd87cb42b34f25
  accessed_at: '2026-12-09T04:47:57Z'
  locator: Permanent owner, active identifiers and chemical property; complete SSSOM
    position 2173
  support: supports
  summary: The oxalic acid chemical property and emitted synonym both carry the invalid
    number. The ChEBI object does not establish this CAS annotation.
assessments:
- assessment_id: assessment-held-cas-0001139
  area: identity
  topic: Retention of the full invalid-CAS assertion under mandatory WITHHOLD
  outcome: supported
  summary: The owner retains the invalid CAS as a chemical property of furaltadone
    hydrochloride. The NCIT object does not validate that annotation.
  target_ids:
  - held-cas-0001139
  evidence_ids:
  - owner-1266
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Full historical row retained in diagnostic data
    evidence_ids:
    - owner-1266
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Scoped CAS claim at the acquired revision
    evidence_ids:
    - owner-1266
  - name: hold_disposition
    value: WITHHOLD
    definition: Complete row must be withheld from supported output
    evidence_ids:
    - owner-1266
- assessment_id: assessment-held-cas-0001389
  area: identity
  topic: Retention of the full invalid-CAS assertion under mandatory WITHHOLD
  outcome: supported
  summary: The sulfate owner and the emitted synonym still carry the transposed CAS.
    The selection cannot resolve sulfate form, names or selective-agent role.
  target_ids:
  - held-cas-0001389
  evidence_ids:
  - owner-1548
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Full historical row retained in diagnostic data
    evidence_ids:
    - owner-1548
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Scoped CAS claim at the acquired revision
    evidence_ids:
    - owner-1548
  - name: hold_disposition
    value: WITHHOLD
    definition: Complete row must be withheld from supported output
    evidence_ids:
    - owner-1548
- assessment_id: assessment-held-cas-0001639
  area: identity
  topic: Retention of the full invalid-CAS assertion under mandatory WITHHOLD
  outcome: supported
  summary: The same invalid number is the owner primary, ontology grounding, chemical
    property and resolving legacy alias. The ambiguous imported label and checksum
    supply no verified replacement identity.
  target_ids:
  - held-cas-0001639
  evidence_ids:
  - owner-1841
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Full historical row retained in diagnostic data
    evidence_ids:
    - owner-1841
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Scoped CAS claim at the acquired revision
    evidence_ids:
    - owner-1841
  - name: hold_disposition
    value: WITHHOLD
    definition: Complete row must be withheld from supported output
    evidence_ids:
    - owner-1841
- assessment_id: assessment-held-cas-0001663
  area: identity
  topic: Retention of the full invalid-CAS assertion under mandatory WITHHOLD
  outcome: supported
  summary: The methylglyoxal owner retains the invalid chemical property, which the
    complete row repeats as a synonym. Its independent ChEBI grounding does not support
    the erroneous number.
  target_ids:
  - held-cas-0001663
  evidence_ids:
  - owner-1868
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Full historical row retained in diagnostic data
    evidence_ids:
    - owner-1868
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Scoped CAS claim at the acquired revision
    evidence_ids:
    - owner-1868
  - name: hold_disposition
    value: WITHHOLD
    definition: Complete row must be withheld from supported output
    evidence_ids:
    - owner-1868
- assessment_id: assessment-held-cas-0001956
  area: identity
  topic: Retention of the full invalid-CAS assertion under mandatory WITHHOLD
  outcome: supported
  summary: The oxalic acid chemical property and emitted synonym both carry the invalid
    number. The ChEBI object does not establish this CAS annotation.
  target_ids:
  - held-cas-0001956
  evidence_ids:
  - owner-2173
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Full historical row retained in diagnostic data
    evidence_ids:
    - owner-2173
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Scoped CAS claim at the acquired revision
    evidence_ids:
    - owner-2173
  - name: hold_disposition
    value: WITHHOLD
    definition: Complete row must be withheld from supported output
    evidence_ids:
    - owner-2173
checks:
- check_id: canonical-owner-and-hold
  name: Complete row, owner, disposition and invalid-token validation
  required: true
  status: passed
  target_ids:
  - held-cas-0001139
  - held-cas-0001389
  - held-cas-0001639
  - held-cas-0001663
  - held-cas-0001956
  evidence_ids:
  - owner-1266
  - owner-1548
  - owner-1841
  - owner-1868
  - owner-2173
  summary: Checked each row and owner against the December decision and Git bytes,
    then ran the pin-verified Claw diagnostic selector on every complete row.
findings: []
actions: []
limitations:
- These assessments authorize only complete-row diagnostic retention at the acquired
  candidate. They cannot authorize replacement CAS numbers or a supported contribution
  to KG-Microbe.
- The full seven-entry diagnostic set requires its own exact native review pair and
  current source endpoint. This scoped report cannot be extended by appending two
  entries.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1726
- https://github.com/CultureBotAI/MediaIngredientMech/issues/753
```
