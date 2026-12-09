# Independent review of plain yeast extract at 27 MediaDive ingredient positions

- Review: 20261209T110542Z-yeast-extract-coordinates-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T10:57:00Z
- Finished UTC: 2026-12-09T11:05:42Z
- Reviewer: Codex /root, independent material reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Each selected original specifies unqualified, weighed yeast extract as a constituent. MIM:0002661 represents that undefined mixture at the level identified by the source. The supplier-specific dry biomass counterexample and preparation-specific materials stay outside this cohort.

## Scope And Provenance

Identity of the incoming material at the 27 listed original positions.

Selection: Original ingredient 16 at the fixed coordinate list and frozen provider snapshots. The enclosing media, supplier grades and recipes have separate identities.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base b1c55e3a7c4f59d6e014e348a25b8880a755ecbb.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/mediadive-release-inputs/solutions.json # {"coordinates_sha256":"ad6cc5d8718d40ece912a0ba8e32ce2a206f72789e6580226e463bbded7a4441","source_id":"mediadive.ingredient:16"} | snapshot_row | mediadive.ingredient:16 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Check the supplied material at all selected locations | passed | True | coordinate-cohort | All 27 original rows have the same ingredient identifier, literal name and positive mass in grams. Their only variable material fields express quantity. Each position has one matching complete embedded parent. |
| Distinguish extract from biomass, stock or grade-specific material | passed | True | coordinate-cohort | The catalogue and the registered undefined mixture agree on the stated material. Separate records distinguish baker's yeast biomass. The selected positions do not state a brand, preparation, optional alternative or concentration stock. |
| Read the reviewed external assertion and actual consumer state | passed | True | coordinate-cohort | Position 2976 remains withheld. The current KG source previously emitted its external target for all 1,876 positions. That output alone cannot establish material identity. |

## Scientific And Domain Assessments

### Whole material at the selected ingredient positions

identity: supported. Targets: coordinate-cohort.

Bind the 27 selected incoming materials to the existing generic yeast-extract owner. Record this source evidence at coordinate scope.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/mediadive-release-inputs/solutions.json | supports | All 27 listed positions independently recover source ingredient 16, the exact plain extract label and a positive amount expressed in grams. Each is a distinct constituent in a main solution, with no per-ingredient qualifiers or preparation instruction in its parent. |
| media_detailed | .temp/mediadive-release-inputs/media_detailed.json | supports | Every selected original has a single identical embedded parent in a single-solution record. The enclosing titles describe their media. Other extract types, where present as siblings, have their own ingredient rows. |
| catalog | .temp/mediadive-release-inputs/mediadive-catalog-download.json | supports | MediaDive's catalogue calls ingredient 16 yeast extract and lists CAS 8013-01-2. It gives no single-molecule formula or ChEBI identifier. |
| owner | data/ingredients/mapped/Yeast_Extract.yaml | supports | MIM:0002661 denotes the undefined mixture yeast extract and lists the unqualified source spelling as an exact synonym. Separate alias types record vendor wording, prepared forms and source text. |
| registry | data/ids/mim_id_registry.tsv | supports | The registry carries active permanent MIM:0002661 for yeast extract. It also carries distinct stock preparations. |
| dry | data/ingredients/mapped/dried_yeast_material.yaml | context_only | MIM:0003223 denotes dried yeast material. A separate source-16 coordinate records dry baker's yeast under the generic extract label. It requires separate resolution under MIM issue 1837. |
| baker | data/ingredients/mapped/Bakers_Yeast.yaml | context_only | MIM:0000440 denotes baker's yeast. The different organismal material warrants an independent comparison with the dried biomass owner. |
| mapping_review | reports/successor_sssom_20261208/mapping-review.json | supports | Release decision 2976 flags concentration-bearing and malformed aliases as well as a provisional nutritional role. No source-coordinate decision here requalifies those fields. |
| archive | .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz | supports | The selected package preserves the complete external assertion to FOODON:03315426 at canonical position 2976 as WITHHOLD, assertion digest 9fa0511125ace9b949bbad3529b7333a6337ced4008ccc6e5dcdf46354e40694. |
| graph | .temp/mediadive-release-inputs/edges.tsv | context_only | The frozen ordinary source graph retains the original ingredient rows and currently emits the FoodOn target for this source. The original source evidence supplies the identity decision. |
| census | .temp/mediadive-release-inputs/census.json | context_only | At KG ff04e84f8 all 1,876 source-16 positions carry the same external endpoint and await current ingredient identity review. |

