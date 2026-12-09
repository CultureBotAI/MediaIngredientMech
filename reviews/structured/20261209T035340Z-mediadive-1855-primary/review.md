# Primary identity review of MediaDive ingredient 1855

- Review: 20261209T035340Z-mediadive-1855-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T03:47:00Z
- Finished UTC: 2026-12-09T03:53:40Z
- Reviewer: Codex MIM source-binding primary reviewer (mixture_review) (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

All eleven frozen MediaDive occurrences of ingredient 1855 identify the JCM 403 vitamin stock represented by permanent MIM entry 0002625. The documented collection, identifying pointer, distinct stock record and import lineage support this source-to-MIM identity.

## Scope And Provenance

Identity of the whole stock in every captured occurrence of MediaDive ingredient 1855.

Selection: All rows with original compound ID 1855 in both complete pinned MediaDive bulk views, joined to the original JCM medium records.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 42f2faa5c46836649aa713be34547cfa80129e3b.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| source-1 | reports/mediadive_1855_source_identity_20261208/source.tsv # {"source_id":"mediadive.ingredient:1855","source_position":1} | snapshot_row | mediadive.ingredient:1855 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Complete provider occurrence and dictionary comparison | passed | True | source-1 | Recovered eleven distinct solution coordinates from each bulk view. All original recipe rows matched their counterpart and the selected compound label. The J403 stock has one source ID, 4132, in both bulk objects. |
| Native source-binding selection | passed | True | source-1 | The 9,984 native inspection inputs cover the complete current owner inventory, both ID ledgers and the selected source tables. Native inspection returned one source, the proposed owner and eleven occurrences. I verified the returned semantic digest before authoring this review. |

## Scientific And Domain Assessments

### Whole source-defined JCM stock

identity: supported. Targets: source-1.

The whole stock referred to by MediaDive 1855 in the frozen JCM source contexts is represented by MIM:0002625.

I checked the complete provider occurrence population, source collection and primary JCM stock designation. Both datasets identify one formulation-specific material. A generic vitamin-solution class, or one of JCM 403’s other separately named stocks, would identify a different entity.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| provider | reports/mediadive_1855_source_identity_20261208/provider-evidence.json; M5 hashes of compounds, solutions and medium records, and stock ID 4132 | supports | The primary provider dataset lists the vitamin stock separately from the neighboring thiamine and B12 stocks within JCM 403. Its complete stock row has been hash checked. |
| history | data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml; mim_id, preferred_term, first import record, source-scoped notes and rejected synonyms | supports | The native owner records original MediaDive ingredient ID 1855 in its import and describes the particular JCM 403 preparation. It restricts providerless pointers to provenance. |
| occurrences | reports/mediadive_1855_source_identity_20261208/occurrences.tsv; Rows 1–11, original medium IDs, solution coordinates and complete-row digests | supports | I checked all eleven frozen source rows against both bulk views. Their source collection is JCM and their pointer selects medium 403. |
| source-dictionary | reports/mediadive_1855_source_identity_20261208/source.tsv; Original compound 1855 and its complete dictionary-row digest | supports | The original compound dictionary names the exact numbered medium in its pointer. |
| withheld | reports/successor_sssom_20261208/evidence/rows-029.json; Positions 2935 and 2936 | context_only | The external close and registry exact assertions remain withheld, independently of the provider-source review. |

## Limits And Additional Notes

- KG-Microbe’s frozen registry node still carries an unqualified source pointer, which MIM rejects as a name. This review only supports the source identity. The unqualified string may be retained as raw provider provenance.
- The canonical external assertions, including the KG-local row at position 2936, retain their independent withheld decisions. Production graph selection and presentation of source labels require separate decisions.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T035340Z-mediadive-1855-primary
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Primary identity review of MediaDive ingredient 1855
started_at: '2026-12-09T03:47:00Z'
finished_at: '2026-12-09T03:53:40Z'
reviewer:
  identity: Codex MIM source-binding primary reviewer (mixture_review)
  kind: agent
  independence: self_review
  independence_basis: I inspected the provider and native MIM records and prepared
    this source extraction. A different reviewer must assess the source independently.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
native_verdict: same_material at the source-specific JCM 403 vitamin-stock scope
scientific_review: true
summary: All eleven frozen MediaDive occurrences of ingredient 1855 identify the JCM
  403 vitamin stock represented by permanent MIM entry 0002625. The documented collection,
  identifying pointer, distinct stock record and import lineage support this source-to-MIM
  identity.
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
scope:
  description: Identity of the whole stock in every captured occurrence of MediaDive
    ingredient 1855.
  selection: All rows with original compound ID 1855 in both complete pinned MediaDive
    bulk views, joined to the original JCM medium records.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - source-1
checks:
- check_id: provider-replay
  name: Complete provider occurrence and dictionary comparison
  status: passed
  required: true
  summary: Recovered eleven distinct solution coordinates from each bulk view. All
    original recipe rows matched their counterpart and the selected compound label.
    The J403 stock has one source ID, 4132, in both bulk objects.
  command: python -B scripts/adhoc/prepare_mediadive_1855_review.py .temp/mediadive-1855/input
    .temp/mediadive-1855/inspection-request.json
  exit_code: 0
  target_ids:
  - source-1
  evidence_ids:
  - source-dictionary
  - occurrences
  - provider
- check_id: native-inspection
  name: Native source-binding selection
  status: passed
  required: true
  summary: The 9,984 native inspection inputs cover the complete current owner inventory,
    both ID ledgers and the selected source tables. Native inspection returned one
    source, the proposed owner and eleven occurrences. I verified the returned semantic
    digest before authoring this review.
  command: PYTHONPATH=src python -B -m mediaingredientmech.export.source_bindings
    --root . --review .temp/mediadive-1855/inspection-request.json --inspect
  exit_code: 0
  target_ids:
  - source-1
  evidence_ids:
  - source-dictionary
  - history
  - occurrences
evidence:
- evidence_id: provider
  kind: database
  reference: reports/mediadive_1855_source_identity_20261208/provider-evidence.json
  locator: M5 hashes of compounds, solutions and medium records, and stock ID 4132
  summary: The primary provider dataset lists the vitamin stock separately from the
    neighboring thiamine and B12 stocks within JCM 403. Its complete stock row has
    been hash checked.
  accessed_at: '2026-12-09T03:53:40Z'
  support: supports
  snapshot_sha256: 6ac9c41ab01107dcb83b09cf7b6beb186437c6c44e48439daca0aba92a43d111
- evidence_id: history
  kind: record_content
  reference: data/ingredients/mapped/Vitamin_Solution_See_Medium_No_403.yaml
  locator: mim_id, preferred_term, first import record, source-scoped notes and rejected
    synonyms
  summary: The native owner records original MediaDive ingredient ID 1855 in its import
    and describes the particular JCM 403 preparation. It restricts providerless pointers
    to provenance.
  accessed_at: '2026-12-09T03:53:40Z'
  support: supports
  snapshot_sha256: a820f607100c9a3767065d463e60a647ceca3caf4f5a66455452459a188a3a8b
- evidence_id: occurrences
  kind: primary_source
  reference: reports/mediadive_1855_source_identity_20261208/occurrences.tsv
  locator: Rows 1–11, original medium IDs, solution coordinates and complete-row digests
  summary: I checked all eleven frozen source rows against both bulk views. Their
    source collection is JCM and their pointer selects medium 403.
  accessed_at: '2026-12-09T03:53:40Z'
  support: supports
  snapshot_sha256: 2564a319ab03d95bae200392700729d94e41fb80ff256a803f2123193ba9b074
- evidence_id: source-dictionary
  kind: database
  reference: reports/mediadive_1855_source_identity_20261208/source.tsv
  locator: Original compound 1855 and its complete dictionary-row digest
  summary: The original compound dictionary names the exact numbered medium in its
    pointer.
  accessed_at: '2026-12-09T03:53:40Z'
  support: supports
  snapshot_sha256: a6c293fb40c273241f8ab9464a1e5b7c695938646ef9e2798b627078ec544018
- evidence_id: withheld
  kind: prior_review
  reference: reports/successor_sssom_20261208/evidence/rows-029.json
  locator: Positions 2935 and 2936
  summary: The external close and registry exact assertions remain withheld, independently
    of the provider-source review.
  accessed_at: '2026-12-09T03:53:40Z'
  support: context_only
  snapshot_sha256: 705b1abe8376710259c0524d84ee354db7170bba952a3af14c1505b1663895db
assessments:
- assessment_id: identity-1855
  area: identity
  topic: Whole source-defined JCM stock
  outcome: supported
  summary: The whole stock referred to by MediaDive 1855 in the frozen JCM source
    contexts is represented by MIM:0002625.
  details: I checked the complete provider occurrence population, source collection
    and primary JCM stock designation. Both datasets identify one formulation-specific
    material. A generic vitamin-solution class, or one of JCM 403’s other separately
    named stocks, would identify a different entity.
  target_ids:
  - source-1
  evidence_ids:
  - provider
  - history
  - occurrences
  - source-dictionary
  - withheld
  dimensions:
  - name: source_identity_scope
    value: all_source_occurrences
    definition: All eleven occurrences independently identified in the frozen solution
      and complete medium inputs.
    evidence_ids:
    - occurrences
    - provider
  - name: source_identity_disposition
    value: same_material
    definition: Only the named whole stock, retaining the collection qualifier and
      source-specific identity.
    evidence_ids:
    - history
    - source-dictionary
    - provider
findings: []
actions: []
limitations:
- KG-Microbe’s frozen registry node still carries an unqualified source pointer, which
  MIM rejects as a name. This review only supports the source identity. The unqualified
  string may be retained as raw provider provenance.
- The canonical external assertions, including the KG-local row at position 2936,
  retain their independent withheld decisions. Production graph selection and presentation
  of source labels require separate decisions.
links:
- https://mediadive.dsmz.de/ingredients/1855
- https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=403
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1698
```
