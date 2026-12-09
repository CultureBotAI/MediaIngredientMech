# Independent check of the provider-defined stock at MediaDive solution 241

- Review: 20261209T175121Z-mediadive-stock-241-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:46:40Z
- Finished UTC: 2026-12-09T17:51:21Z
- Reviewer: Codex MIM source-scope reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The typed reference to MediaDive solution 241 identifies the source-specific permanent stock MIM:0002999. All 170 distinct positions match across three retained representations. The owner explicitly restricts use of its generic label.

## Scope And Provenance

The whole stock designated by the provider's solution key 241.

Selection: All positions that retain the numeric child key 241 in the pinned bulk source and their corresponding embedded records and native audit entries.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base a45114d7534a41049eacb47714ca9505861a2497.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-241 | data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml # Typed source definition, permanent whole-stock identity and restrictions on a resolving label | maintained | MIM:0002999 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare every distinct typed reference with both additional representations | passed | True | stock-241 | The 182 embedded references reduce to 170 distinct positions in 169 parents. Each full source record matches the corresponding audit row. All 169 complete embedded copies of the child match its standalone definition. |
| Test the proposed owner against native evidence, alternatives and the paired release | passed | True | stock-241 | The selected owner's structured source citation identifies this specific solution. The separately registered related stock has no matching typed source citation. The paired registry declares the selected owner and gives it zero supported and zero withheld external assertions. |

## Scientific And Domain Assessments

### Source-defined whole stock at the verified typed positions

identity: supported. Targets: stock-241.

Both original views identify the same stock at these positions, and the permanent owner independently cites its typed definition. Unique wording within this edition does not change the owner's rejection of that wording for global resolution.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| source | https://mediadive.dsmz.de/rest/solution/241; Frozen solutions.json, provider definition 241 and all original numeric child references | supports | Exactly one provider definition has this exact display name in this edition. All 170 selected positions explicitly identify child 241. |
| embedded | MediaDive frozen media_detailed.json; Detailed provider export, complete embedded child definitions and parent positions | supports | Repeated appearances across the detailed view agree on the full original records. One parent has two distinct positions. |
| audit | KG-Microbe mediadive_nested_solution_identity.tsv; Rows whose retained identifier is mediadive.solution:241 | supports | Each of the 170 coordinate and physical source-record pairs appears once with the original native reference disposition. |
| owner | data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml; Identity, stock class, component-assertion source citation and rejected-label annotation | supports | The source-qualified record explicitly cites the precise provider definition. Its retained generic text is rejected as a resolving synonym. |
| second-stock | data/ingredients/mapped/wolin_mineral_05n_naoh.yaml; Separate permanent stock MIM:0003368 and its source identity | supports | A distinct registered stock shares part of the name. Its record does not cite source 241. A whole-corpus search at the pinned revision found the exact provider URL only in the selected record. |
| registry | MIM registered-owner KGX candidate archive; registered-identities.tsv row for MIM:0002999 | supports | The active stock has the pinned native owner digest, a projected ingredient node, and no external assertion in either release partition. |

## Limits And Additional Notes

- The retained provider reference and the separately assessed ingredient role have different graph meanings. This assessment makes zero graph or release decisions.
- The alternate stock, component identities, concentration or preparation interpretations and uses of a bare name require separate evidence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T175121Z-mediadive-stock-241-skeptic
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Independent check of the provider-defined stock at MediaDive solution 241
started_at: '2026-12-09T17:46:40Z'
finished_at: '2026-12-09T17:51:21Z'
reviewer:
  identity: Codex MIM source-scope reviewer
  kind: agent
  independence: independent
  independence_basis: I did not propose or select this stock for the cohort, author
    the primary review or create the provider records. I reproduced the typed join
    independently on the two original provider views and the native KG audit, and
    searched the pinned ingredient corpus for competing records.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
summary: The typed reference to MediaDive solution 241 identifies the source-specific
  permanent stock MIM:0002999. All 170 distinct positions match across three retained
  representations. The owner explicitly restricts use of its generic label.
source:
  state: git_commit
  git_revision: a45114d7534a41049eacb47714ca9505861a2497
  inputs:
  - path: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
    sha256: fc76866fea7b95fa4d08b056926166186610dcc30e30d101f8d08d37c38f5e4b
    role: target
  - path: data/ingredients/mapped/wolin_mineral_05n_naoh.yaml
    sha256: 72b1645ea0b6e07002603249a9d7bc70c3807a6b94870ca4120467510e72eb73
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
targets:
- target_id: stock-241
  kind: maintained
  path: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
  label: MIM:0002999
  selector: Typed source definition, permanent whole-stock identity and restrictions
    on a resolving label
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
    role: Maintained source-qualified stock
