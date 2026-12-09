# Primary decision on the prospective catalog scope of the MIM:0000794 cyclopentanol component

- Review: 20261209T053803Z-prospective-component-scope-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T05:27:00Z
- Finished UTC: 2026-12-09T05:38:03Z
- Reviewer: Codex, MIM present-day source-scope primary assessor (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The existing cyclopentanol component already names CHEBI:16133. A distinct active standalone owner represents precisely that component. The requested action concerns the present catalog membership of this reference.

## Scope And Provenance

One existing component reference at the pinned 9,980-owner acquisition.

Selection: components[component_id=CHEBI:16133].reference_scope
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| current-catalog-scope | reports/prospective_component_scope_20261209/payload.json # MIM:0000794 | snapshot_row | Prospective component catalog scope |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Exact historical field delta and live standalone identity | passed | True | current-catalog-scope | Only reference_scope changed, and complete current partonomy passes. Replacing the owner by its original beforeimage produces precisely one STALE_EXTERNAL_SCOPE violation. |
| Held composite mapping and limits of historical evidence | passed | True | current-catalog-scope | The operation preserves the missing historical assessed application and current withholding of the composite exactMatch. |

## Scientific And Domain Assessments

### Present adoption of one component catalog reference

scope: supported. Targets: current-catalog-scope.

The reviewed present-day action retains separate identities for MIM:0003370 and MIM:0000794 and leaves position 868 withheld.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| selected | reports/prospective_component_scope_20261209/payload.json; MIM:0000794 | supports | Complete prospective operation, preserved historical gap and mapping hold. |
| owner | data/ingredients/mapped/CyclopentanolCO2.yaml; components[component_id=CHEBI:16133].reference_scope | supports | The compound in the first declared component of this composite is cyclopentanol. |
| registered | data/ingredients/mapped/Cyclopentanol.yaml; MIM:0003370 | supports | The separately registered material MIM:0003370 owns CHEBI:16133. |
| original | reports/original_cyclopentanol_scope_20261209/observation.json; original_change | supports | The earlier owner-postimage observation and aggregate roundtrips record this one-field change. |
| hold | reports/successor_sssom_20261208/evidence/rows-008.json; entries.868 | supports | Position 868 retains the composite's exactMatch WITHHOLD and its original reason. |
| semantics | MAPPING_SEMANTICS.md; component semantics | supports | A component relation retains independent material and composite identities. |

## Limits And Additional Notes

- This assessment covers the current source field only. The original assessed application is absent. The prospective action cannot establish retrospective authorization, whole-intake acceptance, or external mapping publication.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T053803Z-prospective-component-scope-primary
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Primary decision on the prospective catalog scope of the MIM:0000794 cyclopentanol
  component
started_at: '2026-12-09T05:27:00Z'
finished_at: '2026-12-09T05:38:03Z'
reviewer:
  identity: Codex, MIM present-day source-scope primary assessor
  kind: agent
  independence: self_review
  independence_basis: Authored the prospective operation and examined the original
    and current composite, present standalone material, row evidence and retained
    historical observation.
skill: Current MIM material and component review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Adopt the current MIM_CATALOG scope for this single component.
summary: The existing cyclopentanol component already names CHEBI:16133. A distinct
  active standalone owner represents precisely that component. The requested action
  concerns the present catalog membership of this reference.
source:
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/curated/mapped_ingredients.yaml
    sha256: 8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863
    role: context
  - path: data/curated/unmapped_ingredients.yaml
    sha256: 9593080fd464d3a3715e968c88f2c6f4138878aa7068034e982adfb9fecaa924
    role: context
  - path: data/curation_successor.json
    sha256: 2272ae571e3e6f70726227c0f2a28ec240731e24c89ae7955bb823d475ace2c1
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Cyclopentanol.yaml
    sha256: abcc1862101b872bc3b9189ef440df17cc1e22e96663ef1e1d7c69c25c1180f1
    role: context
  - path: data/ingredients/mapped/CyclopentanolCO2.yaml
    sha256: 66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c
    role: context
  - path: reports/defined_substrate_intake_20261208/README.md
    sha256: 80b2b875e8f9cf3204053cb60fb4658dc77390ca3fb602ce742044e37047f666
    role: context
  - path: reports/original_cyclopentanol_scope_20261209/observation.json
    sha256: da2b13a9ce2ceecb6d2ce22e1a63d688aebcbd65909a67129b86727e84724a01
    role: context
  - path: reports/prospective_component_scope_20261209/payload.json
    sha256: faf608c8ce1b59395569a5604b1d51e8ac4d02023d6b61abfa443d94803c0c0c
    role: target
  - path: reports/successor_sssom_20261208/evidence/rows-008.json
    sha256: 274ba57f35092fd48bd8e451d9556d2f4656785043ede7b363beb571d15f70b2
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
  - path: src/mediaingredientmech/validation/component_partonomy.py
    sha256: d2ec0640fb3d9bbb71d69cd285397a8b6a95876a199957c5b164908fec0f8696
    role: context
scope:
  description: One existing component reference at the pinned 9,980-owner acquisition.
  selection: components[component_id=CHEBI:16133].reference_scope
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - current-catalog-scope
targets:
- target_id: current-catalog-scope
  kind: snapshot_row
  label: Prospective component catalog scope
  path: reports/prospective_component_scope_20261209/payload.json
  selector: MIM:0000794
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: 802720f7361d8c1fdfc618005dbdd83324a0029c56bf243a14c876d2c5339162
    description: Exact prospective catalog-scope decision and retained source obligations
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: reports/prospective_component_scope_20261209/payload.json
    role: prospective source scope
evidence:
- evidence_id: selected
  kind: record_content
  reference: reports/prospective_component_scope_20261209/payload.json
  locator: MIM:0000794
  snapshot_sha256: faf608c8ce1b59395569a5604b1d51e8ac4d02023d6b61abfa443d94803c0c0c
  accessed_at: '2026-12-09T05:38:03Z'
  support: supports
  summary: Complete prospective operation, preserved historical gap and mapping hold.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/CyclopentanolCO2.yaml
  locator: components[component_id=CHEBI:16133].reference_scope
  snapshot_sha256: 66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c
  accessed_at: '2026-12-09T05:38:03Z'
  support: supports
  summary: The compound in the first declared component of this composite is cyclopentanol.
- evidence_id: registered
  kind: record_content
  reference: data/ingredients/mapped/Cyclopentanol.yaml
  locator: MIM:0003370
  snapshot_sha256: abcc1862101b872bc3b9189ef440df17cc1e22e96663ef1e1d7c69c25c1180f1
  accessed_at: '2026-12-09T05:38:03Z'
  support: supports
  summary: The separately registered material MIM:0003370 owns CHEBI:16133.
- evidence_id: original
  kind: record_content
  reference: reports/original_cyclopentanol_scope_20261209/observation.json
  locator: original_change
  snapshot_sha256: da2b13a9ce2ceecb6d2ce22e1a63d688aebcbd65909a67129b86727e84724a01
  accessed_at: '2026-12-09T05:38:03Z'
  support: supports
  summary: The earlier owner-postimage observation and aggregate roundtrips record
    this one-field change.
- evidence_id: hold
  kind: record_content
  reference: reports/successor_sssom_20261208/evidence/rows-008.json
  locator: entries.868
  snapshot_sha256: 274ba57f35092fd48bd8e451d9556d2f4656785043ede7b363beb571d15f70b2
  accessed_at: '2026-12-09T05:38:03Z'
  support: supports
  summary: Position 868 retains the composite's exactMatch WITHHOLD and its original
    reason.
- evidence_id: semantics
  kind: record_content
  reference: MAPPING_SEMANTICS.md
  locator: component semantics
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  accessed_at: '2026-12-09T05:38:03Z'
  support: supports
  summary: A component relation retains independent material and composite identities.
checks:
- check_id: scope
  name: Exact historical field delta and live standalone identity
  required: true
  status: passed
  target_ids:
  - current-catalog-scope
  evidence_ids:
  - owner
  - registered
  - original
  - semantics
  summary: Only reference_scope changed, and complete current partonomy passes. Replacing
    the owner by its original beforeimage produces precisely one STALE_EXTERNAL_SCOPE
    violation.
- check_id: authority
  name: Held composite mapping and limits of historical evidence
  required: true
  status: passed
  target_ids:
  - current-catalog-scope
  evidence_ids:
  - selected
  - original
  - hold
  summary: The operation preserves the missing historical assessed application and
    current withholding of the composite exactMatch.
assessments:
- assessment_id: disposition
  area: scope
  topic: Present adoption of one component catalog reference
  outcome: supported
  target_ids:
  - current-catalog-scope
  evidence_ids:
  - selected
  - owner
  - registered
  - original
  - hold
  - semantics
  dimensions:
  - name: action
    value: adopt_present_component_catalog_scope
    definition: Source operation assessed here.
    evidence_ids:
    - selected
    - owner
    - registered
    - original
    - hold
    - semantics
  - name: owner
    value: MIM:0000794
    definition: Permanent composite owner.
    evidence_ids:
    - selected
    - owner
    - registered
    - original
    - hold
    - semantics
  - name: selection
    value: MIM:0000794
    definition: Single owner whose current reference is assessed.
    evidence_ids:
    - selected
    - owner
    - registered
    - original
    - hold
    - semantics
  - name: held_mapping
    value: 868:WITHHOLD
    definition: Existing composite row and retained published decision.
    evidence_ids:
    - selected
    - owner
    - registered
    - original
    - hold
    - semantics
  - name: original_assessed_application
    value: absent
    definition: Authority recovered for the original historical operation.
    evidence_ids:
    - selected
    - owner
    - registered
    - original
    - hold
    - semantics
  - name: effective
    value: present_only
    definition: Time scope of this scientific decision.
    evidence_ids:
    - selected
    - owner
    - registered
    - original
    - hold
    - semantics
  summary: The reviewed present-day action retains separate identities for MIM:0003370
    and MIM:0000794 and leaves position 868 withheld.
findings: []
actions: []
limitations:
- This assessment covers the current source field only. The original assessed application
  is absent. The prospective action cannot establish retrospective authorization,
  whole-intake acceptance, or external mapping publication.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1734
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1649
```
