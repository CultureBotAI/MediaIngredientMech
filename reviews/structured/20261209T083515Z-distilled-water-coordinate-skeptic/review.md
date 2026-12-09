# Independent review of the distilled-water constituent at 118 MediaDive coordinates

- Review: 20261209T083515Z-distilled-water-coordinate-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T08:30:00Z
- Finished UTC: 2026-12-09T08:35:15Z
- Reviewer: Codex /root/release_state, coordinate material skeptic (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Independent enumeration of 3,958 original positions and 6,779 embedded copies reproduced the selected and open populations. The literal source wording, persistence across both views and active named MIM record support the selected 118 positions.

## Scope And Provenance

Distilled-water ingredient identity at 118 enumerated coordinates in the original MediaDive solutions.

Selection: {"coordinates_sha256":"b55ec758e51cdda0645c4130ce7f1b17163fac455253a2a7c6ae84eaea48ef10","source_id":"mediadive.ingredient:4"}
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 18da765c39940b54157429edf529063a9f88e18c.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/coordinate-1798/solutions.json # {"coordinates_sha256":"b55ec758e51cdda0645c4130ce7f1b17163fac455253a2a7c6ae84eaea48ef10","source_id":"mediadive.ingredient:4"} | snapshot_row | mediadive.ingredient:4 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Independently rebuild the selected set from all original and embedded contexts | passed | True | coordinate-cohort | The inspected target contains exactly the 118 selected source coordinates. The 3,840 complementary coordinates comprise 9 with ingredient attributes or conditions, 2,895 with parent instructions or equipment, and 936 with further medium context. Every one remains OPEN. |
| Check constituent identity and water preparation scope | passed | True | coordinate-cohort | The source and permanent owner name the same distilled preparation. Composite titles describe the enclosing formulation. Each selected water entry is a separately identified constituent. |
| Test that the reviewed archive keeps the external claim withheld | passed | True | coordinate-cohort | All three records agree on the explicit WITHHOLD at position 1078; the supported table has no such exact assertion. |

## Scientific And Domain Assessments

### Identity of the explicitly named constituent

identity: supported. Targets: coordinate-cohort.

Apply the permanent MIM owner to these 118 source coordinates only. Keep 3,840 original positions open and the package's exact ChEBI mapping withheld.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/coordinate-1798/solutions.json; compound_id=4, 118 listed solution ID and recipe-index pairs | supports | The full unembedded water rows say Distilled water, have no ingredient attribute or condition at the selected positions, and each names one constituent alongside other identified ingredients. The parent solutions at these positions have no preparation or equipment qualifier. |
| media_detailed | .temp/coordinate-1798/media_detailed.json; All embedded solution and medium contexts for compound_id=4 | supports | The 120 copies in 116 media preserve each selected parent name, complete ordered ingredient list and water row. One enclosing formulation mentions artificial seawater. Its parent has multiple ingredients and its original constituent still says Distilled water. The remaining qualified positions stay open. |
| compounds | .temp/coordinate-1798/compounds.json; original catalogue key 4 | supports | The provider catalogue itself labels compound 4 as Distilled water. The material wording is stronger evidence than a generic water synonym or molecular identifier. |
| owner | data/ingredients/mapped/Distilled_Water.yaml; MIM:0000963 preferred term, preparation-specific rejected labels and scope notes | supports | The owner names the distilled preparation and rejects tap, demineralized and double-distilled water as equivalent labels. Its CHEBI chemistry field describes molecular water. The proposed occurrence decision requires none of those alternative preparations. |
| registry | data/ids/mim_id_registry.tsv; MIM:0000963 | supports | The registry has a single active permanent owner minted for Distilled water, with no replacement. |
| lifecycle | data/ids/mim_id_lifecycle.tsv; events for MIM:0000963 | supports | No lifecycle event redirects this permanent ingredient owner. |
| canonical | mappings/ingredient_mappings.sssom.tsv; canonical row 1078 | supports | The complete row associates this owner with CHEBI:15377 through skos:exactMatch. Its full-row SHA-256 is ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a. |
| mapping_review | reports/successor_sssom_20261208/mapping-review.json; decisions[1077] | supports | The final row-level review binds the same complete row at source position 1078 to the distilled-water owner and explicitly withholds it. |
| archive | .temp/coordinate-1798/mim-reviewed-sssom.tar.gz; mapping-dispositions.tsv row 1078 and both partitioned SSSOM tables | supports | I reopened the original archive, found the exact reviewed row in the withheld table and disposition ledger, and found no corresponding assertion in the supported partition. |

## Limits And Additional Notes

- Only the listed coordinates and the frozen source versions were assessed. No water-quality measurement, chemical equivalence, source-wide assignment, change to the enclosing formulation, graph release or production publication is authorized.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T083515Z-distilled-water-coordinate-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent review of the distilled-water constituent at 118 MediaDive coordinates
started_at: '2026-12-09T08:30:00Z'
finished_at: '2026-12-09T08:35:15Z'
reviewer:
  identity: Codex /root/release_state, coordinate material skeptic
  kind: agent
  independence: independent
  independence_basis: I previously investigated the broad source-owner and external
    hold. I did not select these 118 coordinates, author their proposal or exporter,
    or conduct the primary review. I reconstructed every coordinate and context from
    both original provider files with a separate implementation and reopened the owner's
    evidence and archive.
skill: lbnl-mech-record-review, bounded primary-source material identity review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support use of MIM:0000963 for the constituent at the 118 listed coordinates.
summary: Independent enumeration of 3,958 original positions and 6,779 embedded copies
  reproduced the selected and open populations. The literal source wording, persistence
  across both views and active named MIM record support the selected 118 positions.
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
scope:
  description: Distilled-water ingredient identity at 118 enumerated coordinates in
    the original MediaDive solutions.
  selection: '{"coordinates_sha256":"b55ec758e51cdda0645c4130ce7f1b17163fac455253a2a7c6ae84eaea48ef10","source_id":"mediadive.ingredient:4"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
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
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/coordinate-1798/solutions.json
  locator: compound_id=4, 118 listed solution ID and recipe-index pairs
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The full unembedded water rows say Distilled water, have no ingredient
    attribute or condition at the selected positions, and each names one constituent
    alongside other identified ingredients. The parent solutions at these positions
    have no preparation or equipment qualifier.
- evidence_id: media_detailed
  kind: primary_source
  reference: .temp/coordinate-1798/media_detailed.json
  locator: All embedded solution and medium contexts for compound_id=4
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The 120 copies in 116 media preserve each selected parent name, complete
    ordered ingredient list and water row. One enclosing formulation mentions artificial
    seawater. Its parent has multiple ingredients and its original constituent still
    says Distilled water. The remaining qualified positions stay open.
- evidence_id: compounds
  kind: database
  reference: .temp/coordinate-1798/compounds.json
  locator: original catalogue key 4
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The provider catalogue itself labels compound 4 as Distilled water. The
    material wording is stronger evidence than a generic water synonym or molecular
    identifier.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Distilled_Water.yaml
  locator: MIM:0000963 preferred term, preparation-specific rejected labels and scope
    notes
  snapshot_sha256: 30756e9f8b487208580935713a6b5dc42318379e75e39300fa2bf6e700405234
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The owner names the distilled preparation and rejects tap, demineralized
    and double-distilled water as equivalent labels. Its CHEBI chemistry field describes
    molecular water. The proposed occurrence decision requires none of those alternative
    preparations.
- evidence_id: registry
  kind: record_content
  reference: data/ids/mim_id_registry.tsv
  locator: MIM:0000963
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The registry has a single active permanent owner minted for Distilled water,
    with no replacement.
- evidence_id: lifecycle
  kind: record_content
  reference: data/ids/mim_id_lifecycle.tsv
  locator: events for MIM:0000963
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: No lifecycle event redirects this permanent ingredient owner.
- evidence_id: canonical
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  locator: canonical row 1078
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The complete row associates this owner with CHEBI:15377 through skos:exactMatch.
    Its full-row SHA-256 is ffde678f2543c2e5d822dad6cdc206f06fb2cab9dff2aa0c9694b0e9eb538e7a.
- evidence_id: mapping_review
  kind: record_content
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: decisions[1077]
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: The final row-level review binds the same complete row at source position
    1078 to the distilled-water owner and explicitly withholds it.
- evidence_id: archive
  kind: record_content
  reference: .temp/coordinate-1798/mim-reviewed-sssom.tar.gz
  locator: mapping-dispositions.tsv row 1078 and both partitioned SSSOM tables
  snapshot_sha256: 4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d
  support: supports
  accessed_at: '2026-12-09T08:35:15Z'
  summary: I reopened the original archive, found the exact reviewed row in the withheld
    table and disposition ledger, and found no corresponding assertion in the supported
    partition.
checks:
- check_id: scoped
  name: Independently rebuild the selected set from all original and embedded contexts
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  summary: The inspected target contains exactly the 118 selected source coordinates.
    The 3,840 complementary coordinates comprise 9 with ingredient attributes or conditions,
    2,895 with parent instructions or equipment, and 936 with further medium context.
    Every one remains OPEN.
- check_id: denotation
  name: Check constituent identity and water preparation scope
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - compounds
  - solutions
  - media_detailed
  - owner
  - registry
  - lifecycle
  summary: The source and permanent owner name the same distilled preparation. Composite
    titles describe the enclosing formulation. Each selected water entry is a separately
    identified constituent.
- check_id: external
  name: Test that the reviewed archive keeps the external claim withheld
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - canonical
  - mapping_review
  - archive
  summary: All three records agree on the explicit WITHHOLD at position 1078; the
    supported table has no such exact assertion.
assessments:
- assessment_id: disposition
  area: identity
  topic: Identity of the explicitly named constituent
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
    definition: Only the source-row positions in this native digest.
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
    definition: All unselected source positions retain their open status.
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
    definition: Preserve the external exact-match disposition in the reviewed archive.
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
    definition: The constituent at each selected position denotes the named distilled-water
      preparation.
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
  summary: Apply the permanent MIM owner to these 118 source coordinates only. Keep
    3,840 original positions open and the package's exact ChEBI mapping withheld.
findings: []
actions: []
limitations:
- Only the listed coordinates and the frozen source versions were assessed. No water-quality
  measurement, chemical equivalence, source-wide assignment, change to the enclosing
  formulation, graph release or production publication is authorized.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1798
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1988
```
