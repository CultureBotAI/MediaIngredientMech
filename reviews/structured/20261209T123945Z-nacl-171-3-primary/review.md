# Sodium chloride as an incoming constituent at MediaDive solution 171 position 3

- Review: 20261209T123945Z-nacl-171-3-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T12:34:40Z
- Finished UTC: 2026-12-09T12:39:45Z
- Reviewer: Codex /root, sodium chloride coordinate primary reviewer (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The original provider records name sodium chloride at this position. Its active permanent MIM entry describes the material supplied. The complete external mapping carries a separate unresolved synonym.

## Scope And Provenance

The one original position represented by the native target digest.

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
| Original ingredient and context | passed | True | coordinate-cohort | The standalone and embedded records agree on the incoming constituent. The enclosing title supports use as a constituent. |
| Permanent whole-material owner | passed | True | coordinate-cohort | The active single-ingredient entry fits the original material. The named complete medium and a concentration-specific stock exceed the source scope. |
| Independent external disposition | passed | True | coordinate-cohort | The exact external row retains its WITHHOLD decision. This assessment covers only the permanent MIM owner at the listed coordinate. |

## Scientific And Domain Assessments

### Material identity of one source constituent

identity: supported. Targets: coordinate-cohort.

The selected original ingredient and the permanent single-ingredient entry both identify sodium chloride.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | .temp/mediadive-release-inputs/solutions.json | supports | The selected original position identifies provider ingredient 43 as NaCl. This required constituent is measured by mass and has no ingredient attribute or condition. |
| medium | .temp/mediadive-release-inputs/media_detailed.json | supports | The original solution appears once in the enclosing medium. The title explicitly describes medium with NaCl. The component and its multicomponent parent have different identities. There is no supplied NaCl stock at the selected position. |
| compound | .temp/mediadive-release-inputs/compounds.json | supports | The original compound dictionary names provider ID 43 NaCl. |
| catalogue | .temp/mediadive-release-inputs/mediadive-catalog-download.json | supports | The separately retained provider catalogue identifies 43 as NaCl, with CAS 7647-14-5 and CHEBI:26710. This corroborates the chemical name. |
| owner | data/ingredients/mapped/Nacl.yaml | supports | The single-ingredient owner has preferred name NaCl and permanent ID MIM:0001837. Its synonyms include preparation-specific material and require separate adjudication. |
| parent | data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml | supports | MIM:0002722 describes a named whole medium. The original position specifies a single constituent. |
| registry | data/ids/mim_id_registry.tsv | supports | The permanent label and active mint for MIM:0001837 match this material. |
| lifecycle | data/ids/mim_id_lifecycle.tsv | supports | The native resolver finds the registered owner active and without a replacement. |
| archive | .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz | supports | The selected archive withholds exact CHEBI:26710 at position 2048. |
| ledger | reports/successor_sssom_20261208/mapping-review.json | supports | The original decision identifies the owner and full held row. Its concentration-specific synonym is inappropriate for the generic compound. |
| canonical | mappings/ingredient_mappings.sssom.tsv | supports | The original exact assertion, including its synonyms and metadata, remains in the digest-bound review. |
| intake | .temp/nacl-source-canary/graph-intake.json | supports | The frozen M1 and M5 intake matches this original row, standalone solution and entire enclosing medium. The historical graph emitted CHEBI:26710 without a current source admission. |

## Limits And Additional Notes

- The other 1,653 source positions remain open. This assessment alone adds zero graph admissions.
- The exact ChEBI assertion remains withheld at position 2048. Finite-concentration preparations, named media, and the external relations of the complete owner are outside this assessment.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T123945Z-nacl-171-3-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Sodium chloride as an incoming constituent at MediaDive solution 171 position
  3
started_at: '2026-12-09T12:34:40Z'
finished_at: '2026-12-09T12:39:45Z'
reviewer:
  identity: Codex /root, sodium chloride coordinate primary reviewer
  kind: agent
  independence: self_review
  independence_basis: I prepared the native request, examined both original source
    representations and compared the permanent chemical and named-medium owners.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support MIM:0001837 for the single incoming constituent.
summary: The original provider records name sodium chloride at this position. Its
  active permanent MIM entry describes the material supplied. The complete external
  mapping carries a separate unresolved synonym.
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
  - path: .temp/nacl-source-canary/graph-intake.json
    sha256: 8425993681249ff9b3a51b8e72cb63b610eebbd56dce5defbf2f91699b912c91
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
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: reports/successor_sssom_20261208/mediadive-nacl-native/proposed-request.json
    sha256: 34a93b9780c89faab2ebb5c30ec0edbaba9181c58655558d23671237dbdab79a
    role: context
scope:
  description: The one original position represented by the native target digest.
  selection: '{"coordinates_sha256":"844117368ef53f7613bc9ff9142d1af17d3f85a453fc2e95a6ecf441568cb56b","source_id":"mediadive.ingredient:43"}'
  population_size: 1
  coverage: full
  reviewed_target_ids:
  - coordinate-cohort
targets:
- kind: snapshot_row
  label: mediadive.ingredient:43
  owner_paths:
  - path: data/ingredients/mapped/Nacl.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: proposed material owner for selected ingredient coordinates
  path: .temp/mediadive-release-inputs/solutions.json
  selector: '{"coordinates_sha256":"844117368ef53f7613bc9ff9142d1af17d3f85a453fc2e95a6ecf441568cb56b","source_id":"mediadive.ingredient:43"}'
  semantic_digest:
    algorithm: mim-source-coordinate-cohort-sha256-v1
    description: Original ingredient coordinates and context, open remainder, current
      owner and frozen external package
    sha256: e61c8636be511f328009ad47205523999a96f3498bd0287451f77ab030dab0b4
  target_id: coordinate-cohort
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: .temp/mediadive-release-inputs/solutions.json
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The selected original position identifies provider ingredient 43 as NaCl.
    This required constituent is measured by mass and has no ingredient attribute
    or condition.
- evidence_id: medium
  kind: primary_source
  reference: .temp/mediadive-release-inputs/media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The original solution appears once in the enclosing medium. The title explicitly
    describes medium with NaCl. The component and its multicomponent parent have different
    identities. There is no supplied NaCl stock at the selected position.
- evidence_id: compound
  kind: database
  reference: .temp/mediadive-release-inputs/compounds.json
  snapshot_sha256: 5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The original compound dictionary names provider ID 43 NaCl.
- evidence_id: catalogue
  kind: database
  reference: .temp/mediadive-release-inputs/mediadive-catalog-download.json
  snapshot_sha256: 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The separately retained provider catalogue identifies 43 as NaCl, with
    CAS 7647-14-5 and CHEBI:26710. This corroborates the chemical name.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Nacl.yaml
  snapshot_sha256: cb0278d64ef3218f5ee194f0f3e5cbc50b9bfd1245bf8271406f059c2b3db438
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The single-ingredient owner has preferred name NaCl and permanent ID MIM:0001837.
    Its synonyms include preparation-specific material and require separate adjudication.
- evidence_id: parent
  kind: record_content
  reference: data/ingredients/mapped/Basal_Mineral_NaCl_Medium.yaml
  snapshot_sha256: 6b7e7c1ac17563f97820c1be38f097f9abb6fef44bf4ae639acfdff6569e9be6
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: MIM:0002722 describes a named whole medium. The original position specifies
    a single constituent.
- evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The permanent label and active mint for MIM:0001837 match this material.
- evidence_id: lifecycle
  kind: authority
  reference: data/ids/mim_id_lifecycle.tsv
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The native resolver finds the registered owner active and without a replacement.
- evidence_id: archive
  kind: authority
  reference: .temp/mediadive-release-inputs/mim-reviewed-sssom.tar.gz
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The selected archive withholds exact CHEBI:26710 at position 2048.
- evidence_id: ledger
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The original decision identifies the owner and full held row. Its concentration-specific
    synonym is inappropriate for the generic compound.
- evidence_id: canonical
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The original exact assertion, including its synonyms and metadata, remains
    in the digest-bound review.
- evidence_id: intake
  kind: prior_review
  reference: .temp/nacl-source-canary/graph-intake.json
  snapshot_sha256: 8425993681249ff9b3a51b8e72cb63b610eebbd56dce5defbf2f91699b912c91
  accessed_at: '2026-12-09T12:39:45Z'
  support: supports
  summary: The frozen M1 and M5 intake matches this original row, standalone solution
    and entire enclosing medium. The historical graph emitted CHEBI:26710 without
    a current source admission.
checks:
- check_id: position
  name: Original ingredient and context
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - medium
  - compound
  - intake
  summary: The standalone and embedded records agree on the incoming constituent.
    The enclosing title supports use as a constituent.
- check_id: identity
  name: Permanent whole-material owner
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - catalogue
  - owner
  - parent
  - registry
  - lifecycle
  summary: The active single-ingredient entry fits the original material. The named
    complete medium and a concentration-specific stock exceed the source scope.
- check_id: external
  name: Independent external disposition
  required: true
  status: passed
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - archive
  - ledger
  - canonical
  summary: The exact external row retains its WITHHOLD decision. This assessment covers
    only the permanent MIM owner at the listed coordinate.
assessments:
- assessment_id: disposition
  area: identity
  topic: Material identity of one source constituent
  outcome: supported
  target_ids:
  - coordinate-cohort
  evidence_ids:
  - solutions
  - medium
  - compound
  - catalogue
  - owner
  - parent
  - registry
  - lifecycle
  - archive
  - ledger
  - canonical
  - intake
  dimensions:
  - name: source_identity_scope
    value: listed_source_coordinates
    definition: The selected third constituent of original solution 171.
    evidence_ids:
    - solutions
    - medium
  - name: source_remainder
    value: OPEN
    definition: The other 1,653 source positions have their own contexts.
    evidence_ids:
    - solutions
    - medium
  - name: external_mapping_effect
    value: preserve_selected_archive
    definition: The complete external assertion stays withheld.
    evidence_ids:
    - archive
    - ledger
  - name: source_identity_disposition
    value: same_material
    definition: The selected incoming sodium chloride corresponds to the permanent
      single-ingredient owner.
    evidence_ids:
    - solutions
    - medium
    - owner
    - catalogue
  summary: The selected original ingredient and the permanent single-ingredient entry
    both identify sodium chloride.
findings: []
actions: []
limitations:
- The other 1,653 source positions remain open. This assessment alone adds zero graph
  admissions.
- The exact ChEBI assertion remains withheld at position 2048. Finite-concentration
  preparations, named media, and the external relations of the complete owner are
  outside this assessment.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1829
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1831
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985
```
