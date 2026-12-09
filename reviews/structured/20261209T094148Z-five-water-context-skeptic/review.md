# Independent review of supplied water at five previously open MediaDive positions

- Review: 20261209T094148Z-five-water-context-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T09:37:00Z
- Finished UTC: 2026-12-09T09:41:48Z
- Reviewer: Codex /root/release_state, coordinate material skeptic (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Both provider views designate the same incoming distilled water. The surviving contextual qualifications refer to medium purpose, another stock, or the preparation made using the incoming water.

## Scope And Provenance

Incoming material at five enumerated MediaDive water positions.

Selection: {"coordinates_sha256":"d9b8049e5147ca7cc081a49e496030035151a604ddc57d917d9897741f4e3f92","source_id":"mediadive.ingredient:4"}
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base c5e804bbfcf47bad1746296ec0fa556da1e5ddb2.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/coordinate-1798/solutions.json # {"coordinates_sha256":"d9b8049e5147ca7cc081a49e496030035151a604ddc57d917d9897741f4e3f92","source_id":"mediadive.ingredient:4"} | snapshot_row | mediadive.ingredient:4 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Reopen the original provider evidence | passed | True | coordinate-cohort | All 3,958 source positions and 6,779 embedded copies agree with the frozen population. Each selected position has one embedded copy and was open in the earlier product. |
| Distinguish the incoming constituent from its enclosing preparation | passed | True | coordinate-cohort | The supplied water grade is explicit at all five positions. The intended-use notes, separate stock equipment and later processing of a mixture do not specify another input water grade. |
| Preserve the final archived chemical disposition | passed | True | coordinate-cohort | The full canonical row, current final decision, and both archived partitions preserve the external exact-match hold. |

## Scientific And Domain Assessments

### Preparation-specific supplied ingredient

identity: supported. Targets: coordinate-cohort.

Use the permanent owner at the five selected positions. The prior 118 have separate evidence. This review grants no source-wide or native-to-ChEBI equivalence.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/coordinate-1798/solutions.json; Five specified constituent rows in original solutions | supports | Each direct, nonoptional row explicitly identifies provider compound 4 and the distilled preparation. Each parent contains other identified ingredients. |
| media_detailed | .temp/coordinate-1798/media_detailed.json; Four enclosing media and all five embedded solution copies | supports | I compared every complete embedded parent to the standalone original. The descriptions in media 1047 and 1816 concern intended use. In 1815 the German text refers to processing a separate, source-listed cereal constituent with water. In 1653 the equipment belongs to stock 2243. Only parent 3427 lists that stock as a separate constituent. |
| compounds | .temp/coordinate-1798/compounds.json; Catalogue record 4 | supports | The provider's record labels this material Distilled water. |
| owner | data/ingredients/mapped/Distilled_Water.yaml; Permanent record MIM:0000963 | supports | The native owner denotes the distilled preparation and has distinct rejected labels for alternative grades. |
| registry | data/ids/mim_id_registry.tsv; Minting record for MIM:0000963 | supports | The source registry retains this active permanent ID. |
| lifecycle | data/ids/mim_id_lifecycle.tsv; Events for the selected permanent ID | supports | There is no replacement or lifecycle redirection for this owner. |
| canonical | mappings/ingredient_mappings.sssom.tsv; Position 1078 | supports | The original full row proposes exact identity with CHEBI:15377. |
| mapping_review | reports/successor_sssom_20261208/mapping-review.json; Final decision for original position 1078 | supports | The matching full-row decision is WITHHOLD. |
| archive | .temp/coordinate-1798/mim-reviewed-sssom.tar.gz; Disposition ledger and both published mapping partitions | supports | The same exact claim is withheld in the archived ledger and withheld table. The supported partition omits that claim. |

## Limits And Additional Notes

- The original provider establishes a supplied grade by name. This review does not measure chemical purity, assign the parent mixtures or the other 3,953 positions, combine or supersede a previous approval, or authorize publication.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T094148Z-five-water-context-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent review of supplied water at five previously open MediaDive positions
started_at: '2026-12-09T09:37:00Z'
finished_at: '2026-12-09T09:41:48Z'
reviewer:
  identity: Codex /root/release_state, coordinate material skeptic
  kind: agent
  independence: independent
  independence_basis: I assessed the original source documents independently before
    the five-position proposal was committed and previously assessed the separate
    118-position cohort. The other reviewer selected these five positions and authored
    the proposal. I did not author the proposal or its primary review.
skill: lbnl-mech-record-review, source-specific ingredient identity
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support MIM:0000963 for the supplied ingredient at the five listed
  positions.
summary: Both provider views designate the same incoming distilled water. The surviving
  contextual qualifications refer to medium purpose, another stock, or the preparation
  made using the incoming water.
source:
  git_revision: c5e804bbfcf47bad1746296ec0fa556da1e5ddb2
  state: working_tree
  inputs:
  - path: .temp/coordinate-1798/compounds.json
    sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
    role: context
  - path: .temp/coordinate-1798/media_detailed.json
    sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
    role: context
  - path: .temp/coordinate-1798/mim-reviewed-sssom.tar.gz
    sha256: 4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d
    role: context
  - path: .temp/coordinate-1798/solutions.json
    sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
    role: target
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Distilled_Water.yaml
    sha256: 30756e9f8b487208580935713a6b5dc42318379e75e39300fa2bf6e700405234
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
scope:
  description: Incoming material at five enumerated MediaDive water positions.
  selection: '{"coordinates_sha256":"d9b8049e5147ca7cc081a49e496030035151a604ddc57d917d9897741f4e3f92","source_id":"mediadive.ingredient:4"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
targets:
- target_id: coordinate-cohort
  kind: snapshot_row
  path: .temp/coordinate-1798/solutions.json
  selector: '{"coordinates_sha256":"d9b8049e5147ca7cc081a49e496030035151a604ddc57d917d9897741f4e3f92","source_id":"mediadive.ingredient:4"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    sha256: ef19ebd8d16010ed291d9611e0277653469dde1a1ad1519650b543fd9df3e379
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
  label: mediadive.ingredient:4
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Distilled_Water.yaml
    role: proposed material owner for selected ingredient coordinates
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/coordinate-1798/solutions.json
  locator: Five specified constituent rows in original solutions
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: Each direct, nonoptional row explicitly identifies provider compound 4
    and the distilled preparation. Each parent contains other identified ingredients.
- evidence_id: media_detailed
  kind: primary_source
  reference: .temp/coordinate-1798/media_detailed.json
  locator: Four enclosing media and all five embedded solution copies
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: I compared every complete embedded parent to the standalone original. The
    descriptions in media 1047 and 1816 concern intended use. In 1815 the German text
    refers to processing a separate, source-listed cereal constituent with water.
    In 1653 the equipment belongs to stock 2243. Only parent 3427 lists that stock
    as a separate constituent.
- evidence_id: compounds
  kind: database
  reference: .temp/coordinate-1798/compounds.json
  locator: Catalogue record 4
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: The provider's record labels this material Distilled water.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Distilled_Water.yaml
  locator: Permanent record MIM:0000963
  snapshot_sha256: 30756e9f8b487208580935713a6b5dc42318379e75e39300fa2bf6e700405234
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: The native owner denotes the distilled preparation and has distinct rejected
    labels for alternative grades.
- evidence_id: registry
  kind: record_content
  reference: data/ids/mim_id_registry.tsv
  locator: Minting record for MIM:0000963
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: The source registry retains this active permanent ID.
- evidence_id: lifecycle
  kind: record_content
  reference: data/ids/mim_id_lifecycle.tsv
  locator: Events for the selected permanent ID
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: There is no replacement or lifecycle redirection for this owner.
- evidence_id: canonical
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  locator: Position 1078
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: The original full row proposes exact identity with CHEBI:15377.
- evidence_id: mapping_review
  kind: record_content
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: Final decision for original position 1078
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: The matching full-row decision is WITHHOLD.
- evidence_id: archive
  kind: record_content
  reference: .temp/coordinate-1798/mim-reviewed-sssom.tar.gz
  locator: Disposition ledger and both published mapping partitions
  snapshot_sha256: 4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d
  support: supports
  accessed_at: '2026-12-09T09:41:48Z'
  summary: The same exact claim is withheld in the archived ledger and withheld table.
    The supported partition omits that claim.
checks:
- check_id: originals
  name: Reopen the original provider evidence
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  summary: All 3,958 source positions and 6,779 embedded copies agree with the frozen
    population. Each selected position has one embedded copy and was open in the earlier
    product.
- check_id: scope
  name: Distinguish the incoming constituent from its enclosing preparation
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - owner
  - registry
  - lifecycle
  summary: The supplied water grade is explicit at all five positions. The intended-use
    notes, separate stock equipment and later processing of a mixture do not specify
    another input water grade.
- check_id: hold
  name: Preserve the final archived chemical disposition
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - canonical
  - mapping_review
  - archive
  summary: The full canonical row, current final decision, and both archived partitions
    preserve the external exact-match hold.
assessments:
- assessment_id: disposition
  area: identity
  topic: Preparation-specific supplied ingredient
  outcome: supported
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  - owner
  - registry
  - lifecycle
  - canonical
  - mapping_review
  - archive
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Only the five source coordinates in the reviewed digest.
    evidence_ids:
    - solutions
    - media_detailed
    - compounds
    - owner
    - registry
    - lifecycle
    - canonical
    - mapping_review
    - archive
  - name: source_remainder
    value: OPEN
    definition: No claim for the remaining 3,953 positions in this standalone request.
    evidence_ids:
    - solutions
    - media_detailed
    - compounds
    - owner
    - registry
    - lifecycle
    - canonical
    - mapping_review
    - archive
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: Retain the archived exact-water hold.
    evidence_ids:
    - solutions
    - media_detailed
    - compounds
    - owner
    - registry
    - lifecycle
    - canonical
    - mapping_review
    - archive
  - name: source_identity_disposition
    value: same_material
    definition: The supplied constituent matches the active distilled-water owner.
    evidence_ids:
    - solutions
    - media_detailed
    - compounds
    - owner
    - registry
    - lifecycle
    - canonical
    - mapping_review
    - archive
  summary: Use the permanent owner at the five selected positions. The prior 118 have
    separate evidence. This review grants no source-wide or native-to-ChEBI equivalence.
findings: []
actions: []
limitations:
- The original provider establishes a supplied grade by name. This review does not
  measure chemical purity, assign the parent mixtures or the other 3,953 positions,
  combine or supersede a previous approval, or authorize publication.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1823
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1988
```
