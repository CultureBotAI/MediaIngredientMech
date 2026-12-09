# Primary review of the two tablet names on the nicotinic acid owner

- Review: 20261209T134900Z-nicotinic-owner-brand-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T13:34:00Z
- Finished UTC: 2026-12-09T13:49:00Z
- Reviewer: Codex primary source reviewer (self_review)
- Completion: completed
- Verdict: pass
- Scientific review: true

## Summary

Niacor and Niaspan are finished tablets that contain niacin. Treating their names as exact synonyms of the neutral acid loses the distinction between the preparation and its active chemical. The proposed native record preserves the source spellings, chemical structure and permanent ID, and excludes both spellings from exact ingredient-name matching.

## Scope And Provenance

The exact proposed source-record delta and its chemical basis.

Selection: One registered ingredient record and the two source spellings whose classification changes.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 5422e8bc4e4a4d66aeb037d0cfe41cf6f7fbc5e8.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| nicotinic-acid-owner-brands | reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml # Complete proposed native YAML for the two product-label scope changes | source | Two tablet-brand annotations on the neutral nicotinic acid owner |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Distinguish the marketed tablets from the chemical | passed | True | nicotinic-acid-owner-brands | I inspected both original product label XML files, verified their version 1 set IDs and confirmed the active and inactive ingredient declarations on the named products. |
| Compare synonym scope and structures | passed | True | nicotinic-acid-owner-brands | The neutral ChEBI chemical matches the owner structure. ChEBI classifies the named tablet products as related brand names. |
| Compare source records and validate the proposal | passed | True | nicotinic-acid-owner-brands | I reopened the serialized source candidate after MIM schema validation. The comparison identified only the two synonym classifications and an appended curation event. |

## Scientific And Domain Assessments

### Whole-product identity

nomenclature: supported. Targets: nicotinic-acid-owner-brands.

Excluding these two names from exact matching on the acid owner is justified by the complete product records and the independent chemical ontology.

### Stable ingredient identity

ownership: supported. Targets: nicotinic-acid-owner-brands.

The proposed change preserves MIM:0001893 and CHEBI:15940, the complete chemical description and the available source spellings.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| niacor | https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/bf287412-160b-403f-8eb4-57f29a475902.xml | supports | The original product section identifies Niacor as a tablet containing niacin and inactive ingredients. |
| niaspan | https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/ccc64ee7-f581-493b-b8c2-6147a0db197e.xml | supports | Niaspan identifies a film-coated extended-release tablet. Its structured product declarations include niacin and inactive ingredients. |
| chebi | https://www.ebi.ac.uk/chebi/CHEBI:15940 | supports | The registry treats both strings as related brand names. Its neutral-acid InChI exactly matches the registered MIM owner. |
| before | data/ingredients/mapped/Nicotinic_Acid.yaml | supports | The maintained owner has permanent ID MIM:0001893 and records both brands as exact synonyms. |
| after | reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml | supports | Both product spellings retain their original provenance under REJECTED_LABEL. All pre-existing history, identifiers, chemical properties and other synonym entries survive the proposed correction. |

## Limits And Additional Notes

- This assessment covers the proposed source bytes. A verified native source application and reviewed generated assertions remain outstanding.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T134900Z-nicotinic-owner-brand-primary
title: Primary review of the two tablet names on the nicotinic acid owner
kind: record
skill: lbnl-mech-record-review
reviewer:
  identity: Codex primary source reviewer
  kind: agent
  independence: self_review
  independence_basis: I inspected the DailyMed labels and ChEBI name types and prepared
    this source correction.
started_at: '2026-12-09T13:34:00Z'
finished_at: '2026-12-09T13:49:00Z'
scientific_review: true
completion: completed
verdict: pass
native_verdict: Support the scientific scope of the two rejected product labels in
  owner postimage 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9.
  The production source transition and all external release decisions are separate.
summary: Niacor and Niaspan are finished tablets that contain niacin. Treating their
  names as exact synonyms of the neutral acid loses the distinction between the preparation
  and its active chemical. The proposed native record preserves the source spellings,
  chemical structure and permanent ID, and excludes both spellings from exact ingredient-name
  matching.
scope:
  description: The exact proposed source-record delta and its chemical basis.
  selection: One registered ingredient record and the two source spellings whose classification
    changes.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - nicotinic-acid-owner-brands
  exclusions:
  - target: All remaining aliases, the full generated SSSOM assertion, and KG-Microbe
      source occurrences
    reason: Each has its own qualification or release decision.
evidence:
- evidence_id: niacor
  kind: primary_source
  reference: https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/bf287412-160b-403f-8eb4-57f29a475902.xml
  summary: The original product section identifies Niacor as a tablet containing niacin
    and inactive ingredients.
  snapshot_sha256: 7676fcd11c8cc9ed09f3c50f264fcc343883266d51144b33054dabf72291c3e8
  support: supports
  accessed_at: '2026-12-09T13:47:00Z'
