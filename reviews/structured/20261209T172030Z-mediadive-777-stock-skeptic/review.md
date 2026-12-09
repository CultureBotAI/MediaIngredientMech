# Independent source-identity review of MediaDive stock 777

- Review: 20261209T172030Z-mediadive-777-stock-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:18:27Z
- Finished UTC: 2026-12-09T17:20:30Z
- Reviewer: Codex, independent MIM source-material reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The numeric key and the two original source views identify a single provider-defined stock at 178 distinct parent positions. The registered MIM stock cites that same provider definition. The bare name occurs on seven different provider IDs and is explicitly rejected as a resolving label by the owner. The two JCM stocks have separate source-specific registrations.

## Scope And Provenance

Whole-material identity for the original provider child record identified as MediaDive solution 777.

Selection: All original positions explicitly referencing child solution 777 in the frozen provider acquisition, and the current source-qualified MIM stock record.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-777 | data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml # mim_id, ingredient_type, preferred_term, rejected label and the structured MediaDive solution 777 source references | maintained | MIM:0003232 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Original child definition and every distinct parent coordinate | passed | True | stock-777 | The 178 distinct coordinates occur in 178 distinct parents. All original row values match across both original views and the native retained-reference audit. One repeated occurrence in the second view increases the embedded count to 179. |
| Compare exact-name collisions and source-qualified competing stock owners | passed | True | stock-777 | The seven same-name provider IDs have distinct keys. MIM:0003232 cites 777 in both structured source evidence fields. The other registered records cite JCM 431 or 852, which supplies no identity evidence for selecting either as the 777 owner. |

## Scientific And Domain Assessments

### Typed MediaDive solution 777 as a source-defined whole stock

identity: supported. Targets: stock-777.

Every observed reference explicitly identifies the same source definition. The native MIM owner links to that definition and has the corresponding whole-stock type. The provider dictionary independently demonstrates why the bare name cannot identify this owner. The JCM alternatives remain distinct.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| solutions | https://mediadive.dsmz.de/rest/solution/777; Frozen solutions.json, standalone entry 777 and all parent positions bearing numeric solution_id 777 | supports | All 178 selected parent references use the same source ID and exact name. The dictionary contains that bare name on IDs 777, 1725, 1915, 2804, 3177, 4172 and 5543. |
| second-view | DSMZ MediaDive frozen media_detailed.json; Embedded parent rows matching typed child 777, plus embedded complete child definitions with ID 777 | supports | There are 179 complete embedded child definitions identical to the standalone record and 179 embedded parent references. Grouping on both parent ID and literal position produces exactly 178 unique, concordant original rows. |
| native-audit | KG-Microbe mediadive_nested_solution_identity.tsv; Rows whose retained_identifier is mediadive.solution:777, compared by source_assertion_id and decoded complete source_record | supports | All 178 distinct positions retain the original recipe reference and match every original record field. This confirms the observed positions under the earlier native graph policy. |
| owner | data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml; Permanent ID, source-qualified preferred term, ontology_mapping and component_assertion source URLs, rejected synonym and quarantine note | supports | The maintained stock has source-specific DSMZ S777 naming and two citations of the exact provider solution URL. The generic synonym has type REJECTED_LABEL. The native note records that the historical citronellol quarantine is in force. |
| jcm431 | data/ingredients/mapped/Selenite-tungstate_Solution_See_Medium_No_431.yaml; MIM:0002903, preferred term and JCM 431 source citations | context_only | This independently registered stock denotes a JCM 431 reference. |
| jcm852 | data/ingredients/mapped/JCM_852_Se_W_Solution.yaml; MIM:0003078, preferred term and JCM 852 source citations | context_only | This independently registered stock denotes a JCM 852 reference. |
| registry | mim-registered-owner-kgx.tar.gz; Physical registered-identities.tsv entries MIM:0003232, MIM:0002903 and MIM:0003078 | supports | All three stocks are separate active entries with distinct native records. MIM:0003232 has zero supported and zero withheld SSSOM mappings in this registered edition. |

## Limits And Additional Notes

