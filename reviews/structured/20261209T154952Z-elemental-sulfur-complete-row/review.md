# Independent assessment of the regenerated elemental sulfur assertion

- Review: 20261209T154952Z-elemental-sulfur-complete-row
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T15:39:00Z
- Finished UTC: 2026-12-09T15:49:52Z
- Reviewer: Codex independent reviewer, pytest_release task (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

The native generator corrects the stated discovery method and faithfully carries source-specific names. The same ontology places several names on narrower or chemically distinct entities. KG-Microbe imports this list into general lexical lookup. Unrestricted name resolution needs a separate scope decision.

## Scope And Provenance

All thirteen fields of the November generated row for the stable sulfur ingredient, including the sixteen alternate names and their downstream interpretation.

Selection: Historical row 3056 for the owner and exact pair at December held position 2719.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base cd567a48e760d0755ce4680f75dcf8e02a97e9e6.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| sulfur-3056 | reports/successor_sssom_20261208/newly-held-native-comparison.json # rows[source_position=2719].historical_rows_for_subject[historical_position=3056].row | snapshot_row | Complete independently regenerated elemental sulfur row |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare the physical regenerated row and the held assertion | passed | True | sulfur-3056 | I read the complete historical TSV row and the physical withheld row. The identifiers, labels, source ontology and exact predicate agree. Six fields change. The method, source, date, confidence, comment and alternate names must all be evaluated. |
| Trace method, predicate, score and date through the native producer | passed | True | sulfur-3056 | Source adjudication identifies weighable elemental sulfur. The producer uses manual mapping and 0.9 for this quality. Rule D restores the exact predicate for the owner's own identifier. The date follows the history and the last curator contributes to its source metadata. Validation method and comment are empty on fresh output. |
| Check whether alternate names distinguish the released material in unqualified lookup | failed | True | sulfur-3056 | Four translated bare names reappear on the atom. Sulfur, precipitated appears on the polysulfur child. Sulphur also occurs on both competing records after case normalization. These ambiguities persist when the contextual labels become ordinary lookup terms. |

## Scientific And Domain Assessments

### Curated external identifier and predicate

identity: supported. Targets: sulfur-3056.

MIM:0002427 represents the bulk material and its exact match to elemental sulfur is scientifically defensible. The original provider endpoints and specific allotropes require independent evidence.

### Source, method, date, score, comment and validation state

provenance: supported. Targets: sulfur-3056.

The regenerated manual method truthfully describes the earlier explicit adjudication. The 0.9 grade is an algorithmic output without a row-specific probability calibration. Changing only the older lexical method would fail to reproduce the source list, date, score, alternate names and blank comment. The validation field is blank on both.

### Sixteen lexical alternatives in material and general lookup contexts

nomenclature: concern. Targets: sulfur-3056.

Sources attest the added strings Sulfur (powdered), So(Sulfur Powder), Ground sulfur powder, Elemental sulfer and powdered sulfur. One is stored as an exact synonym and four as raw text. Spelling errors and physical descriptions can identify the ingredient within their original context. Six inherited alternate strings also name competing ontology records, and the bare preferred term is ambiguous. The nonpreferred KG lookup assertions are lexical close matches. No CAS or owner-rejected term appears in this regenerated list.

## Findings

### lexical-scope: The symmetric material row carries shared lookup labels without source context

major / open / confirmed; issue key: sulfur-material-lexical-scope-2719.

The prior source review and the ontology support their respective meanings. The general lookup cannot tell whether sulfur denotes the bulk material, the atom, or a narrower polysulfur entity when only a shared name is available.

## Recommended Actions And Acceptance Checks

### resolve-lookup

Retain the source-attested spellings on the owner. Review an explicit context or ambiguity policy for names imported into general lookup, or restrict the released lexical list. Regenerate and review the complete current row and read back the consumer.

- The exact owner mapping and manual origin remain verifiable on the full current candidate.
- The producer and lookup consumer demonstrate that shared names preserve the distinctions between elemental sulfur, the atom and polysulfur.
- A source-role decision, if selected later, independently identifies its original coordinate and material.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| packet | reports/successor_sssom_20261208/newly-held-native-comparison.json; Source position 2719 and historical position 3056. | supports | Held row 5096d1b75e3c5bcc6567e1f4c48ec971bbe0166e8e821b223f48e4ae900dab89 has lexical justification, 0.99 and eleven aliases. The singly matched regenerated assertion carries manual justification, 0.9 and sixteen aliases. |
| native | https://github.com/CultureBotAI/MediaIngredientMech/pull/1868; Physical historical-generated/candidate.sssom.tsv line 3097. Historical independent replay manifest 86754be99eaf3b0d6f2f74c4e1720c842a8a2d6bbad631fb7b5c0bde057ce0e6. | supports | The historical diagnostic TSV contains the asserted manual row dated 2026-11-10 against the same owner bytes. It carries both MIM curator evidence and KG provenance. |
| owner | data/ingredients/mapped/Sulfur.yaml; ontology_mapping, identifier, synonyms, curation_history and later stable ID adoption. | supports | The independently recorded correction under issue 368 chose bulk elemental sulfur and rejected atom-only and polysulfur-only labels. Later LLM-authored history explains the manual method. It records powder descriptions and transcription variants as source-scoped additions with separate publication review. |
| prior | reports/yaml_record_review/Sulfur.md; Earlier owner review, Identity and Evidence. | partial | The earlier review supports the material and retained names as names of the MIM subject. It predates the complete November candidate and its five additional spellings. |
| chebi-nodes | https://www.ebi.ac.uk/chebi/CHEBI:33403; Original KGM ChEBI input 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71, physical chebi_nodes.tsv entries CHEBI:33403, CHEBI:17909 and CHEBI:26833. | supports | Elemental sulfur has the alternate elemental sulphur. The sulfur atom has Schwefel, azufre, soufre and theion. Polysulfur has Sulfur, precipitated. The unqualified sulfur and sulphur spellings are shared with the competing entries. |
| chebi-edges | https://www.ebi.ac.uk/chebi/CHEBI:17909; Original KGM chebi_edges.tsv, outgoing subclass relations for CHEBI:17909, CHEBI:26833 and CHEBI:33403. | supports | Polysulfur, CHEBI:17909, is a direct subclass of elemental sulfur. CHEBI:26833 is the distinct atom and has different direct parents. Material data here give no basis for requiring a polymer or individual atom. |
| generator | https://github.com/CultureBotAI/culturebotai-claw/blob/7da4dd7b33ef99e912a7133432141c8514d46636/scripts/build_mim_ingredient_sssom.py; _row_from_yaml, Rule D, _mapping_date and _join_sources. | supports | Manual curation produces the appropriate matching method and the fixed grade 0.9. Identity with the owner's own external identifier supplies the exact predicate. The date records the latest valid history date. The stable_id_adoption event is provenance for the owner. |
| kg | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/0a2740cb0490e9f0d958ec2e6b2516f4bd39bc8f/scripts/mim_conservative_refresh.py; add_reviewed_exact and _fresh_rows, exact MIM xref and lookup name handling. | supports | The consumer adds other tokens to lexical lookup. It uses LexicalMatching on name keys, closeMatch for nonpreferred keys and exactMatch for the preferred key. The separately typed exact xref keeps the reported owner method under this reviewed KG implementation. |

## Limits And Additional Notes

- This assessment covers an independently regenerated historical row using an owner byte-identical to the current owner. The complete December input differs from the November source population.
- The lexical interpretation follows the identified KG consumer code and the frozen ontology. I did not execute a new lookup simulation or collect new source samples for this assessment.
- The review confers no occurrence-level approvals, release authorization, measured physical form or CAS assignment.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T154952Z-elemental-sulfur-complete-row
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent assessment of the regenerated elemental sulfur assertion
started_at: '2026-12-09T15:39:00Z'
finished_at: '2026-12-09T15:49:52Z'
reviewer:
  identity: Codex independent reviewer, pytest_release task
  kind: agent
  independence: independent
  independence_basis: I inspected the candidate row, owner, ontology and consumer
    independently of the authors of the frozen comparison and source curation. My
    earlier work verified historical candidate replay. It did not decide sulfur mapping
    or alias scope.
skill: lbnl-mech-record-review
completion: completed
verdict: needs_curation
scientific_review: true
native_verdict: WITHHOLD the complete regenerated row cc3f43bbdefd706dc13ca790099f7bc907767cec20dbcefab65216a00a4ceaa0
  for unqualified reuse of its lexical payload. I support the exact MIM:0002427 to
  CHEBI:33403 material identity and the ManualMappingCuration method. The December
  decision at position 2719 remains WITHHOLD.
summary: The native generator corrects the stated discovery method and faithfully
  carries source-specific names. The same ontology places several names on narrower
  or chemically distinct entities. KG-Microbe imports this list into general lexical
  lookup. Unrestricted name resolution needs a separate scope decision.
source:
  git_revision: cd567a48e760d0755ce4680f75dcf8e02a97e9e6
  state: working_tree
  inputs:
  - path: reports/successor_sssom_20261208/newly-held-native-comparison.json
    sha256: 9b57cebd59d41d56ceee2585947256535edcd484bd02cb838bf296c032cf67aa
    role: target
  - path: data/ingredients/mapped/Sulfur.yaml
    sha256: 3aa820229763c69b9c7db0229bbfcd150f2dd4c28372ca1e894d1e484eef7ddc
    role: context
  - path: reports/yaml_record_review/Sulfur.md
    sha256: 095b1cf43d0a839dfa7499ef701c18c7642da1ab1a7c3b82f8215c0ea895dcd1
    role: context
scope:
  description: All thirteen fields of the November generated row for the stable sulfur
    ingredient, including the sixteen alternate names and their downstream interpretation.
  selection: Historical row 3056 for the owner and exact pair at December held position
    2719.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - sulfur-3056
  exclusions:
  - target: MediaDive source 80 and other original source occurrences
    reason: Chemical mapping of this MIM owner provides no coordinate-specific evidence
      for any of the 123 open positions.
  - target: Specific allotrope, grade, preparation and lot
    reason: These physical characteristics are unstated in the owner-level identity.
targets:
- target_id: sulfur-3056
  kind: snapshot_row
  path: reports/successor_sssom_20261208/newly-held-native-comparison.json
  selector: rows[source_position=2719].historical_rows_for_subject[historical_position=3056].row
  label: Complete independently regenerated elemental sulfur row
  semantic_digest:
    algorithm: sha256
    description: Sorted-key compact UTF-8 JSON of the complete thirteen-field historical
      row.
    sha256: cc3f43bbdefd706dc13ca790099f7bc907767cec20dbcefab65216a00a4ceaa0
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Sulfur.yaml
    role: Stable owner and curation record
checks:
- check_id: full-row
  name: Compare the physical regenerated row and the held assertion
  required: true
  status: passed
  target_ids:
  - sulfur-3056
  evidence_ids:
  - packet
  - native
  - owner
  summary: I read the complete historical TSV row and the physical withheld row. The
    identifiers, labels, source ontology and exact predicate agree. Six fields change.
    The method, source, date, confidence, comment and alternate names must all be
    evaluated.
- check_id: method
  name: Trace method, predicate, score and date through the native producer
  required: true
  status: passed
  target_ids:
  - sulfur-3056
  evidence_ids:
  - owner
  - generator
  - native
  summary: Source adjudication identifies weighable elemental sulfur. The producer
    uses manual mapping and 0.9 for this quality. Rule D restores the exact predicate
    for the owner's own identifier. The date follows the history and the last curator
    contributes to its source metadata. Validation method and comment are empty on
    fresh output.
- check_id: generic-lookup
  name: Check whether alternate names distinguish the released material in unqualified
    lookup
  required: true
  status: failed
  target_ids:
  - sulfur-3056
  evidence_ids:
  - chebi-nodes
  - chebi-edges
  - owner
  - prior
  - kg
  summary: Four translated bare names reappear on the atom. Sulfur, precipitated appears
    on the polysulfur child. Sulphur also occurs on both competing records after case
    normalization. These ambiguities persist when the contextual labels become ordinary
    lookup terms.
evidence:
- evidence_id: packet
  accessed_at: '2026-12-09T15:49:52Z'
  kind: record_content
  reference: reports/successor_sssom_20261208/newly-held-native-comparison.json
  locator: Source position 2719 and historical position 3056.
  snapshot_sha256: 9b57cebd59d41d56ceee2585947256535edcd484bd02cb838bf296c032cf67aa
  support: supports
  summary: Held row 5096d1b75e3c5bcc6567e1f4c48ec971bbe0166e8e821b223f48e4ae900dab89
    has lexical justification, 0.99 and eleven aliases. The singly matched regenerated
    assertion carries manual justification, 0.9 and sixteen aliases.
- evidence_id: native
  accessed_at: '2026-12-09T15:49:52Z'
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1868
  locator: Physical historical-generated/candidate.sssom.tsv line 3097. Historical
    independent replay manifest 86754be99eaf3b0d6f2f74c4e1720c842a8a2d6bbad631fb7b5c0bde057ce0e6.
  snapshot_sha256: a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670
  support: supports
  summary: The historical diagnostic TSV contains the asserted manual row dated 2026-11-10
    against the same owner bytes. It carries both MIM curator evidence and KG provenance.
- evidence_id: owner
  accessed_at: '2026-12-09T15:49:52Z'
  kind: record_content
  reference: data/ingredients/mapped/Sulfur.yaml
  locator: ontology_mapping, identifier, synonyms, curation_history and later stable
    ID adoption.
  snapshot_sha256: 3aa820229763c69b9c7db0229bbfcd150f2dd4c28372ca1e894d1e484eef7ddc
  support: supports
  summary: The independently recorded correction under issue 368 chose bulk elemental
    sulfur and rejected atom-only and polysulfur-only labels. Later LLM-authored history
    explains the manual method. It records powder descriptions and transcription variants
    as source-scoped additions with separate publication review.
- evidence_id: prior
  accessed_at: '2026-12-09T15:49:52Z'
  kind: prior_review
  reference: reports/yaml_record_review/Sulfur.md
  locator: Earlier owner review, Identity and Evidence.
  snapshot_sha256: 095b1cf43d0a839dfa7499ef701c18c7642da1ab1a7c3b82f8215c0ea895dcd1
  support: partial
  summary: The earlier review supports the material and retained names as names of
    the MIM subject. It predates the complete November candidate and its five additional
    spellings.
- evidence_id: chebi-nodes
  accessed_at: '2026-12-09T15:49:52Z'
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:33403
  locator: Original KGM ChEBI input 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71,
    physical chebi_nodes.tsv entries CHEBI:33403, CHEBI:17909 and CHEBI:26833.
  snapshot_sha256: 02024ca0a29cafaac16b43a06a786edd0368a8a646b75ab1002b6239c1219f60
  support: supports
  summary: Elemental sulfur has the alternate elemental sulphur. The sulfur atom has
    Schwefel, azufre, soufre and theion. Polysulfur has Sulfur, precipitated. The
    unqualified sulfur and sulphur spellings are shared with the competing entries.
- evidence_id: chebi-edges
  accessed_at: '2026-12-09T15:49:52Z'
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:17909
  locator: Original KGM chebi_edges.tsv, outgoing subclass relations for CHEBI:17909,
    CHEBI:26833 and CHEBI:33403.
  snapshot_sha256: 9a74dd1a3d92a5f82fd7361c58d1ba971abde1f8ebb5c8f2ed0c77990544e1e1
  support: supports
  summary: Polysulfur, CHEBI:17909, is a direct subclass of elemental sulfur. CHEBI:26833
    is the distinct atom and has different direct parents. Material data here give
    no basis for requiring a polymer or individual atom.
- evidence_id: generator
  accessed_at: '2026-12-09T15:49:52Z'
  kind: record_content
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/7da4dd7b33ef99e912a7133432141c8514d46636/scripts/build_mim_ingredient_sssom.py
  locator: _row_from_yaml, Rule D, _mapping_date and _join_sources.
  snapshot_sha256: 5ffb658e85089d90fe5108385e755b1722a6a4b23d85266ed7193795bfa545c0
  support: supports
  summary: Manual curation produces the appropriate matching method and the fixed
    grade 0.9. Identity with the owner's own external identifier supplies the exact
    predicate. The date records the latest valid history date. The stable_id_adoption
    event is provenance for the owner.
- evidence_id: kg
  accessed_at: '2026-12-09T15:49:52Z'
  kind: record_content
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/0a2740cb0490e9f0d958ec2e6b2516f4bd39bc8f/scripts/mim_conservative_refresh.py
  locator: add_reviewed_exact and _fresh_rows, exact MIM xref and lookup name handling.
  snapshot_sha256: ddd4955150035eb5b940d004627f60218a9e452f0686c9114e2ea0a5a1d7d798
  support: supports
  summary: The consumer adds other tokens to lexical lookup. It uses LexicalMatching
    on name keys, closeMatch for nonpreferred keys and exactMatch for the preferred
    key. The separately typed exact xref keeps the reported owner method under this
    reviewed KG implementation.
assessments:
- assessment_id: material
  area: identity
  topic: Curated external identifier and predicate
  outcome: supported
  target_ids:
  - sulfur-3056
  evidence_ids:
  - owner
  - prior
  - chebi-nodes
  - chebi-edges
  - generator
  summary: MIM:0002427 represents the bulk material and its exact match to elemental
    sulfur is scientifically defensible. The original provider endpoints and specific
    allotropes require independent evidence.
- assessment_id: producer
  area: provenance
  topic: Source, method, date, score, comment and validation state
  outcome: supported
  target_ids:
  - sulfur-3056
  evidence_ids:
  - native
  - generator
  - packet
  - owner
  summary: The regenerated manual method truthfully describes the earlier explicit
    adjudication. The 0.9 grade is an algorithmic output without a row-specific probability
    calibration. Changing only the older lexical method would fail to reproduce the
    source list, date, score, alternate names and blank comment. The validation field
    is blank on both.
- assessment_id: lookup
  area: nomenclature
  topic: Sixteen lexical alternatives in material and general lookup contexts
  outcome: concern
  target_ids:
  - sulfur-3056
  evidence_ids:
  - packet
  - owner
  - prior
  - chebi-nodes
  - chebi-edges
  - kg
  summary: Sources attest the added strings Sulfur (powdered), So(Sulfur Powder),
    Ground sulfur powder, Elemental sulfer and powdered sulfur. One is stored as an
    exact synonym and four as raw text. Spelling errors and physical descriptions
    can identify the ingredient within their original context. Six inherited alternate
    strings also name competing ontology records, and the bare preferred term is ambiguous.
    The nonpreferred KG lookup assertions are lexical close matches. No CAS or owner-rejected
    term appears in this regenerated list.
findings:
- finding_id: lexical-scope
  issue_key: sulfur-material-lexical-scope-2719
  category: nomenclature
  severity: major
  status: open
  certainty: confirmed
  title: The symmetric material row carries shared lookup labels without source context
  description: The prior source review and the ontology support their respective meanings.
    The general lookup cannot tell whether sulfur denotes the bulk material, the atom,
    or a narrower polysulfur entity when only a shared name is available.
  target_ids:
  - sulfur-3056
  field_paths:
  - other
  - subject_label
  evidence_ids:
  - packet
  - prior
  - chebi-nodes
  - chebi-edges
  - kg
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Sulfur.yaml
    role: Native owner for contextual lexical and material identity scope
actions:
- action_id: resolve-lookup
  description: Retain the source-attested spellings on the owner. Review an explicit
    context or ambiguity policy for names imported into general lookup, or restrict
    the released lexical list. Regenerate and review the complete current row and
    read back the consumer.
  finding_ids:
  - lexical-scope
  target_ids:
  - sulfur-3056
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Sulfur.yaml
    role: Maintained owner and its mapping provenance
  acceptance_checks:
  - The exact owner mapping and manual origin remain verifiable on the full current
    candidate.
  - The producer and lookup consumer demonstrate that shared names preserve the distinctions
    between elemental sulfur, the atom and polysulfur.
  - A source-role decision, if selected later, independently identifies its original
    coordinate and material.
limitations:
- This assessment covers an independently regenerated historical row using an owner
  byte-identical to the current owner. The complete December input differs from the
  November source population.
- The lexical interpretation follows the identified KG consumer code and the frozen
  ontology. I did not execute a new lookup simulation or collect new source samples
  for this assessment.
- The review confers no occurrence-level approvals, release authorization, measured
  physical form or CAS assignment.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/368
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1588
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1723
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1868
- https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2057
```
