# Independent assessment of five successor invalid-CAS holds

- Review: 20261209T045551Z-successor-five-cas-independent
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T04:54:21Z
- Finished UTC: 2026-12-09T04:55:51Z
- Reviewer: Codex, independent December CAS hold reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Four rows export an invalid CAS alias on an ontology-grounded assertion. One uses the invalid CAS as both its identity target and alias.

## Scope And Provenance

Whole-row diagnostic retention for five withheld assertions

Selection: Five CAS holds in the December claims
Coverage: full; 5 reviewed / 5 in the declared population.
Source: working_tree at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| held-cas-0001139 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001139 | snapshot_row | MIM:0001139 |
| held-cas-0001389 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001389 | snapshot_row | MIM:0001389 |
| held-cas-0001639 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001639 | snapshot_row | MIM:0001639 |
| held-cas-0001663 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001663 | snapshot_row | MIM:0001663 |
| held-cas-0001956 | reports/successor_sssom_20261208/held-cas-diagnostic-claims.json # held-cas-0001956 | snapshot_row | MIM:0001956 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Independent CAS checksum and two complete withheld-row comparisons | passed | True | held-cas-0001139 | Position 1266, CAS 3759-92-1: weighted sum 120, calculated digit 0, stored digit 1. |
| Independent CAS checksum and two complete withheld-row comparisons | passed | True | held-cas-0001389 | Position 1548, CAS 25839-94-0: weighted sum 145, calculated digit 5, stored digit 0. |
| Independent CAS checksum and two complete withheld-row comparisons | passed | True | held-cas-0001639 | Position 1841, CAS 89471-28-0: weighted sum 173, calculated digit 3, stored digit 0. |
| Independent CAS checksum and two complete withheld-row comparisons | passed | True | held-cas-0001663 | Position 1868, CAS 79-98-8: weighted sum 81, calculated digit 1, stored digit 8. |
| Independent CAS checksum and two complete withheld-row comparisons | passed | True | held-cas-0001956 | Position 2173, CAS 144-62-1: weighted sum 47, calculated digit 7, stored digit 1. |

## Scientific And Domain Assessments

### Eligibility for diagnostic retention

identity: supported. Targets: held-cas-0001139.

The current hydrochloride record grounds to NCIT:C217928. The prior review records that its CAS lookup found no PubChem CID. The invalid CAS annotation still occupies the entire alias cell and the current record repeats it. Retain the whole row under hold.

### Eligibility for diagnostic retention

identity: supported. Targets: held-cas-0001389.

The owner and object identify kanamycin A sulfate. The archived ChEBI cross-reference differs by transposed digits from the exported CAS, which fails its check digit. The remaining sulfate aliases do not make the complete assertion suitable for release.

### Eligibility for diagnostic retention

identity: supported. Targets: held-cas-0001639.

The invalid CAS is the exact object and the alias. The native primary identifier, grounding and chemical property repeat the same string. The older favorable review accepted that internal agreement and describes skipping direct CAS validation. Independent arithmetic and the later archived calculation refute the identifier. Retain the material's permanent MIM identity and the whole-row hold.

### Eligibility for diagnostic retention

identity: supported. Targets: held-cas-0001663.

Methylglyoxal has a ChEBI grounding and a 2-Oxopropanal synonym. The exported CAS begins with 79 and fails its check digit. The earlier structure and database review reports a different CAS beginning with 78. Approve only diagnostic retention of the unchanged row.

### Eligibility for diagnostic retention

identity: supported. Targets: held-cas-0001956.