- Distinct stock IDs sharing the provider name remain unreviewed here. The rejected generic label and historical citronellol quarantine retain their original scopes.
- The paired release has no external assertions for this owner. This scientific review authorizes no external mapping, graph edge, source admission or production release.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T172030Z-mediadive-777-stock-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent source-identity review of MediaDive stock 777
started_at: '2026-12-09T17:18:27Z'
finished_at: '2026-12-09T17:20:30Z'
reviewer:
  identity: Codex, independent MIM source-material reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author this stock's source proposal, owner, candidate
    ranking or primary review. I checked the original provider and KG files with a
    separate coordinate join. I also read the three maintained MIM records and their
    registered statuses directly.
skill: lbnl-mech-record-review, source-defined material scope
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The whole provider stock selected by MediaDive solution 777 corresponds
  to MIM:0003232.
summary: The numeric key and the two original source views identify a single provider-defined
  stock at 178 distinct parent positions. The registered MIM stock cites that same
  provider definition. The bare name occurs on seven different provider IDs and is
  explicitly rejected as a resolving label by the owner. The two JCM stocks have separate
  source-specific registrations.
source:
  state: git_commit
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  inputs:
  - path: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
    sha256: 228b46221d1d039a00feee7ed3e78dc526a2cad36f7858bb9f776192e11410c6
    role: target
  - path: data/ingredients/mapped/Selenite-tungstate_Solution_See_Medium_No_431.yaml
    sha256: 7fd2ade8460cf30b9611f7bb474ee2d8133d7bf54631c22345fb52e07366ac32
    role: context
  - path: data/ingredients/mapped/JCM_852_Se_W_Solution.yaml
    sha256: 442a790157a6d9ddc061611a31f6cf52b38b3766f2960085acedf1bd475cf62a
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
scope:
  description: Whole-material identity for the original provider child record identified
    as MediaDive solution 777.
  selection: All original positions explicitly referencing child solution 777 in the
    frozen provider acquisition, and the current source-qualified MIM stock record.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-777
  exclusions:
  - target: Generic labels and other provider stock IDs
    reason: Seven original provider records share this name; each has an independent
      identity.
  - target: Constituent identities and external equivalences
    reason: The target is a whole stock. Existing external and label restrictions
      retain their prior status.
  - target: Source and release graph admissions
    reason: The existing native audit records the provider child. Admission of any
      additional material role requires a separately selected build input.
targets:
- target_id: stock-777
  path: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
  kind: maintained
  label: MIM:0003232
  selector: mim_id, ingredient_type, preferred_term, rejected label and the structured
    MediaDive solution 777 source references
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
    role: Maintained source-scoped whole-stock owner
checks:
- check_id: source-join
  name: Original child definition and every distinct parent coordinate
  status: passed
  required: true
  target_ids:
  - stock-777
  evidence_ids:
  - solutions
  - second-view
  - native-audit
  summary: The 178 distinct coordinates occur in 178 distinct parents. All original
    row values match across both original views and the native retained-reference
    audit. One repeated occurrence in the second view increases the embedded count
    to 179.
- check_id: collisions
  name: Compare exact-name collisions and source-qualified competing stock owners
  status: passed
  required: true
  target_ids:
  - stock-777
  evidence_ids:
  - solutions
  - owner
  - jcm431
  - jcm852
  - registry
  summary: The seven same-name provider IDs have distinct keys. MIM:0003232 cites
    777 in both structured source evidence fields. The other registered records cite
    JCM 431 or 852, which supplies no identity evidence for selecting either as the
    777 owner.
evidence:
- evidence_id: solutions
  kind: primary_source
  reference: https://mediadive.dsmz.de/rest/solution/777
  locator: Frozen solutions.json, standalone entry 777 and all parent positions bearing
    numeric solution_id 777
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T17:20:30Z'
  support: supports
  summary: All 178 selected parent references use the same source ID and exact name.
    The dictionary contains that bare name on IDs 777, 1725, 1915, 2804, 3177, 4172
    and 5543.
