# Primary identity assessment of four weighed ferrous sulfate heptahydrate constituents

- Review: 20261209T102933Z-ferrous-sulfate-four-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T10:21:00Z
- Finished UTC: 2026-12-09T10:29:33Z
- Reviewer: Codex /root, primary reviewer of the MediaDive source 12 selection (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The four original positions identify iron(II) sulfate heptahydrate as a separately weighed ingredient. I support binding these four to MIM:0001089. The provider and the reviewed MIM assertion identify the same heptahydrate as CHEBI:75836.

## Scope And Provenance

Identity of the original incoming ingredient at the four listed coordinates.

Selection: Four mass-denominated positions, each with one concordant complete parent in one medium, without a local preparation qualifier. The full source inventory has 409 positions.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 841c8271135e819a80d0c5bc73572a22d66dd32b.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| coordinate-cohort | .temp/ferrous-source/solutions.json # {"coordinates_sha256":"a97e3a686d7427f2d334cf93e255c56cfb92a4dcefa6879c387efc7c81a6a301","source_id":"mediadive.ingredient:12"} | snapshot_row | mediadive.ingredient:12 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Read original ingredient and enclosing context | passed | True | coordinate-cohort | I recovered all four original and embedded records. Each selected row names one weighed heptahydrate constituent. |
| Verify iron oxidation state and hydrate identity | passed | True | coordinate-cohort | The original chemical label, provider formula and released ChEBI term agree on one iron(II) sulfate unit and seven waters. |
| Verify permanent record, historical twin and exact mapping decision | passed | True | coordinate-cohort | The mapped owner has the supported full row. The rejected spelling twin is excluded. |
| Verify original graph rows and pre-review reference population | passed | True | coordinate-cohort | The physical graph preserves 409 original records, and the previous census identifies all 409 as awaiting source review. |

## Scientific And Domain Assessments

### Original ingredient identity at four selected positions

identity: supported. Targets: coordinate-cohort.

The original material at each selected position is the heptahydrate represented by MIM:0001089. The candidate's reviewed whole-material external ID is CHEBI:75836.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/ferrous-source/solutions.json | supports | Each selected original names provider ingredient 12 and specifies the seven-water iron sulfate as a weighed constituent. Each has a nonzero mass unit and no alternative, condition or per-row description. |
| media_detailed | .temp/ferrous-source/media_detailed.json | supports | The four selected constituents each have one independently located complete embedded parent, identical to its original. None of the four parent records lists a preparation step, equipment, nested solution or enclosing description qualifying the incoming material. |
| catalog | .temp/ferrous-source/mediadive-catalog-download.json | supports | MediaDive catalogue entry 12 explicitly identifies FeSO4 x 7 H2O with ChEBI 75836, CAS 7782-63-0 and formula FeH14O11S. |
| chebi | .temp/ferrous-source/chebi-75836.json | supports | The released ChEBI record specifically denotes iron(2+) sulfate heptahydrate and gives the formula Fe.7H2O.O4S. The anhydrous salt is a distinct related entity. |
| owner | data/ingredients/mapped/Feso4_X_7_H2o.yaml | supports | The selected active record names the same supplied hydrate. Its preferred label, MIM ID and reviewed chemical identifier agree with the source. |
| twin | data/ingredients/mapped/Feso4_X_7h2o.yaml | context_only | The spelling twin is marked REJECTED. Its history documents the merge into the 7 H2O entry. It carries its own minted identifier and supplies no supported release assertion for this decision. |
| registry | data/ids/mim_id_registry.tsv | supports | The MIM registry and lifecycle preserve MIM:0001089 as an active owner. |
| archive | .temp/ferrous-source/mim-reviewed-sssom.tar.gz | supports | The candidate package supports the complete exact MIM:0001089 to CHEBI:75836 assertion at canonical position 1213. The full decoded assertion SHA-256 is 2b32692cdf3c24a6413e52bcee804f60a343114057deba3ad330bf4013d8ac05. |
| edges | .temp/ferrous-source/edges.tsv | context_only | The frozen ordinary KG source graph retains all 409 original ingredient positions as has_part edges, carries the same decoded originals and emits CHEBI:75836. The graph identifier is a readback, rather than independent source evidence. |
| census | .temp/ferrous-source/census-final.json | context_only | At the pinned earlier build all 409 positions still lack source identity review. The gate records the physical edge digest used here. |

## Limits And Additional Notes

- The numerical source ID and catalogue cross-reference do not by themselves resolve the other 405 positions.
- The review covers the incoming material. The dissolved species, stock solutions, finished media and biological performance are outside the claim.
- The ordinary KG build must consume the resulting evidence and check the final packaged occurrence before a production release.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T102933Z-ferrous-sulfate-four-primary
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Primary identity assessment of four weighed ferrous sulfate heptahydrate constituents
started_at: '2026-12-09T10:21:00Z'
finished_at: '2026-12-09T10:29:33Z'
reviewer:
  identity: Codex /root, primary reviewer of the MediaDive source 12 selection
  kind: agent
  model: GPT-6
  independence: self_review
  independence_basis: I selected these four positions and verified their original
    rows, complete parent copies and chemical evidence. The separate skeptical reviewer
    screened the source independently and identified the single-copy cases.
skill: MIM native structured review with original-source and ChEBI material readback
completion: completed
verdict: pass_with_limitations
scientific_review: true
summary: The four original positions identify iron(II) sulfate heptahydrate as a separately
  weighed ingredient. I support binding these four to MIM:0001089. The provider and
  the reviewed MIM assertion identify the same heptahydrate as CHEBI:75836.
source:
  git_revision: 841c8271135e819a80d0c5bc73572a22d66dd32b
  state: working_tree
  inputs:
  - path: .temp/ferrous-source/census-final.json
    sha256: 35d8dcfe5b8a03a8fd30e1ea2406c0d5df262fbe6b23a652f45c38166ba97172
    role: context
  - path: .temp/ferrous-source/chebi-75836.json
    sha256: 660f9a3e9db82e3aed76c1249472c80cc06883c7d75d7f260fc040d9a6ffce3e
    role: context
  - path: .temp/ferrous-source/compounds.json
    sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
    role: context
  - path: .temp/ferrous-source/edges.tsv
    sha256: 699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866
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
targets:
- kind: snapshot_row
  label: mediadive.ingredient:12
  owner_paths:
  - path: data/ingredients/mapped/Feso4_X_7_H2o.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: proposed material owner for selected ingredient coordinates
  path: .temp/ferrous-source/solutions.json
  selector: '{"coordinates_sha256":"a97e3a686d7427f2d334cf93e255c56cfb92a4dcefa6879c387efc7c81a6a301","source_id":"mediadive.ingredient:12"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
    sha256: 24fb8887c55ca37a506c4197ff694db3fe9551155cbbb230fffb05bea3ba3e4d
  target_id: coordinate-cohort
scope:
  description: Identity of the original incoming ingredient at the four listed coordinates.
  selection: Four mass-denominated positions, each with one concordant complete parent
    in one medium, without a local preparation qualifier. The full source inventory
    has 409 positions.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - coordinate-cohort
checks:
- check_id: source
  name: Read original ingredient and enclosing context
  required: true
  status: passed
  summary: I recovered all four original and embedded records. Each selected row names
    one weighed heptahydrate constituent.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - catalog
- check_id: form
  name: Verify iron oxidation state and hydrate identity
  required: true
  status: passed
  summary: The original chemical label, provider formula and released ChEBI term agree
    on one iron(II) sulfate unit and seven waters.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - catalog
  - chebi
- check_id: owner
  name: Verify permanent record, historical twin and exact mapping decision
  required: true
  status: passed
  summary: The mapped owner has the supported full row. The rejected spelling twin
    is excluded.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - owner
  - twin
  - registry
  - archive
- check_id: graph
  name: Verify original graph rows and pre-review reference population
  required: true
  status: passed
  summary: The physical graph preserves 409 original records, and the previous census
    identifies all 409 as awaiting source review.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - edges
  - census
  - solutions
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/ferrous-source/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: Each selected original names provider ingredient 12 and specifies the seven-water
    iron sulfate as a weighed constituent. Each has a nonzero mass unit and no alternative,
    condition or per-row description.
- evidence_id: media_detailed
  kind: primary_source
  reference: .temp/ferrous-source/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: The four selected constituents each have one independently located complete
    embedded parent, identical to its original. None of the four parent records lists
    a preparation step, equipment, nested solution or enclosing description qualifying
    the incoming material.
- evidence_id: catalog
  kind: database
  reference: .temp/ferrous-source/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: MediaDive catalogue entry 12 explicitly identifies FeSO4 x 7 H2O with ChEBI
    75836, CAS 7782-63-0 and formula FeH14O11S.
- evidence_id: chebi
  kind: authority
  reference: .temp/ferrous-source/chebi-75836.json
  snapshot_sha256: 660f9a3e9db82e3aed76c1249472c80cc06883c7d75d7f260fc040d9a6ffce3e
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: The released ChEBI record specifically denotes iron(2+) sulfate heptahydrate
    and gives the formula Fe.7H2O.O4S. The anhydrous salt is a distinct related entity.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Feso4_X_7_H2o.yaml
  snapshot_sha256: 6895354b0f39c8e050d0d434e50a8f3cecf56b111a826d6cd2051e2e35eef8fc
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: The selected active record names the same supplied hydrate. Its preferred
    label, MIM ID and reviewed chemical identifier agree with the source.
- evidence_id: twin
  kind: record_content
  reference: data/ingredients/mapped/Feso4_X_7h2o.yaml
  snapshot_sha256: 417fb42a7b8e26a5c6939f2c868192a868ab86ff82dc3a0a9440f90fd7088316
  accessed_at: '2026-12-09T10:29:33Z'
  support: context_only
  summary: The spelling twin is marked REJECTED. Its history documents the merge into
    the 7 H2O entry. It carries its own minted identifier and supplies no supported
    release assertion for this decision.
- evidence_id: registry
  kind: record_content
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: The MIM registry and lifecycle preserve MIM:0001089 as an active owner.
- evidence_id: archive
  kind: prior_review
  reference: .temp/ferrous-source/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T10:29:33Z'
  support: supports
  summary: The candidate package supports the complete exact MIM:0001089 to CHEBI:75836
    assertion at canonical position 1213. The full decoded assertion SHA-256 is 2b32692cdf3c24a6413e52bcee804f60a343114057deba3ad330bf4013d8ac05.
- evidence_id: edges
  kind: database
  reference: .temp/ferrous-source/edges.tsv
  snapshot_sha256: 699240a37c6c44405008d8f1a8fb4efbbafd8aa0d19ec825f451cf04d6904866
  accessed_at: '2026-12-09T10:29:33Z'
  support: context_only
  summary: The frozen ordinary KG source graph retains all 409 original ingredient
    positions as has_part edges, carries the same decoded originals and emits CHEBI:75836.
    The graph identifier is a readback, rather than independent source evidence.
- evidence_id: census
  kind: prior_review
  reference: .temp/ferrous-source/census-final.json
  snapshot_sha256: 35d8dcfe5b8a03a8fd30e1ea2406c0d5df262fbe6b23a652f45c38166ba97172
  accessed_at: '2026-12-09T10:29:33Z'
  support: context_only
  summary: At the pinned earlier build all 409 positions still lack source identity
    review. The gate records the physical edge digest used here.
assessments:
- assessment_id: disposition
  area: identity
  topic: Original ingredient identity at four selected positions
  outcome: supported
  summary: The original material at each selected position is the heptahydrate represented
    by MIM:0001089. The candidate's reviewed whole-material external ID is CHEBI:75836.
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - media_detailed
  - catalog
  - chebi
  - owner
  - twin
  - registry
  - archive
  - edges
  - census
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: Applies to four exact original positions.
    evidence_ids:
    - solutions
    - media_detailed
  - name: source_identity_disposition
    value: same_material
    definition: The explicitly weighed heptahydrate matches the registered material.
    evidence_ids:
    - catalog
    - chebi
    - owner
  - name: source_remainder
    value: OPEN
    definition: The remaining 405 coordinates require other review. Forty rows in
      the full source inventory have explicit attributes, including stock and acidified
      preparations.
    evidence_ids:
    - solutions
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: Canonical exact assertion 1213 retains its existing supported disposition.
    evidence_ids:
    - archive
findings: []
actions: []
limitations:
- The numerical source ID and catalogue cross-reference do not by themselves resolve
  the other 405 positions.
- The review covers the incoming material. The dissolved species, stock solutions,
  finished media and biological performance are outside the claim.
- The ordinary KG build must consume the resulting evidence and check the final packaged
  occurrence before a production release.
```
