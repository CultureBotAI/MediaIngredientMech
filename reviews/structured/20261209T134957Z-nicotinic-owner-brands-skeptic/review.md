# Independent review of two tablet names on the native nicotinic acid owner

- Review: 20261209T134957Z-nicotinic-owner-brands-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T13:48:47Z
- Finished UTC: 2026-12-09T13:49:57Z
- Reviewer: Codex /root/release_state (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The two commercial names identify multi-ingredient tablet products. I support marking both names REJECTED_LABEL on the single-molecule owner and preserving their provenance in the exact proposed YAML.

## Scope And Provenance

Present-day source correction on one permanent owner. Full comparison of both proposed synonym annotations and the one history append.

Selection: MIM:0001893 at the source-correction proposal in MIM #1864.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 5422e8bc4e4a4d66aeb037d0cfe41cf6f7fbc5e8.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| nicotinic-owner-brand-labels | reports/successor_sssom_20261208/row-2108-owner-correction.json # Complete source proposal and committed owner YAML identified by proposed_yaml_sha256 | source | Two brand synonym types and one appended event for MIM:0001893 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Inspect product-level evidence in both original SPL documents | passed | True | nicotinic-owner-brand-labels | Read the two native set IDs and version numbers and joined each labeled product to its dosage form, active substance, and inactive substances. All three manufactured product records contain active niacin and excipients. |
| Compare the complete old and proposed owner against the proposal hashes | passed | True | nicotinic-owner-brand-labels | The semantic and full-file comparison agree on two renamed synonym types and exactly one appended event. Chemical fields and MIM:0001893 remain identical. |
| Reconcile structure and brand terminology with ChEBI and native release history | passed | True | nicotinic-owner-brand-labels | The neutral acid is structurally distinct from its carboxylate and amide. The terminology authority preserves both names as brands. The held whole-row digest remains in the reviewed release ledger. |

## Scientific And Domain Assessments

### Two previously exact product names on the neutral nicotinic acid ingredient

identity: supported. Targets: nicotinic-owner-brand-labels.

Niacor and Niaspan name tablet formulations whose active ingredient is niacin. Component membership explains the association with the chemical. It cannot establish exact synonymy between each complete product and the neutral acid. The proposed retained literals, rejected exact-synonym status and audit event fit both primary labels and the native single-ingredient owner.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| niacor | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=bf287412-160b-403f-8eb4-57f29a475902; DailyMed SPL version 1, named manufacturedProduct, formCode and ingredient / ingredientSubstance | supports | The Niacor product is a tablet. Its active substance has UNII 2679MF687A (niacin). Four separately designated inactive substances include croscarmellose sodium and microcrystalline cellulose. The product therefore contains several material components. |
| niaspan | https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ccc64ee7-f581-493b-b8c2-6147a0db197e; DailyMed SPL version 1, both named manufacturedProduct elements, formCode and ingredient / ingredientSubstance | supports | Both Niaspan manufactured products are film-coated extended-release tablets. Each lists active niacin with UNII 2679MF687A and eight distinct inactive entries, including povidone and stearic acid. Both named products fail whole-material equality with a single molecule. |
| chebi | https://www.ebi.ac.uk/chebi/CHEBI:15940; Structural properties, ontology relationships, Brand Names and registry numbers | supports | ChEBI assigns the neutral acid formula C6H5NO2 and CAS 59-67-6. It indexes both names in the Brand Names section with KEGG DRUG attribution. That is positive evidence of a brand association. ChEBI identifies CHEBI:32544 separately as the conjugate base and CHEBI:17154 as a functional derivative. |
| before | data/ingredients/mapped/Nicotinic_Acid.yaml; Complete beforeimage including all synonym types, chemical properties, occurrence counts, prior history and permanent ID | supports | MIM:0001893 declares one chemical ingredient. Both tablet names were EXACT_SYNONYM with kg_microbe provenance. The native record already distinguishes the rejected Nicotinate surface and the neutral niacin alias. |
| after | reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml; Entire proposed owner byte stream and raw full-file unified diff against maintained owner | supports | The proposed record changes both source-preserved synonym types to REJECTED_LABEL and appends one original event. The permanent ID, structure, all other synonym rows, status, occurrence statistics, roles and chronology preceding the append compare identically. |
| receipt | reports/successor_sssom_20261208/row-2108-owner-correction.json; Full source correction receipt including before_sha256, proposed_yaml_sha256, product_labels, event and impacts | supports | The proposal binds the actual beforeimage, proposed YAML, two source label XML digests and event. The staged and committed proposal agree exactly. The declared occurrence and release effects are zero. |
| hold | reports/successor_sssom_20261208/mapping-review.json; decisions[2107], source_position 2108 and row_sha256 e66e2f1fd8d10685769c4886df27515b829ccc5d793a19b37f23c9705cb2e967 | supports | The current complete canonical assertion remains WITHHOLD. Its original published alias set includes Nicotinate. The two-label source proposal makes no new disposition on that 13-field assertion. |

## Limits And Additional Notes

- Only the two brand annotations and the related event were admitted. Remaining synonyms, their downstream lexical projection and any future SSSOM method/confidence require their own scope.
- The XML represents the identified, versioned products. It supplies no crosswalk for a source recipe, drug indication, substance substitution or patient use.
- This agent scientific assessment provides no authorization to apply, merge, publish, or alter the active M5 source application.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T134957Z-nicotinic-owner-brands-skeptic
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Independent review of two tablet names on the native nicotinic acid owner
started_at: '2026-12-09T13:48:47Z'
finished_at: '2026-12-09T13:49:57Z'
reviewer:
  identity: Codex /root/release_state
  kind: agent
  model: GPT-6
  independence: independent
  independence_basis: I did not propose the two label edits, implement their producer,
    write the proposed YAML, or author the associated whole-row or primary scientific
    assessments. I independently compared both complete owner files, the actual DailyMed
    XML product records, the ChEBI entry and the original row decision. My previous
    work concerns other MIM owners and general release machinery.
skill: review-yaml-record
completion: completed
verdict: pass_with_limitations
native_verdict: SUPPORTED_TWO_REJECTED_FORMULATION_LABELS_ONLY
scientific_review: true
summary: The two commercial names identify multi-ingredient tablet products. I support
  marking both names REJECTED_LABEL on the single-molecule owner and preserving their
  provenance in the exact proposed YAML.
source:
  git_revision: 5422e8bc4e4a4d66aeb037d0cfe41cf6f7fbc5e8
  state: git_commit
  inputs:
  - path: reports/successor_sssom_20261208/row-2108-owner-correction.json
    sha256: 4b45a985137059bef7d49d19aa0cf1eddbe52b85c375893065d1aaa076765170
    role: target
  - path: reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml
    sha256: 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9
    role: proposed owner record
  - path: data/ingredients/mapped/Nicotinic_Acid.yaml
    sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
    role: maintained owner before correction
  - path: reports/successor_sssom_20261208/row-2108-scope.json
    sha256: 3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030
    role: source and whole-row scope
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: successor assertion decisions
scope:
  description: Present-day source correction on one permanent owner. Full comparison
    of both proposed synonym annotations and the one history append.
  selection: 'MIM:0001893 at the source-correction proposal in MIM #1864.'
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - nicotinic-owner-brand-labels
  exclusions:
  - target: SSSOM position 2108 and any proposed replacement
    reason: Release review requires a separate complete row and source/generation
      provenance.
  - target: Source ingredient occurrences and other lexical labels
    reason: The provider documents characterize branded products. They do not identify
      materials used at individual source coordinates or establish remaining alias
      semantics.
targets:
- target_id: nicotinic-owner-brand-labels
  kind: source
  path: reports/successor_sssom_20261208/row-2108-owner-correction.json
  label: Two brand synonym types and one appended event for MIM:0001893
  selector: Complete source proposal and committed owner YAML identified by proposed_yaml_sha256
  semantic_digest:
    algorithm: sha256
    description: SHA-256 of the exact proposed owner YAML indicated by the source
      correction receipt
    sha256: 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained owner whose beforeimage is bound by the receipt
  - repository: CultureBotAI/MediaIngredientMech
    path: reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml
    role: Committed candidate owner value under review
checks:
- check_id: label_scope
  name: Inspect product-level evidence in both original SPL documents
  status: passed
  required: true
  summary: Read the two native set IDs and version numbers and joined each labeled
    product to its dosage form, active substance, and inactive substances. All three
    manufactured product records contain active niacin and excipients.
  target_ids:
  - nicotinic-owner-brand-labels
  evidence_ids:
  - niacor
  - niaspan
- check_id: complete_diff
  name: Compare the complete old and proposed owner against the proposal hashes
  status: passed
  required: true
  summary: The semantic and full-file comparison agree on two renamed synonym types
    and exactly one appended event. Chemical fields and MIM:0001893 remain identical.
  target_ids:
  - nicotinic-owner-brand-labels
  evidence_ids:
  - before
  - after
  - receipt
- check_id: chemical_scope
  name: Reconcile structure and brand terminology with ChEBI and native release history
  status: passed
  required: true
  summary: The neutral acid is structurally distinct from its carboxylate and amide.
    The terminology authority preserves both names as brands. The held whole-row digest
    remains in the reviewed release ledger.
  target_ids:
  - nicotinic-owner-brand-labels
  evidence_ids:
  - chebi
  - hold
evidence:
- evidence_id: niacor
  kind: primary_source
  reference: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=bf287412-160b-403f-8eb4-57f29a475902
  locator: DailyMed SPL version 1, named manufacturedProduct, formCode and ingredient
    / ingredientSubstance
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: The Niacor product is a tablet. Its active substance has UNII 2679MF687A
    (niacin). Four separately designated inactive substances include croscarmellose
    sodium and microcrystalline cellulose. The product therefore contains several
    material components.
  snapshot_sha256: 7676fcd11c8cc9ed09f3c50f264fcc343883266d51144b33054dabf72291c3e8
- evidence_id: niaspan
  kind: primary_source
  reference: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=ccc64ee7-f581-493b-b8c2-6147a0db197e
  locator: DailyMed SPL version 1, both named manufacturedProduct elements, formCode
    and ingredient / ingredientSubstance
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: Both Niaspan manufactured products are film-coated extended-release tablets.
    Each lists active niacin with UNII 2679MF687A and eight distinct inactive entries,
    including povidone and stearic acid. Both named products fail whole-material equality
    with a single molecule.
  snapshot_sha256: db7224519fec0179c6ca59567c606b82b7e85656ecb5d8f097464da7129c778a
- evidence_id: chebi
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:15940
  locator: Structural properties, ontology relationships, Brand Names and registry
    numbers
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: ChEBI assigns the neutral acid formula C6H5NO2 and CAS 59-67-6. It indexes
    both names in the Brand Names section with KEGG DRUG attribution. That is positive
    evidence of a brand association. ChEBI identifies CHEBI:32544 separately as the
    conjugate base and CHEBI:17154 as a functional derivative.
- evidence_id: before
  kind: record_content
  reference: data/ingredients/mapped/Nicotinic_Acid.yaml
  locator: Complete beforeimage including all synonym types, chemical properties,
    occurrence counts, prior history and permanent ID
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: MIM:0001893 declares one chemical ingredient. Both tablet names were EXACT_SYNONYM
    with kg_microbe provenance. The native record already distinguishes the rejected
    Nicotinate surface and the neutral niacin alias.
  snapshot_sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
- evidence_id: after
  kind: record_content
  reference: reports/successor_sssom_20261208/source-corrections/Nicotinic_Acid.yaml
  locator: Entire proposed owner byte stream and raw full-file unified diff against
    maintained owner
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: The proposed record changes both source-preserved synonym types to REJECTED_LABEL
    and appends one original event. The permanent ID, structure, all other synonym
    rows, status, occurrence statistics, roles and chronology preceding the append
    compare identically.
  snapshot_sha256: 8d955dfb689a52b246da450b6ba1858f0545d3ec0b272796e645463048f6cea9
- evidence_id: receipt
  kind: validation
  reference: reports/successor_sssom_20261208/row-2108-owner-correction.json
  locator: Full source correction receipt including before_sha256, proposed_yaml_sha256,
    product_labels, event and impacts
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: The proposal binds the actual beforeimage, proposed YAML, two source label
    XML digests and event. The staged and committed proposal agree exactly. The declared
    occurrence and release effects are zero.
  snapshot_sha256: 4b45a985137059bef7d49d19aa0cf1eddbe52b85c375893065d1aaa076765170
- evidence_id: hold
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: decisions[2107], source_position 2108 and row_sha256 e66e2f1fd8d10685769c4886df27515b829ccc5d793a19b37f23c9705cb2e967
  accessed_at: '2026-12-09T13:48:00Z'
  support: supports
  summary: The current complete canonical assertion remains WITHHOLD. Its original
    published alias set includes Nicotinate. The two-label source proposal makes no
    new disposition on that 13-field assertion.
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
assessments:
- assessment_id: disposition
  area: identity
  topic: Two previously exact product names on the neutral nicotinic acid ingredient
  outcome: supported
  target_ids:
  - nicotinic-owner-brand-labels
  evidence_ids:
  - niacor
  - niaspan
  - chebi
  - before
  - after
  - receipt
  - hold
  summary: Niacor and Niaspan name tablet formulations whose active ingredient is
    niacin. Component membership explains the association with the chemical. It cannot
    establish exact synonymy between each complete product and the neutral acid. The
    proposed retained literals, rejected exact-synonym status and audit event fit
    both primary labels and the native single-ingredient owner.
  dimensions:
  - name: owner_correction
    value: support_exact_proposed_bytes
    definition: The vote concerns only the proposed version of the source record bound
      in the target.
    evidence_ids:
    - after
    - receipt
  - name: source_occurrences
    value: unassessed
    definition: The product labels do not identify an occurrence in MediaDive, BacDive,
      CultureMech or another inventory.
    evidence_ids:
    - niacor
    - niaspan
  - name: release_disposition
    value: preserve_withhold
    definition: The source correction supplies evidence on two names. Existing row
      2108 continues to have its own whole-row hold.
    evidence_ids:
    - hold
    - receipt
findings: []
actions: []
limitations:
- Only the two brand annotations and the related event were admitted. Remaining synonyms,
  their downstream lexical projection and any future SSSOM method/confidence require
  their own scope.
- The XML represents the identified, versioned products. It supplies no crosswalk
  for a source recipe, drug indication, substance substitution or patient use.
- This agent scientific assessment provides no authorization to apply, merge, publish,
  or alter the active M5 source application.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1864
```
