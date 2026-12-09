# Independent review of ferrous sulfate heptahydrate at four MediaDive coordinates

- Review: 20261209T102908Z-four-ferrous-sulfate-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T10:21:19Z
- Finished UTC: 2026-12-09T10:29:08Z
- Reviewer: Codex /root/release_state, source coordinate reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The source explicitly names the same hydrate at each position. The complete enclosing records, catalogue and active native owner agree on its supplied identity.

## Scope And Provenance

The four enumerated incoming ingredient materials.

Selection: {"coordinates_sha256":"a97e3a686d7427f2d334cf93e255c56cfb92a4dcefa6879c387efc7c81a6a301","source_id":"mediadive.ingredient:12"}
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 841c8271135e819a80d0c5bc73572a22d66dd32b.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/ferrous-source/solutions.json # {"coordinates_sha256":"a97e3a686d7427f2d334cf93e255c56cfb92a4dcefa6879c387efc7c81a6a301","source_id":"mediadive.ingredient:12"} | snapshot_row | mediadive.ingredient:12 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Check original positions and all embedded copies | passed | True | coordinate-cohort | All 409 original positions and 1,058 copies agree. Four listed positions match the scope. The other 405 remain open. |
| Check supplied salt, hydration and permanent owner | passed | True | coordinate-cohort | The ferrous sulfate formula contains seven waters. No selected ingredient is an anhydrous salt, alternate hydrate or stock solution. |
| Check the separate archived mapping | passed | True | coordinate-cohort | Position 1213 preserves the previously reviewed exact assertion from MIM:0001089 to CHEBI:75836. |

## Scientific And Domain Assessments

### Supplied chemical form at four provider coordinates

identity: supported. Targets: coordinate-cohort.

The four reviewed ingredients are ferrous sulfate heptahydrate. The permanent owner is MIM:0001089.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/ferrous-source/solutions.json | supports | Four numbered rows explicitly name ferrous sulfate with seven waters. The quantities describe constituent use within a medium. |
| media_detailed | .temp/ferrous-source/media_detailed.json | supports | The enclosing media identify mixtures. Each of the four ingredients has one identical embedded parent, and none has an alternate supplied form. |
| compounds | .temp/ferrous-source/compounds.json | supports | Original ingredient 12 names the sulfate heptahydrate. |
| catalogue | .temp/ferrous-source/mediadive-catalog-download.json | supports | The separate provider catalogue records formula FeH14O11S, CAS 7782-63-0 and ChEBI 75836 for source 12. |
| owner | data/ingredients/mapped/Feso4_X_7_H2o.yaml | supports | The mapped native material is MIM:0001089 with the same seven-water ferrous sulfate wording. |
| duplicate | data/ingredients/mapped/Feso4_X_7h2o.yaml | supports | MIM:0001090 is a rejected spelling duplicate with a recorded merge into the correctly spaced material. |
| registry | data/ids/mim_id_registry.tsv | supports | Both mints are active. The rejected scientific record remains distinguishable from the accepted owner. |
| lifecycle | data/ids/mim_id_lifecycle.tsv | supports | Neither mint has a lifecycle redirect in the frozen table. |
| canonical | mappings/ingredient_mappings.sssom.tsv | supports | The exact canonical sulfate heptahydrate statement is the basis of row 1213. |
| mapping_review | reports/successor_sssom_20261208/mapping-review.json | supports | The final whole-row review supports row 1213 for this owner and external identifier. |
| archive | .temp/ferrous-source/mim-reviewed-sssom.tar.gz | supports | The supported table contains the owner-to-CHEBI:75836 exact relation once. The withheld table contains no assertion for that object. |

## Limits And Additional Notes

- The review covers the four listed incoming salts. The remaining source coordinates, parent mixtures, chemical purity and production release each require their own evidence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T102908Z-four-ferrous-sulfate-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent review of ferrous sulfate heptahydrate at four MediaDive coordinates
started_at: '2026-12-09T10:21:19Z'
finished_at: '2026-12-09T10:29:08Z'
reviewer:
  identity: Codex /root/release_state, source coordinate reviewer
  kind: agent
  independence: independent
  independence_basis: I independently examined the original inventories and identified
    six simple contexts before the proposer selected these four. I recommended the
    first as a canary. I did not author the request, primary assessment, native producer
    or original MIM mapping.
skill: lbnl-mech-record-review, source coordinate identity
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support MIM:0001089 for the incoming ferrous sulfate heptahydrate
  at the four listed positions.
summary: The source explicitly names the same hydrate at each position. The complete
  enclosing records, catalogue and active native owner agree on its supplied identity.
