# Independent assessment of three complete menadione mapping payloads

- Review: 20261209T172515Z-menadione-three-row-independent
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:20:00Z
- Finished UTC: 2026-12-09T17:25:15Z
- Reviewer: Codex build_checks independent chemical reviewer (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

The neutral compound identity is corroborated across the three payloads. The original exports a rejected ambiguous name. Both candidate payloads remove that name and add an authentic, chemically scoped provider spelling. Their provenance differs.

## Scope And Provenance

Every field of the three specified SSSOM payloads for the one registered owner.

Selection: Current December held row, November native projection and the separately selected candidate. Each has its own full semantic digest.
Coverage: full; 3 reviewed / 3 in the declared population.
Source: git_commit at Git base 6bbbd4aa459c776ed546b99aaad90529b47a7ae9.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| held-1822 | mappings/ingredient_mappings.sssom.tsv # Canonical position 1822, subject MIM:0001622 | snapshot_row | December held menadione row |
| generated-2049 | reports/successor_sssom_20261208/newly-held-native-comparison.json # rows[source_position=1822].historical_rows_for_subject[historical_position=2049].row | snapshot_row | Native November generated row |
| selected-1822 | reports/successor_sssom_20261208/menadione-1822/physical-row.json # selected_row | snapshot_row | Native publication selection row |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Check the neutral structure and the adduct distinction | passed | True | held-1822, generated-2049, selected-1822 | Compared neutral structure, formula, CAS and named sodium bisulfite at the original chemical authorities and supplier. |
| Review the union of all original and candidate tokens | passed | True | held-1822, generated-2049, selected-1822 | Reviewed six structural names, Vitamin K3, three historical chemical trade names, menadion, menaphthon, menaphthone, menaquinone 0, the CAS literal, the original Hemodal and its replacement provider spelling. The 3-methyl numbering describes the same quinone ring by symmetry. |
| Check methods, full provenance, dates and decisions | passed | True | held-1822, generated-2049, selected-1822 | Both original tabular rows and the thirteen-field selection were inspected. The two candidate rows differ only in source. The original stamp and bare Hemodal are absent in both candidates. |

## Scientific And Domain Assessments

### Original complete assertion and continuing hold

identity: concern. Targets: held-1822.

Retain the December WITHHOLD on the original whole row. It correctly names neutral menadione but carries the unqualified Hemodal token. The original July validation stamp cannot certify an identity shared between a neutral molecule and its chemically distinct sodium bisulfite product.

### Complete native generated chemical assertion

identity: supported. Targets: generated-2049.

Support the exact November generated payload for neutral menadione. It removes Hemodal and adds the provider compound spelling. The 16 other tokens comprise 14 chemical or historical chemical-sense names, the compound spelling and the explicit CAS label. The method and 0.99 score are accurate historical generator evidence for the exact preferred-label pair. The five recorded sources describe provenance.

### Complete selected assertion and provenance

identity: supported. Targets: selected-1822.

Support the exact native selection with the same 16 tokens and its distinct fourteen-token source union. It uses November 10, 2026 with an empty comment and validation_method. Older curation, occurrence-refresh, ontology and mapping-import markers preserve history. They do not grant scientific or operational approvals.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| full-payloads | reports/successor_sssom_20261208/menadione-1822/physical-row.json | supports | The pinned physical refetch records all three distinct row hashes and the actual original WITHHOLD. The selected object and the complete historical comparator supply all thirteen fields. The native selector has no disposition for its candidate. |
| registered-owner | data/ingredients/mapped/Menadione.yaml | supports | The owner preserves the neutral structure, CAS, exact quality, provenance, eleven chemically scoped lexical variants, the three trade spellings, and the original provider compound label. It explicitly excludes the bare Hemodal entry from resolution. |
| ch-evidence | https://www.ebi.ac.uk/chebi/CHEBI:28869 | supports | The neutral molecular structure has formula C11H8O2 and InChIKey MJVAVZPDRWSRRC-UHFFFAOYSA-N. ChEBI distinguishes the systematic IUPAC name and several related chemical labels, including historical brand names. Its sodium-sulfonate derivative has a different identifier. |
| nist | https://webbook.nist.gov/cgi/cbook.cgi?ID=58-27-5 | supports | NIST independently identifies CAS 58-27-5 with the same formula and complete InChIKey. Its nomenclature supports the historical chemical senses of Aquakay, Aquinone and Kappaxin; it also records a neutral sense of Hemodal. |
| supplier-neutral | https://datasheets.scbt.com/sc-205990.pdf; Sections 1 and 3 | supports | The supplier lists Hemodal, Aquakay, Aquinone and Kappaxin among names of neutral menadione. Its chemical identity is explicit. |
| supplier-adduct | https://datasheets.scbt.com/sc-215295.pdf; Sections 1 and 3 | supports | The same supplier also lists Hemodal for the distinct menadione sodium bisulfite, CAS 130-37-0. That is affirmative ambiguity of the unqualified token. |
| iarc | https://www.ncbi.nlm.nih.gov/sites/books/NBK401424/; Vitamin K substances, historical chemical and trade names | supports | The IARC chemical nomenclature identifies Aquakay, Aquinone and Kappaxin as historical menadione trade names. It separately enumerates the sodium bisulfite names. The provenance concerns chemical naming, with no inference about every branded product. |
| compound-spelling | ATCC document 1257, archived revision 2e25253395194bf58b7a7ac18c5c1933; Original PDF, ingredient label alone | supports | The original provider document explicitly labels a component Menadione (Vitamin K3) within a separately named preparation. This supports the parenthetical spelling in the solute sense. The reviewed target excludes the larger preparation or any quantitative claim. |
| generator-method | https://github.com/CultureBotAI/culturebotai-claw/blob/7070392fc/scripts/build_mim_ingredient_sssom.py | supports | The native primary projection uses LexicalMatching for EXACT_MATCH and the fixed score 0.99. The owner and ChEBI preferred labels agree ignoring case. Blank validation_method makes no authority-stamp claim. |
| source-history | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json | supports | The actual source selector retained ten earlier provenance tokens and added previously absent native tokens from the five-token generated version. The shared CultureMech token accounts for the fourteen-token union. The original date and OAK/OLS stamp were superseded. Both generated and selected comments are empty. |

## Limits And Additional Notes

- The supported commercial spellings refer to documented chemical-name senses. An individual product or stock requires its own material evidence. A CAS literal in this row adds no separate typed CAS mapping.
- This assessment does not install either candidate, change the original WITHHOLD, establish a specific KG occurrence, alter current release counts or pass a publication gate.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T172515Z-menadione-three-row-independent
repository: CultureBotAI/MediaIngredientMech
kind: batch
title: Independent assessment of three complete menadione mapping payloads
started_at: '2026-12-09T17:20:00Z'
finished_at: '2026-12-09T17:25:15Z'
reviewer:
  identity: Codex build_checks independent chemical reviewer
  kind: agent
  independence: independent
  independence_basis: I independently compared the two original tabular inputs, the
    selector output, the maintained owner and external chemical and supplier evidence.
    I did not author the owner, the new three-row chemical evidence packet, the primary
    scientific assessment or either original mapping. I authored the general historical
    17-row selector diagnostic and declare that prior technical role.
skill: lbnl-mech-record-review
completion: completed
verdict: needs_curation
scientific_review: true
native_verdict: Retain WITHHOLD on original 1822. Support generated 2049 and selected
  1822 as distinct chemical assertions about neutral menadione. Zero release votes,
  installations or occurrence bindings.
summary: The neutral compound identity is corroborated across the three payloads.
  The original exports a rejected ambiguous name. Both candidate payloads remove that
  name and add an authentic, chemically scoped provider spelling. Their provenance
  differs.
scope:
  description: Every field of the three specified SSSOM payloads for the one registered
    owner.
  selection: Current December held row, November native projection and the separately
    selected candidate. Each has its own full semantic digest.
  coverage: full
  population_size: 3
  reviewed_target_ids:
  - held-1822
  - generated-2049
  - selected-1822
  exclusions:
  - target: Release and occurrence admission
    reason: These votes examine named chemical assertions and retained source history
      only.
checks:
- check_id: chemical-material
  name: Check the neutral structure and the adduct distinction
  status: passed
  required: true
  target_ids:
  - held-1822
  - generated-2049
  - selected-1822
  summary: Compared neutral structure, formula, CAS and named sodium bisulfite at
    the original chemical authorities and supplier.
  evidence_ids:
  - ch-evidence
  - nist
  - supplier-neutral
  - supplier-adduct
- check_id: all-aliases
  name: Review the union of all original and candidate tokens
  status: passed
  required: true
  target_ids:
  - held-1822
  - generated-2049
  - selected-1822
  summary: Reviewed six structural names, Vitamin K3, three historical chemical trade
    names, menadion, menaphthon, menaphthone, menaquinone 0, the CAS literal, the
    original Hemodal and its replacement provider spelling. The 3-methyl numbering
    describes the same quinone ring by symmetry.
  evidence_ids:
  - registered-owner
  - ch-evidence
  - nist
  - supplier-neutral
  - supplier-adduct
  - iarc
  - compound-spelling
- check_id: full-fields
  name: Check methods, full provenance, dates and decisions
  status: passed
  required: true
  target_ids:
  - held-1822
  - generated-2049
  - selected-1822
  summary: Both original tabular rows and the thirteen-field selection were inspected.
    The two candidate rows differ only in source. The original stamp and bare Hemodal
    are absent in both candidates.
  evidence_ids:
  - full-payloads
  - source-history
  - generator-method
evidence:
- evidence_id: full-payloads
  kind: record_content
  reference: reports/successor_sssom_20261208/menadione-1822/physical-row.json
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The pinned physical refetch records all three distinct row hashes and the
    actual original WITHHOLD. The selected object and the complete historical comparator
    supply all thirteen fields. The native selector has no disposition for its candidate.
  snapshot_sha256: 91f1f619074cb0b44a0f74755097d53d119d5ec2fe6a370e2774347cb6a82695
- evidence_id: registered-owner
  kind: record_content
  reference: data/ingredients/mapped/Menadione.yaml
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The owner preserves the neutral structure, CAS, exact quality, provenance,
    eleven chemically scoped lexical variants, the three trade spellings, and the
    original provider compound label. It explicitly excludes the bare Hemodal entry
    from resolution.
  snapshot_sha256: 7dd7735dfad88a5ab2487064979aac55340ed438e6655c60867a63765488f6b8
- evidence_id: ch-evidence
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:28869
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The neutral molecular structure has formula C11H8O2 and InChIKey MJVAVZPDRWSRRC-UHFFFAOYSA-N.
    ChEBI distinguishes the systematic IUPAC name and several related chemical labels,
    including historical brand names. Its sodium-sulfonate derivative has a different
    identifier.
- evidence_id: nist
  kind: authority
  reference: https://webbook.nist.gov/cgi/cbook.cgi?ID=58-27-5
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: NIST independently identifies CAS 58-27-5 with the same formula and complete
    InChIKey. Its nomenclature supports the historical chemical senses of Aquakay,
    Aquinone and Kappaxin; it also records a neutral sense of Hemodal.
- evidence_id: supplier-neutral
  kind: primary_source
  reference: https://datasheets.scbt.com/sc-205990.pdf
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The supplier lists Hemodal, Aquakay, Aquinone and Kappaxin among names
    of neutral menadione. Its chemical identity is explicit.
  locator: Sections 1 and 3
- evidence_id: supplier-adduct
  kind: primary_source
  reference: https://datasheets.scbt.com/sc-215295.pdf
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The same supplier also lists Hemodal for the distinct menadione sodium
    bisulfite, CAS 130-37-0. That is affirmative ambiguity of the unqualified token.
  locator: Sections 1 and 3
- evidence_id: iarc
  kind: authority
  reference: https://www.ncbi.nlm.nih.gov/sites/books/NBK401424/
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The IARC chemical nomenclature identifies Aquakay, Aquinone and Kappaxin
    as historical menadione trade names. It separately enumerates the sodium bisulfite
    names. The provenance concerns chemical naming, with no inference about every
    branded product.
  locator: Vitamin K substances, historical chemical and trade names
- evidence_id: compound-spelling
  kind: primary_source
  reference: ATCC document 1257, archived revision 2e25253395194bf58b7a7ac18c5c1933
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The original provider document explicitly labels a component Menadione
    (Vitamin K3) within a separately named preparation. This supports the parenthetical
    spelling in the solute sense. The reviewed target excludes the larger preparation
    or any quantitative claim.
  locator: Original PDF, ingredient label alone
- evidence_id: generator-method
  kind: record_content
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/7070392fc/scripts/build_mim_ingredient_sssom.py
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The native primary projection uses LexicalMatching for EXACT_MATCH and
    the fixed score 0.99. The owner and ChEBI preferred labels agree ignoring case.
    Blank validation_method makes no authority-stamp claim.
- evidence_id: source-history
  kind: record_content
  reference: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  accessed_at: '2026-12-09T17:25:15Z'
  support: supports
  summary: The actual source selector retained ten earlier provenance tokens and added
    previously absent native tokens from the five-token generated version. The shared
    CultureMech token accounts for the fourteen-token union. The original date and
    OAK/OLS stamp were superseded. Both generated and selected comments are empty.
  snapshot_sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
assessments:
- assessment_id: original-hold
  area: identity
  topic: Original complete assertion and continuing hold
  outcome: concern
  summary: Retain the December WITHHOLD on the original whole row. It correctly names
    neutral menadione but carries the unqualified Hemodal token. The original July
    validation stamp cannot certify an identity shared between a neutral molecule
    and its chemically distinct sodium bisulfite product.
  target_ids:
  - held-1822
  evidence_ids:
  - full-payloads
  - registered-owner
  - ch-evidence
  - supplier-neutral
  - supplier-adduct
  dimensions:
  - name: scientific_finding
    value: WITHHOLD
    definition: Independent material-identity assessment of the complete frozen payload.
    evidence_ids:
    - full-payloads
  - name: release_or_installation_votes
    value: '0'
    definition: This scientific assessment grants no release, installation or source
      binding.
    evidence_ids:
    - full-payloads
- assessment_id: generated-scientific-support
  area: identity
  topic: Complete native generated chemical assertion
  outcome: supported
  summary: Support the exact November generated payload for neutral menadione. It
    removes Hemodal and adds the provider compound spelling. The 16 other tokens comprise
    14 chemical or historical chemical-sense names, the compound spelling and the
    explicit CAS label. The method and 0.99 score are accurate historical generator
    evidence for the exact preferred-label pair. The five recorded sources describe
    provenance.
  target_ids:
  - generated-2049
  evidence_ids:
  - full-payloads
  - registered-owner
  - nist
  - ch-evidence
  - iarc
  - compound-spelling
  - generator-method
  - source-history
  dimensions:
  - name: scientific_finding
    value: SUPPORT_CHEMICAL_ROW_ONLY
    definition: Independent material-identity assessment of the complete frozen payload.
    evidence_ids:
    - full-payloads
  - name: release_or_installation_votes
    value: '0'
    definition: This scientific assessment grants no release, installation or source
      binding.
    evidence_ids:
    - full-payloads
- assessment_id: selected-scientific-support
  area: identity
  topic: Complete selected assertion and provenance
  outcome: supported
  summary: Support the exact native selection with the same 16 tokens and its distinct
    fourteen-token source union. It uses November 10, 2026 with an empty comment and
    validation_method. Older curation, occurrence-refresh, ontology and mapping-import
    markers preserve history. They do not grant scientific or operational approvals.
  target_ids:
  - selected-1822
  evidence_ids:
  - full-payloads
  - source-history
  - ch-evidence
  - nist
  - compound-spelling
  - generator-method
  dimensions:
  - name: scientific_finding
    value: SUPPORT_CHEMICAL_ROW_ONLY
    definition: Independent material-identity assessment of the complete frozen payload.
    evidence_ids:
    - full-payloads
  - name: release_or_installation_votes
    value: '0'
    definition: This scientific assessment grants no release, installation or source
      binding.
    evidence_ids:
    - full-payloads
findings: []
actions: []
limitations:
- The supported commercial spellings refer to documented chemical-name senses. An
  individual product or stock requires its own material evidence. A CAS literal in
  this row adds no separate typed CAS mapping.
- This assessment does not install either candidate, change the original WITHHOLD,
  establish a specific KG occurrence, alter current release counts or pass a publication
  gate.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1884
targets:
- target_id: held-1822
  kind: snapshot_row
  path: mappings/ingredient_mappings.sssom.tsv
  selector: Canonical position 1822, subject MIM:0001622
  label: December held menadione row
  semantic_digest:
    algorithm: sha256
    description: SHA-256 of compact sorted-key UTF-8 JSON over all thirteen SSSOM
      values
    sha256: fcbbc55ba269c7dc2bfea74565c5ed1f96153bea608cf35475d569a7d37c85bf
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Registered owner and retained source attributions
- target_id: generated-2049
  kind: snapshot_row
  path: reports/successor_sssom_20261208/newly-held-native-comparison.json
  selector: rows[source_position=1822].historical_rows_for_subject[historical_position=2049].row
  label: Native November generated row
  semantic_digest:
    algorithm: sha256
    description: SHA-256 of compact sorted-key UTF-8 JSON over all thirteen SSSOM
      values
    sha256: bf5703eb46592feb6d6cc28cd9005ba2ba73e34a2114afbcc8c2201245eb4d35
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Registered owner and retained source attributions
- target_id: selected-1822
  kind: snapshot_row
  path: reports/successor_sssom_20261208/menadione-1822/physical-row.json
  selector: selected_row
  label: Native publication selection row
  semantic_digest:
    algorithm: sha256
    description: SHA-256 of compact sorted-key UTF-8 JSON over all thirteen SSSOM
      values
    sha256: c6bd446c2af34cbfbecd1d9b14ad06613f0312140af6b9e9ab656dc376c8c946
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Registered owner and retained source attributions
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
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: target
  - path: reports/successor_sssom_20261208/menadione-1822/physical-row.json
    sha256: 91f1f619074cb0b44a0f74755097d53d119d5ec2fe6a370e2774347cb6a82695
    role: target
  - path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
    sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
    role: context
  - path: reports/successor_sssom_20261208/newly-held-native-comparison.json
    sha256: 9b57cebd59d41d56ceee2585947256535edcd484bd02cb838bf296c032cf67aa
    role: target
  - path: scripts/adhoc/recheck_menadione_1822.py
    sha256: afaf37f54c9af74a6b7109330640e9af3523dbc1d24aa7857a870e18fc57cda4
    role: context
```
