# Independent review of the current catalog scope for the cyclopentanol component

- Review: 20261209T054032Z-prospective-component-scope-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T05:37:00Z
- Finished UTC: 2026-12-09T05:40:32Z
- Reviewer: Codex, KG-Microbe ingredient integration skeptical assessor (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The current registry and aggregate records identify one standalone cyclopentanol owner. The scope is correct for that component reference inside MIM:0000794.

## Scope And Provenance

The selected reference_scope on one component of MIM:0000794.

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
| Independent resolution of the chemical identifier | passed | True | current-catalog-scope | The current catalog has exactly one primary owner for CHEBI:16133. The active composite and standalone records represent different materials. |
| Test the proposed action against held external use and historical authority | passed | True | current-catalog-scope | The canonical claim and reviewed hold agree at position 868. Applying this catalog-scope decision cannot settle the stale composite record notes or authorize its KGM equivalence. |

## Scientific And Domain Assessments

### Present component membership

scope: supported. Targets: current-catalog-scope.

Keep CHEBI:16133 as the component identifier and acknowledge its active standalone MIM owner. Preserve the held composite assertion and the gap in original assessed application evidence.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| payload | reports/prospective_component_scope_20261209/payload.json; MIM:0000794 | supports | The action is present-only and applies to one reference scope. |
| owner | data/ingredients/mapped/CyclopentanolCO2.yaml; components[component_id=CHEBI:16133] | supports | The selected ingredient is the cyclopentanol component of the composite, which also names carbon dioxide. |
| standalone | data/ingredients/mapped/Cyclopentanol.yaml; mim_id,identifier,ontology_mapping | supports | The separate cyclopentanol owner is MIM:0003370, with CHEBI:16133 as its primary and exact mapped identifier. |
| registry | data/ids/mim_id_registry.tsv; MIM:0000794 and MIM:0003370 | supports | Both permanent owners are active and have distinct identifiers. |
| lifecycle | data/ids/mim_id_lifecycle.tsv; MIM:0000794 and MIM:0003370 | supports | Neither permanent owner has a redirect or retirement entry. |
| mapped | data/curated/mapped_ingredients.yaml; identifier=CHEBI:16133 | supports | The mapped aggregate has one material with the selected chemical identifier. |
| unmapped | data/curated/unmapped_ingredients.yaml; identifier=CHEBI:16133 | supports | The remaining aggregate contributes no competing primary owner. |
| sssom | mappings/ingredient_mappings.sssom.tsv; source_position=868 | supports | The composite's only canonical assertion is its KG-local whole-material exactMatch. |
| hold | reports/successor_sssom_20261208/evidence/rows-008.json; entries.868 | supports | The complete assessment of that separate assertion retains WITHHOLD because of stale record notes. |
| observation | reports/original_cyclopentanol_scope_20261209/observation.json; original_change | supports | The original field and owner afterimage were observed. An assessed historical application remains unverified. |

## Limits And Additional Notes

- This assessment is specific to the selected current source field. It establishes no new source-to-external mapping or release approval. The reviewed input retains the original scope edit as an observed historical change.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T054032Z-prospective-component-scope-skeptic
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Independent review of the current catalog scope for the cyclopentanol component
started_at: '2026-12-09T05:37:00Z'
finished_at: '2026-12-09T05:40:32Z'
reviewer:
  identity: Codex, KG-Microbe ingredient integration skeptical assessor
  kind: agent
  independence: independent
  independence_basis: I did not author the prospective operation, its payload, the
    December material edit or its primary review. I previously recovered the historical
    observations. I independently checked the current registry, both aggregates and
    the separate held mapping for this decision.
skill: Independent current material catalog and identifier assessment
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support the present scope MIM_CATALOG for the CHEBI:16133 component
  only.
summary: The current registry and aggregate records identify one standalone cyclopentanol
  owner. The scope is correct for that component reference inside MIM:0000794.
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
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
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
  description: The selected reference_scope on one component of MIM:0000794.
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
- evidence_id: payload
  kind: record_content
  reference: reports/prospective_component_scope_20261209/payload.json
  locator: MIM:0000794
  snapshot_sha256: faf608c8ce1b59395569a5604b1d51e8ac4d02023d6b61abfa443d94803c0c0c
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The action is present-only and applies to one reference scope.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/CyclopentanolCO2.yaml
  locator: components[component_id=CHEBI:16133]
  snapshot_sha256: 66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The selected ingredient is the cyclopentanol component of the composite,
    which also names carbon dioxide.
- evidence_id: standalone
  kind: record_content
  reference: data/ingredients/mapped/Cyclopentanol.yaml
  locator: mim_id,identifier,ontology_mapping
  snapshot_sha256: abcc1862101b872bc3b9189ef440df17cc1e22e96663ef1e1d7c69c25c1180f1
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The separate cyclopentanol owner is MIM:0003370, with CHEBI:16133 as its
    primary and exact mapped identifier.
- evidence_id: registry
  kind: record_content
  reference: data/ids/mim_id_registry.tsv
  locator: MIM:0000794 and MIM:0003370
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: Both permanent owners are active and have distinct identifiers.
- evidence_id: lifecycle
  kind: record_content
  reference: data/ids/mim_id_lifecycle.tsv
  locator: MIM:0000794 and MIM:0003370
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: Neither permanent owner has a redirect or retirement entry.
- evidence_id: mapped
  kind: record_content
  reference: data/curated/mapped_ingredients.yaml
  locator: identifier=CHEBI:16133
  snapshot_sha256: 8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The mapped aggregate has one material with the selected chemical identifier.
- evidence_id: unmapped
  kind: record_content
  reference: data/curated/unmapped_ingredients.yaml
  locator: identifier=CHEBI:16133
  snapshot_sha256: 9593080fd464d3a3715e968c88f2c6f4138878aa7068034e982adfb9fecaa924
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The remaining aggregate contributes no competing primary owner.
- evidence_id: sssom
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  locator: source_position=868
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The composite's only canonical assertion is its KG-local whole-material
    exactMatch.
- evidence_id: hold
  kind: record_content
  reference: reports/successor_sssom_20261208/evidence/rows-008.json
  locator: entries.868
  snapshot_sha256: 274ba57f35092fd48bd8e451d9556d2f4656785043ede7b363beb571d15f70b2
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The complete assessment of that separate assertion retains WITHHOLD because
    of stale record notes.
- evidence_id: observation
  kind: record_content
  reference: reports/original_cyclopentanol_scope_20261209/observation.json
  locator: original_change
  snapshot_sha256: da2b13a9ce2ceecb6d2ce22e1a63d688aebcbd65909a67129b86727e84724a01
  accessed_at: '2026-12-09T05:40:32Z'
  support: supports
  summary: The original field and owner afterimage were observed. An assessed historical
    application remains unverified.
checks:
- check_id: identity
  name: Independent resolution of the chemical identifier
  required: true
  status: passed
  target_ids:
  - current-catalog-scope
  evidence_ids:
  - owner
  - standalone
  - mapped
  - unmapped
  - registry
  - lifecycle
  summary: The current catalog has exactly one primary owner for CHEBI:16133. The
    active composite and standalone records represent different materials.
- check_id: reach
  name: Test the proposed action against held external use and historical authority
  required: true
  status: passed
  target_ids:
  - current-catalog-scope
  evidence_ids:
  - payload
  - sssom
  - hold
  - observation
  summary: The canonical claim and reviewed hold agree at position 868. Applying this
    catalog-scope decision cannot settle the stale composite record notes or authorize
    its KGM equivalence.
assessments:
- assessment_id: disposition
  area: scope
  topic: Present component membership
  outcome: supported
  target_ids:
  - current-catalog-scope
  evidence_ids:
  - payload
  - owner
  - standalone
  - registry
  - lifecycle
  - mapped
  - unmapped
  - sssom
  - hold
  - observation
  dimensions:
  - name: action
    value: adopt_present_component_catalog_scope
    definition: The current catalog membership decision.
    evidence_ids:
    - payload
    - owner
    - standalone
    - registry
    - lifecycle
    - mapped
    - unmapped
    - sssom
    - hold
    - observation
  - name: owner
    value: MIM:0000794
    definition: The composite that contains the reviewed component.
    evidence_ids:
    - payload
    - owner
    - standalone
    - registry
    - lifecycle
    - mapped
    - unmapped
    - sssom
    - hold
    - observation
  - name: selection
    value: MIM:0000794
    definition: The stable record identified by the scoped operation.
    evidence_ids:
    - payload
    - owner
    - standalone
    - registry
    - lifecycle
    - mapped
    - unmapped
    - sssom
    - hold
    - observation
  - name: held_mapping
    value: 868:WITHHOLD
    definition: The independently checked composite assertion and its disposition.
    evidence_ids:
    - payload
    - owner
    - standalone
    - registry
    - lifecycle
    - mapped
    - unmapped
    - sssom
    - hold
    - observation
  - name: original_assessed_application
    value: absent
    definition: Availability of reviewed application evidence for the historical edit.
    evidence_ids:
    - payload
    - owner
    - standalone
    - registry
    - lifecycle
    - mapped
    - unmapped
    - sssom
    - hold
    - observation
  - name: effective
    value: present_only
    definition: The time scope of this assessment's authority.
    evidence_ids:
    - payload
    - owner
    - standalone
    - registry
    - lifecycle
    - mapped
    - unmapped
    - sssom
    - hold
    - observation
  summary: Keep CHEBI:16133 as the component identifier and acknowledge its active
    standalone MIM owner. Preserve the held composite assertion and the gap in original
    assessed application evidence.
findings: []
actions: []
limitations:
- This assessment is specific to the selected current source field. It establishes
  no new source-to-external mapping or release approval. The reviewed input retains
  the original scope edit as an observed historical change.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1734
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1742
```
