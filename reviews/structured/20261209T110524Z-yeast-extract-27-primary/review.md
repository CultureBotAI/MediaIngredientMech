# Primary identity assessment of plain yeast extract at 27 MediaDive source positions

- Review: 20261209T110524Z-yeast-extract-27-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T11:03:05Z
- Finished UTC: 2026-12-09T11:05:24Z
- Reviewer: Codex /root/release_state, MediaDive yeast-extract primary reviewer (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The complete source records support the incoming ingredient as plain yeast extract at these 27 positions. Its permanent entry represents the generic mixture; supplier equivalence, chemical composition and exact FoodOn mapping retain their individual scopes.

## Scope And Provenance

Identity of the incoming constituent at the 27 enumerated original source positions.

Selection: {"coordinates_sha256":"ad6cc5d8718d40ece912a0ba8e32ce2a206f72789e6580226e463bbded7a4441","source_id":"mediadive.ingredient:16"}
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base b1c55e3a7c4f59d6e014e348a25b8880a755ecbb.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/mediadive-release-inputs/solutions.json # {"coordinates_sha256":"ad6cc5d8718d40ece912a0ba8e32ce2a206f72789e6580226e463bbded7a4441","source_id":"mediadive.ingredient:16"} | snapshot_row | mediadive.ingredient:16 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Match original constituents and their enclosing source context | passed | True | coordinate-cohort | I examined the whole source inventory. The 27 named constituents have one concordant parent copy apiece. Seven additional simple positions have title wording I deferred. |
| Distinguish plain extract from named preparation and supplier scope | passed | True | coordinate-cohort | The direct wording and source structure support the permanent generic extract at all selected positions. Branded products, named solutions, amount-qualified stocks and whole biomass are outside this decision. |
| Preserve the separate external disposition | passed | True | coordinate-cohort | The digest of the full held exact FoodOn row is unchanged. Its ontology relation, provisional role and inherited aliases receive no new authority. |

## Scientific And Domain Assessments

### Incoming yeast-extract material at 27 source coordinates

identity: supported. Targets: coordinate-cohort.

The supplied ingredient at each listed position has the material identity of the permanent generic yeast-extract entry.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/mediadive-release-inputs/solutions.json | supports | Each listed position names yeast extract, expresses its amount by mass, and has no ingredient qualifier or condition. The separate parent is a multicomponent medium. |
| media_detailed | .temp/mediadive-release-inputs/media_detailed.json | supports | Each selected row and its whole parent recur exactly once in the detailed source. The direct preparation, surrounding solution structure, medium description and reviewed titles give no evidence for a more specific supplied yeast material. |
| compounds | .temp/mediadive-release-inputs/compounds.json | supports | The original provider ingredient dictionary identifies source 16 as yeast extract. |
| catalogue | .temp/mediadive-release-inputs/mediadive-catalog-download.json | supports | The second catalogue records the same generic material, CAS 8013-01-2, and no formula or ChEBI ID. This corroborates the mixture's name. |
| owner | data/ingredients/mapped/Yeast_Extract.yaml | supports | The permanent MIM entry identifies yeast extract as an undefined mixture. Its commercial variants and concentration-truncated source synonym are insufficient to resolve the full provider population. |
| registry | data/ids/mim_id_registry.tsv | supports | The registry records MIM:0002661 as the active permanent yeast-extract identifier. |
| lifecycle | data/ids/mim_id_lifecycle.tsv | supports | The frozen lifecycle table contains no redirect for this identifier. |
| one_percent_stock | data/ingredients/mapped/jcm_1344_yeast_extract_1_percent_stock.yaml | supports | MIM:0003270 distinguishes a source-qualified yeast-extract stock. |
| branded_stock | data/ingredients/mapped/jcm_1435_oxoid_yeast_extract_10_percent_stock.yaml | supports | MIM:0003273 distinguishes a source-qualified, branded yeast-extract stock. |
| bakers_preparation | data/ingredients/mapped/nbrc_1407_boiled_bakers_yeast_extract.yaml | supports | MIM:0003312 distinguishes a source-qualified preparation of baker yeast. Whole yeast biomass also differs from its extract. |
| canonical | mappings/ingredient_mappings.sssom.tsv | supports | The original full assertion at 2976 proposes an exact relationship to FOODON:03315426. |
| mapping_review | reports/successor_sssom_20261208/mapping-review.json | supports | The final review withholds the full assertion because of unresolved preparation aliases and role scope. |
| archive | .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz | supports | The archived mapping disposition keeps the FoodOn exact row in the withheld partition. This source review retains the same row and disposition. |
| edges | .temp/mediadive-release-inputs/edges.tsv | supports | The source graph has one exact full source row at each of the 1,876 provider positions. Each currently emits the mechanical FoodOn endpoint. |
| census | .temp/mediadive-release-inputs/census.json | supports | The complete source census attributes zero verified ingredient identities to these 1,876 positions in the selected graph. |

## Limits And Additional Notes

- The decision covers the constituent. It gives no composition, molecular, nutritional-role, commercial-product, substitution, whole-medium, or production assertion.
- The provider label also occurs on other prepared products and on a conflicting biomass record in the open complement. FoodOn exact row 2976 remains withheld.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T110524Z-yeast-extract-27-primary
repository: CultureBotAI/MediaIngredientMech
kind: batch
title: Primary identity assessment of plain yeast extract at 27 MediaDive source positions
started_at: '2026-12-09T11:03:05Z'
finished_at: '2026-12-09T11:05:24Z'
reviewer:
  identity: Codex /root/release_state, MediaDive yeast-extract primary reviewer
  kind: agent
  independence: self_review
  independence_basis: I inspected the original records and wrote the cohort selector,
    including the seven deferred titles. I am the primary assessor of that proposal.
skill: lbnl-mech-record-review, source coordinate identity
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support the permanent MIM:0002661 ingredient at the 27 listed coordinates.
summary: The complete source records support the incoming ingredient as plain yeast
  extract at these 27 positions. Its permanent entry represents the generic mixture;
  supplier equivalence, chemical composition and exact FoodOn mapping retain their
  individual scopes.
source:
  git_revision: b1c55e3a7c4f59d6e014e348a25b8880a755ecbb
  state: working_tree
  inputs:
  - path: .temp/mediadive-release-inputs/census.json
    sha256: c0e0bc8f09e5696f843db11ff07b33f64f1f8b17424092d09039ee22bc8c5163
    role: context
  - path: .temp/mediadive-release-inputs/compounds.json
    sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
    role: context
  - path: .temp/mediadive-release-inputs/edges.tsv
    sha256: 699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866
    role: context
  - path: .temp/mediadive-release-inputs/media_detailed.json
    sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
    role: context
  - path: .temp/mediadive-release-inputs/mediadive-catalog-download.json
    sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
    role: context
  - path: .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz
    sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
    role: context
  - path: .temp/mediadive-release-inputs/solutions.json
    sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
    role: target
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Yeast_Extract.yaml
    sha256: 4d4ebb3d838185ca291e1a592d5b7aaed05dbf7017320eef060f8466cecf79c2
    role: context
  - path: data/ingredients/mapped/jcm_1344_yeast_extract_1_percent_stock.yaml
    sha256: f0ece42ffc64fb48f206cddc7510d90870fce9227e04109913cc0e73a9d1e3f3
    role: context
  - path: data/ingredients/mapped/jcm_1435_oxoid_yeast_extract_10_percent_stock.yaml
    sha256: 72de838a73a537cbf5f1ca2506f54b4e535ad195be7539774a75eb1aedb9623f
    role: context
  - path: data/ingredients/mapped/nbrc_1407_boiled_bakers_yeast_extract.yaml
    sha256: 3e11dd184347538b876a8fb3211a31457a9d21dab07b15a7f1e00260119c0b11
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: reports/successor_sssom_20261208/mediadive-yeast-extract/proposed-coordinate-request.json
    sha256: 11d351c5039266fe16587fcd32cc66c54d53bd7a3059c3b6eca5f51d764919b5
    role: context
scope:
  description: Identity of the incoming constituent at the 27 enumerated original
    source positions.
  selection: '{"coordinates_sha256":"ad6cc5d8718d40ece912a0ba8e32ce2a206f72789e6580226e463bbded7a4441","source_id":"mediadive.ingredient:16"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
targets:
- kind: snapshot_row
  label: mediadive.ingredient:16
  owner_paths:
  - path: data/ingredients/mapped/Yeast_Extract.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: proposed material owner for selected ingredient coordinates
  path: .temp/mediadive-release-inputs/solutions.json
  selector: '{"coordinates_sha256":"ad6cc5d8718d40ece912a0ba8e32ce2a206f72789e6580226e463bbded7a4441","source_id":"mediadive.ingredient:16"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
    sha256: ce251729d76f69f00991237769e7f0121c9dc160ba8541c1ed155185d5e4d0ac
  target_id: coordinate-cohort
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/mediadive-release-inputs/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: Each listed position names yeast extract, expresses its amount by mass,
    and has no ingredient qualifier or condition. The separate parent is a multicomponent
    medium.
- evidence_id: media_detailed
  kind: primary_source
  reference: .temp/mediadive-release-inputs/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: Each selected row and its whole parent recur exactly once in the detailed
    source. The direct preparation, surrounding solution structure, medium description
    and reviewed titles give no evidence for a more specific supplied yeast material.
- evidence_id: compounds
  kind: database
  reference: .temp/mediadive-release-inputs/compounds.json
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The original provider ingredient dictionary identifies source 16 as yeast
    extract.
- evidence_id: catalogue
  kind: database
  reference: .temp/mediadive-release-inputs/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The second catalogue records the same generic material, CAS 8013-01-2,
    and no formula or ChEBI ID. This corroborates the mixture's name.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Yeast_Extract.yaml
  snapshot_sha256: 4d4ebb3d838185ca291e1a592d5b7aaed05dbf7017320eef060f8466cecf79c2
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The permanent MIM entry identifies yeast extract as an undefined mixture.
    Its commercial variants and concentration-truncated source synonym are insufficient
    to resolve the full provider population.
- evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The registry records MIM:0002661 as the active permanent yeast-extract
    identifier.
- evidence_id: lifecycle
  kind: authority
  reference: data/ids/mim_id_lifecycle.tsv
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The frozen lifecycle table contains no redirect for this identifier.
- evidence_id: one_percent_stock
  kind: record_content
  reference: data/ingredients/mapped/jcm_1344_yeast_extract_1_percent_stock.yaml
  snapshot_sha256: f0ece42ffc64fb48f206cddc7510d90870fce9227e04109913cc0e73a9d1e3f3
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: MIM:0003270 distinguishes a source-qualified yeast-extract stock.
- evidence_id: branded_stock
  kind: record_content
  reference: data/ingredients/mapped/jcm_1435_oxoid_yeast_extract_10_percent_stock.yaml
  snapshot_sha256: 72de838a73a537cbf5f1ca2506f54b4e535ad195be7539774a75eb1aedb9623f
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: MIM:0003273 distinguishes a source-qualified, branded yeast-extract stock.
- evidence_id: bakers_preparation
  kind: record_content
  reference: data/ingredients/mapped/nbrc_1407_boiled_bakers_yeast_extract.yaml
  snapshot_sha256: 3e11dd184347538b876a8fb3211a31457a9d21dab07b15a7f1e00260119c0b11
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: MIM:0003312 distinguishes a source-qualified preparation of baker yeast.
    Whole yeast biomass also differs from its extract.
- evidence_id: canonical
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The original full assertion at 2976 proposes an exact relationship to FOODON:03315426.
- evidence_id: mapping_review
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The final review withholds the full assertion because of unresolved preparation
    aliases and role scope.
- evidence_id: archive
  kind: authority
  reference: .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The archived mapping disposition keeps the FoodOn exact row in the withheld
    partition. This source review retains the same row and disposition.
- evidence_id: edges
  kind: record_content
  reference: .temp/mediadive-release-inputs/edges.tsv
  snapshot_sha256: 699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The source graph has one exact full source row at each of the 1,876 provider
    positions. Each currently emits the mechanical FoodOn endpoint.
- evidence_id: census
  kind: prior_review
  reference: .temp/mediadive-release-inputs/census.json
  snapshot_sha256: c0e0bc8f09e5696f843db11ff07b33f64f1f8b17424092d09039ee22bc8c5163
  accessed_at: '2026-12-09T11:05:24Z'
  support: supports
  summary: The complete source census attributes zero verified ingredient identities
    to these 1,876 positions in the selected graph.
checks:
- check_id: source
  name: Match original constituents and their enclosing source context
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  - edges
  - census
  summary: I examined the whole source inventory. The 27 named constituents have one
    concordant parent copy apiece. Seven additional simple positions have title wording
    I deferred.
- check_id: material
  name: Distinguish plain extract from named preparation and supplier scope
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - catalogue
  - owner
  - registry
  - lifecycle
  - one_percent_stock
  - branded_stock
  - bakers_preparation
  summary: The direct wording and source structure support the permanent generic extract
    at all selected positions. Branded products, named solutions, amount-qualified
    stocks and whole biomass are outside this decision.
- check_id: external
  name: Preserve the separate external disposition
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - canonical
  - mapping_review
  - archive
  summary: The digest of the full held exact FoodOn row is unchanged. Its ontology
    relation, provisional role and inherited aliases receive no new authority.
assessments:
- assessment_id: disposition
  area: identity
  topic: Incoming yeast-extract material at 27 source coordinates
  outcome: supported
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  - catalogue
  - owner
  - registry
  - lifecycle
  - one_percent_stock
  - branded_stock
  - bakers_preparation
  - canonical
  - mapping_review
  - archive
  - edges
  - census
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Twenty-seven original constituent positions in the target digest.
    evidence_ids:
    - solutions
    - media_detailed
  - name: source_remainder
    value: OPEN
    definition: The 1,849 remaining positions retain their existing review state.
      They include specified stocks, source qualifications and a whole-biomass conflict.
    evidence_ids:
    - solutions
    - one_percent_stock
    - branded_stock
    - bakers_preparation
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: Archive position 2976 remains WITHHOLD.
    evidence_ids:
    - canonical
    - archive
    - mapping_review
  - name: source_identity_disposition
    value: same_material
    definition: I support the incoming plain yeast-extract mixture at these positions
      as MIM:0002661.
    evidence_ids:
    - solutions
    - media_detailed
    - compounds
    - catalogue
    - owner
    - registry
  summary: The supplied ingredient at each listed position has the material identity
    of the permanent generic yeast-extract entry.
findings: []
actions: []
limitations:
- The decision covers the constituent. It gives no composition, molecular, nutritional-role,
  commercial-product, substitution, whole-medium, or production assertion.
- The provider label also occurs on other prepared products and on a conflicting biomass
  record in the open complement. FoodOn exact row 2976 remains withheld.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1837
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985
```