The owner grounds oxalic acid to CHEBI:16995. The only exported alias contains an invalid CAS ending in 1. The earlier ChEBI record review reports an accession ending in 7. The candidate repeats the rejected number and remains withheld.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| ref-1266-0 | data/ingredients/mapped/Furaltadone_Hydrochloride.yaml; MIM:0001139, full historical row 1266 | supports | Evidence read when reassessing diagnostic retention. Position 1266, CAS 3759-92-1: weighted sum 120, calculated digit 0, stored digit 1. |
| ref-1266-1 | reports/successor_sssom_20261208/december-dispositions.tsv; MIM:0001139, full historical row 1266 | supports | Evidence read when reassessing diagnostic retention. Position 1266, CAS 3759-92-1: weighted sum 120, calculated digit 0, stored digit 1. |
| ref-1266-2 | reports/yaml_record_review/Furaltadone_Hydrochloride.md; MIM:0001139, full historical row 1266 | context_only | Evidence read when reassessing diagnostic retention. Position 1266, CAS 3759-92-1: weighted sum 120, calculated digit 0, stored digit 1. |
| ref-1548-0 | data/ingredients/mapped/Kanamycin_Sulfate.yaml; MIM:0001389, full historical row 1548 | supports | Evidence read when reassessing diagnostic retention. Position 1548, CAS 25839-94-0: weighted sum 145, calculated digit 5, stored digit 0. |
| ref-1548-1 | reports/successor_sssom_20261208/december-dispositions.tsv; MIM:0001389, full historical row 1548 | supports | Evidence read when reassessing diagnostic retention. Position 1548, CAS 25839-94-0: weighted sum 145, calculated digit 5, stored digit 0. |
| ref-1548-2 | reports/yaml_record_review/Kanamycin_Sulfate.md; MIM:0001389, full historical row 1548 | context_only | Evidence read when reassessing diagnostic retention. Position 1548, CAS 25839-94-0: weighted sum 145, calculated digit 5, stored digit 0. |
| ref-1841-0 | data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml; MIM:0001639, full historical row 1841 | supports | Evidence read when reassessing diagnostic retention. Position 1841, CAS 89471-28-0: weighted sum 173, calculated digit 3, stored digit 0. |
| ref-1841-1 | reports/successor_sssom_20261208/december-dispositions.tsv; MIM:0001639, full historical row 1841 | supports | Evidence read when reassessing diagnostic retention. Position 1841, CAS 89471-28-0: weighted sum 173, calculated digit 3, stored digit 0. |
| ref-1841-2 | reports/yaml_record_review/Methyl-2-Hydroxy-Phenylproprionate.md; MIM:0001639, full historical row 1841 | context_only | Evidence read when reassessing diagnostic retention. Position 1841, CAS 89471-28-0: weighted sum 173, calculated digit 3, stored digit 0. |
| ref-1841-3 | reports/sssom_completion_20260921/mapping_review/cas-check-digit-evidence.json; MIM:0001639, full historical row 1841 | supports | Evidence read when reassessing diagnostic retention. Position 1841, CAS 89471-28-0: weighted sum 173, calculated digit 3, stored digit 0. |
| ref-1868-0 | data/ingredients/mapped/Methylglyoxal.yaml; MIM:0001663, full historical row 1868 | supports | Evidence read when reassessing diagnostic retention. Position 1868, CAS 79-98-8: weighted sum 81, calculated digit 1, stored digit 8. |
| ref-1868-1 | reports/successor_sssom_20261208/december-dispositions.tsv; MIM:0001663, full historical row 1868 | supports | Evidence read when reassessing diagnostic retention. Position 1868, CAS 79-98-8: weighted sum 81, calculated digit 1, stored digit 8. |
| ref-1868-2 | reports/yaml_record_review/Methylglyoxal.md; MIM:0001663, full historical row 1868 | context_only | Evidence read when reassessing diagnostic retention. Position 1868, CAS 79-98-8: weighted sum 81, calculated digit 1, stored digit 8. |
| ref-2173-0 | data/ingredients/mapped/Oxalic_Acid.yaml; MIM:0001956, full historical row 2173 | supports | Evidence read when reassessing diagnostic retention. Position 2173, CAS 144-62-1: weighted sum 47, calculated digit 7, stored digit 1. |
| ref-2173-1 | reports/successor_sssom_20261208/december-dispositions.tsv; MIM:0001956, full historical row 2173 | supports | Evidence read when reassessing diagnostic retention. Position 2173, CAS 144-62-1: weighted sum 47, calculated digit 7, stored digit 1. |
| ref-2173-2 | reports/yaml_record_review/Oxalic_Acid.md; MIM:0001956, full historical row 2173 | context_only | Evidence read when reassessing diagnostic retention. Position 2173, CAS 144-62-1: weighted sum 47, calculated digit 7, stored digit 1. |

