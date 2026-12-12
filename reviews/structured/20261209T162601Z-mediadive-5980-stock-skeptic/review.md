# Independent whole-stock identity review of MediaDive solution 5980

- Review: 20261209T162601Z-mediadive-5980-stock-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T16:24:00Z
- Finished UTC: 2026-12-09T16:26:01Z
- Reviewer: Codex, independent MIM source-material reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The provider uses one identifier and one concentration-qualified stock designation at all 308 observed child positions. Its standalone definition is reproduced in the second original inventory. The maintained MIM stock cites that exact provider identifier and preserves the 10x designation. The similarly named unqualified provider solution has a different ID.

## Scope And Provenance

Identity of one whole, source-defined stock at one explicit provider solution ID.

Selection: MediaDive solution 5980 and native MIM:0002997 in the pinned December acquisition.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-5980 | data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml # mim_id, preferred_term, ingredient_type and both source evidence links | maintained | MIM:0002997 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Standalone provider definition and retained designation | passed | True | stock-5980 | The standalone record and all 308 embedded copies agree on the complete source definition. The source ID and 10x designation are explicit. |
| Original parent-child coordinates across both source inventories | passed | True | stock-5980 | The two original inventories have the same 308 parent identifiers, one-based positions and complete child reference payloads. All 308 child references use the same exact stock label; optional is zero throughout. |
| Permanent stock owner, registration and distinct alternative provider IDs | passed | True | stock-5980 | Only the maintained 5980 owner cites the exact provider source among native owner files. Its original bytes match the physical declaration in the complete registry companion. Provider IDs 242 and 2395 retain their distinct designations. |

## Scientific And Domain Assessments

### MediaDive solution 5980 as the source-defined 10x stock

identity: supported. Targets: stock-5980.

The source key, explicit 10x stock designation, complete second-view match, registered material type and exact provider citations identify the same whole preparation. The amount attached to a parent occurrence describes use of that stock and does not rename the supplied material.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| provider | https://mediadive.dsmz.de/rest/solution/5980; Frozen solutions.json, standalone key 5980 and all original parent references with solution_id equal to 5980 | supports | The standalone record identifies Wolin's vitamin solution (10x). Every original parent reference retains both ID 5980 and that complete designation. |
| second-view | DSMZ MediaDive frozen media_detailed.json; All embedded solution objects and original child positions selecting identifier 5980 | supports | The 308 embedded definitions are equal to the standalone provider object. The unique sets of 308 parent IDs, positions and complete source reference rows match across both independent files. |
| owner | data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml; Permanent ID, preferred term, stock type, ontology_mapping.evidence source and component_assertion.evidence source | supports | The maintained whole-stock record has the source-specific 10x label and two structured evidence fields naming the exact DSMZ solution endpoint. The grounding is a local stock identity. |
| register | mim-registered-owner-kgx.tar.gz; registered-identities.tsv, MIM:0002997 | supports | The original native register and complete registry download identify the same active permanent stock owner. Its physical declaration binds the same owner file SHA and has zero SSSOM rows in either partition. |
| alternatives | DSMZ MediaDive frozen solutions.json and native MIM owner inventory; Original provider definition names, including IDs 242, 2395 and 5980, and exact URL occurrences in data/ingredients | context_only | IDs 242 and 2395 denote separate provider stocks. Only ID 5980 carries the assessed exact 10x wording. Only MIM:0002997 cites the complete source URL in the native owner inventory. |

## Limits And Additional Notes

- Other provider IDs require their own material reviews, including the stock lacking the 10x qualifier.
- This assessment covers whole-stock identity in one frozen release. Constituents, use conditions, external equivalence, graph construction and release eligibility require separate evidence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T162601Z-mediadive-5980-stock-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent whole-stock identity review of MediaDive solution 5980
started_at: '2026-12-09T16:24:00Z'
finished_at: '2026-12-09T16:26:01Z'
reviewer:
  identity: Codex, independent MIM source-material reviewer
  kind: agent
  independence: independent
  independence_basis: I did not write the nested-solution ranking, the source record,
    or the primary review. I read the original standalone and embedded inventories
    directly, including competing provider definitions, and joined the original owner
    and complete registry release independently.
skill: lbnl-mech-record-review, primary provider and registered material identity
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The supplier-defined 10x stock identified by MediaDive solution 5980
  corresponds to active MIM:0002997.
summary: The provider uses one identifier and one concentration-qualified stock designation
  at all 308 observed child positions. Its standalone definition is reproduced in
  the second original inventory. The maintained MIM stock cites that exact provider
  identifier and preserves the 10x designation. The similarly named unqualified provider
  solution has a different ID.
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
  description: Identity of one whole, source-defined stock at one explicit provider
    solution ID.
  selection: MediaDive solution 5980 and native MIM:0002997 in the pinned December
    acquisition.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-5980
  exclusions:
  - target: Other stock IDs, concentration designations, final medium, and individual
      constituents
    reason: Each identifies a different level of material or a separately designated
      provider entity.
  - target: Release or graph participation
    reason: The assessed assertion identifies the source-defined material. Build selection
      requires separate native evidence.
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
- check_id: provider-identity
  name: Standalone provider definition and retained designation
  status: passed
  required: true
  target_ids:
  - stock-5980
  evidence_ids:
  - provider
  - second-view
  summary: The standalone record and all 308 embedded copies agree on the complete
    source definition. The source ID and 10x designation are explicit.
