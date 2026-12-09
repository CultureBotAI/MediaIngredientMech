# Independent scientific assessment of corrected nicotinic acid row 2108

- Review: 20261209T133908Z-nicotinic-2108-independent-hold
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T13:33:00Z
- Finished UTC: 2026-12-09T13:39:08Z
- Reviewer: Codex independent reviewer, pytest_release task (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

The acid, its conjugate base and its amide are chemically distinguishable. Removing Nicotinate addresses the original objection. The proposed symmetric assertion still transports Niacor and Niaspan as names for the ingredient. ChEBI marks both as related brand names. The historical numerical score is a generator grade.

## Scope And Provenance

Scientific assessment of every field in the submitted row, including the 21 remaining alternate-name or registry tokens and the lexical method.

Selection: One proposed corrected SSSOM row at December position 2108.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| nicotinic-acid-2108 | reports/successor_sssom_20261208/row-2108-scope.json # corrected_row at source position 2108; exclude proposed_for_fresh_review.row | snapshot_row | Complete proposed nicotinic acid assertion after removing Nicotinate |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare full correction and source decision | passed | True | nicotinic-acid-2108 | I read the complete physical proposed SSSOM row and the ledger that binds both row digests and the owner. The correction removes the rejected carboxylate name. |
| Compare neutral acid, conjugate base and amide | passed | True | nicotinic-acid-2108 | The ChEBI names, formulae and charges distinguish the three entities. I compared the neutral formula and registry number with the registered owner. |
| Test whether remaining names preserve physical material scope | failed | True | nicotinic-acid-2108 | Two related brand labels are carried without qualification as owner synonyms. The error persists after the conjugate-base correction. |

## Scientific And Domain Assessments

### Exact chemical predicate

identity: supported. Targets: nicotinic-acid-2108.

MIM:0001893 describes the neutral acid. Its preferred term, structural formula, CAS and the source mapping agree with CHEBI:15940. The signed charge and molecular formula distinguish the separate nicotinate anion.

### Remaining alias scope on a symmetric row

nomenclature: concern. Targets: nicotinic-acid-2108.

Niacor and Niaspan describe branded products associated with the acid. The two ChEBI brand annotations have related scope. The proposed row and its maintained owner lose that distinction. Niacin occurs on more than one vitamer in the same source. The qualified acid name, exact IUPAC synonym and several conventional names provide direct nomenclatural evidence, whereas generic PP or anti-pellagra descriptions require context.

### Lexical method, source history and score

provenance: supported. Targets: nicotinic-acid-2108.

The matched preferred labels support a lexical method, and independent structure evidence supports the judgment of chemical identity. The 0.99 value follows a generator rule. Its interpretation is a recorded source grade. The earlier review identified the generic PubMed hit as incidental to identity.

## Findings

### formulation-names: Unqualified brand names remain on the proposed exact acid assertion

major / open / confirmed; issue key: nicotinic-acid-formulation-aliases-1862.

Niacor and Niaspan retain formulation-level meaning in the source ontology. They remain in the same alternate-name list as the systematic name of the molecular entity. The string list carries no synonym qualifier, and the maintained owner types both brand names as exact.

## Recommended Actions And Acceptance Checks

### limit-exported-names

Curate the two brand annotations at the maintained owner and review the typed scope of the other exported names. Regenerate the assertion and assess the exact full result.

- The generated acid row preserves the neutral molecular identity and supported acid-specific names.
- The symmetric name list excludes the two unqualified formulation names and the rejected nicotinate anion. Shared vitamin names require a documented context or appropriate restriction.
- A fresh complete-row and consumer readback verifies the meaning of the remaining names before release admission.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| ontology | https://www.ebi.ac.uk/chebi/CHEBI:15940; Retained ChEBI release 253, original OBO Graphs JSON, nodes CHEBI_15940, CHEBI_32544 and CHEBI_17154. | supports | CHEBI:15940 is neutral nicotinic acid (C6H5NO2, charge 0, CAS 59-67-6). Its conjugate base CHEBI:32544 has formula C6H4NO2 and charge −1. The separate nicotinamide CHEBI:17154 has formula C6H6N2O. |
| authority-synonym-scope | https://www.ebi.ac.uk/chebi/CHEBI:15940; Original typed meta.synonyms of CHEBI_15940 and CHEBI_17154 in ChEBI release 253. | refutes | ChEBI types Niacor and Niaspan as brand names with related-synonym scope. Niacin occurs as a related label on the acid and, case-insensitively, on the amide. Pyridine-3-carboxylic acid is an exact IUPAC synonym on the acid. The record attaches the PP-factor and anti-pellagra strings as related synonyms. |
| owner | data/ingredients/mapped/Nicotinic_Acid.yaml; MIM:0001893 identifier, ontology_mapping, typed synonyms and chemical_properties. | supports | The maintained owner records a direct lexical match to the acid and the matching neutral molecular formula and InChI. It marks Nicotinate as rejected, retains Niacin as a manual exact label, and classifies the two imported brand names as exact synonyms. |
| canonical-proposal | reports/successor_sssom_20261208/canonical-preflight/proposed-corrections.tsv; Position 2108 and the original complete trial with SHA-256 00420542391df9048107ccc61598ba366896502b80a8be388f9f6a12cbeeff7b. | supports | The original e66e2f1f… becomes 121056e8… through removal of Nicotinate. The full proposed row retains both trade names. Original and proposed ledger entries both carry WITHHOLD. |
| prior-assessment | https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/reports/yaml_record_review/Nicotinic_Acid.md; Historical owner review sections Identity and Evidence. | partial | The earlier review reports ChEBI and PubChem agreement on the CAS and structure. It also describes the generic PubMed search item as incidental. The historical assessment of aliases did not distinguish the two brand-type annotations in the original ontology. |
| method | https://github.com/CultureBotAI/culturebotai-claw/blob/ce1892be1249f919d058dfba29c8c765ba10adda/scripts/build_mim_ingredient_sssom.py; Native primary row defaults in the source generator, lines 891–900. | supports | The native producer supplies LexicalMatching for EXACT_MATCH and selects its numerical grade by mapping quality. The invariant preferred labels differ only in letter case. The row-specific record provides no separate numerical calibration. |
| release-policy | https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/docs/SSSOM_RELEASE.md; Release policy on inherited numerical confidence and historical validation annotations. | supports | The release preserves source confidence, explicitly leaves its provenance open under issue 662 and describes scores as uncalibrated. |
| procurement | MAPPING_SEMANTICS.md; Uppercase CAS token in the other extension column. | supports | The other extension is a pipe-separated list of names carried downstream on symmetric mappings. An uppercase CAS token is display text. The maintained owner and original ChEBI xrefs support the acid registry number. |
| frozen-row | reports/successor_sssom_20261208/row-2108-scope.json; Position 2108, corrected_row only; input_sha256 and remaining_names. | supports | This frozen input reproduces the 13-field proposed corrected row. Its 21 displayed tokens include both brands, the ambiguous niacin string, and the uppercase CAS label. It separately identifies a new proposal with a different complete-row digest. |

## Limits And Additional Notes

- The chemical authorities were inspected from the retained source files. The current score has a documented generator rule and lacks a calibrated row-specific probability.
- The assessment of the original owner and alternate labels carries no source-ingredient binding.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T133908Z-nicotinic-2108-independent-hold
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent scientific assessment of corrected nicotinic acid row 2108
started_at: '2026-12-09T13:33:00Z'
finished_at: '2026-12-09T13:39:08Z'
reviewer:
  identity: Codex independent reviewer, pytest_release task
  kind: agent
  independence: independent
  independence_basis: I reviewed the maintained owner, the physical correction trial
    and the original typed ChEBI records independently. I did not author the canonical
    projection or the diagnostic input. I reported the brand and vitamer scope findings
    prior to receiving the completed diagnostic.
skill: lbnl-mech-record-review
completion: completed
verdict: needs_curation
scientific_review: true
native_verdict: WITHHOLD the complete corrected position 2108 row with SHA-256 121056e8ec13b0e957128a86e89af84fc6915b25bc4e64dc646dd4f4c62c3aa1.
  The MIM:0001893 exact match to neutral nicotinic acid CHEBI:15940 is supported.
  The remaining unqualified formulation names prevent admission of this row.
summary: The acid, its conjugate base and its amide are chemically distinguishable.
  Removing Nicotinate addresses the original objection. The proposed symmetric assertion
  still transports Niacor and Niaspan as names for the ingredient. ChEBI marks both
  as related brand names. The historical numerical score is a generator grade.
source:
  git_revision: 5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/Nicotinic_Acid.yaml
    sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/canonical-preflight/proposed-corrections.tsv
    sha256: 030fae5093cb935dd9f46657da7e13c915866eca77e6d4987899215cedea3061
    role: context
  - path: reports/successor_sssom_20261208/changed_owners.tsv
    sha256: de1f5b7128eb912c9cce26174aa6aed29fca26786fc000262a935776ed3d69c3
    role: context
  - path: reports/successor_sssom_20261208/row-2108-scope.json
    sha256: 3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030
    role: target
  - path: scripts/adhoc/review_nicotinic_acid_scope_1862.py
    sha256: 21946b9e50710a7f002d5178d155d9b344f22fce9f5f8221142dca3db001ee98
    role: context
scope:
  description: Scientific assessment of every field in the submitted row, including
    the 21 remaining alternate-name or registry tokens and the lexical method.
  selection: One proposed corrected SSSOM row at December position 2108.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - nicotinic-acid-2108
  exclusions:
  - target: New minimal proposal dbaa9a6ea11af263d160482e6bf87626c0184061fc547ab2df4d2371eefee384
    reason: It is a distinct complete assertion awaiting fresh review.
  - target: Original source-occurrence links and release admission
    reason: The disposition is restricted to this proposed row.
targets:
- target_id: nicotinic-acid-2108
  kind: snapshot_row
  path: reports/successor_sssom_20261208/row-2108-scope.json
  selector: corrected_row at source position 2108; exclude proposed_for_fresh_review.row
  label: Complete proposed nicotinic acid assertion after removing Nicotinate
  semantic_digest:
    algorithm: sha256
    description: SHA-256 of sorted-key compact UTF-8 JSON over all 13 fields of corrected_row
    sha256: 121056e8ec13b0e957128a86e89af84fc6915b25bc4e64dc646dd4f4c62c3aa1
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained nicotinic acid owner and its synonym annotations
checks:
- check_id: complete-row
  name: Compare full correction and source decision
  status: passed
  required: true
  target_ids:
  - nicotinic-acid-2108
  summary: I read the complete physical proposed SSSOM row and the ledger that binds
    both row digests and the owner. The correction removes the rejected carboxylate
    name.
  evidence_ids:
  - canonical-proposal
  - owner
  - frozen-row
- check_id: acid-identity
  name: Compare neutral acid, conjugate base and amide
  status: passed
  required: true
  target_ids:
  - nicotinic-acid-2108
  summary: The ChEBI names, formulae and charges distinguish the three entities. I
    compared the neutral formula and registry number with the registered owner.
  evidence_ids:
  - owner
  - ontology
- check_id: name-scope
  name: Test whether remaining names preserve physical material scope
  status: failed
  required: true
  target_ids:
  - nicotinic-acid-2108
  summary: Two related brand labels are carried without qualification as owner synonyms.
    The error persists after the conjugate-base correction.
  evidence_ids:
  - authority-synonym-scope
  - owner
  - canonical-proposal
  - procurement
evidence:
- evidence_id: ontology
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:15940
  locator: Retained ChEBI release 253, original OBO Graphs JSON, nodes CHEBI_15940,
    CHEBI_32544 and CHEBI_17154.
  accessed_at: '2026-12-09T13:36:00Z'
  support: supports
  summary: CHEBI:15940 is neutral nicotinic acid (C6H5NO2, charge 0, CAS 59-67-6).
    Its conjugate base CHEBI:32544 has formula C6H4NO2 and charge −1. The separate
    nicotinamide CHEBI:17154 has formula C6H6N2O.
  snapshot_sha256: 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71
- evidence_id: authority-synonym-scope
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:15940
  locator: Original typed meta.synonyms of CHEBI_15940 and CHEBI_17154 in ChEBI release
    253.
  accessed_at: '2026-12-09T13:36:00Z'
  support: refutes
  summary: ChEBI types Niacor and Niaspan as brand names with related-synonym scope.
    Niacin occurs as a related label on the acid and, case-insensitively, on the amide.
    Pyridine-3-carboxylic acid is an exact IUPAC synonym on the acid. The record attaches
    the PP-factor and anti-pellagra strings as related synonyms.
  snapshot_sha256: 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Nicotinic_Acid.yaml
  locator: MIM:0001893 identifier, ontology_mapping, typed synonyms and chemical_properties.
  accessed_at: '2026-12-09T13:36:00Z'
  support: supports
  summary: The maintained owner records a direct lexical match to the acid and the
    matching neutral molecular formula and InChI. It marks Nicotinate as rejected,
    retains Niacin as a manual exact label, and classifies the two imported brand
    names as exact synonyms.
  snapshot_sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
- evidence_id: canonical-proposal
  kind: validation
  reference: reports/successor_sssom_20261208/canonical-preflight/proposed-corrections.tsv
  locator: Position 2108 and the original complete trial with SHA-256 00420542391df9048107ccc61598ba366896502b80a8be388f9f6a12cbeeff7b.
  accessed_at: '2026-12-09T13:36:00Z'
  support: supports
  summary: The original e66e2f1f… becomes 121056e8… through removal of Nicotinate.
    The full proposed row retains both trade names. Original and proposed ledger entries
    both carry WITHHOLD.
  snapshot_sha256: 030fae5093cb935dd9f46657da7e13c915866eca77e6d4987899215cedea3061
- evidence_id: prior-assessment
  kind: prior_review
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/reports/yaml_record_review/Nicotinic_Acid.md
  locator: Historical owner review sections Identity and Evidence.
  accessed_at: '2026-12-09T13:36:00Z'
  support: partial
  summary: The earlier review reports ChEBI and PubChem agreement on the CAS and structure.
    It also describes the generic PubMed search item as incidental. The historical
    assessment of aliases did not distinguish the two brand-type annotations in the
    original ontology.
  snapshot_sha256: 0e845af46dec8420833a3efef4040217d9bf9b9d157d84f58dee109cb0e2137a
- evidence_id: method
  kind: record_content
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/ce1892be1249f919d058dfba29c8c765ba10adda/scripts/build_mim_ingredient_sssom.py
  locator: Native primary row defaults in the source generator, lines 891–900.
  accessed_at: '2026-12-09T13:36:00Z'
  support: supports
  summary: The native producer supplies LexicalMatching for EXACT_MATCH and selects
    its numerical grade by mapping quality. The invariant preferred labels differ
    only in letter case. The row-specific record provides no separate numerical calibration.
  snapshot_sha256: e5571d3bf5b29003324559dbe33abadc08978a6db8140a880ffa05f201b28462
- evidence_id: release-policy
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/docs/SSSOM_RELEASE.md
  locator: Release policy on inherited numerical confidence and historical validation
    annotations.
  accessed_at: '2026-12-09T13:36:00Z'
  support: supports
  summary: The release preserves source confidence, explicitly leaves its provenance
    open under issue 662 and describes scores as uncalibrated.
  snapshot_sha256: dd49acc052d8716c719980d73af41f1e59180a98d3102ec3209e4eb0c0e179aa
- evidence_id: procurement
  kind: record_content
  reference: MAPPING_SEMANTICS.md
  locator: Uppercase CAS token in the other extension column.
  accessed_at: '2026-12-09T13:36:00Z'
  support: supports
  summary: The other extension is a pipe-separated list of names carried downstream
    on symmetric mappings. An uppercase CAS token is display text. The maintained
    owner and original ChEBI xrefs support the acid registry number.
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
- evidence_id: frozen-row
  kind: record_content
  reference: reports/successor_sssom_20261208/row-2108-scope.json
  locator: Position 2108, corrected_row only; input_sha256 and remaining_names.
  accessed_at: '2026-12-09T13:39:08Z'
  support: supports
  summary: This frozen input reproduces the 13-field proposed corrected row. Its 21
    displayed tokens include both brands, the ambiguous niacin string, and the uppercase
    CAS label. It separately identifies a new proposal with a different complete-row
    digest.
  snapshot_sha256: 3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030
assessments:
- assessment_id: acid-pair
  area: identity
  topic: Exact chemical predicate
  outcome: supported
  target_ids:
  - nicotinic-acid-2108
  summary: MIM:0001893 describes the neutral acid. Its preferred term, structural
    formula, CAS and the source mapping agree with CHEBI:15940. The signed charge
    and molecular formula distinguish the separate nicotinate anion.
  evidence_ids:
  - owner
  - ontology
  - prior-assessment
- assessment_id: row-scope
  area: nomenclature
  topic: Remaining alias scope on a symmetric row
  outcome: concern
  target_ids:
  - nicotinic-acid-2108
  summary: Niacor and Niaspan describe branded products associated with the acid.
    The two ChEBI brand annotations have related scope. The proposed row and its maintained
    owner lose that distinction. Niacin occurs on more than one vitamer in the same
    source. The qualified acid name, exact IUPAC synonym and several conventional
    names provide direct nomenclatural evidence, whereas generic PP or anti-pellagra
    descriptions require context.
  evidence_ids:
  - authority-synonym-scope
  - owner
  - procurement
  - canonical-proposal
  - frozen-row
- assessment_id: method-and-confidence
  area: provenance
  topic: Lexical method, source history and score
  outcome: supported
  target_ids:
  - nicotinic-acid-2108
  summary: The matched preferred labels support a lexical method, and independent
    structure evidence supports the judgment of chemical identity. The 0.99 value
    follows a generator rule. Its interpretation is a recorded source grade. The earlier
    review identified the generic PubMed hit as incidental to identity.
  evidence_ids:
  - owner
  - method
  - release-policy
  - prior-assessment
findings:
- finding_id: formulation-names
  issue_key: nicotinic-acid-formulation-aliases-1862
  category: nomenclature
  severity: major
  status: open
  certainty: confirmed
  title: Unqualified brand names remain on the proposed exact acid assertion
  description: Niacor and Niaspan retain formulation-level meaning in the source ontology.
    They remain in the same alternate-name list as the systematic name of the molecular
    entity. The string list carries no synonym qualifier, and the maintained owner
    types both brand names as exact.
  target_ids:
  - nicotinic-acid-2108
  field_paths:
  - proposed_row.other
  - synonyms
  evidence_ids:
  - authority-synonym-scope
  - owner
  - canonical-proposal
  - procurement
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained nicotinic acid owner and its synonym annotations
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1862
actions:
- action_id: limit-exported-names
  description: Curate the two brand annotations at the maintained owner and review
    the typed scope of the other exported names. Regenerate the assertion and assess
    the exact full result.
  finding_ids:
  - formulation-names
  target_ids:
  - nicotinic-acid-2108
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained nicotinic acid owner and its synonym annotations
  acceptance_checks:
  - The generated acid row preserves the neutral molecular identity and supported
    acid-specific names.
  - The symmetric name list excludes the two unqualified formulation names and the
    rejected nicotinate anion. Shared vitamin names require a documented context or
    appropriate restriction.
  - A fresh complete-row and consumer readback verifies the meaning of the remaining
    names before release admission.
limitations:
- The chemical authorities were inspected from the retained source files. The current
  score has a documented generator rule and lacks a calibrated row-specific probability.
- The assessment of the original owner and alternate labels carries no source-ingredient
  binding.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1862
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1729
- https://github.com/CultureBotAI/MediaIngredientMech/issues/662
```