## Limits And Additional Notes

- The source does not establish a manufacturer, lot or fixed molecular composition for the 27 accepted ingredients.
- The decision concerns the supplied ingredient. It conveys no composition, role, finished-medium or biological performance claim.
- Production coverage requires KG-Microbe to consume and verify these positions in its own published build.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T110542Z-yeast-extract-coordinates-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: batch
title: Independent review of plain yeast extract at 27 MediaDive ingredient positions
started_at: '2026-12-09T10:57:00Z'
finished_at: '2026-12-09T11:05:42Z'
reviewer:
  identity: Codex /root, independent material reviewer
  kind: agent
  model: GPT-6
  independence: independent
  independence_basis: I did not select these positions or author the primary scientific
    assessment. I examined the provider records and catalogue, the native MIM owners
    and the complete external decision. I also parameterized the technical graph check
    used in the intake. My source identity decision uses the two original source views
    and the native material definition.
skill: lbnl-mech-record-review, source-coordinate material identity
completion: completed
verdict: pass_with_limitations
scientific_review: true
summary: Each selected original specifies unqualified, weighed yeast extract as a
  constituent. MIM:0002661 represents that undefined mixture at the level identified
  by the source. The supplier-specific dry biomass counterexample and preparation-specific
  materials stay outside this cohort.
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
  - path: data/ingredients/mapped/Bakers_Yeast.yaml
    sha256: de9498865e4704c0a782dbfd481a1035006ef3e812972f9692c61f8d7029772e
    role: context
  - path: data/ingredients/mapped/dried_yeast_material.yaml
    sha256: 2cbbad7cd8971df451488ddd62c1af30beabd05e8668394731413b88901067c6
    role: context
  - path: data/ingredients/mapped/Yeast_Extract.yaml
    sha256: 4d4ebb3d838185ca291e1a592d5b7aaed05dbf7017320eef060f8466cecf79c2
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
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
scope:
  description: Identity of the incoming material at the 27 listed original positions.
  selection: Original ingredient 16 at the fixed coordinate list and frozen provider
    snapshots. The enclosing media, supplier grades and recipes have separate identities.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - coordinate-cohort
checks:
- check_id: source
  name: Check the supplied material at all selected locations
  required: true
  status: passed
  summary: All 27 original rows have the same ingredient identifier, literal name
    and positive mass in grams. Their only variable material fields express quantity.
    Each position has one matching complete embedded parent.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
- check_id: scope
  name: Distinguish extract from biomass, stock or grade-specific material
  required: true
  status: passed
  summary: The catalogue and the registered undefined mixture agree on the stated
    material. Separate records distinguish baker's yeast biomass. The selected positions
    do not state a brand, preparation, optional alternative or concentration stock.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - catalog
  - owner
  - dry
  - baker
  - registry
- check_id: release
  name: Read the reviewed external assertion and actual consumer state
  required: true
  status: passed
  summary: Position 2976 remains withheld. The current KG source previously emitted
    its external target for all 1,876 positions. That output alone cannot establish
    material identity.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - mapping_review
  - archive
  - graph
  - census
evidence:
- evidence_id: solutions
  kind: primary_source
  support: supports
  reference: .temp/mediadive-release-inputs/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T11:05:42Z'
  summary: All 27 listed positions independently recover source ingredient 16, the
    exact plain extract label and a positive amount expressed in grams. Each is a
    distinct constituent in a main solution, with no per-ingredient qualifiers or
    preparation instruction in its parent.
- evidence_id: media_detailed
  kind: primary_source
  support: supports
  reference: .temp/mediadive-release-inputs/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T11:05:42Z'
  summary: Every selected original has a single identical embedded parent in a single-solution
    record. The enclosing titles describe their media. Other extract types, where
    present as siblings, have their own ingredient rows.
- evidence_id: catalog
  kind: database
  support: supports
  reference: .temp/mediadive-release-inputs/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  accessed_at: '2026-12-09T11:05:42Z'
  summary: MediaDive's catalogue calls ingredient 16 yeast extract and lists CAS 8013-01-2.
    It gives no single-molecule formula or ChEBI identifier.
