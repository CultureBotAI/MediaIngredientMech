# Permanent identity of the whole stock specified by MediaDive solution 777

- Review: 20261209T171500Z-mediadive-stock-777-source-identity
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:11:00Z
- Finished UTC: 2026-12-09T17:15:00Z
- Reviewer: Codex, MIM ingredient source assessor (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The provider records identify a single typed child across 178 nested references. The registered stock owner cites exactly that child as its source. Seven provider records have the same name, and the MIM owner explicitly rejects generic use of that label. This assessment supports only the source-specific correspondence. Graph and release admissions remain separate decisions.

## Scope And Provenance

Identity of the single material defined by the original MediaDive solution 777 record.

Selection: Selected source, its 178 explicit child references, the corresponding permanent owner, and competing stock names.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-777 | data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml # mim_id, ingredient_type, preferred_term, rejected label and the structured provider-source evidence | maintained | MIM:0003232 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Reopen an original coordinate and compare its typed child identity and full source-row digest with the producer audit | passed | True | stock-777 | The original parent 1007, position 9, identifies solution 777 by its numeric ID and provider name. Its complete original row has digest 234a98b34cd140eaa1f8353032801ab73a88fc9e2a020c052d1b86e3905acead. |
| Reopen all reviewed-build references and compare the exact source link across the registry owners | passed | True | stock-777 | The original provider views and native audit agree at 178 positions, all with one child label. The complete registered owner search returned one candidate carrying the structured original solution URL. The scoped ranking command exited zero. |
| Test name ambiguity against the original provider dictionary and the other maintained stock records | passed | True | stock-777 | The exact original label occurs on solution IDs 777, 1725, 1915, 2804, 3177, 4172 and 5543. JCM 431 and JCM 852 have separate permanent records with different source citations. Both checks used the complete frozen inputs. |

## Scientific And Domain Assessments

### The permanent owner for precisely the stock defined by MediaDive 777

identity: supported. Targets: stock-777.

Retain the native provider identity and use MIM:0003232 as the reviewed whole-material counterpart specifically at explicit references to source 777 in this edition. Independent assessment and build admission remain outstanding.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| original | https://mediadive.dsmz.de/rest/solution/777; Retained original solutions.json, member 777 and the exact-name cohort in the same file. | supports | Source 777 bears the provider name Selenite-tungstate solution. Six other source IDs have the identical label. |
| embedded | https://mediadive.dsmz.de/; Original media_detailed.json from the same frozen provider generation, compared with standalone solution records for the selected catalogue. | supports | Each detailed parent copy compared by the source inventory agreed with its standalone record. The reviewed occurrences all identify source child 777 explicitly. |
| native | data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml; Source-specific preferred term, STOCK_SOLUTION type, component assertion recipe-source evidence, secondary ontology-mapping evidence and rejected synonym. | supports | MIM:0003232 explicitly identifies DSMZ S777 and cites its exact provider URL as RECIPE_SOURCE. Its second occurrence of the same URL is labelled LLM_SUGGESTION and adds no independent source. The generic source wording remains a rejected resolving label. |
| registry | https://github.com/CultureBotAI/MediaIngredientMech/pull/1875; Paired MIM companion, registered-identities.tsv and mim_nodes.tsv for MIM:0003232, and the preserved mapping partitions. | supports | The ingredient registry contains the active eligible stock owner with this native digest. Its supported and withheld external SSSOM assertion counts are both zero. |
| jcm431 | data/ingredients/mapped/Selenite-tungstate_Solution_See_Medium_No_431.yaml; MIM:0002903 preferred term and JCM 431 source. | context_only | This whole stock has a separate JCM definition. Related wording supplies no authority to merge it with DSMZ S777. |
| jcm852 | data/ingredients/mapped/JCM_852_Se_W_Solution.yaml; MIM:0003078 preferred term and JCM 852 source. | context_only | This JCM stock has its own source and permanent identifier. Its abbreviated stock name does not identify the DSMZ source. |
| producer | https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071; Frozen mediadive_nested_solution_identity.tsv, retained_identifier mediadive.solution:777. | supports | The complete original-coordinate rejoin compared full source rows with the ledger and retained the native child endpoint at each selected occurrence. |
| candidate | https://github.com/CultureBotAI/MediaIngredientMech/pull/1832; rank_nested_mediadive_materials.py from 43689c740 with source-id mediadive.solution:777, scoped owner-candidates.tsv. | supports | The paired source search examined every registered owner and mapping partition. The single structured-URL candidate has zero exact preferred-term hits for the original name. No second owner claims the exact source URL in the inspected component or mapping evidence fields. |

## Limits And Additional Notes

- The unqualified stock label supplies insufficient specificity for an alias or fallback. The other six same-name provider records and the two JCM source-defined stocks receive no correspondence here.
- The historical quarantine of the citronellol assertion and the rejected generic label remain in force. No sole constituent represents the stock.
- One scientific assessment cannot enroll graph edges or establish production release approval. The 178 uses remain outside the current credited stock cohort.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T171500Z-mediadive-stock-777-source-identity
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Permanent identity of the whole stock specified by MediaDive solution 777
started_at: '2026-12-09T17:11:00Z'
finished_at: '2026-12-09T17:15:00Z'
reviewer:
  identity: Codex, MIM ingredient source assessor
  kind: agent
  independence: self_review
  independence_basis: I authored the earlier inventory crosswalk and this primary
    assessment. The provider records and permanent MIM owner predate both. A separate
    scientific reviewer can independently assess the same source identity.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The whole stock explicitly identified by MediaDive solution 777 is
  represented by MIM:0003232. Preserve the rejected unqualified label and the separate
  identities of similarly named preparations.
summary: The provider records identify a single typed child across 178 nested references.
  The registered stock owner cites exactly that child as its source. Seven provider
  records have the same name, and the MIM owner explicitly rejects generic use of
  that label. This assessment supports only the source-specific correspondence. Graph
  and release admissions remain separate decisions.
source:
  state: git_commit
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  inputs:
  - path: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
    sha256: 228b46221d1d039a00feee7ed3e78dc526a2cad36f7858bb9f776192e11410c6
    role: target
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Selenite-tungstate_Solution_See_Medium_No_431.yaml
    sha256: 7fd2ade8460cf30b9611f7bb474ee2d8133d7bf54631c22345fb52e07366ac32
    role: context
  - path: data/ingredients/mapped/JCM_852_Se_W_Solution.yaml
    sha256: 442a790157a6d9ddc061611a31f6cf52b38b3766f2960085acedf1bd475cf62a
    role: context
scope:
  description: Identity of the single material defined by the original MediaDive solution
    777 record.
  selection: Selected source, its 178 explicit child references, the corresponding
    permanent owner, and competing stock names.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-777
  exclusions:
  - target: Other child solutions, label-only inputs, and individual constituents
    reason: Each requires independent source evidence. The MIM owner retains its rejected
      generic label and historical external-identity quarantine.
  - target: Build and release admissions
    reason: This review adds no graph assertions, archive credits, identifiers, or
      SSSOM rows.
targets:
- target_id: stock-777
  path: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
  label: MIM:0003232
  kind: maintained
  selector: mim_id, ingredient_type, preferred_term, rejected label and the structured
    provider-source evidence
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
    role: Maintained whole-stock entry
checks:
- check_id: original-coordinate
  name: Reopen an original coordinate and compare its typed child identity and full
    source-row digest with the producer audit
  required: true
  status: passed
  target_ids:
  - stock-777
  evidence_ids:
  - original
  - producer
  summary: The original parent 1007, position 9, identifies solution 777 by its numeric
    ID and provider name. Its complete original row has digest 234a98b34cd140eaa1f8353032801ab73a88fc9e2a020c052d1b86e3905acead.
- check_id: complete-source-cohort
  name: Reopen all reviewed-build references and compare the exact source link across
    the registry owners
  required: true
  status: passed
  target_ids:
  - stock-777
  evidence_ids:
  - original
  - embedded
  - producer
  - native
  - registry
  - candidate
  summary: The original provider views and native audit agree at 178 positions, all
    with one child label. The complete registered owner search returned one candidate
    carrying the structured original solution URL. The scoped ranking command exited
    zero.
- check_id: distinct-stock-names
  name: Test name ambiguity against the original provider dictionary and the other
    maintained stock records
  required: true
  status: passed
  target_ids:
  - stock-777
  evidence_ids:
  - original
  - native
  - jcm431
  - jcm852
  summary: The exact original label occurs on solution IDs 777, 1725, 1915, 2804,
    3177, 4172 and 5543. JCM 431 and JCM 852 have separate permanent records with
    different source citations. Both checks used the complete frozen inputs.
evidence:
- evidence_id: original
  kind: primary_source
  reference: https://mediadive.dsmz.de/rest/solution/777
  locator: Retained original solutions.json, member 777 and the exact-name cohort
    in the same file.
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T17:15:00Z'
  support: supports
  summary: Source 777 bears the provider name Selenite-tungstate solution. Six other
    source IDs have the identical label.
- evidence_id: embedded
  kind: primary_source
  reference: https://mediadive.dsmz.de/
  locator: Original media_detailed.json from the same frozen provider generation,
    compared with standalone solution records for the selected catalogue.
  snapshot_sha256: 82a7d02a5a85378d6acaa535c5d4e07a2fe3ede5c5cb743bee0892eed738bb81
  accessed_at: '2026-12-09T17:15:00Z'
  support: supports
  summary: Each detailed parent copy compared by the source inventory agreed with
    its standalone record. The reviewed occurrences all identify source child 777
    explicitly.
- evidence_id: native
  kind: record_content
  reference: data/ingredients/mapped/dsmz_s777_selenite_tungstate_solution.yaml
  locator: Source-specific preferred term, STOCK_SOLUTION type, component assertion
    recipe-source evidence, secondary ontology-mapping evidence and rejected synonym.
  snapshot_sha256: 228b46221d1d039a00feee7ed3e78dc526a2cad36f7858bb9f776192e11410c6
  accessed_at: '2026-12-09T17:15:00Z'
  support: supports
  summary: MIM:0003232 explicitly identifies DSMZ S777 and cites its exact provider
    URL as RECIPE_SOURCE. Its second occurrence of the same URL is labelled LLM_SUGGESTION
    and adds no independent source. The generic source wording remains a rejected
    resolving label.
- evidence_id: registry
  kind: database
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1875
  locator: Paired MIM companion, registered-identities.tsv and mim_nodes.tsv for MIM:0003232,
    and the preserved mapping partitions.
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T17:15:00Z'
  support: supports
  summary: The ingredient registry contains the active eligible stock owner with this
    native digest. Its supported and withheld external SSSOM assertion counts are
    both zero.
- evidence_id: jcm431
  kind: record_content
  reference: data/ingredients/mapped/Selenite-tungstate_Solution_See_Medium_No_431.yaml
  locator: MIM:0002903 preferred term and JCM 431 source.
  snapshot_sha256: 7fd2ade8460cf30b9611f7bb474ee2d8133d7bf54631c22345fb52e07366ac32
  accessed_at: '2026-12-09T17:15:00Z'
  support: context_only
  summary: This whole stock has a separate JCM definition. Related wording supplies
    no authority to merge it with DSMZ S777.
- evidence_id: jcm852
  kind: record_content
  reference: data/ingredients/mapped/JCM_852_Se_W_Solution.yaml
  locator: MIM:0003078 preferred term and JCM 852 source.
  snapshot_sha256: 442a790157a6d9ddc061611a31f6cf52b38b3766f2960085acedf1bd475cf62a
  accessed_at: '2026-12-09T17:15:00Z'
  support: context_only
  summary: This JCM stock has its own source and permanent identifier. Its abbreviated
    stock name does not identify the DSMZ source.
- evidence_id: producer
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2071
  locator: Frozen mediadive_nested_solution_identity.tsv, retained_identifier mediadive.solution:777.
  snapshot_sha256: e07f7d03f2cc5746878e745ed9c8aea396761eeb0178f25c15233f6a7be85847
  accessed_at: '2026-12-09T17:15:00Z'
  support: supports
  summary: The complete original-coordinate rejoin compared full source rows with
    the ledger and retained the native child endpoint at each selected occurrence.
- evidence_id: candidate
  kind: validation
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
  locator: rank_nested_mediadive_materials.py from 43689c740 with source-id mediadive.solution:777,
    scoped owner-candidates.tsv.
  snapshot_sha256: c993215c4e12e12eb91d4ac630f1f4dbe66ce64646ade06eeac8bf613757f9b8
  accessed_at: '2026-12-09T17:15:00Z'
  support: supports
  summary: The paired source search examined every registered owner and mapping partition.
    The single structured-URL candidate has zero exact preferred-term hits for the
    original name. No second owner claims the exact source URL in the inspected component
    or mapping evidence fields.
assessments:
- assessment_id: scoped-material
  area: identity
  topic: The permanent owner for precisely the stock defined by MediaDive 777
  outcome: supported
  target_ids:
  - stock-777
  evidence_ids:
  - original
  - embedded
  - native
  - registry
  - producer
  - candidate
  - jcm431
  - jcm852
  summary: Retain the native provider identity and use MIM:0003232 as the reviewed
    whole-material counterpart specifically at explicit references to source 777 in
    this edition. Independent assessment and build admission remain outstanding.
findings: []
actions: []
limitations:
- The unqualified stock label supplies insufficient specificity for an alias or fallback.
  The other six same-name provider records and the two JCM source-defined stocks receive
  no correspondence here.
- The historical quarantine of the citronellol assertion and the rejected generic
  label remain in force. No sole constituent represents the stock.
- One scientific assessment cannot enroll graph edges or establish production release
  approval. The 178 uses remain outside the current credited stock cohort.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1832
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2080
```
