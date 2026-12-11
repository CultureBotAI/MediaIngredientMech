# 17β-estradiol primary identity and the December SSSOM assertion

- Review: 20261209T093516Z-estradiol-primary-1724
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T09:22:00Z
- Finished UTC: 2026-12-09T09:35:16Z
- Reviewer: Codex (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

NBRC names the 17β isomer. ChEBI assigns that isomer to CHEBI:16469 and distinguishes the broader estradiol class. The single-record December projection reproduces all 13 historical fields. Recommend the exact assertion at the recovered payload digest for ordinary successor review.

## Scope And Provenance

One maintained ingredient, its primary mapping and complete recovered assertion.

Selection: First MAPPED owner whose absent canonical row stops the December graph producer at 3d44f8229e58e9d35783473b71ba2435095e088a.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 3d44f8229e58e9d35783473b71ba2435095e088a.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| MIM:0002957 | data/ingredients/mapped/17beta-Estradiol.yaml | maintained | 17β-Estradiol |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Strict native owner schema | passed | True | MIM:0002957 | The native schema validator found zero errors in the one material. |
| Native row and source comparison | passed | True | MIM:0002957 | Validated all 9,980 registered owners, the aggregate counterpart, the current KG-Microbe enrichment and the finalized target. All 13 row fields match the recovered historical assertion. |

## Scientific And Domain Assessments

### Stereochemical scope

identity: supported. Targets: MIM:0002957.

The source and authority identify the same 17β form. Retain MIM:0002957 and the specific ChEBI target. The class and 17α isomer require separate identities.

### Complete 13-field payload

grounding: supported. Targets: MIM:0002957.

The Greek source name corresponds to the ASCII ChEBI label. The native exact-name KGM enrichment duplicates the canonical label and contributes no display alias. The recovered row has empty comment, other and validation_method fields. Its external predicate is scientifically supported.

### Historical method, date and numerical confidence

provenance: supported. Targets: MIM:0002957.

SYNONYM_MATCH yields an exact predicate, native method code semapv:ManualMappingCuration and policy score 0.99. The underlying judgment is agent-assisted. The curator token and November 10 date refer to the subsequent stable-ID event. Keep those definitions with any reuse.

### Permanent registry and graph use

scope: supported. Targets: MIM:0002957.

A later build may use the reviewed material identity when the precise source occurrence is admitted. The molecular identity alone supplies no evidence that an arbitrary source used this material.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| nbrc | https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1181 | supports | The source ingredient cell explicitly identifies 17β-estradiol. It supplies the material name. |
| chebi | https://www.ebi.ac.uk/chebi/backend/api/public/compound/16469/ | supports | Released ChEBI record 16469 gives the 17β isomer, formula C18H24O2, InChIKey VOXZDWNPVJITMN-ZBRFXRBCSA-N and a separate is-a parent CHEBI:23965. It also records KEGG COMPOUND C00951. |
| owner | data/ingredients/mapped/17beta-Estradiol.yaml | supports | Both maintained representations agree. The native mapping evidence explicitly credits an agent. The last event assigns the permanent MIM identifier. |
| historic | reports/successor_sssom_20261208/estradiol-primary/historical-row.tsv | supports | The original November generated and installed rows match at position 43. The content digest is a3ec71b30c9c4db66534b3111f2e836727a68ac35b556ddc2e226757552a1b05. |
| node | reports/successor_sssom_20261208/estradiol-primary/readback.json#/target_node | supports | The M5 scoped ontology archive contains CHEBI:16469 as biolink:ChemicalEntity with the matching ASCII label. |
| projection | reports/successor_sssom_20261208/estradiol-primary/readback.json | supports | Pinned native Claw projection using the December owner and KGM inputs reproduces the historic decoded row digest. Both asserted KGM source tokens are present. The ordinary canonical table contains zero assertions for this owner or target. |

## Limits And Additional Notes

- This result applies to the one recorded assertion digest. The complete native generation and installation procedure must still assess the candidate that it actually emits under issue 1724.
- The finalized ontology node is from a scoped M5 archive. Ingredient source bindings and a final KG-Microbe build were outside this assessment.
- The source provider specifies the isomer by name. The structure identifier comes from ChEBI. Concentration, organisms and growth claims were outside scope.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T093516Z-estradiol-primary-1724
kind: record
repository: CultureBotAI/MediaIngredientMech
title: 17β-estradiol primary identity and the December SSSOM assertion
started_at: '2026-12-09T09:22:00Z'
finished_at: '2026-12-09T09:35:16Z'
reviewer:
  identity: Codex
  kind: agent
  independence: independent
  independence_basis: Fresh assessment of the historical agent-authored assertion
    against its original provider, the ChEBI authority and a current row projection.
    This reviewer authored the diagnostic comparison.
skill: review-yaml-record; lbnl-mech-record-review; shared-literature
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Exact identity supported for successor intake; operational installation
  still pending
summary: NBRC names the 17β isomer. ChEBI assigns that isomer to CHEBI:16469 and distinguishes
  the broader estradiol class. The single-record December projection reproduces all
  13 historical fields. Recommend the exact assertion at the recovered payload digest
  for ordinary successor review.
scope:
  description: One maintained ingredient, its primary mapping and complete recovered
    assertion.
  selection: First MAPPED owner whose absent canonical row stops the December graph
    producer at 3d44f8229e58e9d35783473b71ba2435095e088a.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - MIM:0002957
  exclusions:
  - target: Recipe occurrence acceptance and the whole-source SSSOM publication
    reason: These depend on independent source bindings and complete native assembly
      and application.
checks:
- check_id: owner-schema
  name: Strict native owner schema
  status: passed
  required: true
  target_ids:
  - MIM:0002957
  command: python scripts/validate_strict.py data/ingredients/mapped/17beta-Estradiol.yaml
    --workers 1 --out .temp/estradiol-primary-1724/strict.tsv
  summary: The native schema validator found zero errors in the one material.
  evidence_ids:
  - owner
  exit_code: 0
  expected_exit_code: 0
- check_id: projection
  name: Native row and source comparison
  status: passed
  required: true
  target_ids:
  - MIM:0002957
  command: python scripts/adhoc/review_estradiol_primary_1724.py (original inputs
    in the readback and reproduction instructions)
  summary: Validated all 9,980 registered owners, the aggregate counterpart, the current
    KG-Microbe enrichment and the finalized target. All 13 row fields match the recovered
    historical assertion.
  evidence_ids:
  - historic
  - node
  - projection
  - nbrc
  - chebi
  exit_code: 0
  expected_exit_code: 0
evidence:
- evidence_id: nbrc
  kind: primary_source
  reference: https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1181
  accessed_at: '2026-12-09T09:29:24Z'
  support: supports
  summary: The source ingredient cell explicitly identifies 17β-estradiol. It supplies
    the material name.
  snapshot_sha256: 2724a0074719e6a1ba3cb6b324fc3efb08557d978b430ab4a9f295af8fd57367
- evidence_id: chebi
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/16469/
  accessed_at: '2026-12-09T09:29:12Z'
  support: supports
  summary: Released ChEBI record 16469 gives the 17β isomer, formula C18H24O2, InChIKey
    VOXZDWNPVJITMN-ZBRFXRBCSA-N and a separate is-a parent CHEBI:23965. It also records
    KEGG COMPOUND C00951.
  snapshot_sha256: e3e0bbe5a6792d343410cb6a882b035ab5e28be7d09762ab6f440e14ca86418f
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/17beta-Estradiol.yaml
  accessed_at: '2026-12-09T09:35:16Z'
  support: supports
  summary: Both maintained representations agree. The native mapping evidence explicitly
    credits an agent. The last event assigns the permanent MIM identifier.
  snapshot_sha256: b75068dc78421aad7e5d4458300f98dfceda40b2f29cde0b0ffe9af38267b38d
- evidence_id: historic
  kind: prior_review
  reference: reports/successor_sssom_20261208/estradiol-primary/historical-row.tsv
  accessed_at: '2026-12-09T09:35:16Z'
  support: supports
  summary: The original November generated and installed rows match at position 43.
    The content digest is a3ec71b30c9c4db66534b3111f2e836727a68ac35b556ddc2e226757552a1b05.
- evidence_id: node
  kind: database
  reference: reports/successor_sssom_20261208/estradiol-primary/readback.json#/target_node
  accessed_at: '2026-12-09T09:35:16Z'
  support: supports
  summary: The M5 scoped ontology archive contains CHEBI:16469 as biolink:ChemicalEntity
    with the matching ASCII label.
- evidence_id: projection
  kind: validation
  reference: reports/successor_sssom_20261208/estradiol-primary/readback.json
  accessed_at: '2026-12-09T09:35:16Z'
  support: supports
  summary: Pinned native Claw projection using the December owner and KGM inputs reproduces
    the historic decoded row digest. Both asserted KGM source tokens are present.
    The ordinary canonical table contains zero assertions for this owner or target.
assessments:
- assessment_id: material
  area: identity
  topic: Stereochemical scope
  outcome: supported
  summary: The source and authority identify the same 17β form. Retain MIM:0002957
    and the specific ChEBI target. The class and 17α isomer require separate identities.
  target_ids:
  - MIM:0002957
  evidence_ids:
  - nbrc
  - chebi
  - owner
- assessment_id: full-row
  area: grounding
  topic: Complete 13-field payload
  outcome: supported
  summary: The Greek source name corresponds to the ASCII ChEBI label. The native
    exact-name KGM enrichment duplicates the canonical label and contributes no display
    alias. The recovered row has empty comment, other and validation_method fields.
    Its external predicate is scientifically supported.
  target_ids:
  - MIM:0002957
  evidence_ids:
  - historic
  - node
  - projection
  - owner
  - chebi
- assessment_id: attribution
  area: provenance
  topic: Historical method, date and numerical confidence
  outcome: supported
  summary: SYNONYM_MATCH yields an exact predicate, native method code semapv:ManualMappingCuration
    and policy score 0.99. The underlying judgment is agent-assisted. The curator
    token and November 10 date refer to the subsequent stable-ID event. Keep those
    definitions with any reuse.
  target_ids:
  - MIM:0002957
  evidence_ids:
  - historic
  - owner
  - projection
- assessment_id: scope
  area: scope
  topic: Permanent registry and graph use
  outcome: supported
  summary: A later build may use the reviewed material identity when the precise source
    occurrence is admitted. The molecular identity alone supplies no evidence that
    an arbitrary source used this material.
  target_ids:
  - MIM:0002957
  evidence_ids:
  - owner
  - nbrc
  - projection
findings: []
actions: []
limitations:
- This result applies to the one recorded assertion digest. The complete native generation
  and installation procedure must still assess the candidate that it actually emits
  under issue 1724.
- The finalized ontology node is from a scoped M5 archive. Ingredient source bindings
  and a final KG-Microbe build were outside this assessment.
- The source provider specifies the isomer by name. The structure identifier comes
  from ChEBI. Concentration, organisms and growth claims were outside scope.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1724
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1748
tags:
- chemical-identity
- stereochemistry
- sssom
- successor-intake
source:
  git_revision: 3d44f8229e58e9d35783473b71ba2435095e088a
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/curated/mapped_ingredients.yaml
    sha256: 8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/17beta-Estradiol.yaml
    sha256: b75068dc78421aad7e5d4458300f98dfceda40b2f29cde0b0ffe9af38267b38d
    role: target
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/estradiol-primary/historical-row.tsv
    sha256: e5654230bb394248176cab4579152504d4437b55361cffe51a3159c0f3229d76
    role: context
  - path: reports/successor_sssom_20261208/estradiol-primary/readback.json
    sha256: 5dca6af21956b501bda14ba68f429007198e9ba8f6becfe02a29b72d5f4b4f2a
    role: context
  - path: scripts/adhoc/review_estradiol_primary_1724.py
    sha256: 515c7e501ac171ccd6b1b5d2fcbc21e100ba3ce8a52c13328f51a0878ae927b6
    role: context
  - path: src/mediaingredientmech/schema/mediaingredientmech.yaml
    sha256: 5d23a1fe91588652321f36317c8894b6699e002e122915e9d1e59d7f3c3e2cfb
    role: context
targets:
- target_id: MIM:0002957
  path: data/ingredients/mapped/17beta-Estradiol.yaml
  label: 17β-Estradiol
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/17beta-Estradiol.yaml
    role: Native material record and primary mapping
  - repository: CultureBotAI/MediaIngredientMech
    path: data/curated/mapped_ingredients.yaml
    role: Corresponding mapped ingredient collection entry selected by permanent MIM
      ID
```