## Limits And Additional Notes

- This review concerns diagnostic retention. Mapping support, replacement CAS assignments and publication require separate decisions.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T045551Z-successor-five-cas-independent
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Independent assessment of five successor invalid-CAS holds
started_at: '2026-12-09T04:54:21Z'
finished_at: '2026-12-09T04:55:51Z'
reviewer:
  identity: Codex, independent December CAS hold reviewer
  kind: agent
  independence: independent
  independence_basis: I performed the earlier whole-table comparison. A separate reviewer
    authored the five claims and their primary report. I checked the full source and
    reviewed the conflicting record evidence independently.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Require WITHHOLD for each complete diagnostic row.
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
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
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
summary: Four rows export an invalid CAS alias on an ontology-grounded assertion.
  One uses the invalid CAS as both its identity target and alias.
scope:
  description: Whole-row diagnostic retention for five withheld assertions
  selection: Five CAS holds in the December claims
  coverage: full
  population_size: 5
  reviewed_target_ids:
  - held-cas-0001139
  - held-cas-0001389
  - held-cas-0001639
  - held-cas-0001663
  - held-cas-0001956
  exclusions:
  - target: The two CAS retirements
    reason: Their native source-correction endpoint requires separate evidence.
targets:
- target_id: held-cas-0001139
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001139
  label: MIM:0001139
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Furaltadone_Hydrochloride.yaml
    role: Current MIM record
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 56e35b8cd5aa8956d4850c85631fa4dce5524316153793195f132777d477b63f
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001389
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001389
  label: MIM:0001389
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Kanamycin_Sulfate.yaml
    role: Current MIM record
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 63ba1145d80e211db659173795dbb84ace8d303cc620c63b222cb672d13161a3
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001639
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001639
  label: MIM:0001639
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml
    role: Current MIM record
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 88dd3537115b783fd6b3bbfd8b7b16f637f736d43c8194ff2d7ea8685e75ca00
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001663
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001663
  label: MIM:0001663
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Methylglyoxal.yaml
    role: Current MIM record
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: b14e95052f28e48b2fa371bdbad10a225d88ab4871757a290bbd72eb33d8b763
    description: Complete diagnostic CAS disposition
- target_id: held-cas-0001956
  kind: snapshot_row
  path: reports/successor_sssom_20261208/held-cas-diagnostic-claims.json
  selector: held-cas-0001956
  label: MIM:0001956
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Oxalic_Acid.yaml
    role: Current MIM record
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 035d96ce7aa026af72818cd1fada6c3f13976fd7f77b6b87a89bfc988761ede7
    description: Complete diagnostic CAS disposition
checks:
- check_id: check-held-cas-0001139
  name: Independent CAS checksum and two complete withheld-row comparisons
  required: true
  status: passed
  target_ids:
  - held-cas-0001139
  evidence_ids:
  - ref-1266-0
  - ref-1266-1
  - ref-1266-2
  summary: 'Position 1266, CAS 3759-92-1: weighted sum 120, calculated digit 0, stored
    digit 1.'
- check_id: check-held-cas-0001389
  name: Independent CAS checksum and two complete withheld-row comparisons
  required: true
  status: passed
  target_ids:
  - held-cas-0001389
  evidence_ids:
  - ref-1548-0
  - ref-1548-1
  - ref-1548-2
  summary: 'Position 1548, CAS 25839-94-0: weighted sum 145, calculated digit 5, stored
    digit 0.'
- check_id: check-held-cas-0001639
  name: Independent CAS checksum and two complete withheld-row comparisons
  required: true
  status: passed
  target_ids:
  - held-cas-0001639
  evidence_ids:
  - ref-1841-0
  - ref-1841-1
  - ref-1841-2
  - ref-1841-3
  summary: 'Position 1841, CAS 89471-28-0: weighted sum 173, calculated digit 3, stored
    digit 0.'
- check_id: check-held-cas-0001663
  name: Independent CAS checksum and two complete withheld-row comparisons
  required: true
  status: passed
  target_ids:
  - held-cas-0001663
  evidence_ids:
  - ref-1868-0
  - ref-1868-1
  - ref-1868-2
  summary: 'Position 1868, CAS 79-98-8: weighted sum 81, calculated digit 1, stored
    digit 8.'
