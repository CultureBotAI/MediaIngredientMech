# Current catalog scope for the cyclopentanol component of MIM:0000794

- Review: 20261209T050419Z-cyclopentanol-catalog-component
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T05:03:45Z
- Finished UTC: 2026-12-09T05:04:19Z
- Reviewer: Codex, current MIM component-scope assessor (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The composite includes cyclopentanol by CHEBI:16133. The active standalone MIM:0003370 record represents that identity, so the current catalog scope is supported. The earlier scope edit preserved the component identifier, label, source and the other component.

## Scope And Provenance

Current catalog membership for one reference on MIM:0000794.

Selection: The single component whose identifier is CHEBI:16133.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| cyclopentanol-reference-scope | data/ingredients/mapped/CyclopentanolCO2.yaml # components[component_id=CHEBI:16133].reference_scope | maintained | MIM:0000794 cyclopentanol component catalog reference |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Single historical scope delta and current individual/aggregate owner parity | passed | True | cyclopentanol-reference-scope | Reconstructed the one-field delta and matched the two complete individual records to their unique aggregate entries. |
| Current native component partonomy | passed | True | cyclopentanol-reference-scope | The native partonomy validator accepted all 9,980 aggregate records, including the selected component and its active target. |

## Scientific And Domain Assessments

### Present catalog membership of the referenced component

scope: supported. Targets: cyclopentanol-reference-scope.

CHEBI:16133 resolves to active MIM:0003370. MIM:0000794 retains its own composite identity and its existing cyclopentanol relation.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| composite | data/ingredients/mapped/CyclopentanolCO2.yaml; components[component_id=CHEBI:16133] | supports | The current exact YAML retains the same cyclopentanol component with catalog scope. |
| part | data/ingredients/mapped/Cyclopentanol.yaml; identifier, ontology_mapping, mapping_status and mim_id | supports | The active standalone record grounds cyclopentanol to CHEBI:16133. |
| semantics | MAPPING_SEMANTICS.md; Component references and has-part semantics | supports | The catalog scope applies when an active material record represents the component identity. |
| prior | reports/defined_substrate_intake_20261208/README.md; Opening paragraph and issue 1649 | supports | The historical correction selected this one component reference after the standalone owner was registered. |

## Limits And Additional Notes

- This current field assessment does not supply the historical application receipt for the edit or authorize the proposed cross-lineage source endpoint. It covers neither whole-recipe equivalence, a source-to-MIM binding, nor external SSSOM release approval.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T050419Z-cyclopentanol-catalog-component
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Current catalog scope for the cyclopentanol component of MIM:0000794
started_at: '2026-12-09T05:03:45Z'
finished_at: '2026-12-09T05:04:19Z'
reviewer:
  identity: Codex, current MIM component-scope assessor
  kind: agent
  independence: self_review
  independence_basis: Inspected the retained change, current material records and
    native component rules while auditing the expanded source lineage.
skill: MIM component partonomy
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The current component reference_scope is MIM_CATALOG.
summary: The composite includes cyclopentanol by CHEBI:16133. The active standalone
  MIM:0003370 record represents that identity, so the current catalog scope is supported.
  The earlier scope edit preserved the component identifier, label, source and the
  other component.
source:
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  state: git_commit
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
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Cyclopentanol.yaml
    sha256: abcc1862101b872bc3b9189ef440df17cc1e22e96663ef1e1d7c69c25c1180f1
    role: context
  - path: data/ingredients/mapped/CyclopentanolCO2.yaml
    sha256: 66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c
    role: target
  - path: reports/defined_substrate_intake_20261208/README.md
    sha256: 80b2b875e8f9cf3204053cb60fb4658dc77390ca3fb602ce742044e37047f666
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
  - path: scripts/validate_component_partonomy.py
    sha256: 5a39cc6e2a26cddf0af8affdcb9efa856b07f5af24cda83bb369b9581ca757c9
    role: context
  - path: src/mediaingredientmech/validation/component_partonomy.py
    sha256: d2ec0640fb3d9bbb71d69cd285397a8b6a95876a199957c5b164908fec0f8696
    role: context
scope:
  description: Current catalog membership for one reference on MIM:0000794.
  selection: The single component whose identifier is CHEBI:16133.
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - cyclopentanol-reference-scope
targets:
- target_id: cyclopentanol-reference-scope
  kind: maintained
  label: MIM:0000794 cyclopentanol component catalog reference
  path: data/ingredients/mapped/CyclopentanolCO2.yaml
  selector: components[component_id=CHEBI:16133].reference_scope
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/CyclopentanolCO2.yaml
    role: Maintained composite owner
evidence:
- evidence_id: composite
  kind: record_content
  reference: data/ingredients/mapped/CyclopentanolCO2.yaml
  locator: components[component_id=CHEBI:16133]
  snapshot_sha256: 66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c
  accessed_at: '2026-12-09T05:04:19Z'
  support: supports
  summary: The current exact YAML retains the same cyclopentanol component with catalog
    scope.
- evidence_id: part
  kind: record_content
  reference: data/ingredients/mapped/Cyclopentanol.yaml
  locator: identifier, ontology_mapping, mapping_status and mim_id
  snapshot_sha256: abcc1862101b872bc3b9189ef440df17cc1e22e96663ef1e1d7c69c25c1180f1
  accessed_at: '2026-12-09T05:04:19Z'
  support: supports
  summary: The active standalone record grounds cyclopentanol to CHEBI:16133.
- evidence_id: semantics
  kind: record_content
  reference: MAPPING_SEMANTICS.md
  locator: Component references and has-part semantics
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  accessed_at: '2026-12-09T05:04:19Z'
  support: supports
  summary: The catalog scope applies when an active material record represents the
    component identity.
- evidence_id: prior
  kind: prior_review
  reference: reports/defined_substrate_intake_20261208/README.md
  locator: Opening paragraph and issue 1649
  snapshot_sha256: 80b2b875e8f9cf3204053cb60fb4658dc77390ca3fb602ce742044e37047f666
  accessed_at: '2026-12-09T05:04:19Z'
  support: supports
  summary: The historical correction selected this one component reference after the
    standalone owner was registered.
checks:
- check_id: delta
  name: Single historical scope delta and current individual/aggregate owner parity
  required: true
  status: passed
  target_ids:
  - cyclopentanol-reference-scope
  evidence_ids:
  - composite
  - part
  - prior
  summary: Reconstructed the one-field delta and matched the two complete individual
    records to their unique aggregate entries.
- check_id: native-partonomy
  name: Current native component partonomy
  required: true
  status: passed
  target_ids:
  - cyclopentanol-reference-scope
  evidence_ids:
  - composite
  - semantics
  summary: The native partonomy validator accepted all 9,980 aggregate records, including
    the selected component and its active target.
assessments:
- assessment_id: current-scope
  area: scope
  topic: Present catalog membership of the referenced component
  outcome: supported
  target_ids:
  - cyclopentanol-reference-scope
  evidence_ids:
  - composite
  - part
  - semantics
  - prior
  summary: CHEBI:16133 resolves to active MIM:0003370. MIM:0000794 retains its own
    composite identity and its existing cyclopentanol relation.
findings: []
actions: []
limitations:
- This current field assessment does not supply the historical application receipt
  for the edit or authorize the proposed cross-lineage source endpoint. It covers
  neither whole-recipe equivalence, a source-to-MIM binding, nor external SSSOM release
  approval.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1649
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1734
```
