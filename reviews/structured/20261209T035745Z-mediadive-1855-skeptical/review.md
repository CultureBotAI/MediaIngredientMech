# Independent assessment of the JCM attribution for MediaDive ingredient 1855

- Review: 20261209T035745Z-mediadive-1855-skeptical
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T03:53:00Z
- Finished UTC: 2026-12-09T03:57:45Z
- Reviewer: Codex release reviewer (XMechBay) (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The provider's compound ID, all eleven JCM references and the separately identified vitamin stock support the link to MIM:0002625.

## Scope And Provenance

Whole preparation referred to by the original compound key within the frozen MediaDive records.

Selection: All entries with numeric compound_id 1855, independently selected in the detailed medium and solution snapshots.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 42f2faa5c46836649aa713be34547cfa80129e3b.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| source-1 | reports/mediadive_1855_source_identity_20261208/source.tsv # {"source_id":"mediadive.ingredient:1855","source_position":1} | snapshot_row | mediadive.ingredient:1855 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare every original occurrence and its local solution coordinate | passed | True | source-1 | The medium and solution files each yielded eleven rows. All original recipe fields match at the eleven distinct solution and position coordinates. Every parent medium declares JCM as source. |
| Verify the stock identity against alternative JCM stocks and the MIM owner | passed | True | source-1 | In JCM 403, stock 4132 carries the vitamin designation. Stocks 4133 and 4134 have separate thiamine and B12 designations. The MIM owner explicitly names JCM 403 and records the original MediaDive ID 1855 in its import history. |

## Scientific And Domain Assessments

### Identity of the original source entry across all frozen occurrences

identity: supported. Targets: source-1.

The original source entry designates the JCM 403 stock represented by MIM:0002625.

A generic vitamin-solution label would be insufficient. The common collection in every occurrence, explicit reference to 403, separately enumerated stock and owner import ID jointly establish the identity.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| rows | reports/mediadive_1855_source_identity_20261208/occurrences.tsv; Eleven retained JCM medium and solution positions | supports | Complete raw rows agreed across the two provider snapshots at every retained position. All eleven references designate the same numbered medium in the JCM collection. |
| stock | reports/mediadive_1855_source_identity_20261208/provider-evidence.json; Original compound key, defining stock, separately named stocks and three frozen file digests | supports | I verified the three file digests. Stock 4132 within J403 and the named section in the JCM catalogue identify the whole preparation and distinguish the separate vitamin-specific stocks. |
| owner | data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml; Permanent identifier, original import event, preferred name and rejected source pointers | supports | The original source ID appears in the import event. The owner now qualifies the name by collection and reserves the original source text for provenance. |
| held | reports/successor_sssom_20261208/evidence/rows-029.json; Canonical positions 2935 and 2936 | context_only | The retained decisions withhold the close-match assertion and the KG-local exact assertion, including its rejected label. |

## Limits And Additional Notes

- The raw provider wording is suitable for source provenance. A display or resolution label requires the qualified name.
- The other two assertions and the ordinary KG-Microbe production selection retain their separate review requirements.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T035745Z-mediadive-1855-skeptical
kind: record
title: Independent assessment of the JCM attribution for MediaDive ingredient 1855
started_at: '2026-12-09T03:53:00Z'
finished_at: '2026-12-09T03:57:45Z'
reviewer:
  identity: Codex release reviewer (XMechBay)
  kind: agent
  independence: independent
  independence_basis: I did not author the source extraction, primary report or MIM
    record. I inspected both complete bulk views, the dictionary, JCM record and current
    mapping decisions independently. The primary reviewer's proposed conclusion was
    visible.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
native_verdict: same_material for mediadive.ingredient:1855 in the reviewed JCM source
  contexts
scientific_review: true
summary: The provider's compound ID, all eleven JCM references and the separately
  identified vitamin stock support the link to MIM:0002625.
scope:
  description: Whole preparation referred to by the original compound key within the
    frozen MediaDive records.
  selection: All entries with numeric compound_id 1855, independently selected in
    the detailed medium and solution snapshots.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - source-1
checks:
- check_id: provider-crosscheck
  name: Compare every original occurrence and its local solution coordinate
  status: passed
  required: true
  summary: The medium and solution files each yielded eleven rows. All original recipe
    fields match at the eleven distinct solution and position coordinates. Every parent
    medium declares JCM as source.
  target_ids:
  - source-1
  evidence_ids:
  - rows
  - stock
- check_id: identity-boundary
  name: Verify the stock identity against alternative JCM stocks and the MIM owner
  status: passed
  required: true
  summary: In JCM 403, stock 4132 carries the vitamin designation. Stocks 4133 and
    4134 have separate thiamine and B12 designations. The MIM owner explicitly names
    JCM 403 and records the original MediaDive ID 1855 in its import history.
  target_ids:
  - source-1
  evidence_ids:
  - stock
  - owner
evidence:
- evidence_id: rows
  kind: primary_source
  reference: reports/mediadive_1855_source_identity_20261208/occurrences.tsv
  locator: Eleven retained JCM medium and solution positions
  summary: Complete raw rows agreed across the two provider snapshots at every retained
    position. All eleven references designate the same numbered medium in the JCM
    collection.
  accessed_at: '2026-12-09T03:57:45Z'
  support: supports
  snapshot_sha256: 2564a319ab03d95bae200392700729d94e41fb80ff256a803f2123193ba9b074
- evidence_id: stock
  kind: database
  reference: reports/mediadive_1855_source_identity_20261208/provider-evidence.json
  locator: Original compound key, defining stock, separately named stocks and three
    frozen file digests
  summary: I verified the three file digests. Stock 4132 within J403 and the named
    section in the JCM catalogue identify the whole preparation and distinguish the
    separate vitamin-specific stocks.
  accessed_at: '2026-12-09T03:57:45Z'
  support: supports
  snapshot_sha256: 6ac9c41ab01107dcb83b09cf7b6beb186437c6c44e48439daca0aba92a43d111
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml
  locator: Permanent identifier, original import event, preferred name and rejected
    source pointers
  summary: The original source ID appears in the import event. The owner now qualifies
    the name by collection and reserves the original source text for provenance.
  accessed_at: '2026-12-09T03:57:45Z'
  support: supports
  snapshot_sha256: a820f607100c9a3767065d463e60a647ceca3caf4f5a66455452459a188a3a8b
- evidence_id: held
  kind: prior_review
  reference: reports/successor_sssom_20261208/evidence/rows-029.json
  locator: Canonical positions 2935 and 2936
  summary: The retained decisions withhold the close-match assertion and the KG-local
    exact assertion, including its rejected label.
  accessed_at: '2026-12-09T03:57:45Z'
  support: context_only
  snapshot_sha256: 705b1abe8376710259c0524d84ee354db7170bba952a3af14c1505b1663895db
assessments:
- assessment_id: independent-stock-1855
  area: identity
  topic: Identity of the original source entry across all frozen occurrences
  outcome: supported
  summary: The original source entry designates the JCM 403 stock represented by MIM:0002625.
  details: A generic vitamin-solution label would be insufficient. The common collection
    in every occurrence, explicit reference to 403, separately enumerated stock and
    owner import ID jointly establish the identity.
  target_ids:
  - source-1
  evidence_ids:
  - rows
  - stock
  - owner
  - held
  dimensions:
  - name: source_identity_scope
    value: all_source_occurrences
    definition: The full eleven-row population in both frozen provider views.
    evidence_ids:
    - rows
    - stock
  - name: source_identity_disposition
    value: same_material
    definition: Limited to the verified original provider key and the whole JCM stock.
    evidence_ids:
    - stock
    - owner
findings: []
actions: []
limitations:
- The raw provider wording is suitable for source provenance. A display or resolution
  label requires the qualified name.
- The other two assertions and the ordinary KG-Microbe production selection retain
  their separate review requirements.
links:
- https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=403
- https://mediadive.dsmz.de/ingredients/1855
repository: CultureBotAI/MediaIngredientMech
targets:
- kind: snapshot_row
  label: mediadive.ingredient:1855
  owner_paths:
  - path: data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: proposed source identity owner
  path: reports/mediadive_1855_source_identity_20261208/source.tsv
  selector: '{"source_id":"mediadive.ingredient:1855","source_position":1}'
  semantic_digest:
    algorithm: mim-source-identity-sha256-v1
    description: Entire source row, all exact occurrences, proposed owner bytes, mapping
      status and holds
    sha256: f37b1eefa2c44c18c2a9b658e1bfaa7c03f5fffdf3754af7b0751194a83a0b1a
  target_id: source-1
source:
  git_revision: 42f2faa5c46836649aa713be34547cfa80129e3b
  state: git_commit
  inputs:
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml
    sha256: a820f607100c9a3767065d463e60a647ceca3caf4f5a66455452459a188a3a8b
    role: context
  - path: reports/mediadive_1855_source_identity_20261208/occurrences.tsv
    sha256: 2564a319ab03d95bae200392700729d94e41fb80ff256a803f2123193ba9b074
    role: context
  - path: reports/mediadive_1855_source_identity_20261208/provider-evidence.json
    sha256: 6ac9c41ab01107dcb83b09cf7b6beb186437c6c44e48439daca0aba92a43d111
    role: context
  - path: reports/mediadive_1855_source_identity_20261208/source.tsv
    sha256: a6c293fb40c273241f8ab9464a1e5b7c695938646ef9e2798b627078ec544018
    role: target
  - path: reports/successor_sssom_20261208/evidence/rows-029.json
    sha256: 705b1abe8376710259c0524d84ee354db7170bba952a3af14c1505b1663895db
    role: context
  - path: scripts/adhoc/prepare_mediadive_1855_review.py
    sha256: dbcd58c6cf3ad2447b4510c9a9dc3cd8de90f02ea60be590e0cbe0e474e8a180
    role: context
```