- check_id: check-held-cas-0001956
  name: Independent CAS checksum and two complete withheld-row comparisons
  required: true
  status: passed
  target_ids:
  - held-cas-0001956
  evidence_ids:
  - ref-2173-0
  - ref-2173-1
  - ref-2173-2
  summary: 'Position 2173, CAS 144-62-1: weighted sum 47, calculated digit 7, stored
    digit 1.'
assessments:
- assessment_id: review-held-cas-0001139
  area: identity
  topic: Eligibility for diagnostic retention
  outcome: supported
  summary: The current hydrochloride record grounds to NCIT:C217928. The prior review
    records that its CAS lookup found no PubChem CID. The invalid CAS annotation still
    occupies the entire alias cell and the current record repeats it. Retain the whole
    row under hold.
  target_ids:
  - held-cas-0001139
  evidence_ids:
  - ref-1266-0
  - ref-1266-1
  - ref-1266-2
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Retain the original diagnostic row
    evidence_ids:
    - ref-1266-0
    - ref-1266-1
    - ref-1266-2
  - name: hold_disposition
    value: WITHHOLD
    definition: Entire row excluded from supported mappings
    evidence_ids:
    - ref-1266-0
    - ref-1266-1
    - ref-1266-2
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Decision limited to this input acquisition
    evidence_ids:
    - ref-1266-0
    - ref-1266-1
    - ref-1266-2
- assessment_id: review-held-cas-0001389
  area: identity
  topic: Eligibility for diagnostic retention
  outcome: supported
  summary: The owner and object identify kanamycin A sulfate. The archived ChEBI cross-reference
    differs by transposed digits from the exported CAS, which fails its check digit.
    The remaining sulfate aliases do not make the complete assertion suitable for
    release.
  target_ids:
  - held-cas-0001389
  evidence_ids:
  - ref-1548-0
  - ref-1548-1
  - ref-1548-2
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Retain the original diagnostic row
    evidence_ids:
    - ref-1548-0
    - ref-1548-1
    - ref-1548-2
  - name: hold_disposition
    value: WITHHOLD
    definition: Entire row excluded from supported mappings
    evidence_ids:
    - ref-1548-0
    - ref-1548-1
    - ref-1548-2
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Decision limited to this input acquisition
    evidence_ids:
    - ref-1548-0
    - ref-1548-1
    - ref-1548-2
- assessment_id: review-held-cas-0001639
  area: identity
  topic: Eligibility for diagnostic retention
  outcome: supported
  summary: The invalid CAS is the exact object and the alias. The native primary identifier,
    grounding and chemical property repeat the same string. The older favorable review
    accepted that internal agreement and describes skipping direct CAS validation.
    Independent arithmetic and the later archived calculation refute the identifier.
    Retain the material's permanent MIM identity and the whole-row hold.
  target_ids:
  - held-cas-0001639
  evidence_ids:
  - ref-1841-0
  - ref-1841-1
  - ref-1841-2
  - ref-1841-3
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Retain the original diagnostic row
    evidence_ids:
    - ref-1841-0
    - ref-1841-1
    - ref-1841-2
    - ref-1841-3
  - name: hold_disposition
    value: WITHHOLD
    definition: Entire row excluded from supported mappings
    evidence_ids:
    - ref-1841-0
    - ref-1841-1
    - ref-1841-2
    - ref-1841-3
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Decision limited to this input acquisition
    evidence_ids:
    - ref-1841-0
    - ref-1841-1
    - ref-1841-2
    - ref-1841-3
- assessment_id: review-held-cas-0001663
  area: identity
  topic: Eligibility for diagnostic retention
  outcome: supported
  summary: Methylglyoxal has a ChEBI grounding and a 2-Oxopropanal synonym. The exported
    CAS begins with 79 and fails its check digit. The earlier structure and database
    review reports a different CAS beginning with 78. Approve only diagnostic retention
    of the unchanged row.
  target_ids:
  - held-cas-0001663
  evidence_ids:
  - ref-1868-0
  - ref-1868-1
  - ref-1868-2
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Retain the original diagnostic row
    evidence_ids:
    - ref-1868-0
    - ref-1868-1
    - ref-1868-2
  - name: hold_disposition
    value: WITHHOLD
    definition: Entire row excluded from supported mappings
    evidence_ids:
    - ref-1868-0
    - ref-1868-1
    - ref-1868-2
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Decision limited to this input acquisition
    evidence_ids:
    - ref-1868-0
    - ref-1868-1
    - ref-1868-2