- evidence_id: second-view
  kind: primary_source
  reference: DSMZ MediaDive frozen media_detailed.json
  locator: Embedded parent rows matching typed child 777, plus embedded complete child
    definitions with ID 777
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T17:20:30Z'
  support: supports
  summary: There are 179 complete embedded child definitions identical to the standalone
    record and 179 embedded parent references. Grouping on both parent ID and literal
    position produces exactly 178 unique, concordant original rows.
- evidence_id: native-audit
  kind: validation
  reference: KG-Microbe mediadive_nested_solution_identity.tsv
  locator: Rows whose retained_identifier is mediadive.solution:777, compared by source_assertion_id
    and decoded complete source_record
  snapshot_sha256: e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847
  accessed_at: '2026-12-09T17:20:30Z'
  support: supports
  summary: All 178 distinct positions retain the original recipe reference and match
    every original record field. This confirms the observed positions under the earlier
    native graph policy.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
  locator: Permanent ID, source-qualified preferred term, ontology_mapping and component_assertion
    source URLs, rejected synonym and quarantine note
  snapshot_sha256: 228b46221d1d039a00feee7ed3e78dc526a2cad36f7858bb9f776192e11410c6
  accessed_at: '2026-12-09T17:19:30Z'
  support: supports
  summary: The maintained stock has source-specific DSMZ S777 naming and two citations
    of the exact provider solution URL. The generic synonym has type REJECTED_LABEL.
    The native note records that the historical citronellol quarantine is in force.
- evidence_id: jcm431
  kind: record_content
  reference: data/ingredients/mapped/Selenite-tungstate_Solution_See_Medium_No_431.yaml
  locator: MIM:0002903, preferred term and JCM 431 source citations
  snapshot_sha256: 7fd2ade8460cf30b9611f7bb474ee2d8133d7bf54631c22345fb52e07366ac32
  accessed_at: '2026-12-09T17:19:30Z'
  support: context_only
  summary: This independently registered stock denotes a JCM 431 reference.
- evidence_id: jcm852
  kind: record_content
  reference: data/ingredients/mapped/JCM_852_Se_W_Solution.yaml
  locator: MIM:0003078, preferred term and JCM 852 source citations
  snapshot_sha256: 442a790157a6d9ddc061611a31f6cf52b38b3766f2960085acedf1bd475cf62a
  accessed_at: '2026-12-09T17:19:30Z'
  support: context_only
  summary: This independently registered stock denotes a JCM 852 reference.
- evidence_id: registry
  kind: validation
  reference: mim-registered-owner-kgx.tar.gz
  locator: Physical registered-identities.tsv entries MIM:0003232, MIM:0002903 and
    MIM:0003078
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T17:19:30Z'
  support: supports
  summary: All three stocks are separate active entries with distinct native records.
    MIM:0003232 has zero supported and zero withheld SSSOM mappings in this registered
    edition.
assessments:
- assessment_id: disposition
  area: identity
  topic: Typed MediaDive solution 777 as a source-defined whole stock
  outcome: supported
  target_ids:
  - stock-777
  evidence_ids:
  - solutions
  - second-view
  - native-audit
  - owner
  - registry
  - jcm431
  - jcm852
  summary: Every observed reference explicitly identifies the same source definition.
    The native MIM owner links to that definition and has the corresponding whole-stock
    type. The provider dictionary independently demonstrates why the bare name cannot
    identify this owner. The JCM alternatives remain distinct.
  dimensions:
  - name: source_identity_disposition
    value: same_material
    definition: The original provider-defined whole stock identified as solution 777
      corresponds to MIM:0003232.
    evidence_ids:
    - solutions
    - owner
    - registry
  - name: source_identity_scope
    value: source_defined_whole_stock
    definition: Only the exact DSMZ source key and its documented whole-stock role
      are assessed.
    evidence_ids:
    - solutions
    - second-view
    - native-audit
findings: []
actions: []
limitations:
- Distinct stock IDs sharing the provider name remain unreviewed here. The rejected
  generic label and historical citronellol quarantine retain their original scopes.
- The paired release has no external assertions for this owner. This scientific review
  authorizes no external mapping, graph edge, source admission or production release.
```
