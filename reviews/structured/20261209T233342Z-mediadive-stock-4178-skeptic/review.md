# Independent review of the whole material designated by MediaDive solution 4178

- Review: 20261209T233342Z-mediadive-stock-4178-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T23:24:00Z
- Finished UTC: 2026-12-09T23:33:42Z
- Reviewer: Codex independent source-identity reviewer, pytest_release task (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The frozen owner explicitly identifies the provider’s solution 4178 as the source of its complete stock transcription. The two original provider views and two native KG audits agree on the original record at every one of the 21 coordinates. The shared label appears on five separate provider definitions.

## Scope And Provenance

The stock defined by the source’s numeric solution ID 4178.

Selection: Every original reference to typed child ID 4178 and both native KG readings at those same positions.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base ec393267cef930967e707d81b0b9c9bf11498bd6.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-4178 | data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml # Whole stock identified by the original numeric MediaDive child 4178 at the 21 frozen coordinate and source-record hashes | maintained | MIM:0002523 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Verify the stock identity and original source declaration | passed | True | stock-4178 | I read the merged September owner, the frozen December owner, its paired registry declaration and the structured original document roles. The complete recipe-transcription evidence explicitly identifies solution 4178. The second URL is attached to a nutritional-role claim. |
| Compare all originals across four retained views | passed | True | stock-4178 | I ran the verification first for one complete provider position, then for all 21. Each position has the same typed source, physical source-record bytes and SHA-256 in the two provider views, the original ranking audit and the finalized v6 audit. All 21 detailed copies of the selected stock agree with its standalone definition. |
| Distinguish near-identical source definitions | passed | True | stock-4178 | I compared all same-name provider IDs and inspected the original 595 and 4178 definitions. Their ordered constituent identities and recorded amounts correspond. One structured source attribute and the provider instructions differ. The explicit source citation names 4178. |
| Preserve the previous external mapping scope | passed | True | stock-4178 | I reopened the original paired SSSOM archive and checked both owner assertions and their full row digests against the disposition ledger. |

## Scientific And Domain Assessments

### Whole-stock identity at the enumerated original provider references

identity: supported. Targets: stock-4178.

The provider-defined stock 4178 is represented by MIM:0002523. Its 21 exact source coordinates share the permanent owner documented in the original MIM curation. The four other same-name provider IDs have separate definitions. Source 595 has supporting compositional similarity and a material qualifier difference, so it remains a separate unverified candidate.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| source | https://mediadive.dsmz.de/download/solution/4178/pdf; Original numeric solution 4178 and all citing parent positions in frozen solutions.json (hash is for this bulk export) | supports | The original provider stock and the typed references distinguish it from four other IDs sharing its label. |
| embedded | MediaDive frozen media_detailed.json; Original embedded solution and all parent slots citing its numeric ID | supports | The independent detailed view has 21 references in 21 distinct parents and 21 complete copies of the selected definition. Each agrees with the standalone source. |
| audit | KG-Microbe original mediadive_nested_solution_identity.tsv; Original #1832 audit, retained_identifier mediadive.solution:4178 | supports | Every original coordinate and complete native source-row hash agrees. Each native child reference was retained. |
| v6 | KG-Microbe finalized v6 mediadive_nested_solution_identity.tsv; Finalized v6 native audit, same 21 original coordinates | supports | The independently hashed v6 ledger contains precisely the same 21 original coordinate and row-hash pairs with native references retained. |
| owner | data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml; Frozen owner 783620bbf, component_assertion and nutritional_roles evidence | supports | The stock uses a complete source transcription. Its structured source evidence links to the original 4178 PDF and cites that solution numerically. |
| curation | https://github.com/CultureBotAI/MediaIngredientMech/pull/532; Physical owner Git blob at merge 84881aa1f4073f0fd4cff7ee80bf504fd5042e22 | supports | The September curation established this specific source attribution. Its complete structured source citation remains on the permanent December owner. |
| companion | MIM companion for the frozen December reviewed SSSOM, registered-identities.tsv; Active MIM:0002523, maintained original owner path, ingredient_node and both mapping-row counts | supports | MIM registers this eligible stock as an active permanent ingredient node. Its companion reports one supported and one withheld mapping. |
| release | MIM reviewed December SSSOM package, mapping-dispositions.tsv; Source positions 2826 and 2827 in the original 9,620-row disposition ledger | supports | Position 2826 is a withheld closeMatch to NCIT:C896. Position 2827 is the supported exact cross-reference to the KG-local ingredient handle. Neither constitutes a reviewed provider occurrence. |
| closure | reports/stock_4178_source_identity/complete.json; All 21 coordinate and source-record hash pairs | supports | The independently generated receipt covers one whole material at 21 preserved coordinates and reports zero new release decisions or source bindings. |

## Limits And Additional Notes

- This is one independent scientific assessment of the enumerated stock identity. Source-profile integration, physical graph edges and release publication require their own admission.
- The provider’s native solution ID and 21 references retain their authority. Neither external SSSOM disposition changes. This assessment contains no constituent, formulation or use assertions.
- The 267 original references to solution 595 and all references to the other same-name stocks are outside this selection.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T233342Z-mediadive-stock-4178-skeptic
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Independent review of the whole material designated by MediaDive solution 4178
started_at: '2026-12-09T23:24:00Z'
finished_at: '2026-12-09T23:33:42Z'
reviewer:
  identity: Codex independent source-identity reviewer, pytest_release task
  kind: agent
  independence: independent
  independence_basis: I neither proposed the original material citation nor authored
    the MIM stock, the provider definitions, its primary scientific review or the
    new PDF URL indexing change. I independently compared the frozen owner, source
    and measured graph references. I authored the verification script and receipts
    used in this assessment.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORT the source-qualified whole-material relationship from mediadive.solution:4178
  to MIM:0002523 at the 21 verified original coordinates.
summary: The frozen owner explicitly identifies the provider’s solution 4178 as the
  source of its complete stock transcription. The two original provider views and
  two native KG audits agree on the original record at every one of the 21 coordinates.
  The shared label appears on five separate provider definitions.
source:
  state: git_commit
  git_revision: ec393267cef930967e707d81b0b9c9bf11498bd6
  inputs:
  - path: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
    sha256: f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62
    role: target
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: reports/stock_4178_source_identity/canary.json
    sha256: a1eb51cac218f01c0ed4edc3887172baf3f0be1da00e04636a83c9f51580e368
    role: context
  - path: reports/stock_4178_source_identity/complete.json
    sha256: 1855a99c00bbc394510617943bb6ad8e8633f356b9e838c58a20cbd322cd233b
    role: context
  - path: scripts/adhoc/check_stock_4178_identity.py
    sha256: 2f75bd43b5c276ed1f9554a9fd8ae96d9172da6a503c0c2457817af00721884c
    role: context
targets:
- target_id: stock-4178
  kind: maintained
  path: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
  label: MIM:0002523
  selector: Whole stock identified by the original numeric MediaDive child 4178 at
    the 21 frozen coordinate and source-record hashes
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
    role: Maintained source-qualified stock
scope:
  description: The stock defined by the source’s numeric solution ID 4178.
  selection: Every original reference to typed child ID 4178 and both native KG readings
    at those same positions.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-4178
  exclusions:
  - target: Other source definitions sharing this label
    reason: 595, 2243, 2996 and 3527 are separate provider identifiers. The MIM stock’s
      cited original explicitly designates 4178.
  - target: Components, external assertions and release admission
    reason: This judgment assigns identity only to the whole stock named at these
      coordinates. Existing SSSOM decisions and KG source references have separate
      evidence.
checks:
- check_id: original-stock
  name: Verify the stock identity and original source declaration
  status: passed
  required: true
  target_ids:
  - stock-4178
  summary: I read the merged September owner, the frozen December owner, its paired
    registry declaration and the structured original document roles. The complete
    recipe-transcription evidence explicitly identifies solution 4178. The second
    URL is attached to a nutritional-role claim.
  evidence_ids:
  - owner
  - curation
  - companion
- check_id: positions
  name: Compare all originals across four retained views
  status: passed
  required: true
  target_ids:
  - stock-4178
  summary: I ran the verification first for one complete provider position, then for
    all 21. Each position has the same typed source, physical source-record bytes
    and SHA-256 in the two provider views, the original ranking audit and the finalized
    v6 audit. All 21 detailed copies of the selected stock agree with its standalone
    definition.
  evidence_ids:
  - source
  - embedded
  - audit
  - v6
  - closure
- check_id: homonyms
  name: Distinguish near-identical source definitions
  status: passed
  required: true
  target_ids:
  - stock-4178
  summary: I compared all same-name provider IDs and inspected the original 595 and
    4178 definitions. Their ordered constituent identities and recorded amounts correspond.
    One structured source attribute and the provider instructions differ. The explicit
    source citation names 4178.
  evidence_ids:
  - source
  - owner
  - closure
- check_id: prior-decisions
  name: Preserve the previous external mapping scope
  status: passed
  required: true
  target_ids:
  - stock-4178
  summary: I reopened the original paired SSSOM archive and checked both owner assertions
    and their full row digests against the disposition ledger.
  evidence_ids:
  - release
  - companion
evidence:
- evidence_id: source
  kind: primary_source
  reference: https://mediadive.dsmz.de/download/solution/4178/pdf
  locator: Original numeric solution 4178 and all citing parent positions in frozen
    solutions.json (hash is for this bulk export)
  summary: The original provider stock and the typed references distinguish it from
    four other IDs sharing its label.
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: embedded
  kind: primary_source
  reference: MediaDive frozen media_detailed.json
  locator: Original embedded solution and all parent slots citing its numeric ID
  summary: The independent detailed view has 21 references in 21 distinct parents
    and 21 complete copies of the selected definition. Each agrees with the standalone
    source.
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: audit
  kind: validation
  reference: KG-Microbe original mediadive_nested_solution_identity.tsv
  locator: 'Original #1832 audit, retained_identifier mediadive.solution:4178'
  summary: Every original coordinate and complete native source-row hash agrees. Each
    native child reference was retained.
  snapshot_sha256: e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: v6
  kind: validation
  reference: KG-Microbe finalized v6 mediadive_nested_solution_identity.tsv
  locator: Finalized v6 native audit, same 21 original coordinates
  summary: The independently hashed v6 ledger contains precisely the same 21 original
    coordinate and row-hash pairs with native references retained.
  snapshot_sha256: 1d876a4398c531a08a0bcc28422c13efbcf8096cd787da4dcb7ae417da71ed5b
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
  locator: Frozen owner 783620bbf, component_assertion and nutritional_roles evidence
  summary: The stock uses a complete source transcription. Its structured source evidence
    links to the original 4178 PDF and cites that solution numerically.
  snapshot_sha256: f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: curation
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/532
  locator: Physical owner Git blob at merge 84881aa1f4073f0fd4cff7ee80bf504fd5042e22
  summary: The September curation established this specific source attribution. Its
    complete structured source citation remains on the permanent December owner.
  snapshot_sha256: c440675ed940726240b94ea04e0563e6496bbff33da7023fd620b3e623276d9a
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: companion
  kind: database
  reference: MIM companion for the frozen December reviewed SSSOM, registered-identities.tsv
  locator: Active MIM:0002523, maintained original owner path, ingredient_node and
    both mapping-row counts
  summary: MIM registers this eligible stock as an active permanent ingredient node.
    Its companion reports one supported and one withheld mapping.
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: release
  kind: prior_review
  reference: MIM reviewed December SSSOM package, mapping-dispositions.tsv
  locator: Source positions 2826 and 2827 in the original 9,620-row disposition ledger
  summary: Position 2826 is a withheld closeMatch to NCIT:C896. Position 2827 is the
    supported exact cross-reference to the KG-local ingredient handle. Neither constitutes
    a reviewed provider occurrence.
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
- evidence_id: closure
  kind: validation
  reference: reports/stock_4178_source_identity/complete.json
  locator: All 21 coordinate and source-record hash pairs
  summary: The independently generated receipt covers one whole material at 21 preserved
    coordinates and reports zero new release decisions or source bindings.
  snapshot_sha256: 1855a99c00bbc394510617943bb6ad8e8633f356b9e838c58a20cbd322cd233b
  accessed_at: '2026-12-09T23:33:42Z'
  support: supports
assessments:
- assessment_id: stock-4178-owner
  area: identity
  topic: Whole-stock identity at the enumerated original provider references
  outcome: supported
  summary: The provider-defined stock 4178 is represented by MIM:0002523. Its 21 exact
    source coordinates share the permanent owner documented in the original MIM curation.
    The four other same-name provider IDs have separate definitions. Source 595 has
    supporting compositional similarity and a material qualifier difference, so it
    remains a separate unverified candidate.
  target_ids:
  - stock-4178
  evidence_ids:
  - source
  - embedded
  - owner
  - curation
  - audit
  - v6
  - companion
  - release
  - closure
findings: []
actions: []
limitations:
- This is one independent scientific assessment of the enumerated stock identity.
  Source-profile integration, physical graph edges and release publication require
  their own admission.
- The provider’s native solution ID and 21 references retain their authority. Neither
  external SSSOM disposition changes. This assessment contains no constituent, formulation
  or use assertions.
- The 267 original references to solution 595 and all references to the other same-name
  stocks are outside this selection.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/532
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1976
```
