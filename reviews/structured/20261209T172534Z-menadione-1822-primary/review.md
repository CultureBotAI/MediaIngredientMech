# Menadione before and after correction of the Hemodal alias

- Review: 20261209T172534Z-menadione-1822-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:19:00Z
- Finished UTC: 2026-12-09T17:25:34Z
- Reviewer: Codex MIM release curator (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The corrected generator removed the ambiguous bare Hemodal label. The new provider spelling denotes the neutral compound in its solute role. The independently identifiable sodium derivative and whole solution retain their own MIM records.

## Scope And Provenance

All 13 fields of one original mapping, its regenerated replacement and its source-preserving publication proposal.

Selection: Original canonical position 1822 and original Claw generation position 2049 for MIM:0001622.
Coverage: full; 3 reviewed / 3 in the declared population.
Source: git_commit at Git base 6bbbd4aa459c776ed546b99aaad90529b47a7ae9.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| held-1822 | reports/successor_sssom_20261208/menadione-1822/physical-row.json # physical_release_decision.row_sha256 | snapshot_row | Original canonical assertion 1822 |
| generated-2049 | reports/successor_sssom_20261208/menadione-1822/physical-row.json # generated_row_sha256 | snapshot_row | Corrected native generation row 2049 |
| selected-1822 | reports/successor_sssom_20261208/menadione-1822/physical-row.json # selected_row | snapshot_row | Complete selected replacement for canonical row 1822 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Reopen the canonical table, generated table, decision archive and publication proposal | passed | True | held-1822, generated-2049, selected-1822 | The physical candidate archive withholds the original. The selector retains the historical source tokens and emits the same corrected scientific fields as the generator. The independent ChEBI SQLite read confirms the owner structure and CAS cross-reference. |
| Classify all sixteen emitted alias and CAS tokens | passed | True | held-1822, generated-2049, selected-1822 | Fifteen tokens match statements on the actual ChEBI entity including its CAS cross-reference. The remaining composite spelling is attributed to the solute on the current owner. None of the sixteen is the bare rejected label. |

## Scientific And Domain Assessments

### Continue withholding the original complete row

identity: concern. Targets: held-1822.

The underlying neutral identity is sound. The bare Hemodal token resolves to more than one chemical form, so the stamped historical complete row must remain withheld.

### Support the chemistry of the corrected full generated row

identity: supported. Targets: generated-2049.

The subject, exact predicate, ontology target, labels, structure and CAS agree for neutral menadione. The new compound spelling is consistent with its original owner evidence. The exact-match method explains the score. The November date and five source tokens describe the actual generation. Its validation stamp and comment are empty.

### Support the corrected proposal with its full source history

provenance: supported. Targets: selected-1822.

The selector retains fourteen distinct source tokens from ten historical and five current tokens, with one overlap. Several describe prior MIM imports, migrations or KG reuse. Independent chemical support comes from the neutral structure and named chemical authorities. The previous validation stamp stays in history.

### Preserve the original row and its WITHHOLD decision

consistency: supported. Targets: held-1822.

The review ledger, withheld table and full canonical preimage agree on the excluded 13-field assertion. The chemical mapping itself is supported and the negative decision on the complete original payload is justified.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| native | reports/successor_sssom_20261208/menadione-1822/physical-row.json; Original, generated and selected row hashes and each emitted name | supports | All three full payloads are independently locatable. The generated and selected rows differ only in their source field. |
| owner | data/ingredients/mapped/Menadione.yaml; mim_id, ontology_mapping, synonyms, chemical_properties and source curation | supports | The original direct matching evidence, the nonresolving Hemodal annotation and the solute-specific composite name belong to the neutral record. |
| chebi | https://www.ebi.ac.uk/chebi/CHEBI:28869; ChEBI structure, synonym statements and CAS cross-reference as reproduced from the KG snapshot | supports | The neutral structure, formal charge zero, C11H8O2, InChI and CAS 58-27-5 agree. ChEBI records several historic chemical names as related synonyms. |
| nist | https://webbook.nist.gov/cgi/cbook.cgi?ID=C58275&amp;Units=SI; CAS identity, InChI and other names | supports | NIST independently attributes Aquakay, Aquinone and Kappaxin to the neutral chemical. This supports their historical chemical-name senses. A purchased product would need its own form evidence. |
| neutral-sds | https://datasheets.scbt.com/sc-205990.pdf; Sections 1 and 3 | supports | The supplier lists Hemodal under the neutral menadione product. |
| bisulfite-sds | https://datasheets.scbt.com/sc-215295.pdf; Sections 1 and 3 | supports | The same supplier also lists Hemodal for the distinct sodium bisulfite product. The unqualified label cannot resolve uniquely. |
| method | https://github.com/CultureBotAI/culturebotai-claw/blob/54054de9b7/scripts/build_mim_ingredient_sssom.py; Primary quality and mapping justification selection | supports | The recorded direct primary-label match explains LexicalMatching. The generator assigns 0.99 to this mapping-quality class; that number is a convention of the producer. |

## Limits And Additional Notes

- The two corrected payloads come from the reproduced historical generation. The 9,980-owner production generation requires its own full-row comparison and ordinary release review.
- The evidence establishes a compound mapping. Supplier stocks, solutions, recipe quantities and arbitrary uses of a trade name need separate source evidence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T172534Z-menadione-1822-primary
repository: CultureBotAI/MediaIngredientMech
kind: batch
title: Menadione before and after correction of the Hemodal alias
started_at: '2026-12-09T17:19:00Z'
finished_at: '2026-12-09T17:25:34Z'
reviewer:
  identity: Codex MIM release curator
  kind: agent
  independence: self_review
  independence_basis: I prepared the reproducible row comparison and performed the
    primary chemistry review. A separate reviewer is needed for independent scientific
    assessment.
skill: review-sssom-output with LBNL Mech record review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Keep the original row withheld. The chemically scoped replacement
  is supportable at the two examined full-row hashes. This review grants zero production
  or release dispositions.
summary: The corrected generator removed the ambiguous bare Hemodal label. The new
  provider spelling denotes the neutral compound in its solute role. The independently
  identifiable sodium derivative and whole solution retain their own MIM records.
source:
  git_revision: 6bbbd4aa459c776ed546b99aaad90529b47a7ae9
  state: git_commit
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/Menadione.yaml
    sha256: 7dd7735dfad88a5ab2487064979aac55340ed438e6655c60867a63765488f6b8
    role: context
  - path: data/ingredients/mapped/Menadione_Sodium_Bisulfate.yaml
    sha256: 62dcb74ebc89e1390a2f992feab5dcabe776d9382992ec8f4104d9817e65ca23
    role: context
  - path: data/ingredients/mapped/Menadione_Solution.yaml
    sha256: 4f52ee1177c7de958e6a438416c4f489b54bb8e89dd271ad352a7b828bc03442
    role: context
  - path: reports/successor_sssom_20261208/menadione-1822/physical-row.json
    sha256: 91f1f619074cb0b44a0f74755097d53d119d5ec2fe6a370e2774347cb6a82695
    role: target
  - path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
    sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
    role: context
  - path: reports/successor_sssom_20261208/withheld-priorities.tsv
    sha256: 2182bd8d890864686b255e2fa169f513f45e31b6f2587f246070b7987c6dc7e2
    role: context
  - path: scripts/adhoc/recheck_menadione_1822.py
    sha256: afaf37f54c9af74a6b7109330640e9af3523dbc1d24aa7857a870e18fc57cda4
    role: context
targets:
- target_id: held-1822
  kind: snapshot_row
  path: reports/successor_sssom_20261208/menadione-1822/physical-row.json
  label: Original canonical assertion 1822
  selector: physical_release_decision.row_sha256
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: fcbbc55ba269c7dc2bfea74565c5ed1f96153bea608cf35475d569a7d37c85bf
    description: All 13 fields of the indicated physical SSSOM row
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Permanent chemical owner
- target_id: generated-2049
  kind: snapshot_row
  path: reports/successor_sssom_20261208/menadione-1822/physical-row.json
  label: Corrected native generation row 2049
  selector: generated_row_sha256
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: bf5703eb46592feb6d6cc28cd9005ba2ba73e34a2114afbcc8c2201245eb4d35
    description: All 13 fields of the indicated physical SSSOM row
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Permanent chemical owner
- target_id: selected-1822
  kind: snapshot_row
  path: reports/successor_sssom_20261208/menadione-1822/physical-row.json
  label: Complete selected replacement for canonical row 1822
  selector: selected_row
  semantic_digest:
    algorithm: sha256-canonical-json-v1
    sha256: c6bd446c2af34cbfbecd1d9b14ad06613f0312140af6b9e9ab656dc376c8c946
    description: All 13 fields of the indicated physical SSSOM row
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Permanent chemical owner
scope:
  description: All 13 fields of one original mapping, its regenerated replacement
    and its source-preserving publication proposal.
  selection: Original canonical position 1822 and original Claw generation position
    2049 for MIM:0001622.
  coverage: full
  population_size: 3
  reviewed_target_ids:
  - held-1822
  - generated-2049
  - selected-1822
checks:
- check_id: rows
  name: Reopen the canonical table, generated table, decision archive and publication
    proposal
  summary: The physical candidate archive withholds the original. The selector retains
    the historical source tokens and emits the same corrected scientific fields as
    the generator. The independent ChEBI SQLite read confirms the owner structure
    and CAS cross-reference.
  target_ids:
  - held-1822
  - generated-2049
  - selected-1822
  required: true
  status: passed
  evidence_ids:
  - native
  - chebi
- check_id: labels
  name: Classify all sixteen emitted alias and CAS tokens
  summary: Fifteen tokens match statements on the actual ChEBI entity including its
    CAS cross-reference. The remaining composite spelling is attributed to the solute
    on the current owner. None of the sixteen is the bare rejected label.
  target_ids:
  - held-1822
  - generated-2049
  - selected-1822
  required: true
  status: passed
  evidence_ids:
  - native
  - owner
  - nist
  - neutral-sds
  - bisulfite-sds
evidence:
- evidence_id: native
  kind: validation
  reference: reports/successor_sssom_20261208/menadione-1822/physical-row.json
  locator: Original, generated and selected row hashes and each emitted name
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: All three full payloads are independently locatable. The generated and
    selected rows differ only in their source field.
  snapshot_sha256: 91f1f619074cb0b44a0f74755097d53d119d5ec2fe6a370e2774347cb6a82695
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Menadione.yaml
  locator: mim_id, ontology_mapping, synonyms, chemical_properties and source curation
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: The original direct matching evidence, the nonresolving Hemodal annotation
    and the solute-specific composite name belong to the neutral record.
  snapshot_sha256: 7dd7735dfad88a5ab2487064979aac55340ed438e6655c60867a63765488f6b8
- evidence_id: chebi
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:28869
  locator: ChEBI structure, synonym statements and CAS cross-reference as reproduced
    from the KG snapshot
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: The neutral structure, formal charge zero, C11H8O2, InChI and CAS 58-27-5
    agree. ChEBI records several historic chemical names as related synonyms.
  snapshot_sha256: 081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7
- evidence_id: nist
  kind: database
  reference: https://webbook.nist.gov/cgi/cbook.cgi?ID=C58275&Units=SI
  locator: CAS identity, InChI and other names
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: NIST independently attributes Aquakay, Aquinone and Kappaxin to the neutral
    chemical. This supports their historical chemical-name senses. A purchased product
    would need its own form evidence.
- evidence_id: neutral-sds
  kind: primary_source
  reference: https://datasheets.scbt.com/sc-205990.pdf
  locator: Sections 1 and 3
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: The supplier lists Hemodal under the neutral menadione product.
- evidence_id: bisulfite-sds
  kind: primary_source
  reference: https://datasheets.scbt.com/sc-215295.pdf
  locator: Sections 1 and 3
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: The same supplier also lists Hemodal for the distinct sodium bisulfite
    product. The unqualified label cannot resolve uniquely.
- evidence_id: method
  kind: record_content
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/54054de9b7/scripts/build_mim_ingredient_sssom.py
  locator: Primary quality and mapping justification selection
  accessed_at: '2026-12-09T17:25:34Z'
  support: supports
  summary: The recorded direct primary-label match explains LexicalMatching. The generator
    assigns 0.99 to this mapping-quality class; that number is a convention of the
    producer.
assessments:
- assessment_id: original-alias
  topic: Continue withholding the original complete row
  area: identity
  outcome: concern
  summary: The underlying neutral identity is sound. The bare Hemodal token resolves
    to more than one chemical form, so the stamped historical complete row must remain
    withheld.
  target_ids:
  - held-1822
  evidence_ids:
  - native
  - owner
  - neutral-sds
  - bisulfite-sds
  dimensions:
  - name: complete_row_sha256
    value: fcbbc55ba269c7dc2bfea74565c5ed1f96153bea608cf35475d569a7d37c85bf
    definition: Complete 13-field row reviewed at this stage
    evidence_ids:
    - native
- assessment_id: generated-neutral
  topic: Support the chemistry of the corrected full generated row
  area: identity
  outcome: supported
  summary: The subject, exact predicate, ontology target, labels, structure and CAS
    agree for neutral menadione. The new compound spelling is consistent with its
    original owner evidence. The exact-match method explains the score. The November
    date and five source tokens describe the actual generation. Its validation stamp
    and comment are empty.
  target_ids:
  - generated-2049
  evidence_ids:
  - native
  - owner
  - chebi
  - nist
  - method
  dimensions:
  - name: complete_row_sha256
    value: bf5703eb46592feb6d6cc28cd9005ba2ba73e34a2114afbcc8c2201245eb4d35
    definition: Complete 13-field row reviewed at this stage
    evidence_ids:
    - native
- assessment_id: selected-provenance
  topic: Support the corrected proposal with its full source history
  area: provenance
  outcome: supported
  summary: The selector retains fourteen distinct source tokens from ten historical
    and five current tokens, with one overlap. Several describe prior MIM imports,
    migrations or KG reuse. Independent chemical support comes from the neutral structure
    and named chemical authorities. The previous validation stamp stays in history.
  target_ids:
  - selected-1822
  evidence_ids:
  - native
  - owner
  - chebi
  - nist
  - method
  dimensions:
  - name: complete_row_sha256
    value: c6bd446c2af34cbfbecd1d9b14ad06613f0312140af6b9e9ab656dc376c8c946
    definition: Complete 13-field row reviewed at this stage
    evidence_ids:
    - native
- assessment_id: verified-original-disposition
  area: consistency
  outcome: supported
  topic: Preserve the original row and its WITHHOLD decision
  summary: The review ledger, withheld table and full canonical preimage agree on
    the excluded 13-field assertion. The chemical mapping itself is supported and
    the negative decision on the complete original payload is justified.
  target_ids:
  - held-1822
  evidence_ids:
  - native
  - chebi
  - neutral-sds
  - bisulfite-sds
findings: []
actions: []
limitations:
- The two corrected payloads come from the reproduced historical generation. The 9,980-owner
  production generation requires its own full-row comparison and ordinary release
  review.
- The evidence establishes a compound mapping. Supplier stocks, solutions, recipe
  quantities and arbitrary uses of a trade name need separate source evidence.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1698
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1884
```
