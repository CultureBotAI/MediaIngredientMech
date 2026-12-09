# Distilled water as the named constituent at 118 MediaDive ingredient positions

- Review: 20261209T083251Z-mediadive-water-coordinate-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T08:30:00Z
- Finished UTC: 2026-12-09T08:32:51Z
- Reviewer: Codex primary reviewer of the MediaDive water proposal (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

All 118 listed ingredient rows name distilled water as a constituent. MediaDive and the active MIM record agree about the preparation at the specificity asserted by the source. MIM:0000963 is an appropriate endpoint for these occurrences.

## Scope And Provenance

One cohort of original solution positions and their enclosing source records, for the identity of the named ingredient.

Selection: The pinned selector enumerates 118 of the 3,958 positions for MediaDive ingredient 4. Each selected position has a reviewed enclosing title and lacks the source qualification fields used to exclude the other positions.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 18da765c39940b54157429edf529063a9f88e18c.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/coordinate-1798/solutions.json # {"coordinates_sha256":"b55ec758e51cdda0645c4130ce7f1b17163fac455253a2a7c6ae84eaea48ef10","source_id":"mediadive.ingredient:4"} | snapshot_row | mediadive.ingredient:4 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Read the original ingredient at the listed position | passed | True | coordinate-cohort | The provider catalogue and all 118 selected rows give the same preparation name. Every enclosing solution has at least two distinct ingredient IDs. |
| Check the repeated provider views and scope | passed | True | coordinate-cohort | The 120 embedded copies reproduce the selected positions. The formulation title can describe seawater or another mixture while the selected constituent itself reads distilled water. The exact selection matches the independently reproduced 118-position proposal. |
| Check current material identity and the released claim | passed | True | coordinate-cohort | The record names the distilled preparation, retains distinct water grades and rejects aliases for other preparations. The frozen package withholds assertion 1078 to molecular water. |

## Scientific And Domain Assessments

### Identity of the ingredient specified by each selected source row

identity: supported. Targets: coordinate-cohort.

The provider specifies the distilled preparation at each selected position and distinguishes each water addition from its enclosing multi-ingredient material. The owner matches the source at that level of detail.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/coordinate-1798/solutions.json | supports | Original ingredient text, ordinal and the other ingredients of each parent establish a constituent role for the named distilled water. |
| medium-details | .temp/coordinate-1798/media_detailed.json | supports | The 120 repeated views confirm the selected original positions and preserve the corresponding parent formulation context. |
| catalogue | .temp/coordinate-1798/compounds.json | supports | Provider catalogue entry 4 explicitly spells the material Distilled water. |
| owner | data/ingredients/mapped/Distilled_Water.yaml | supports | The preferred term is Distilled water. The native record distinguishes double-distilled water, sterile preparations and water mixtures. |
| published | .temp/coordinate-1798/mim-reviewed-sssom.tar.gz | context_only | The frozen disposition at position 1078 withholds the exact external mapping to CHEBI:15377. |

## Limits And Additional Notes

- The source does not specify analytical purity or a vendor grade. The assessment is limited to the distilled preparation as named.
- The 3,840 other positions are open. A position in a mixture confers no identity on the whole formulation.
- This agent review carries no human release decision and does not extend the withheld exact ChEBI mapping.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T083251Z-mediadive-water-coordinate-primary
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Distilled water as the named constituent at 118 MediaDive ingredient positions
started_at: '2026-12-09T08:30:00Z'
finished_at: '2026-12-09T08:32:51Z'
reviewer:
  identity: Codex primary reviewer of the MediaDive water proposal
  kind: agent
  model: GPT-6
  independence: self_review
  independence_basis: I prepared the coordinate proposal and reviewed its whole-material
    interpretation against the original provider files. A separate skeptical review
    is required by the source exporter.
skill: MIM structured record review
completion: completed
verdict: pass_with_limitations
scientific_review: true
summary: All 118 listed ingredient rows name distilled water as a constituent. MediaDive
  and the active MIM record agree about the preparation at the specificity asserted
  by the source. MIM:0000963 is an appropriate endpoint for these occurrences.
source:
  git_revision: 18da765c39940b54157429edf529063a9f88e18c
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
targets:
- kind: snapshot_row
  label: mediadive.ingredient:4
  owner_paths:
  - path: data/ingredients/mapped/Distilled_Water.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: proposed material owner for selected ingredient coordinates
  path: .temp/coordinate-1798/solutions.json
  selector: '{"coordinates_sha256":"b55ec758e51cdda0645c4130ce7f1b17163fac455253a2a7c6ae84eaea48ef10","source_id":"mediadive.ingredient:4"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
    sha256: fc4ef961ee31fc88114296b8bbd1069c2b366d846317cf5018792f954e874739
  target_id: coordinate-cohort
scope:
  description: One cohort of original solution positions and their enclosing source
    records, for the identity of the named ingredient.
  selection: The pinned selector enumerates 118 of the 3,958 positions for MediaDive
    ingredient 4. Each selected position has a reviewed enclosing title and lacks
    the source qualification fields used to exclude the other positions.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - coordinate-cohort
checks:
- check_id: constituent
  name: Read the original ingredient at the listed position
  required: true
  status: passed
  summary: The provider catalogue and all 118 selected rows give the same preparation
    name. Every enclosing solution has at least two distinct ingredient IDs.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - catalogue
- check_id: source-context
  name: Check the repeated provider views and scope
  required: true
  status: passed
  summary: The 120 embedded copies reproduce the selected positions. The formulation
    title can describe seawater or another mixture while the selected constituent
    itself reads distilled water. The exact selection matches the independently reproduced
    118-position proposal.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - medium-details
- check_id: owner-and-hold
  name: Check current material identity and the released claim
  required: true
  status: passed
  summary: The record names the distilled preparation, retains distinct water grades
    and rejects aliases for other preparations. The frozen package withholds assertion
    1078 to molecular water.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - owner
  - published
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/coordinate-1798/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T08:32:51Z'
  support: supports
  summary: Original ingredient text, ordinal and the other ingredients of each parent
    establish a constituent role for the named distilled water.
- evidence_id: medium-details
  kind: primary_source
  reference: .temp/coordinate-1798/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T08:32:51Z'
  support: supports
  summary: The 120 repeated views confirm the selected original positions and preserve
    the corresponding parent formulation context.
- evidence_id: catalogue
  kind: database
  reference: .temp/coordinate-1798/compounds.json
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  accessed_at: '2026-12-09T08:32:51Z'
  support: supports
  summary: Provider catalogue entry 4 explicitly spells the material Distilled water.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Distilled_Water.yaml
  snapshot_sha256: 30756e9f8b487208580935713a6b5dc42318379e75e39300fa2bf6e700405234
  accessed_at: '2026-12-09T08:32:51Z'
  support: supports
  summary: The preferred term is Distilled water. The native record distinguishes
    double-distilled water, sterile preparations and water mixtures.
- evidence_id: published
  kind: prior_review
  reference: .temp/coordinate-1798/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d
  accessed_at: '2026-12-09T08:32:51Z'
  support: context_only
  summary: The frozen disposition at position 1078 withholds the exact external mapping
    to CHEBI:15377.
assessments:
- assessment_id: disposition
  area: identity
  topic: Identity of the ingredient specified by each selected source row
  outcome: supported
  summary: The provider specifies the distilled preparation at each selected position
    and distinguishes each water addition from its enclosing multi-ingredient material.
    The owner matches the source at that level of detail.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - medium-details
  - catalogue
  - owner
  - published
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Scope is the 118 listed ingredient positions.
    evidence_ids:
    - solutions
  - name: source_identity_disposition
    value: same_material
    definition: The named ingredient agrees with the permanent distilled-water material.
    evidence_ids:
    - solutions
    - owner
    - catalogue
  - name: source_remainder
    value: OPEN
    definition: The other 3,840 positions require their own source evidence and review.
    evidence_ids:
    - solutions
    - medium-details
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: The canonical external claim and its original withheld verdict remain
      evidence.
    evidence_ids:
    - published
findings: []
actions: []
limitations:
- The source does not specify analytical purity or a vendor grade. The assessment
  is limited to the distilled preparation as named.
- The 3,840 other positions are open. A position in a mixture confers no identity
  on the whole formulation.
- This agent review carries no human release decision and does not extend the withheld
  exact ChEBI mapping.
```