- evidence_id: owner
  kind: record_content
  support: supports
  reference: data/ingredients/mapped/Yeast_Extract.yaml
  snapshot_sha256: 4d4ebb3d838185ca291e1a592d5b7aaed05dbf7017320eef060f8466cecf79c2
  accessed_at: '2026-12-09T11:05:42Z'
  summary: MIM:0002661 denotes the undefined mixture yeast extract and lists the unqualified
    source spelling as an exact synonym. Separate alias types record vendor wording,
    prepared forms and source text.
- evidence_id: registry
  kind: record_content
  support: supports
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T11:05:42Z'
  summary: The registry carries active permanent MIM:0002661 for yeast extract. It
    also carries distinct stock preparations.
- evidence_id: dry
  kind: record_content
  support: context_only
  reference: data/ingredients/mapped/dried_yeast_material.yaml
  snapshot_sha256: 2cbbad7cd8971df451488ddd62c1af30beabd05e8668394731413b88901067c6
  accessed_at: '2026-12-09T11:05:42Z'
  summary: MIM:0003223 denotes dried yeast material. A separate source-16 coordinate
    records dry baker's yeast under the generic extract label. It requires separate
    resolution under MIM issue 1837.
- evidence_id: baker
  kind: record_content
  support: context_only
  reference: data/ingredients/mapped/Bakers_Yeast.yaml
  snapshot_sha256: de9498865e4704c0a782dbfd481a1035006ef3e812972f9692c61f8d7029772e
  accessed_at: '2026-12-09T11:05:42Z'
  summary: MIM:0000440 denotes baker's yeast. The different organismal material warrants
    an independent comparison with the dried biomass owner.
- evidence_id: mapping_review
  kind: prior_review
  support: supports
  reference: reports/successor_sssom_20261208/mapping-review.json
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  accessed_at: '2026-12-09T11:05:42Z'
  summary: Release decision 2976 flags concentration-bearing and malformed aliases
    as well as a provisional nutritional role. No source-coordinate decision here
    requalifies those fields.
- evidence_id: archive
  kind: prior_review
  support: supports
  reference: .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T11:05:42Z'
  summary: The selected package preserves the complete external assertion to FOODON:03315426
    at canonical position 2976 as WITHHOLD, assertion digest 9fa0511125ace9b949bbad3529b7333a6337ced4008ccc6e5dcdf46354e40694.
- evidence_id: graph
  kind: database
  support: context_only
  reference: .temp/mediadive-release-inputs/edges.tsv
  snapshot_sha256: 699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866
  accessed_at: '2026-12-09T11:05:42Z'
  summary: The frozen ordinary source graph retains the original ingredient rows and
    currently emits the FoodOn target for this source. The original source evidence
    supplies the identity decision.
- evidence_id: census
  kind: prior_review
  support: context_only
  reference: .temp/mediadive-release-inputs/census.json
  snapshot_sha256: c0e0bc8f09e5696f843db11ff07b33f64f1f8b17424092d09039ee22bc8c5163
  accessed_at: '2026-12-09T11:05:42Z'
  summary: At KG ff04e84f8 all 1,876 source-16 positions carry the same external endpoint
    and await current ingredient identity review.
assessments:
- assessment_id: disposition
  area: identity
  topic: Whole material at the selected ingredient positions
  outcome: supported
  summary: Bind the 27 selected incoming materials to the existing generic yeast-extract
    owner. Record this source evidence at coordinate scope.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - catalog
  - owner
  - registry
  - dry
  - baker
  - mapping_review
  - archive
  - graph
  - census
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Exactly the enumerated original positions for source 16.
    evidence_ids:
    - solutions
    - media_detailed
  - name: source_identity_disposition
    value: same_material
    definition: The separately weighed ingredient matches the undefined mixture described
      by the permanent owner.
    evidence_ids:
    - solutions
    - catalog
    - owner
  - name: source_remainder
    value: OPEN
    definition: The remaining 1,849 positions include supplier-specific, conditional,
      prepared and conflicting materials. Each requires appropriate source review.
    evidence_ids:
    - solutions
    - dry
    - baker
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: The release candidate retains its original decision to withhold this
      assertion.
    evidence_ids:
    - mapping_review
    - archive
findings: []
actions: []
limitations:
- The source does not establish a manufacturer, lot or fixed molecular composition
  for the 27 accepted ingredients.
- The decision concerns the supplied ingredient. It conveys no composition, role,
  finished-medium or biological performance claim.
- Production coverage requires KG-Microbe to consume and verify these positions in
  its own published build.
```
