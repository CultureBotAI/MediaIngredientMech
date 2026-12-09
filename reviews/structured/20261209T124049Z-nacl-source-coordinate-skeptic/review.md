# Independent sodium chloride source-coordinate review

- Review: 20261209T124049Z-nacl-source-coordinate-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T12:38:00Z
- Finished UTC: 2026-12-09T12:40:49Z
- Reviewer: Codex /root/release_state, source identity reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Both original views identify plain sodium chloride. The ordinal is a constituent of an enclosing mixture and agrees with the registered single-ingredient owner.

## Scope And Provenance

One specified source-coordinate identity.

Selection: {"coordinates_sha256":"844117368ef53f7613bc9ff9142d1af17d3f85a453fc2e95a6ecf441568cb56b","source_id":"mediadive.ingredient:43"}
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base f44d85ed0eb0d8a63979a36eccab4f58c293bbb3.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/mediadive-release-inputs/solutions.json # {"coordinates_sha256":"844117368ef53f7613bc9ff9142d1af17d3f85a453fc2e95a6ecf441568cb56b","source_id":"mediadive.ingredient:43"} | snapshot_row | mediadive.ingredient:43 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Independently reconstruct both provider inventories | passed | True | coordinate-cohort | All 1,654 original positions and 2,170 embedded copies agree. The sole selected occurrence has one embedded copy; 1,653 positions remain open. |
| Compare plain material with preparations and alternative owners | passed | True | coordinate-cohort | The supplied constituent is plain sodium chloride. The enclosing mixture, sodium chlorate, saline concentration and supplier preparations have different scopes. |
| Read the canonical row, decision and original archive | passed | True | coordinate-cohort | The external exact assertion at 2048 remains wholly withheld, including preparation and procurement labels. |

## Scientific And Domain Assessments

### Plain sodium chloride supplied as one medium constituent

identity: supported. Targets: coordinate-cohort.

The material at mediadive.solution:171#recipe/3 warrants the registered plain NaCl ID MIM:0001837.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/mediadive-release-inputs/solutions.json | supports | The third numbered ingredient of solution 171 is the measured constituent NaCl. Its row has no supplied-form qualification. |
| media_detailed | .temp/mediadive-release-inputs/media_detailed.json | supports | The one embedded copy agrees on the entire parent and row. The medium title distinguishes agar or broth containing NaCl from the salt ingredient. |
| compounds | .temp/mediadive-release-inputs/compounds.json | supports | Native ingredient record 43 has the name NaCl. |
| catalogue | .temp/mediadive-release-inputs/mediadive-catalog-download.json | supports | The original provider catalogue lists NaCl, formula ClNa and CAS 7647-14-5 under ingredient 43. |
| owner | data/ingredients/mapped/Nacl.yaml | supports | MIM:0001837 names the single ingredient NaCl and records CAS 7647-14-5. The record separates its sodium chloride synonym from raw preparation and supplier labels. |
| registry | data/ids/mim_id_registry.tsv | supports | The NaCl owner has an active permanent ID and no replacement. |
| named_medium | data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml | supports | MIM:0002722 is a complete named NaCl medium. Its name does not identify the incoming salt constituent. |
| lifecycle | data/ids/mim_id_lifecycle.tsv | supports | The selected ID has no redirect. |
| canonical | mappings/ingredient_mappings.sssom.tsv | supports | Whole row 2048 contains concentration and supplier label tokens alongside the proposed external relation. |
| mapping_review | reports/successor_sssom_20261208/mapping-review.json | supports | The final canonical owner review withholds row 2048. |
| archive | .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz | supports | The complete held row has SHA-256 0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1 and the supported partition contains zero MIM:0001837 to CHEBI:26710 rows. |
| chlorate | https://github.com/CultureBotAI/MediaIngredientMech/blob/f44d85ed0eb0d8a63979a36eccab4f58c293bbb3/data/ingredients/mapped/Naclo3.yaml | supports | MIM:0001838 is sodium chlorate, whose formula includes three oxygens. |
| seawater | https://github.com/CultureBotAI/MediaIngredientMech/blob/f44d85ed0eb0d8a63979a36eccab4f58c293bbb3/data/ingredients/mapped/Artificial_seawater.yaml | supports | MIM:0000387 describes artificial seawater, a multi-constituent material. |

## Limits And Additional Notes

- The decision concerns the original constituent only. Salt purity, commercial grade, the parent mixture, other positions and KGM production approval require separate evidence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T124049Z-nacl-source-coordinate-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent sodium chloride source-coordinate review
started_at: '2026-12-09T12:38:00Z'
finished_at: '2026-12-09T12:40:49Z'
reviewer:
  identity: Codex /root/release_state, source identity reviewer
  kind: agent
  independence: independent
  independence_basis: I previously reviewed the provisional graph canary. I independently
    reopened both source views, the native owner and archive for this vote, and did
    not write the proposal or the primary assessment.
skill: lbnl-mech-record-review, source identity
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support MIM:0001837 for the single listed NaCl constituent.
summary: Both original views identify plain sodium chloride. The ordinal is a constituent
  of an enclosing mixture and agrees with the registered single-ingredient owner.
source:
  git_revision: f44d85ed0eb0d8a63979a36eccab4f58c293bbb3
  state: working_tree
  inputs:
  - path: .temp/mediadive-release-inputs/compounds.json
    sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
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
  - path: data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml
    sha256: 6b7e7c1ac17563f97820c1be38f097f9abb6fef44bf4ae639acfdff6569e9be6
    role: context
  - path: data/ingredients/mapped/Nacl.yaml
    sha256: cb0278d64ef3218f5ee194f0f3e5cbc50b9bfd1245bf8271406f059c2b3db438
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
scope:
  description: One specified source-coordinate identity.
  selection: '{"coordinates_sha256":"844117368ef53f7613bc9ff9142d1af17d3f85a453fc2e95a6ecf441568cb56b","source_id":"mediadive.ingredient:43"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
