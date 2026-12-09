# Primary material-identity assessment of the 1,582-coordinate NaCl successor

- Review: 20261209T202431Z-nacl-successor-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T20:22:07Z
- Finished UTC: 2026-12-09T20:24:31Z
- Reviewer: Codex /root/xanthine_primary, NaCl successor primary reviewer (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The selected original and embedded records consistently identify sodium chloride as a constituent. Their explicit material names, provider catalogue identity and unqualified supplied-form fields support the permanent single-ingredient owner. This fresh review includes the old control but borrows none of its earlier votes.

## Scope And Provenance

One exact native cohort target comprising 1,582 selected original material coordinates within a complete 1,654-coordinate inventory. The 72-position complement is explicitly open.

Selection: {"coordinates_sha256":"5e3ccf4c702129fb68519f6922ba3edff7f24a966a018ca582bf9f1cd7c4ef89","source_id":"mediadive.ingredient:43"}
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base e242e99cbb4697285269e4960db30cc2224527ef.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/mediadive-release-inputs/solutions.json # {"coordinates_sha256":"5e3ccf4c702129fb68519f6922ba3edff7f24a966a018ca582bf9f1cd7c4ef89","source_id":"mediadive.ingredient:43"} | snapshot_row | mediadive.ingredient:43 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Chemical and permanent-owner identity | passed | True | coordinate-cohort | The supplied constituent is sodium chloride and corresponds to the active single-ingredient owner. Whole media and concentration-specific preparations are excluded from this conclusion. |
| Complete physical source and selected material scope | passed | True | coordinate-cohort | Reconstructed all 1,654 original positions and every embedded parent, then checked all 1,582 selected rows for the declared material qualifications. The 72 open entries receive no positive identity decision. |
| Original external disposition retained | passed | True | coordinate-cohort | The entire external exact row remains withheld. A permanent material binding is not approval of the owner's exported synonym payload or external relations. |

## Scientific And Domain Assessments

### Material identity across the exact selected NaCl source cohort

identity: supported. Targets: coordinate-cohort.

All selected positions support the same permanent sodium-chloride material owner. Qualified and otherwise excluded source entries remain open; external mapping authority is unchanged.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| original | .temp/mediadive-release-inputs/solutions.json | supports | All 1,582 selected original records specify provider material 43 as unqualified, nonoptional NaCl mass entries. All 1,654 original coordinates are accounted for by exact row and contextual digests. |
| embedded | .temp/mediadive-release-inputs/media_detailed.json | supports | Every embedded parent containing the source material equals the original canonical parent. The native reader reconciles every ingredient copy. No organism or performance claim is assessed. |
| catalogue | .temp/mediadive-release-inputs/mediadive-catalog-download.json | supports | The separately captured provider catalogue names ID 43 NaCl and assigns CAS 7647-14-5 and ChEBI 26710. This corroborates the explicit ingredient identity rather than authorizing a source-wide join. |
| owner | data/ingredients/mapped/Nacl.yaml | supports | The maintained active MIM:0001837 record is a single ingredient named NaCl, with CAS 7647-14-5, Cl.Na formula and separate sodium/chloride ions. Its preparation-specific raw aliases are not used to broaden this identity. |
| alternative | data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml | supports | MIM:0002722 is a named whole medium. A sodium-chloride constituent does not identify this complete multicomponent material. |
| registry | data/ids/mim_id_registry.tsv | supports | The permanent MIM:0001837 mint identifies NaCl. The native source reader verifies its active lifecycle against both preserved ledgers. |
| archive | .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz | supports | Native archive replay retained exact row 2048 as WITHHOLD, including its complete original row digest. The proposed source binding changes no external assertion. |
| partition | reports/nacl_open_source_cohort_20261209/plan-summary.json | supports | The plan retains every original coordinate and explicit exclusion reasons. The successor includes 1,581 proposed additions and one freshly reassessed control, leaving 72 qualified entries open. |
| request | reports/nacl_open_source_cohort_20261209/successor-request.json | supports | The exact successor request contains 1,582 selected coordinates and two null review references. Earlier control-coordinate votes are not selected. |

## Limits And Additional Notes

- This is the proposal author's primary self-review. It supplies no independent skeptical decision and cannot alone support source enrollment.
- The 72 excluded source entries are not adjudicated. Their original qualifiers remain in the frozen private evidence and open accounting.
- The external exact assertion remains WITHHOLD. Preparation-specific raw aliases, complete medium identities, organism associations and performance claims are not approved.
- Provider source declarations establish the reviewed material identity. They are not analytical verification of physical reagent lots or a claim about products formed after use.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T202431Z-nacl-successor-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary material-identity assessment of the 1,582-coordinate NaCl successor
started_at: '2026-12-09T20:22:07Z'
finished_at: '2026-12-09T20:24:31Z'
reviewer:
  identity: Codex /root/xanthine_primary, NaCl successor primary reviewer
  kind: agent
  independence: self_review
  independence_basis: I authored this proposal and have now separately reread its
    pinned source population, exact native target, owner and exclusions. This is an
    identified primary self-review. A distinct independent skeptical review remains
    required.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support the selected 1,582 coordinates as MIM:0001837; retain 72 OPEN
  entries and the original external WITHHOLD.
summary: The selected original and embedded records consistently identify sodium chloride
  as a constituent. Their explicit material names, provider catalogue identity and
  unqualified supplied-form fields support the permanent single-ingredient owner.
  This fresh review includes the old control but borrows none of its earlier votes.
source:
  git_revision: e242e99cbb4697285269e4960db30cc2224527ef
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
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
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
  - path: reports/nacl_open_source_cohort_20261209/plan-summary.json
    sha256: ac23155239b773ad9d89e17aaf2d17638942f90b51f7fb4000450a7d27437ca3
    role: context
  - path: reports/nacl_open_source_cohort_20261209/successor-inspection.json
    sha256: ac3bcb1a2860b98461414ccbac7df6fc2ce264519a8841bd646f039ded0f29ad
    role: context
  - path: reports/nacl_open_source_cohort_20261209/successor-request.json
    sha256: 180c735e8ace0dbe89080f3a37412a16ded81a19f2a0344cd0d54925aeec828a
    role: context
  - path: reports/nacl_open_source_cohort_20261209/successor-summary.json
    sha256: bccf1e86573941ebe5788412d931ab560cc4bb1405d2fa9952e817cf23ae55b0
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: scripts/adhoc/prepare_nacl_open_source_cohort.py
    sha256: 49f2feff989ccf75d0dc1436b6e1d3f7bb210a75d131b594f23c3a83e3c910d4
    role: context
  - path: scripts/adhoc/review_nacl_successor_primary_1933.py
    sha256: 95ea251213475afb632ab9e10ce962107b2c7a8b41075672b2f79b7f5340e296
    role: context
  - path: src/mediaingredientmech/export/source_bindings.py
    sha256: dae5d126bc23eb9fd0ca6359d8e1e10a9c64bc1effb8843a880a0c9dae46a69d
    role: context
  - path: src/mediaingredientmech/export/source_coordinates.py
    sha256: 43d05f3e60d9e3246ee02bd43b23b33489fa4f68d87ac093a095c56a285e372e
    role: context
scope:
  description: One exact native cohort target comprising 1,582 selected original material
    coordinates within a complete 1,654-coordinate inventory. The 72-position complement
    is explicitly open.
  selection: '{"coordinates_sha256":"5e3ccf4c702129fb68519f6922ba3edff7f24a966a018ca582bf9f1cd7c4ef89","source_id":"mediadive.ingredient:43"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
targets:
- target_id: coordinate-cohort
  kind: snapshot_row
  path: .temp/mediadive-release-inputs/solutions.json
  selector: '{"coordinates_sha256":"5e3ccf4c702129fb68519f6922ba3edff7f24a966a018ca582bf9f1cd7c4ef89","source_id":"mediadive.ingredient:43"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    sha256: 12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
  label: mediadive.ingredient:43
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nacl.yaml
    role: proposed material owner for selected ingredient coordinates
evidence:
- evidence_id: original
  kind: primary_source
  reference: .temp/mediadive-release-inputs/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: All 1,582 selected original records specify provider material 43 as unqualified,
    nonoptional NaCl mass entries. All 1,654 original coordinates are accounted for
    by exact row and contextual digests.
- evidence_id: embedded
  kind: primary_source
  reference: .temp/mediadive-release-inputs/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: Every embedded parent containing the source material equals the original
    canonical parent. The native reader reconciles every ingredient copy. No organism
    or performance claim is assessed.
- evidence_id: catalogue
  kind: database
  reference: .temp/mediadive-release-inputs/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: The separately captured provider catalogue names ID 43 NaCl and assigns
    CAS 7647-14-5 and ChEBI 26710. This corroborates the explicit ingredient identity
    rather than authorizing a source-wide join.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Nacl.yaml
  snapshot_sha256: cb0278d64ef3218f5ee194f0f3e5cbc50b9bfd1245bf8271406f059c2b3db438
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: The maintained active MIM:0001837 record is a single ingredient named NaCl,
    with CAS 7647-14-5, Cl.Na formula and separate sodium/chloride ions. Its preparation-specific
    raw aliases are not used to broaden this identity.
- evidence_id: alternative
  kind: record_content
  reference: data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml
  snapshot_sha256: 6b7e7c1ac17563f97820c1be38f097f9abb6fef44bf4ae639acfdff6569e9be6
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: MIM:0002722 is a named whole medium. A sodium-chloride constituent does
    not identify this complete multicomponent material.
- evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: The permanent MIM:0001837 mint identifies NaCl. The native source reader
    verifies its active lifecycle against both preserved ledgers.
- evidence_id: archive
  kind: authority
  reference: .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: Native archive replay retained exact row 2048 as WITHHOLD, including its
    complete original row digest. The proposed source binding changes no external
    assertion.
- evidence_id: partition
  kind: record_content
  reference: reports/nacl_open_source_cohort_20261209/plan-summary.json
  snapshot_sha256: ac23155239b773ad9d89e17aaf2d17638942f90b51f7fb4000450a7d27437ca3
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: The plan retains every original coordinate and explicit exclusion reasons.
    The successor includes 1,581 proposed additions and one freshly reassessed control,
    leaving 72 qualified entries open.
- evidence_id: request
  kind: record_content
  reference: reports/nacl_open_source_cohort_20261209/successor-request.json
  snapshot_sha256: 180c735e8ace0dbe89080f3a37412a16ded81a19f2a0344cd0d54925aeec828a
  accessed_at: '2026-12-09T20:24:31Z'
  support: supports
  summary: The exact successor request contains 1,582 selected coordinates and two
    null review references. Earlier control-coordinate votes are not selected.
checks:
- check_id: identity
  name: Chemical and permanent-owner identity
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - original
  - catalogue
  - owner
  - alternative
  - registry
  summary: The supplied constituent is sodium chloride and corresponds to the active
    single-ingredient owner. Whole media and concentration-specific preparations are
    excluded from this conclusion.
- check_id: scope
  name: Complete physical source and selected material scope
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - original
  - embedded
  - partition
  - request
  summary: Reconstructed all 1,654 original positions and every embedded parent, then
    checked all 1,582 selected rows for the declared material qualifications. The
    72 open entries receive no positive identity decision.
- check_id: external
  name: Original external disposition retained
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - archive
  - owner
  summary: The entire external exact row remains withheld. A permanent material binding
    is not approval of the owner's exported synonym payload or external relations.
assessments:
- assessment_id: disposition
  area: identity
  topic: Material identity across the exact selected NaCl source cohort
  outcome: supported
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - original
  - embedded
  - catalogue
  - owner
  - alternative
  - registry
  - archive
  - partition
  - request
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Exactly the 1,582 selected coordinates of the pinned target, including
      a fresh assessment of the original control.
    evidence_ids:
    - original
    - embedded
    - request
  - name: source_remainder
    value: OPEN
    definition: The 72 excluded original entries retain unresolved material qualifications.
    evidence_ids:
    - partition
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: The original external archive and full-row WITHHOLD disposition remain
      unchanged.
    evidence_ids:
    - archive
  - name: source_identity_disposition
    value: same_material
    definition: Each selected incoming sodium-chloride constituent identifies the
      permanent single-ingredient MIM owner.
    evidence_ids:
    - original
    - catalogue
    - owner
  summary: All selected positions support the same permanent sodium-chloride material
    owner. Qualified and otherwise excluded source entries remain open; external mapping
    authority is unchanged.
findings: []
actions: []
limitations:
- This is the proposal author's primary self-review. It supplies no independent skeptical
  decision and cannot alone support source enrollment.
- The 72 excluded source entries are not adjudicated. Their original qualifiers remain
  in the frozen private evidence and open accounting.
- The external exact assertion remains WITHHOLD. Preparation-specific raw aliases,
  complete medium identities, organism associations and performance claims are not
  approved.
- Provider source declarations establish the reviewed material identity. They are
  not analytical verification of physical reagent lots or a claim about products formed
  after use.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1933
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1932
```