source:
  git_revision: 841c8271135e819a80d0c5bc73572a22d66dd32b
  state: working_tree
  inputs:
  - path: .temp/ferrous-source/compounds.json
    sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
    role: context
  - path: .temp/ferrous-source/media_detailed.json
    sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
    role: context
  - path: .temp/ferrous-source/mediadive-catalog-download.json
    sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
    role: context
  - path: .temp/ferrous-source/mim-reviewed-sssom.tar.gz
    sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
    role: context
  - path: .temp/ferrous-source/solutions.json
    sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
    role: target
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Feso4_X_7_H2o.yaml
    sha256: 6895354b0f39c8e050d0d434e50a8f3cecf56b111a826d6cd2051e2e35eef8fc
    role: context
  - path: data/ingredients/mapped/Feso4_X_7h2o.yaml
    sha256: 417fb42a7b8e26a5c6939f2c868192a868ab86ff82dc3a0a9440f90fd7088316
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
scope:
  description: The four enumerated incoming ingredient materials.
  selection: '{"coordinates_sha256":"a97e3a686d7427f2d334cf93e255c56cfb92a4dcefa6879c387efc7c81a6a301","source_id":"mediadive.ingredient:12"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
targets:
- target_id: coordinate-cohort
  kind: snapshot_row
  path: .temp/ferrous-source/solutions.json
  selector: '{"coordinates_sha256":"a97e3a686d7427f2d334cf93e255c56cfb92a4dcefa6879c387efc7c81a6a301","source_id":"mediadive.ingredient:12"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    sha256: 24fb8887c55ca37a506c4197ff694db3fe9551155cbbb230fffb05bea3ba3e4d
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
  label: mediadive.ingredient:12
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Feso4_X_7_H2o.yaml
    role: proposed material owner for selected ingredient coordinates
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/ferrous-source/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: Four numbered rows explicitly name ferrous sulfate with seven waters. The
    quantities describe constituent use within a medium.
- evidence_id: media_detailed
  kind: primary_source
  reference: .temp/ferrous-source/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: The enclosing media identify mixtures. Each of the four ingredients has
    one identical embedded parent, and none has an alternate supplied form.
- evidence_id: compounds
  kind: database
  reference: .temp/ferrous-source/compounds.json
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: Original ingredient 12 names the sulfate heptahydrate.
- evidence_id: catalogue
  kind: database
  reference: .temp/ferrous-source/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: The separate provider catalogue records formula FeH14O11S, CAS 7782-63-0
    and ChEBI 75836 for source 12.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Feso4_X_7_H2o.yaml
  snapshot_sha256: 6895354b0f39c8e050d0d434e50a8f3cecf56b111a826d6cd2051e2e35eef8fc
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: The mapped native material is MIM:0001089 with the same seven-water ferrous
    sulfate wording.
- evidence_id: duplicate
  kind: record_content
  reference: data/ingredients/mapped/Feso4_X_7h2o.yaml
  snapshot_sha256: 417fb42a7b8e26a5c6939f2c868192a868ab86ff82dc3a0a9440f90fd7088316
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: MIM:0001090 is a rejected spelling duplicate with a recorded merge into
    the correctly spaced material.
- evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: Both mints are active. The rejected scientific record remains distinguishable
    from the accepted owner.
- evidence_id: lifecycle
  kind: authority
  reference: data/ids/mim_id_lifecycle.tsv
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: Neither mint has a lifecycle redirect in the frozen table.
- evidence_id: canonical
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: The exact canonical sulfate heptahydrate statement is the basis of row
    1213.
- evidence_id: mapping_review
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: The final whole-row review supports row 1213 for this owner and external
    identifier.
- evidence_id: archive
  kind: authority
  reference: .temp/ferrous-source/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T10:29:08Z'
  support: supports
  summary: The supported table contains the owner-to-CHEBI:75836 exact relation once.
    The withheld table contains no assertion for that object.
checks:
- check_id: population
  name: Check original positions and all embedded copies
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  summary: All 409 original positions and 1,058 copies agree. Four listed positions
    match the scope. The other 405 remain open.
- check_id: material
  name: Check supplied salt, hydration and permanent owner
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - catalogue
  - solutions
  - owner
  - duplicate
  - registry
  - lifecycle
  summary: The ferrous sulfate formula contains seven waters. No selected ingredient
    is an anhydrous salt, alternate hydrate or stock solution.
- check_id: archive
  name: Check the separate archived mapping
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - canonical
  - mapping_review
  - archive
  summary: Position 1213 preserves the previously reviewed exact assertion from MIM:0001089
    to CHEBI:75836.
assessments:
- assessment_id: disposition
  area: identity
  topic: Supplied chemical form at four provider coordinates
  outcome: supported
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - compounds
  - catalogue
  - owner
  - duplicate
  - registry
  - lifecycle
  - canonical
  - mapping_review
  - archive
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Only the four original ingredient positions in the target digest.
    evidence_ids:
    - solutions
    - media_detailed
  - name: source_remainder
    value: OPEN
    definition: Leave the other 405 coordinates for review, including 40 with explicit
      attributes.
    evidence_ids:
    - solutions
    - media_detailed
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: Retain the archived external relation without making a new mapping
      decision.
    evidence_ids:
    - archive
    - mapping_review
  - name: source_identity_disposition
    value: same_material
    definition: The incoming constituent has the ferrous sulfate heptahydrate identity
      of the proposed permanent owner.
    evidence_ids:
    - solutions
    - catalogue
    - owner
  summary: The four reviewed ingredients are ferrous sulfate heptahydrate. The permanent
    owner is MIM:0001089.
findings: []
actions: []
limitations:
- The review covers the four listed incoming salts. The remaining source coordinates,
  parent mixtures, chemical purity and production release each require their own evidence.
links:
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
```
