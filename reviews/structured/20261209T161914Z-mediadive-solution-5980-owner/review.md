# Whole-material identity of the stock defined by MediaDive solution 5980

- Review: 20261209T161914Z-mediadive-solution-5980-owner
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T16:16:00Z
- Finished UTC: 2026-12-09T16:19:14Z
- Reviewer: Codex, MIM and KG-Microbe release coordinator (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The MIM stock record cites the exact provider solution ID in its curated mapping and recipe-source evidence. The active permanent ID is eligible in the paired registry. The native provider name and concentration designation agree, including at all 308 selected graph positions. The selected build has yet to enroll this source binding.

## Scope And Provenance

Whether this original provider-defined whole preparation has a corresponding permanent MIM entry.

Selection: Frozen MediaDive child solution 5980 and the corresponding MIM stock owner.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-5980 | data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml # mim_id, preferred_term, ingredient_type and both source evidence links | maintained | MIM:0002997 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Match the typed provider record, stock scope and permanent owner | passed | True | stock-5980 | The exact original child ID and labelled stock agree with the native owner. The registry marks the entry active and eligible. |
| Verify the population of original references and its current graph status | passed | True | stock-5980 | The current graph conserves each reference under its source recipe identity. The selected material review roster has no nested grants. |

## Scientific And Domain Assessments

### Whether the provider-defined preparation is represented in the selected MIM registry

identity: supported. Targets: stock-5980.

MIM:0002997 represents this source-defined stock. The exact provider definition supplies direct evidence for the whole material, even though this owner has no external SSSOM assertions in the selected edition.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| provider | https://mediadive.dsmz.de/rest/solution/5980; Member 5980 in the original solutions.json used by the paired KG release check. | supports | The record identifies the child stock by ID and the 10x designation. All 308 original references with this ID carry its stock name. |
| native | data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml; The ontology_mapping evidence and component_assertion evidence each cite the same original solution URL. | supports | The owner classifies the preparation as STOCK_SOLUTION, carries the stable ID and retains the original preparation designation. |
| registry | https://github.com/CultureBotAI/MediaIngredientMech/pull/1875; Paired registry companion, registered-identities.tsv row MIM:0002997. | supports | The selected row marks the same source record and digest active, MAPPED, STOCK_SOLUTION and ingredient_node true. Its supported and withheld SSSOM counts are both zero. |
| producer | https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071; Original nested identity TSV; complete graph comparison at the 4,821 original nested positions. | supports | Original source records, the producer audit and its graph edges agree on source coordinates and child IDs. Solution 5980 accounts for 308 original nested positions. |
| gate | https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071; Real ingredient release census from f1de12310127bec512224fe0e6674137e006376f, mediadive_nested_solutions. | context_only | The selected graph retains the native child IDs at all nested positions. The review roster currently supplies zero whole-material bindings for that role. |

## Limits And Additional Notes

- This primary assessment addresses one frozen provider definition. New provider revisions and other preparations require their own identity comparison.
- A separate skeptical assessment and a native occurrence-bound admission with archive readback are still required to use the owner as a production ingredient endpoint.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T161914Z-mediadive-solution-5980-owner
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Whole-material identity of the stock defined by MediaDive solution 5980
started_at: '2026-12-09T16:16:00Z'
finished_at: '2026-12-09T16:19:14Z'
reviewer:
  identity: Codex, MIM and KG-Microbe release coordinator
  kind: agent
  independence: self_review
  independence_basis: I authored the KG coverage change and this primary source assessment.
    The provider definition and MIM owner predate that work. A separate scientific
    source reviewer is still required for build admission.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The source-defined whole stock already has permanent MIM:0002997.
  Use this identity for a proposed nested ingredient binding in the frozen edition.
summary: The MIM stock record cites the exact provider solution ID in its curated
  mapping and recipe-source evidence. The active permanent ID is eligible in the paired
  registry. The native provider name and concentration designation agree, including
  at all 308 selected graph positions. The selected build has yet to enroll this source
  binding.
source:
  state: git_commit
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  inputs:
  - path: data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml
    sha256: 4144014788e64526a4f17239854549a54e2a8002904a8faf7bc4e2b574446b37
    role: target
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
scope:
  description: Whether this original provider-defined whole preparation has a corresponding
    permanent MIM entry.
  selection: Frozen MediaDive child solution 5980 and the corresponding MIM stock
    owner.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-5980
  exclusions:
  - target: Constituents, other dilution designations and other provider solutions
    reason: The proposed identity is limited to the explicitly cited whole preparation.
  - target: Build and release decisions
    reason: The current production profile enrolls direct compound positions and needs
      a separately reviewed nested-source selection.
targets:
- target_id: stock-5980
  path: data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml
  label: MIM:0002997
  kind: maintained
  selector: mim_id, preferred_term, ingredient_type and both source evidence links
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml
    role: Maintained whole-stock owner
checks:
- check_id: native-source
  name: Match the typed provider record, stock scope and permanent owner
  required: true
  status: passed
  target_ids:
  - stock-5980
  evidence_ids:
  - provider
  - native
  - registry
  summary: The exact original child ID and labelled stock agree with the native owner.
    The registry marks the entry active and eligible.
- check_id: graph-scope
  name: Verify the population of original references and its current graph status
  required: true
  status: passed
  target_ids:
  - stock-5980
  evidence_ids:
  - producer
  - gate
  summary: The current graph conserves each reference under its source recipe identity.
    The selected material review roster has no nested grants.
evidence:
- evidence_id: provider
  kind: primary_source
  reference: https://mediadive.dsmz.de/rest/solution/5980
  locator: Member 5980 in the original solutions.json used by the paired KG release
    check.
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T16:19:14Z'
  support: supports
  summary: The record identifies the child stock by ID and the 10x designation. All
    308 original references with this ID carry its stock name.
- evidence_id: native
  kind: record_content
  reference: data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml
  locator: The ontology_mapping evidence and component_assertion evidence each cite
    the same original solution URL.
  snapshot_sha256: 4144014788e64526a4f17239854549a54e2a8002904a8faf7bc4e2b574446b37
  accessed_at: '2026-12-09T16:19:14Z'
  support: supports
  summary: The owner classifies the preparation as STOCK_SOLUTION, carries the stable
    ID and retains the original preparation designation.
- evidence_id: registry
  kind: database
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1875
  locator: Paired registry companion, registered-identities.tsv row MIM:0002997.
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T16:19:14Z'
  support: supports
  summary: The selected row marks the same source record and digest active, MAPPED,
    STOCK_SOLUTION and ingredient_node true. Its supported and withheld SSSOM counts
    are both zero.
- evidence_id: producer
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071
  locator: Original nested identity TSV; complete graph comparison at the 4,821 original
    nested positions.
  snapshot_sha256: e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847
  accessed_at: '2026-12-09T16:19:14Z'
  support: supports
  summary: Original source records, the producer audit and its graph edges agree on
    source coordinates and child IDs. Solution 5980 accounts for 308 original nested
    positions.
- evidence_id: gate
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071
  locator: Real ingredient release census from f1de12310127bec512224fe0e6674137e006376f,
    mediadive_nested_solutions.
  snapshot_sha256: 0c3960c01fb0cc2559c7dfdd21461b58ac37f51ff01b886626cced8e92b9fc47
  accessed_at: '2026-12-09T16:19:14Z'
  support: context_only
  summary: The selected graph retains the native child IDs at all nested positions.
    The review roster currently supplies zero whole-material bindings for that role.
assessments:
- assessment_id: material
  area: identity
  topic: Whether the provider-defined preparation is represented in the selected MIM
    registry
  outcome: supported
  target_ids:
  - stock-5980
  evidence_ids:
  - provider
  - native
  - registry
  - producer
  summary: MIM:0002997 represents this source-defined stock. The exact provider definition
    supplies direct evidence for the whole material, even though this owner has no
    external SSSOM assertions in the selected edition.
findings: []
actions: []
limitations:
- This primary assessment addresses one frozen provider definition. New provider revisions
  and other preparations require their own identity comparison.
- A separate skeptical assessment and a native occurrence-bound admission with archive
  readback are still required to use the owner as a production ingredient endpoint.
links:
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2074
- https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
```