targets:
- target_id: coordinate-cohort
  kind: snapshot_row
  path: .temp/mediadive-release-inputs/solutions.json
  selector: '{"coordinates_sha256":"844117368ef53f7613bc9ff9142d1af17d3f85a453fc2e95a6ecf441568cb56b","source_id":"mediadive.ingredient:43"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    sha256: e61c8636be511f328009ad47205523999a96f3498bd0287451f77ab030dab0b4
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
  label: mediadive.ingredient:43
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nacl.yaml
    role: proposed material owner for selected ingredient coordinates
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/mediadive-release-inputs/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The third numbered ingredient of solution 171 is the measured constituent
    NaCl. Its row has no supplied-form qualification.
- evidence_id: media_detailed
  kind: primary_source
  reference: .temp/mediadive-release-inputs/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The one embedded copy agrees on the entire parent and row. The medium title
    distinguishes agar or broth containing NaCl from the salt ingredient.
- evidence_id: compounds
  kind: database
  reference: .temp/mediadive-release-inputs/compounds.json
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: Native ingredient record 43 has the name NaCl.
- evidence_id: catalogue
  kind: database
  reference: .temp/mediadive-release-inputs/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The original provider catalogue lists NaCl, formula ClNa and CAS 7647-14-5
    under ingredient 43.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Nacl.yaml
  snapshot_sha256: cb0278d64ef3218f5ee194f0f3e5cbc50b9bfd1245bf8271406f059c2b3db438
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: MIM:0001837 names the single ingredient NaCl and records CAS 7647-14-5.
    The record separates its sodium chloride synonym from raw preparation and supplier
    labels.
- evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The NaCl owner has an active permanent ID and no replacement.
- evidence_id: named_medium
  kind: record_content
  reference: data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml
  snapshot_sha256: 6b7e7c1ac17563f97820c1be38f097f9abb6fef44bf4ae639acfdff6569e9be6
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: MIM:0002722 is a complete named NaCl medium. Its name does not identify
    the incoming salt constituent.
- evidence_id: lifecycle
  kind: authority
  reference: data/ids/mim_id_lifecycle.tsv
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The selected ID has no redirect.
- evidence_id: canonical
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: Whole row 2048 contains concentration and supplier label tokens alongside
    the proposed external relation.
- evidence_id: mapping_review
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The final canonical owner review withholds row 2048.
- evidence_id: archive
  kind: authority
  reference: .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  support: supports
  accessed_at: '2026-12-09T12:40:49Z'
  summary: The complete held row has SHA-256 0c8769ed4b891e7f340c435a7fd0b1dc9b34d7cffefb2be3c69ab82c5ffe16b1
    and the supported partition contains zero MIM:0001837 to CHEBI:26710 rows.
- evidence_id: chlorate
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/f44d85ed0eb0d8a63979a36eccab4f58c293bbb3/data/ingredients/mapped/Naclo3.yaml
  snapshot_sha256: 78b0410c19e67440cf8918a4736c9fac90d9ec213aa4f938bf2030d71b4cd453
  accessed_at: '2026-12-09T12:40:49Z'
  support: supports
  summary: MIM:0001838 is sodium chlorate, whose formula includes three oxygens.
- evidence_id: seawater
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/f44d85ed0eb0d8a63979a36eccab4f58c293bbb3/data/ingredients/mapped/Artificial_seawater.yaml
  snapshot_sha256: 707b9ba3a30e3390b4a307840f71d6f617ac2e695a6414f0dfcb9a309d8acee6
  accessed_at: '2026-12-09T12:40:49Z'
  support: supports
  summary: MIM:0000387 describes artificial seawater, a multi-constituent material.
checks:
- check_id: population
  name: Independently reconstruct both provider inventories
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  summary: All 1,654 original positions and 2,170 embedded copies agree. The sole
    selected occurrence has one embedded copy; 1,653 positions remain open.
- check_id: identity
  name: Compare plain material with preparations and alternative owners
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - owner
  - catalogue
  - chlorate
  - seawater
  - named_medium
  - registry
  - lifecycle
  summary: The supplied constituent is plain sodium chloride. The enclosing mixture,
    sodium chlorate, saline concentration and supplier preparations have different
    scopes.
- check_id: archive
  name: Read the canonical row, decision and original archive
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - canonical
  - mapping_review
  - archive
  summary: The external exact assertion at 2048 remains wholly withheld, including
    preparation and procurement labels.
assessments:
- assessment_id: disposition
  area: identity
  topic: Plain sodium chloride supplied as one medium constituent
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
  - named_medium
  - lifecycle
  - canonical
  - mapping_review
  - archive
  - chlorate
  - seawater
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: One incoming ingredient at the specified ordinal.
    evidence_ids:
    - solutions
    - media_detailed
  - name: source_remainder
    value: OPEN
    definition: The other 1,653 originals have not received this decision.
    evidence_ids:
    - solutions
    - media_detailed
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: Keep the complete external relation and its aliases held.
    evidence_ids:
    - canonical
    - mapping_review
    - archive
  - name: source_identity_disposition
    value: same_material
    definition: The source constituent and permanent owner identify the same plain
      sodium chloride material.
    evidence_ids:
    - solutions
    - owner
    - catalogue
  summary: The material at mediadive.solution:171#recipe/3 warrants the registered
    plain NaCl ID MIM:0001837.
findings: []
actions: []
limitations:
- The decision concerns the original constituent only. Salt purity, commercial grade,
  the parent mixture, other positions and KGM production approval require separate
  evidence.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1829
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1831
```
