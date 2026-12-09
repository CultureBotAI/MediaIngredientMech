# Independent review of the single-name nicotinic acid assertion

- Review: 20261209T134518Z-fresh-nicotinic-native-provenance
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T13:38:00Z
- Finished UTC: 2026-12-09T13:45:18Z
- Reviewer: Codex independent scientific reviewer, build_checks task (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

The proposal fixes the alias and validation-stamp objection. ChEBI and the original MIM import support the lexical identity. The full proposed payload retains an earlier canonical mapping date and an incomplete source list for the current publication selector.

## Scope And Provenance

Thirteen candidate fields, neutral chemical identity, exported names, method, score and generation provenance.

Selection: Exactly proposed_for_fresh_review.row at position 2108.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| fresh-nicotinic-2108 | reports/successor_sssom_20261208/row-2108-scope.json # proposed_for_fresh_review.row at December canonical position 2108 | snapshot_row | Fresh single-systematic-name neutral nicotinic acid proposal |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Verify the permanent owner and distinct chemical forms | passed | True | fresh-nicotinic-2108 | Preferred name, chemical structure and typed alias agree with the neutral acid. |
| Evaluate the complete symmetric alias transport | passed | True | fresh-nicotinic-2108 | The subject label denotes the target. The only other name is the exact systematic alias. The proposal omits product names, the shared vitamin label, the conjugate base and the old validation stamp. |
| Check lexical method and numerical grade | passed | True | fresh-nicotinic-2108 | The source import and actual producer agree. 0.99 is a rule-assigned score, without an empirical calibration claim. |
| Compare both native projections and prospective publication provenance | failed | True | fresh-nicotinic-2108 | The proposed date and source list are inherited verbatim from the older canonical table. Neither complete native projection yields that date or source list for the same owner. |

## Scientific And Domain Assessments

### Chemical identity and primary relation

identity: supported. Targets: fresh-nicotinic-2108.

MIM:0001893 and CHEBI:15940 denote neutral nicotinic acid. Formula, structure and preferred label support skos:exactMatch.

### One systematic alias and cleared validation stamp

nomenclature: supported. Targets: fresh-nicotinic-2108.

Pyridine-3-carboxylic acid identifies the same neutral molecule. Transporting only that alternative and its acid-specific subject label addresses the prior alias concern for this row.

### Original lexical basis and producer grade

grounding: supported. Targets: fresh-nicotinic-2108.

LexicalMatching and the generator grade 0.99 reproduce for this direct primary-name match. Later CAS lookups and the imported literature label are historical context rather than independent calibrated scores.

### Whole proposed row for new build

provenance: concern. Targets: fresh-nicotinic-2108.

The full dbaa9a6e… assertion needs the native mapping date and current plus retained provenance. Assess the newly reconstructed 13 fields before admission.

## Findings

### stale-generated-provenance: Fresh alias proposal still carries the previous canonical date and source list

major / open / confirmed; issue key: nicotinic-primary-provenance-1863.

The August 27 occurrence-refresh attribution remains valid historical provenance. Both actual native projections produce November 10 and stable_id_adoption, with a different, captured list of KG sources. The publication selection combines original and current source tokens and starts from the new mapping date.

## Recommended Actions And Acceptance Checks

### reselect-current

Reconstruct the actual publication row, preserve retained source provenance, and review that payload with the limited alias and empty stamp.

- The selected row matches the current producer date and the publication selector's complete source list.
- Every transported name refers to the neutral acid.
- The exact revised payload receives a new assessment and is traceable through the ordinary writer.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| proposal | reports/successor_sssom_20261208/row-2108-scope.json; proposed_for_fresh_review.row and adjacent corrected_row | supports | The bounded proposal has one alias, an empty validation_method and its own 13-field digest. |
| owner | data/ingredients/mapped/Nicotinic_Acid.yaml; ontology_mapping, chemical_properties, synonyms and curation_history | supports | The original direct name import precedes the CAS annotations. CAS 59-67-6, the structural formula and neutral InChI agree with the named acid. A later identity adoption is dated 2026-11-10. |
| chebi | https://www.ebi.ac.uk/chebi/CHEBI:15940; Frozen ChEBI OBO Graphs release, CHEBI:15940, CHEBI:32544 and CHEBI:17154; exact IUPAC name and charge checked against the chemical record. | supports | The acid is neutral C6H5NO2 with InChIKey PVNIIMVLHYAWGP-UHFFFAOYSA-N. Pyridine-3-carboxylic acid is an exact IUPAC synonym. Nicotinate is the anion; nicotinamide has a different molecular formula and connectivity. |
| rules | MAPPING_SEMANTICS.md; Mapping quality and exact chemical identity | supports | EXACT_MATCH describes primary-label grounding. Later CAS annotation does not establish a CAS-driven original match. |
| generator | https://github.com/CultureBotAI/culturebotai-claw/blob/ce1892be1249f919d058dfba29c8c765ba10adda/scripts/build_mim_ingredient_sssom.py; _row_from_yaml, _join_sources, _last_curator and _mapping_date | supports | The exact-label code path assigns lexical matching and the fixed 0.99 grade; source and date come from current input and curation history. |
| archived | Retained native generation from MIM 7bcc5a5b and Claw 7070392f; Original candidate.sssom.tsv, exact subject and CHEBI:15940, with identical MIM owner bytes. | refutes | The ordinary historical native row has date 2026-11-10 and the stable_id_adoption curator token. |
| rehearsal | https://github.com/CultureBotAI/culturebotai-claw/blob/9eae332250296452beb082ac210dabe3231adea4/reports/mim_primary_method_generation_20261209/README.md; Physical 2,300-row enrolled candidate, same owner, primary CHEBI:15940. | refutes | The independently reproduced current primary repeats the later date and curator. Its KG source includes native_ontology:chebi and a manifest-qualified mapping token absent from the proposed row. |
| publication | https://github.com/CultureBotAI/MediaIngredientMech/blob/5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4/src/mediaingredientmech/curate/stable_sssom_publication.py; _selection, canonical carry-forward for a matched primary | supports | The publication selector starts with the generated candidate and unions retained historical source and comment tokens for an ordinary primary. |
| kg-readback | KG-Microbe source 0a2740cb0490e9f0d958ec2e6b2516f4bd39bc8f, scripts/mim_conservative_refresh.py; Physical hypothetical single-row minimal.tsv readback for the dbaa9a6e proposal | supports | The consumer emitted the acid name as an exact lexical record, the systematic synonym as a lexical closeMatch, and the sole typed exact MIM external assertion, with downstream confidence empty. The earlier product, vitamin, CAS and conjugate-base aliases were absent. |

## Limits And Additional Notes

- No source-occurrence, secondary mapping or release-admission decision was assessed.
- The score is the declared deterministic producer grade. The cited PubMed search and KG source tokens are retained source lineage; they do not calibrate it.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T134518Z-fresh-nicotinic-native-provenance
repository: CultureBotAI/MediaIngredientMech
title: Independent review of the single-name nicotinic acid assertion
kind: record
skill: lbnl-mech-record-review
started_at: '2026-12-09T13:38:00Z'
finished_at: '2026-12-09T13:45:18Z'
completion: completed
verdict: needs_curation
native_verdict: WITHHOLD dbaa9a6e… as a complete assertion for regeneration. The neutral
  ChEBI identity, single systematic alias, lexical method, policy score and cleared
  stamp are supported.
scientific_review: true
reviewer:
  kind: agent
  identity: Codex independent scientific reviewer, build_checks task
  independence: independent
  independence_basis: I did not author the nicotinic acid record, either alias proposal,
    or the earlier hold. I previously worked on a different owner in the scoped Claw
    rehearsal. I matched this row against both that physical rehearsal and a separately
    retained earlier native generation.
scope:
  selection: Exactly proposed_for_fresh_review.row at position 2108.
  description: Thirteen candidate fields, neutral chemical identity, exported names,
    method, score and generation provenance.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - fresh-nicotinic-2108
  exclusions:
  - target: The earlier position-2108 postimage, 121056e8…
    reason: Its scientific disposition belongs to its own review.
  - target: Secondary mappings, source ingredient occurrences, release selection and
      publication
    reason: This assessment addresses one defined primary assertion.
summary: The proposal fixes the alias and validation-stamp objection. ChEBI and the
  original MIM import support the lexical identity. The full proposed payload retains
  an earlier canonical mapping date and an incomplete source list for the current
  publication selector.
evidence:
- evidence_id: proposal
  kind: record_content
  reference: reports/successor_sssom_20261208/row-2108-scope.json
  locator: proposed_for_fresh_review.row and adjacent corrected_row
  snapshot_sha256: 3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030
  accessed_at: '2026-12-09T13:41:48Z'
  support: supports
  summary: The bounded proposal has one alias, an empty validation_method and its
    own 13-field digest.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Nicotinic_Acid.yaml
  locator: ontology_mapping, chemical_properties, synonyms and curation_history
  snapshot_sha256: 29541b91f17017d71a1f21da2b99be2bcdb5e2f5cb070eb0fadea419ae63ddfb
  accessed_at: '2026-12-09T13:41:48Z'
  support: supports
  summary: The original direct name import precedes the CAS annotations. CAS 59-67-6,
    the structural formula and neutral InChI agree with the named acid. A later identity
    adoption is dated 2026-11-10.
- evidence_id: chebi
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:15940
  locator: Frozen ChEBI OBO Graphs release, CHEBI:15940, CHEBI:32544 and CHEBI:17154;
    exact IUPAC name and charge checked against the chemical record.
  snapshot_sha256: 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71
  accessed_at: '2026-12-09T13:41:48Z'
  support: supports
  summary: The acid is neutral C6H5NO2 with InChIKey PVNIIMVLHYAWGP-UHFFFAOYSA-N.
    Pyridine-3-carboxylic acid is an exact IUPAC synonym. Nicotinate is the anion;
    nicotinamide has a different molecular formula and connectivity.
- evidence_id: rules
  kind: record_content
  reference: MAPPING_SEMANTICS.md
  locator: Mapping quality and exact chemical identity
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  accessed_at: '2026-12-09T13:41:48Z'
  support: supports
  summary: EXACT_MATCH describes primary-label grounding. Later CAS annotation does
    not establish a CAS-driven original match.
- evidence_id: generator
  kind: validation
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/ce1892be1249f919d058dfba29c8c765ba10adda/scripts/build_mim_ingredient_sssom.py
  locator: _row_from_yaml, _join_sources, _last_curator and _mapping_date
  snapshot_sha256: e5571d3bf5b29003324559dbe33abadc08978a6db8140a880ffa05f201b28462
  accessed_at: '2026-12-09T13:41:48Z'
  support: supports
  summary: The exact-label code path assigns lexical matching and the fixed 0.99 grade;
    source and date come from current input and curation history.
- evidence_id: archived
  kind: validation
  reference: Retained native generation from MIM 7bcc5a5b and Claw 7070392f
  locator: Original candidate.sssom.tsv, exact subject and CHEBI:15940, with identical
    MIM owner bytes.
  snapshot_sha256: a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670
  accessed_at: '2026-12-09T13:41:48Z'
  support: refutes
  summary: The ordinary historical native row has date 2026-11-10 and the stable_id_adoption
    curator token.
- evidence_id: rehearsal
  kind: validation
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/9eae332250296452beb082ac210dabe3231adea4/reports/mim_primary_method_generation_20261209/README.md
  locator: Physical 2,300-row enrolled candidate, same owner, primary CHEBI:15940.
  snapshot_sha256: c67e2215182841083ab16d42ca2ebd0fa71955da37e4537d29833fdc44ec7911
  accessed_at: '2026-12-09T13:41:48Z'
  support: refutes
  summary: The independently reproduced current primary repeats the later date and
    curator. Its KG source includes native_ontology:chebi and a manifest-qualified
    mapping token absent from the proposed row.
- evidence_id: publication
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4/src/mediaingredientmech/curate/stable_sssom_publication.py
  locator: _selection, canonical carry-forward for a matched primary
  snapshot_sha256: a4938446da4948d9e2bf2965d27a188f2d3350ae14571edbfc6ef4a0b726866f
  accessed_at: '2026-12-09T13:41:48Z'
  support: supports
  summary: The publication selector starts with the generated candidate and unions
    retained historical source and comment tokens for an ordinary primary.
- evidence_id: kg-readback
  kind: validation
  reference: KG-Microbe source 0a2740cb0490e9f0d958ec2e6b2516f4bd39bc8f, scripts/mim_conservative_refresh.py
  locator: Physical hypothetical single-row minimal.tsv readback for the dbaa9a6e
    proposal
  snapshot_sha256: cc5c9b15123a1471b23b483273a6f63b3a37fe72fd59c1de107b4dc871f51e37
  accessed_at: '2026-12-09T13:45:18Z'
  support: supports
  summary: The consumer emitted the acid name as an exact lexical record, the systematic
    synonym as a lexical closeMatch, and the sole typed exact MIM external assertion,
    with downstream confidence empty. The earlier product, vitamin, CAS and conjugate-base
    aliases were absent.
checks:
- check_id: identity
  name: Verify the permanent owner and distinct chemical forms
  status: passed
  required: true
  summary: Preferred name, chemical structure and typed alias agree with the neutral
    acid.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - owner
  - chebi
- check_id: aliases
  name: Evaluate the complete symmetric alias transport
  status: passed
  required: true
  summary: The subject label denotes the target. The only other name is the exact
    systematic alias. The proposal omits product names, the shared vitamin label,
    the conjugate base and the old validation stamp.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - proposal
  - chebi
  - kg-readback
- check_id: method
  name: Check lexical method and numerical grade
  status: passed
  required: true
  summary: The source import and actual producer agree. 0.99 is a rule-assigned score,
    without an empirical calibration claim.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - owner
  - rules
  - generator
- check_id: provenance
  name: Compare both native projections and prospective publication provenance
  status: failed
  required: true
  summary: The proposed date and source list are inherited verbatim from the older
    canonical table. Neither complete native projection yields that date or source
    list for the same owner.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - proposal
  - archived
  - rehearsal
  - publication
assessments:
- assessment_id: acid
  area: identity
  topic: Chemical identity and primary relation
  outcome: supported
  summary: MIM:0001893 and CHEBI:15940 denote neutral nicotinic acid. Formula, structure
    and preferred label support skos:exactMatch.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - chebi
  - owner
- assessment_id: alias
  area: nomenclature
  topic: One systematic alias and cleared validation stamp
  outcome: supported
  summary: Pyridine-3-carboxylic acid identifies the same neutral molecule. Transporting
    only that alternative and its acid-specific subject label addresses the prior
    alias concern for this row.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - chebi
  - proposal
  - kg-readback
- assessment_id: method
  area: grounding
  topic: Original lexical basis and producer grade
  outcome: supported
  summary: LexicalMatching and the generator grade 0.99 reproduce for this direct
    primary-name match. Later CAS lookups and the imported literature label are historical
    context rather than independent calibrated scores.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - owner
  - rules
  - generator
  - rehearsal
- assessment_id: disposition
  area: provenance
  topic: Whole proposed row for new build
  outcome: concern
  summary: The full dbaa9a6e… assertion needs the native mapping date and current
    plus retained provenance. Assess the newly reconstructed 13 fields before admission.
  target_ids:
  - fresh-nicotinic-2108
  evidence_ids:
  - archived
  - rehearsal
  - publication
  - proposal
findings:
- finding_id: stale-generated-provenance
  issue_key: nicotinic-primary-provenance-1863
  category: provenance
  severity: major
  status: open
  certainty: confirmed
  title: Fresh alias proposal still carries the previous canonical date and source
    list
  description: The August 27 occurrence-refresh attribution remains valid historical
    provenance. Both actual native projections produce November 10 and stable_id_adoption,
    with a different, captured list of KG sources. The publication selection combines
    original and current source tokens and starts from the new mapping date.
  target_ids:
  - fresh-nicotinic-2108
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained permanent ingredient owner
  field_paths:
  - proposed_for_fresh_review.row.mapping_date
  - proposed_for_fresh_review.row.source
  evidence_ids:
  - proposal
  - owner
  - generator
  - archived
  - rehearsal
  - publication
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1863
actions:
- action_id: reselect-current
  description: Reconstruct the actual publication row, preserve retained source provenance,
    and review that payload with the limited alias and empty stamp.
  target_ids:
  - fresh-nicotinic-2108
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained permanent ingredient owner
  finding_ids:
  - stale-generated-provenance
  acceptance_checks:
  - The selected row matches the current producer date and the publication selector's
    complete source list.
  - Every transported name refers to the neutral acid.
  - The exact revised payload receives a new assessment and is traceable through the
    ordinary writer.
limitations:
- No source-occurrence, secondary mapping or release-admission decision was assessed.
- The score is the declared deterministic producer grade. The cited PubMed search
  and KG source tokens are retained source lineage; they do not calibrate it.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1863
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1862
- https://www.ebi.ac.uk/chebi/CHEBI:15940
source:
  git_revision: 5c598ad8a6fe6b1ef53f05459aa9876fd28ea9c4
  state: git_commit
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
  - path: reports/successor_sssom_20261208/row-2108-scope.json
    sha256: 3db3221eb757efc941f0b0756ee88e32acab43599c644ba5d1bf0a677a129030
    role: target
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/review_nicotinic_acid_scope_1862.py
    sha256: 21946b9e50710a7f002d5178d155d9b344f22fce9f5f8221142dca3db001ee98
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
targets:
- target_id: fresh-nicotinic-2108
  kind: snapshot_row
  path: reports/successor_sssom_20261208/row-2108-scope.json
  selector: proposed_for_fresh_review.row at December canonical position 2108
  label: Fresh single-systematic-name neutral nicotinic acid proposal
  semantic_digest:
    algorithm: sha256
    description: Canonical UTF-8 JSON of all 13 SSSOM fields, sorted keys and compact
      separators
    sha256: dbaa9a6ea11af263d160482e6bf87626c0184061fc547ab2df4d2371eefee384
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Nicotinic_Acid.yaml
    role: Maintained permanent ingredient owner
```