- check_id: positions
  name: Original parent-child coordinates across both source inventories
  status: passed
  required: true
  target_ids:
  - stock-5980
  evidence_ids:
  - provider
  - second-view
  summary: The two original inventories have the same 308 parent identifiers, one-based
    positions and complete child reference payloads. All 308 child references use
    the same exact stock label; optional is zero throughout.
- check_id: unique-owner
  name: Permanent stock owner, registration and distinct alternative provider IDs
  status: passed
  required: true
  target_ids:
  - stock-5980
  evidence_ids:
  - owner
  - register
  - alternatives
  summary: Only the maintained 5980 owner cites the exact provider source among native
    owner files. Its original bytes match the physical declaration in the complete
    registry companion. Provider IDs 242 and 2395 retain their distinct designations.
evidence:
- evidence_id: provider
  kind: primary_source
  reference: https://mediadive.dsmz.de/rest/solution/5980
  locator: Frozen solutions.json, standalone key 5980 and all original parent references
    with solution_id equal to 5980
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T16:24:47Z'
  support: supports
  summary: The standalone record identifies Wolin's vitamin solution (10x). Every
    original parent reference retains both ID 5980 and that complete designation.
- evidence_id: second-view
  kind: primary_source
  reference: DSMZ MediaDive frozen media_detailed.json
  locator: All embedded solution objects and original child positions selecting identifier
    5980
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T16:25:51Z'
  support: supports
  summary: The 308 embedded definitions are equal to the standalone provider object.
    The unique sets of 308 parent IDs, positions and complete source reference rows
    match across both independent files.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/DSMZ5980_Wolins_Vitamin_Solution_10x.yaml
  locator: Permanent ID, preferred term, stock type, ontology_mapping.evidence source
    and component_assertion.evidence source
  snapshot_sha256: 4144014788e64526a4f17239854549a54e2a8002904a8faf7bc4e2b574446b37
  accessed_at: '2026-12-09T16:25:00Z'
  support: supports
  summary: The maintained whole-stock record has the source-specific 10x label and
    two structured evidence fields naming the exact DSMZ solution endpoint. The grounding
    is a local stock identity.
- evidence_id: register
  kind: validation
  reference: mim-registered-owner-kgx.tar.gz
  locator: registered-identities.tsv, MIM:0002997
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T16:25:51Z'
  support: supports
  summary: The original native register and complete registry download identify the
    same active permanent stock owner. Its physical declaration binds the same owner
    file SHA and has zero SSSOM rows in either partition.
- evidence_id: alternatives
  kind: search
  reference: DSMZ MediaDive frozen solutions.json and native MIM owner inventory
  locator: Original provider definition names, including IDs 242, 2395 and 5980, and
    exact URL occurrences in data/ingredients
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T16:25:00Z'
  support: context_only
  search_scope: Examined vitamin-solution names containing Wolin in either word order
    in the entire frozen provider dictionary; searched all native owner YAMLs for
    the exact 5980 solution URL with ignored files included.
  summary: IDs 242 and 2395 denote separate provider stocks. Only ID 5980 carries
    the assessed exact 10x wording. Only MIM:0002997 cites the complete source URL
    in the native owner inventory.
assessments:
- assessment_id: disposition
  area: identity
  topic: MediaDive solution 5980 as the source-defined 10x stock
  outcome: supported
  target_ids:
  - stock-5980
  evidence_ids:
  - provider
  - second-view
  - owner
  - register
  - alternatives
  summary: The source key, explicit 10x stock designation, complete second-view match,
    registered material type and exact provider citations identify the same whole
    preparation. The amount attached to a parent occurrence describes use of that
    stock and does not rename the supplied material.
  dimensions:
  - name: source_identity_disposition
    value: same_material
    definition: The exact original provider-defined whole stock corresponds to MIM:0002997.
    evidence_ids:
    - provider
    - owner
    - register
  - name: source_identity_scope
    value: source_defined_whole_stock
    definition: MediaDive solution 5980 with its explicit 10x designation in the identified
      frozen inputs.
    evidence_ids:
    - provider
    - second-view
    - alternatives
findings: []
actions: []
limitations:
- Other provider IDs require their own material reviews, including the stock lacking
  the 10x qualifier.
- This assessment covers whole-stock identity in one frozen release. Constituents,
  use conditions, external equivalence, graph construction and release eligibility
  require separate evidence.
```