- evidence_id: niaspan
  kind: primary_source
  reference: https://dailymed.nlm.nih.gov/dailymed/services/v2/spls/ccc64ee7-f581-493b-b8c2-6147a0db197e.xml
  summary: Niaspan identifies a film-coated extended-release tablet. Its structured
    product declarations include niacin and inactive ingredients.
  snapshot_sha256: db7224519fec0179c6ca59567c606b82b7e85656ecb5d8f097464da7129c778a
  support: supports
  accessed_at: '2026-12-09T13:47:00Z'
- evidence_id: chebi
  kind: database
  reference: https://www.ebi.ac.uk/chebi/CHEBI:15940
  summary: The registry treats both strings as related brand names. Its neutral-acid
    InChI exactly matches the registered MIM owner.
  snapshot_sha256: 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71
  support: supports
  accessed_at: '2026-12-09T13:47:00Z'
- evidence_id: before
  kind: record_content
  reference: data/ingredients/mapped/Nicotinic_Acid.yaml
  summary: The maintained owner has permanent ID MIM:0001893 and records both brands
    as exact synonyms.
  snapshot_sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
  support: supports
  accessed_at: '2026-12-09T13:47:00Z'
- evidence_id: after
  kind: record_content
  reference: reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml
  summary: Both product spellings retain their original provenance under REJECTED_LABEL.
    All pre-existing history, identifiers, chemical properties and other synonym entries
    survive the proposed correction.
  snapshot_sha256: 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9
  support: supports
  accessed_at: '2026-12-09T13:47:00Z'
checks:
- check_id: forms
  name: Distinguish the marketed tablets from the chemical
  status: passed
  required: true
  target_ids:
  - nicotinic-acid-owner-brands
  summary: I inspected both original product label XML files, verified their version
    1 set IDs and confirmed the active and inactive ingredient declarations on the
    named products.
  evidence_ids:
  - niacor
  - niaspan
- check_id: authority
  name: Compare synonym scope and structures
  status: passed
  required: true
  target_ids:
  - nicotinic-acid-owner-brands
  summary: The neutral ChEBI chemical matches the owner structure. ChEBI classifies
    the named tablet products as related brand names.
  evidence_ids:
  - chebi
  - before
- check_id: delta
  name: Compare source records and validate the proposal
  status: passed
  required: true
  target_ids:
  - nicotinic-acid-owner-brands
  summary: I reopened the serialized source candidate after MIM schema validation.
    The comparison identified only the two synonym classifications and an appended
    curation event.
  evidence_ids:
  - before
  - after
assessments:
- assessment_id: source-scope
  area: nomenclature
  topic: Whole-product identity
  outcome: supported
  target_ids:
  - nicotinic-acid-owner-brands
  summary: Excluding these two names from exact matching on the acid owner is justified
    by the complete product records and the independent chemical ontology.
  evidence_ids:
  - niacor
  - niaspan
  - chebi
- assessment_id: identity
  area: ownership
  topic: Stable ingredient identity
  outcome: supported
  target_ids:
  - nicotinic-acid-owner-brands
  summary: The proposed change preserves MIM:0001893 and CHEBI:15940, the complete
    chemical description and the available source spellings.
  evidence_ids:
  - before
  - after
findings: []
actions: []
limitations:
- This assessment covers the proposed source bytes. A verified native source application
  and reviewed generated assertions remain outstanding.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1862
source:
  git_revision: 5422e8bc4e4a4d66aeb037d0cfe41cf6f7fbc5e8
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/Nicotinic_Acid.yaml
    sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
    role: context
  - path: reports/successor_sssom_20261208/row-2108-owner-correction.json
    sha256: 4b45a985137059bef7d49d19aa0cf1eddbe52b85c375893065d1aaa076765170
    role: context
  - path: reports/successor_sssom_20261208/row-2108-scope.json
    sha256: 3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030
    role: context
  - path: reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml
    sha256: 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9
    role: target
  - path: scripts/adhoc/prepare_nicotinic_brand_correction_1862.py
    sha256: 4359bcbeed7d4d578e1d2448935efac5f017bacaf9fbdb6e8e46b60424320907
    role: context
targets:
- target_id: nicotinic-acid-owner-brands
  kind: source
  path: reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml
  selector: Complete proposed native YAML for the two product-label scope changes
  label: Two tablet-brand annotations on the neutral nicotinic acid owner
  semantic_digest:
    algorithm: sha256
    description: SHA-256 of the exact proposed UTF-8 native YAML bytes
    sha256: 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Registered ingredient and exact beforeimage for this correction
repository: CultureBotAI/MediaIngredientMech
```
