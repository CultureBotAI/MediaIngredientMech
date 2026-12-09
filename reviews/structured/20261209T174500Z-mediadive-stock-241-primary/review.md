# Permanent material identity of MediaDive solution 241

- Review: 20261209T174500Z-mediadive-stock-241-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:40:00Z
- Finished UTC: 2026-12-09T17:45:00Z
- Reviewer: Codex, KG ingredient source assessor (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The permanent stock record cites the exact provider solution as recipe evidence. All 170 original positions identify this one stock, including two positions in the same parent. The generic stock name remains excluded from global identity resolution.

## Scope And Provenance

Identity of the complete source-defined stock referenced at the frozen provider's numeric child ID 241.

Selection: All 170 distinct native coordinates in 169 parents and their original provider and detailed-view counterparts.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base d0bde7d3112cb526459bf2af0208f8526046021d.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-241 | data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml # Permanent stock identity, source-qualified preferred term, structured recipe citation to solution 241 and local generic-label rejection. | maintained | MIM:0002999 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Reopen one original provider position in both views and its native audit | passed | True | stock-241 | The canary verified the numeric child, preserved source label, complete native row digest and the registered whole owner on one physical source coordinate. |
| Check the source-specific identity at all distinct coordinates, retaining every repeated embedded use | passed | True | stock-241 | All 170 standalone reference rows agree with the original audit and every repeated provider view. There are 169 distinct parents and 182 embedded reference copies. All 169 embedded child definitions agree with the original child. |
| Compare the structured source citation, registry record, candidate owners and lexical restriction | passed | True | stock-241 | The stock record cites the original definition as structured recipe evidence. The inventory contains one owner with that citation. Its generic synonym is explicitly rejected even though only child 241 has that exact name in the present standalone dictionary. |

## Scientific And Domain Assessments

### The whole material represented by an original typed child reference to MediaDive 241

identity: supported. Targets: stock-241.

MIM:0002999 supports the source-specific material identity at all 170 original positions. Zero of these require a separate identity hold. Each still requires separate graph admission.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| original | https://mediadive.dsmz.de/rest/solution/241; Frozen solutions.json. Child 241 and each original numeric reference. | supports | The typed ID and raw source label agree at all 170 positions. No selected row also carries a compound ID. Complete child digest d79fc8a5f02f68500e2e473476cd4b6f355ce4c50f4006389bf63ed091beae27. |
| embedded | https://mediadive.dsmz.de; Original media_detailed.json solution definitions and nested references by exact parent and source position. | supports | Repetition across detailed records adds twelve embedded mentions beyond the 170 original coordinates. Every repeated original row and full child copy agrees. |
| audit | https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071; mediadive_nested_solution_identity.tsv, retained_identifier mediadive.solution:241. | supports | One retained native child reference per coordinate, with an exact match to the complete original row and its recorded hash. |
| owner | data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml; mim_id, ingredient_type, source-qualified preferred term, component_assertion.evidence and rejected synonym. | supports | The maintained entry identifies the DSMZ 161 stock and records MediaDive 241 and the DSMZ 161 publication as recipe sources. The repeated ontology evidence is recorded as an LLM suggestion. The owner retains the original wording as a restricted local label. |
| register | https://github.com/CultureBotAI/MediaIngredientMech/pull/1875; registered-identities.tsv in the December paired owner download | supports | MIM:0002999 is an active, eligible stock and its registered file has the matching digest. It has zero supported and zero withheld external assertions. |
| inventory | https://github.com/CultureBotAI/MediaIngredientMech/pull/1832; Complete frozen owner-candidates.tsv for mediadive.solution:241 | supports | The all-owner inventory gives one candidate from a structured recipe-source URL. None of its evidence is an approved SSSOM assertion for the stock. |
| canary | scripts/adhoc/check_stock_241_source.py; Saved single-position JSON produced with --first. | supports | The saved original full source row digest is 3873684dcf433efc62e88292fd682f33d7229f576764037f4bf71f665f0835cf. |
| result | scripts/adhoc/check_stock_241_source.py; Saved full JSON produced without --first. | supports | The ordered coordinate-and-source-row commitments reproduce 9f68093448e21da8b114e2108a7db1b2c1e2c6b7949ae1fe18e7cc1f9ceb87b0. No selected row adds a second typed identity or conflicting name. |

## Limits And Additional Notes

- The exact provider name occurs on a single standalone definition in this edition. Its documented MIM rejection as a global synonym still applies, including other sources that use the same wording.
- This review covers the whole stock. It approves no individual component assertion, preparation detail, organism association, or equivalence between a recipe and a material.
- This scientific primary contributes zero graph admissions, external mappings or release approvals. The native child identity remains available separately.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T174500Z-mediadive-stock-241-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Permanent material identity of MediaDive solution 241
started_at: '2026-12-09T17:40:00Z'
finished_at: '2026-12-09T17:45:00Z'
reviewer:
  identity: Codex, KG ingredient source assessor
  kind: agent
  independence: self_review
  independence_basis: I wrote the source comparison and this primary assessment. The
    original provider records, native KG audit, stock owner, release registry and
    candidate inventory predate the assessment.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The whole material identified by an explicit reference to MediaDive
  solution 241 is represented by MIM:0002999 in this source edition.
summary: The permanent stock record cites the exact provider solution as recipe evidence.
  All 170 original positions identify this one stock, including two positions in the
  same parent. The generic stock name remains excluded from global identity resolution.
source:
  state: git_commit
  git_revision: d0bde7d3112cb526459bf2af0208f8526046021d
  inputs:
  - path: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
    sha256: fc76866fea7b95fa4d08b056926166186610dcc30e30d101f8d08d37c38f5e4b
    role: target
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: reports/successor_sssom_20261208/withheld-graph-priorities/nested-solutions/owner-candidates.tsv
    sha256: b8d1c705829f69aba249d171a77d699235fc0f40f7f626586404086deaf556ef
    role: context
scope:
  description: Identity of the complete source-defined stock referenced at the frozen
    provider's numeric child ID 241.
  selection: All 170 distinct native coordinates in 169 parents and their original
    provider and detailed-view counterparts.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-241
  exclusions:
  - target: Unqualified terms, other source definitions and component identities
    reason: These uses have no verified numeric child reference to this stock.
  - target: Source admission, graph, archives and release decisions
    reason: Build admission requires a separate native consumer and persisted output.
targets:
- target_id: stock-241
  path: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
  label: MIM:0002999
  kind: maintained
  selector: Permanent stock identity, source-qualified preferred term, structured
    recipe citation to solution 241 and local generic-label rejection.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
    role: Maintained whole stock
checks:
- check_id: single-position
  name: Reopen one original provider position in both views and its native audit
  required: true
  status: passed
  target_ids:
  - stock-241
  evidence_ids:
  - original
  - embedded
  - audit
  - canary
  summary: The canary verified the numeric child, preserved source label, complete
    native row digest and the registered whole owner on one physical source coordinate.
- check_id: whole-population
  name: Check the source-specific identity at all distinct coordinates, retaining
    every repeated embedded use
  required: true
  status: passed
  target_ids:
  - stock-241
  evidence_ids:
  - original
  - embedded
  - audit
  - result
  summary: All 170 standalone reference rows agree with the original audit and every
    repeated provider view. There are 169 distinct parents and 182 embedded reference
    copies. All 169 embedded child definitions agree with the original child.
- check_id: owner-and-rejected-label
  name: Compare the structured source citation, registry record, candidate owners
    and lexical restriction
  required: true
  status: passed
  target_ids:
  - stock-241
  evidence_ids:
  - original
  - owner
  - register
  - inventory
  summary: The stock record cites the original definition as structured recipe evidence.
    The inventory contains one owner with that citation. Its generic synonym is explicitly
    rejected even though only child 241 has that exact name in the present standalone
    dictionary.
evidence:
- evidence_id: original
  kind: primary_source
  reference: https://mediadive.dsmz.de/rest/solution/241
  locator: Frozen solutions.json. Child 241 and each original numeric reference.
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: The typed ID and raw source label agree at all 170 positions. No selected
    row also carries a compound ID. Complete child digest d79fc8a5f02f68500e2e473476cd4b6f355ce4c50f4006389bf63ed091beae27.
- evidence_id: embedded
  kind: primary_source
  reference: https://mediadive.dsmz.de
  locator: Original media_detailed.json solution definitions and nested references
    by exact parent and source position.
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: Repetition across detailed records adds twelve embedded mentions beyond
    the 170 original coordinates. Every repeated original row and full child copy
    agrees.
- evidence_id: audit
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071
  locator: mediadive_nested_solution_identity.tsv, retained_identifier mediadive.solution:241.
  snapshot_sha256: e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: One retained native child reference per coordinate, with an exact match
    to the complete original row and its recorded hash.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
  locator: mim_id, ingredient_type, source-qualified preferred term, component_assertion.evidence
    and rejected synonym.
  snapshot_sha256: fc76866fea7b95fa4d08b056926166186610dcc30e30d101f8d08d37c38f5e4b
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: The maintained entry identifies the DSMZ 161 stock and records MediaDive
    241 and the DSMZ 161 publication as recipe sources. The repeated ontology evidence
    is recorded as an LLM suggestion. The owner retains the original wording as a
    restricted local label.
- evidence_id: register
  kind: database
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1875
  locator: registered-identities.tsv in the December paired owner download
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: MIM:0002999 is an active, eligible stock and its registered file has the
    matching digest. It has zero supported and zero withheld external assertions.
- evidence_id: inventory
  kind: validation
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
  locator: Complete frozen owner-candidates.tsv for mediadive.solution:241
  snapshot_sha256: b8d1c705829f69aba249d171a77d699235fc0f40f7f626586404086deaf556ef
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: The all-owner inventory gives one candidate from a structured recipe-source
    URL. None of its evidence is an approved SSSOM assertion for the stock.
- evidence_id: canary
  kind: validation
  reference: scripts/adhoc/check_stock_241_source.py
  locator: Saved single-position JSON produced with --first.
  snapshot_sha256: 2b88e8f60e7403a8ab72ccee03101c73bf19a5dc3c14113ac4134356d9311e2d
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: The saved original full source row digest is 3873684dcf433efc62e88292fd682f33d7229f576764037f4bf71f665f0835cf.
- evidence_id: result
  kind: validation
  reference: scripts/adhoc/check_stock_241_source.py
  locator: Saved full JSON produced without --first.
  snapshot_sha256: 24d1e38cf26376e680ae2af02688905ca57aafe60e4ffba91152082477e15ba2
  accessed_at: '2026-12-09T17:45:00Z'
  support: supports
  summary: The ordered coordinate-and-source-row commitments reproduce 9f68093448e21da8b114e2108a7db1b2c1e2c6b7949ae1fe18e7cc1f9ceb87b0.
    No selected row adds a second typed identity or conflicting name.
assessments:
- assessment_id: scoped-material
  area: identity
  topic: The whole material represented by an original typed child reference to MediaDive
    241
  outcome: supported
  target_ids:
  - stock-241
  evidence_ids:
  - original
  - embedded
  - audit
  - owner
  - register
  - inventory
  - canary
  - result
  summary: MIM:0002999 supports the source-specific material identity at all 170 original
    positions. Zero of these require a separate identity hold. Each still requires
    separate graph admission.
findings: []
actions: []
limitations:
- The exact provider name occurs on a single standalone definition in this edition.
  Its documented MIM rejection as a global synonym still applies, including other
  sources that use the same wording.
- This review covers the whole stock. It approves no individual component assertion,
  preparation detail, organism association, or equivalence between a recipe and a
  material.
- This scientific primary contributes zero graph admissions, external mappings or
  release approvals. The native child identity remains available separately.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2080
```