- assessment_id: review-held-cas-0001956
  area: identity
  topic: Eligibility for diagnostic retention
  outcome: supported
  summary: The owner grounds oxalic acid to CHEBI:16995. The only exported alias contains
    an invalid CAS ending in 1. The earlier ChEBI record review reports an accession
    ending in 7. The candidate repeats the rejected number and remains withheld.
  target_ids:
  - held-cas-0001956
  evidence_ids:
  - ref-2173-0
  - ref-2173-1
  - ref-2173-2
  dimensions:
  - name: cas_disposition
    value: RETAIN_INVALID_CAS_WITHHOLD
    definition: Retain the original diagnostic row
    evidence_ids:
    - ref-2173-0
    - ref-2173-1
    - ref-2173-2
  - name: hold_disposition
    value: WITHHOLD
    definition: Entire row excluded from supported mappings
    evidence_ids:
    - ref-2173-0
    - ref-2173-1
    - ref-2173-2
  - name: diagnostic_scope
    value: diagnostic_candidate_only
    definition: Decision limited to this input acquisition
    evidence_ids:
    - ref-2173-0
    - ref-2173-1
    - ref-2173-2
evidence:
- evidence_id: ref-1266-0
  kind: record_content
  reference: data/ingredients/mapped/Furaltadone_Hydrochloride.yaml
  snapshot_sha256: 7be5ca1c837dc8003680e81d72df056fbf2e69bf8c44e0208c682abef747d0e1
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001139, full historical row 1266
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1266, CAS
    3759-92-1: weighted sum 120, calculated digit 0, stored digit 1.'
- evidence_id: ref-1266-1
  kind: prior_review
  reference: reports/successor_sssom_20261208/december-dispositions.tsv
  snapshot_sha256: f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001139, full historical row 1266
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1266, CAS
    3759-92-1: weighted sum 120, calculated digit 0, stored digit 1.'
- evidence_id: ref-1266-2
  kind: prior_review
  reference: reports/yaml_record_review/Furaltadone_Hydrochloride.md
  snapshot_sha256: 4fe409820f79b03a7a779764bc8adf1fd3af60ccd368bf1e5e9f48efd8367241
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001139, full historical row 1266
  support: context_only
  summary: 'Evidence read when reassessing diagnostic retention. Position 1266, CAS
    3759-92-1: weighted sum 120, calculated digit 0, stored digit 1.'
- evidence_id: ref-1548-0
  kind: record_content
  reference: data/ingredients/mapped/Kanamycin_Sulfate.yaml
  snapshot_sha256: 445218d5336935d0186a08073985d850b2864dfe36d0ac0a334fbe0fbe089351
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001389, full historical row 1548
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1548, CAS
    25839-94-0: weighted sum 145, calculated digit 5, stored digit 0.'
- evidence_id: ref-1548-1
  kind: prior_review
  reference: reports/successor_sssom_20261208/december-dispositions.tsv
  snapshot_sha256: f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001389, full historical row 1548
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1548, CAS
    25839-94-0: weighted sum 145, calculated digit 5, stored digit 0.'
- evidence_id: ref-1548-2
  kind: prior_review
  reference: reports/yaml_record_review/Kanamycin_Sulfate.md
  snapshot_sha256: 6ccd007af05634cdb0484f80410162e4043176dc9fd7996aba3b610d4348afd7
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001389, full historical row 1548
  support: context_only
  summary: 'Evidence read when reassessing diagnostic retention. Position 1548, CAS
    25839-94-0: weighted sum 145, calculated digit 5, stored digit 0.'