scope:
  description: The whole stock designated by the provider's solution key 241.
  selection: All positions that retain the numeric child key 241 in the pinned bulk
    source and their corresponding embedded records and native audit entries.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-241
  exclusions:
  - target: Free-text stock names and other preparations
    reason: The native record explicitly rejects the generic text for global resolution.
  - target: Component mappings, quantitative interpretations and KG or release admissions
    reason: These require their own source evidence or build decisions.
checks:
- check_id: three-views
  name: Compare every distinct typed reference with both additional representations
  required: true
  status: passed
  target_ids:
  - stock-241
  evidence_ids:
  - source
  - embedded
  - audit
  summary: The 182 embedded references reduce to 170 distinct positions in 169 parents.
    Each full source record matches the corresponding audit row. All 169 complete
    embedded copies of the child match its standalone definition.
- check_id: owner-boundary
  name: Test the proposed owner against native evidence, alternatives and the paired
    release
  required: true
  status: passed
  target_ids:
  - stock-241
  evidence_ids:
  - owner
  - second-stock
  - registry
  summary: The selected owner's structured source citation identifies this specific
    solution. The separately registered related stock has no matching typed source
    citation. The paired registry declares the selected owner and gives it zero supported
    and zero withheld external assertions.
evidence:
- evidence_id: source
  kind: primary_source
  reference: https://mediadive.dsmz.de/rest/solution/241
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  locator: Frozen solutions.json, provider definition 241 and all original numeric
    child references
  accessed_at: '2026-12-09T17:51:21Z'
  support: supports
  summary: Exactly one provider definition has this exact display name in this edition.
    All 170 selected positions explicitly identify child 241.
- evidence_id: embedded
  kind: primary_source
  reference: MediaDive frozen media_detailed.json
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  locator: Detailed provider export, complete embedded child definitions and parent
    positions
  accessed_at: '2026-12-09T17:51:21Z'
  support: supports
  summary: Repeated appearances across the detailed view agree on the full original
    records. One parent has two distinct positions.
- evidence_id: audit
  kind: validation
  reference: KG-Microbe mediadive_nested_solution_identity.tsv
  snapshot_sha256: e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847
  locator: Rows whose retained identifier is mediadive.solution:241
  accessed_at: '2026-12-09T17:51:21Z'
  support: supports
  summary: Each of the 170 coordinate and physical source-record pairs appears once
    with the original native reference disposition.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/DSMZ_161_Modified_Wolin_Mineral_Solution.yaml
  snapshot_sha256: fc76866fea7b95fa4d08b056926166186610dcc30e30d101f8d08d37c38f5e4b
  locator: Identity, stock class, component-assertion source citation and rejected-label
    annotation
  accessed_at: '2026-12-09T17:51:21Z'
  support: supports
  summary: The source-qualified record explicitly cites the precise provider definition.
    Its retained generic text is rejected as a resolving synonym.
- evidence_id: second-stock
  kind: record_content
  reference: data/ingredients/mapped/wolin_mineral_05n_naoh.yaml
  snapshot_sha256: 72b1645ea0b6e07002603249a9d7bc70c3807a6b94870ca4120467510e72eb73
  locator: Separate permanent stock MIM:0003368 and its source identity
  accessed_at: '2026-12-09T17:51:21Z'
  support: supports
  summary: A distinct registered stock shares part of the name. Its record does not
    cite source 241. A whole-corpus search at the pinned revision found the exact
    provider URL only in the selected record.
- evidence_id: registry
  kind: validation
  reference: MIM registered-owner KGX candidate archive
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  locator: registered-identities.tsv row for MIM:0002999
  accessed_at: '2026-12-09T17:51:21Z'
  support: supports
  summary: The active stock has the pinned native owner digest, a projected ingredient
    node, and no external assertion in either release partition.
assessments:
- assessment_id: disposition
  area: identity
  topic: Source-defined whole stock at the verified typed positions
  outcome: supported
  target_ids:
  - stock-241
  evidence_ids:
  - source
  - embedded
  - audit
  - owner
  - second-stock
  - registry
  summary: Both original views identify the same stock at these positions, and the
    permanent owner independently cites its typed definition. Unique wording within
    this edition does not change the owner's rejection of that wording for global
    resolution.
  dimensions:
  - name: source_identity_disposition
    value: same_material
    definition: The original whole stock at source 241 corresponds to MIM:0002999.
    evidence_ids:
    - source
    - owner
    - registry
  - name: source_identity_scope
    value: source_defined_whole_stock
    definition: Identity applies only to the exact provider-defined material and its
      typed references.
    evidence_ids:
    - source
    - embedded
    - audit
findings: []
actions: []
limitations:
- The retained provider reference and the separately assessed ingredient role have
  different graph meanings. This assessment makes zero graph or release decisions.
- The alternate stock, component identities, concentration or preparation interpretations
  and uses of a bare name require separate evidence.
```