- evidence_id: ref-1841-0
  kind: record_content
  reference: data/ingredients/mapped/Methyl-2-Hydroxy-Phenylproprionate.yaml
  snapshot_sha256: 25cbb95675ee8660b42cafbc1bfc8759e77c4e1444e78726f08e9e4aa8946d2e
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001639, full historical row 1841
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1841, CAS
    89471-28-0: weighted sum 173, calculated digit 3, stored digit 0.'
- evidence_id: ref-1841-1
  kind: prior_review
  reference: reports/successor_sssom_20261208/december-dispositions.tsv
  snapshot_sha256: f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001639, full historical row 1841
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1841, CAS
    89471-28-0: weighted sum 173, calculated digit 3, stored digit 0.'
- evidence_id: ref-1841-2
  kind: prior_review
  reference: reports/yaml_record_review/Methyl-2-Hydroxy-Phenylproprionate.md
  snapshot_sha256: 100969056a1f92ac8ad1b06e4203be534223601c08dbc108953758f05c4f7890
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001639, full historical row 1841
  support: context_only
  summary: 'Evidence read when reassessing diagnostic retention. Position 1841, CAS
    89471-28-0: weighted sum 173, calculated digit 3, stored digit 0.'
- evidence_id: ref-1841-3
  kind: prior_review
  reference: reports/sssom_completion_20260921/mapping_review/cas-check-digit-evidence.json
  snapshot_sha256: c7cd8f0d9b36cc11ae19ea129a1e9a9e4d828a938af41e27612695254b1003fb
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001639, full historical row 1841
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1841, CAS
    89471-28-0: weighted sum 173, calculated digit 3, stored digit 0.'
- evidence_id: ref-1868-0
  kind: record_content
  reference: data/ingredients/mapped/Methylglyoxal.yaml
  snapshot_sha256: 500cc73f11811daf04ee8b806bb3b5f23ac2ad078f9f44705dc36bbe2ab4723f
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001663, full historical row 1868
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1868, CAS
    79-98-8: weighted sum 81, calculated digit 1, stored digit 8.'
- evidence_id: ref-1868-1
  kind: prior_review
  reference: reports/successor_sssom_20261208/december-dispositions.tsv
  snapshot_sha256: f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001663, full historical row 1868
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 1868, CAS
    79-98-8: weighted sum 81, calculated digit 1, stored digit 8.'
- evidence_id: ref-1868-2
  kind: prior_review
  reference: reports/yaml_record_review/Methylglyoxal.md
  snapshot_sha256: b575cd7e152c9b91f4ce3e055396c7129b9df081e428fe569cec2f9270eda231
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001663, full historical row 1868
  support: context_only
  summary: 'Evidence read when reassessing diagnostic retention. Position 1868, CAS
    79-98-8: weighted sum 81, calculated digit 1, stored digit 8.'
- evidence_id: ref-2173-0
  kind: record_content
  reference: data/ingredients/mapped/Oxalic_Acid.yaml
  snapshot_sha256: 427316df263ab014e9caa79523272728d39884dcb7ac5e842acd87cb42b34f25
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001956, full historical row 2173
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 2173, CAS
    144-62-1: weighted sum 47, calculated digit 7, stored digit 1.'
- evidence_id: ref-2173-1
  kind: prior_review
  reference: reports/successor_sssom_20261208/december-dispositions.tsv
  snapshot_sha256: f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001956, full historical row 2173
  support: supports
  summary: 'Evidence read when reassessing diagnostic retention. Position 2173, CAS
    144-62-1: weighted sum 47, calculated digit 7, stored digit 1.'
- evidence_id: ref-2173-2
  kind: prior_review
  reference: reports/yaml_record_review/Oxalic_Acid.md
  snapshot_sha256: 5fea0e87d5d2e8d6689f4c94c4d68f7a4c7f166ea3fd8696f91ab278825e4e78
  accessed_at: '2026-12-09T04:55:51Z'
  locator: MIM:0001956, full historical row 2173
  support: context_only
  summary: 'Evidence read when reassessing diagnostic retention. Position 2173, CAS
    144-62-1: weighted sum 47, calculated digit 7, stored digit 1.'
findings: []
actions: []
limitations:
- This review concerns diagnostic retention. Mapping support, replacement CAS assignments
  and publication require separate decisions.
```
