# Chemical scope to retain in the Rifamycin and Xanthine mapping comments

- Review: 20261209T165043Z-rifamycin-xanthine-comment-scope
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T16:46:30Z
- Finished UTC: 2026-12-09T16:50:43Z
- Reviewer: Codex, independent MIM chemical mapping reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Both generated comments are empty. The Rifamycin row needs explicit family-level scope. The Xanthine row needs a distinction between the selected 9H ingredient representation and the information supplied by the generic name and shared CAS. The source-backed wording below is a recommendation for a future generated row.

## Scope And Provenance

Chemical qualifications appropriate to the two specific mapped ingredient concepts.

Selection: Canonical 2459 and 2961 and corresponding generated rows 2769 and 3334 in the saved native selection.
Coverage: full; 2 reviewed / 2 in the declared population.
Source: git_commit at Git base a61317dce40759b9964153eaca58290c3f9e73f9.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| rifamycin-comment | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json # MIM:0002202, canonical 2459, generated 2769 | snapshot_row | MIM:0002202 family identity comment |
| xanthine-comment | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json # MIM:0002647, canonical 2961, generated 3334 | snapshot_row | MIM:0002647 manually retained ingredient representation |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare current decisions, complete canonical rows and generated comments | passed | True | rifamycin-comment, xanthine-comment | Both current decisions are WITHHOLD. Both generated comments are empty, with ManualMappingCuration and confidence 0.9. The older proposed comments were accumulated from canonical history. |
| Distinguish a family from an individual member | passed | True | rifamycin-comment | CHEBI:26580 is rifamycins. The separate rifamycin SV concept CHEBI:29673 is its child and has CAS 6998-60-3. The generic owner provides no single member or single CAS. |
| Recheck the generic parent, two positional tautomers and their shared identifier | passed | True | xanthine-comment | The 9H and 7H entries both carry the name Xanthine and CAS 69-89-6 and are separate children of CHEBI:15318. The later MIM owner assessment explicitly retains the 9H representation by manual review. |

## Scientific And Domain Assessments

### Retain family scope in a future generated comment

identity: supported. Targets: rifamycin-comment.

Recommended wording for source curation: This record denotes the rifamycins family (CHEBI:26580). A particular member and a single CAS number are unspecified. Rifamycin SV is a separate member (CHEBI:29673). The recommendation excludes source-observation claims and does not reinstate the superseded NCIT:C29406 mapping.

### Qualify the selected tautomer representation

identity: supported. Targets: xanthine-comment.

Recommended wording for source curation: This ingredient record uses the 9H-xanthine representation (CHEBI:17712). CAS 69-89-6 and the name xanthine are shared with 7H-xanthine (CHEBI:48517). Unqualified xanthine is represented by the parent CHEBI:15318. The source name, CAS and standard InChI do not establish the tautomer supplied.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| selection | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json; all_subject_rows, original canonical positions 2459 and 2961, generation positions 2769 and 3334 | context_only | Authenticates all 13 original and generated fields and both previous publication proposals. |
| decisions | reports/successor_sssom_20261208/mapping-review.json; decisions at source_position 2459 and 2961 | context_only | The first hold concerns claims beyond family identity. The second concerns historical CAS-grounding language after a deliberate method correction. |
| rifamycin | data/ingredients/mapped/Rifamycin.yaml; ontology_mapping and its current CURATOR_JUDGMENT | supports | The active record selects the unspecified rifamycin family with manual curation. The SV record remains distinct. |
| xanthine | data/ingredients/mapped/Xanthine.yaml; Current ontology_mapping with method correction tracked in MIM issue 1258, following the representation decision in 760 | supports | The current record distinguishes CAS cross-reference history from deliberate selection of the 9H ingredient representation and preserves the generic concept for unqualified names. |
| source-review | reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md; Rifamycin and Xanthine scope rows, with the earlier Xanthine method corrected in owner history | context_only | The original scope review distinguishes the rifamycin family from the SV material and the xanthine parent from its 9H child. Its earlier wording about CAS is superseded by the Xanthine owner correction. |
| scoped-statements | reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json; chebi.db terms CHEBI:26580, CHEBI:29673, CHEBI:15318 and CHEBI:17712; selected statement hash b8e0a6eddb99cd7d39fe82d30de881de88024df780ffc1e14db9ac6ca27c22f7 | supports | The retained primary database statements establish the family and child relationship for SV and the child relationship of 9H-xanthine to generic xanthine. |
| primary-ontology | KG-Microbe data/raw/chebi.db; statements for CHEBI:26580, CHEBI:29673, CHEBI:15318, CHEBI:17712 and CHEBI:48517, inspecting rdfs:label, rdfs:subClassOf, oio:hasDbXref and xanthine synonym assertions | supports | Read-only lookup independently confirms the two explicit parent-child relations, the additional 7H-xanthine child, its shared name and CAS, and the individual SV CAS. |

## Limits And Additional Notes

- These are recommended chemical-scope statements. Neither proposed text occurs in the two historical generated comments. The selector cannot originate either new statement.
- The generic family and the 9H ingredient representation are the respective limits of the chemical assessment. It supplies no authority for specific source occurrences, for a family CAS, or for a globally resolving CAS, alias or typed identifier across xanthine tautomers.
- Keep both original negative decisions and complete prior wording in history. Any future candidate must originate through a maintained source and generator pathway and undergo fresh review of its complete row, including aliases, method and confidence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T165043Z-rifamycin-xanthine-comment-scope
repository: CultureBotAI/MediaIngredientMech
kind: batch
title: Chemical scope to retain in the Rifamycin and Xanthine mapping comments
started_at: '2026-12-09T16:46:30Z'
finished_at: '2026-12-09T16:50:43Z'
reviewer:
  identity: Codex, independent MIM chemical mapping reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author the chemical owners, historical row generation,
    retained comments, current mapping dispositions or comment selector. I reviewed
    the selector implementation separately for technical integrity. I independently
    queried the retained ChEBI database and compared the identified rows, both owners
    and their original curation evidence for this scientific assessment.
skill: LBNL Mech record review using the retained native chemical authorities and
  MIM record review contract
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The two chemical qualifications below have source support. Both canonical
  mapping rows remain WITHHOLD. This assessment supplies zero installation, full-row
  or release votes.
summary: Both generated comments are empty. The Rifamycin row needs explicit family-level
  scope. The Xanthine row needs a distinction between the selected 9H ingredient representation
  and the information supplied by the generic name and shared CAS. The source-backed
  wording below is a recommendation for a future generated row.
source:
  state: git_commit
  git_revision: a61317dce40759b9964153eaca58290c3f9e73f9
  inputs:
  - path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
    sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
    role: target
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: data/ingredients/mapped/Rifamycin.yaml
    sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
    role: context
  - path: data/ingredients/mapped/Xanthine.yaml
    sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
    sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
    sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
    role: context
scope:
  description: Chemical qualifications appropriate to the two specific mapped ingredient
    concepts.
  selection: Canonical 2459 and 2961 and corresponding generated rows 2769 and 3334
    in the saved native selection.
  coverage: full
  population_size: 2
  reviewed_target_ids:
  - rifamycin-comment
  - xanthine-comment
  exclusions:
  - target: Installation or release of a complete mapping row
    reason: A newly generated and selected full row with fresh assessments is required
      for each change.
  - target: Occurrence and biological assertions
    reason: Only the chemical identity and its wording were reviewed.
targets:
- target_id: rifamycin-comment
  kind: snapshot_row
  path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  label: MIM:0002202 family identity comment
  selector: MIM:0002202, canonical 2459, generated 2769
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Rifamycin.yaml
    role: Maintained family owner
- target_id: xanthine-comment
  kind: snapshot_row
  path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  label: MIM:0002647 manually retained ingredient representation
  selector: MIM:0002647, canonical 2961, generated 3334
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Xanthine.yaml
    role: Maintained ingredient owner
checks:
- check_id: rows
  name: Compare current decisions, complete canonical rows and generated comments
  status: passed
  required: true
  target_ids:
  - rifamycin-comment
  - xanthine-comment
  evidence_ids:
  - selection
  - decisions
  summary: Both current decisions are WITHHOLD. Both generated comments are empty,
    with ManualMappingCuration and confidence 0.9. The older proposed comments were
    accumulated from canonical history.
- check_id: family
  name: Distinguish a family from an individual member
  status: passed
  required: true
  target_ids:
  - rifamycin-comment
  evidence_ids:
  - rifamycin
  - source-review
  - scoped-statements
  - primary-ontology
  summary: CHEBI:26580 is rifamycins. The separate rifamycin SV concept CHEBI:29673
    is its child and has CAS 6998-60-3. The generic owner provides no single member
    or single CAS.
- check_id: tautomer
  name: Recheck the generic parent, two positional tautomers and their shared identifier
  status: passed
  required: true
  target_ids:
  - xanthine-comment
  evidence_ids:
  - xanthine
  - scoped-statements
  - primary-ontology
  summary: The 9H and 7H entries both carry the name Xanthine and CAS 69-89-6 and
    are separate children of CHEBI:15318. The later MIM owner assessment explicitly
    retains the 9H representation by manual review.
evidence:
- evidence_id: selection
  kind: record_content
  reference: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  snapshot_sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
  locator: all_subject_rows, original canonical positions 2459 and 2961, generation
    positions 2769 and 3334
  accessed_at: '2026-12-09T16:47:00Z'
  support: context_only
  summary: Authenticates all 13 original and generated fields and both previous publication
    proposals.
- evidence_id: decisions
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  locator: decisions at source_position 2459 and 2961
  accessed_at: '2026-12-09T16:50:25Z'
  support: context_only
  summary: The first hold concerns claims beyond family identity. The second concerns
    historical CAS-grounding language after a deliberate method correction.
- evidence_id: rifamycin
  kind: record_content
  reference: data/ingredients/mapped/Rifamycin.yaml
  snapshot_sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
  locator: ontology_mapping and its current CURATOR_JUDGMENT
  accessed_at: '2026-12-09T16:47:20Z'
  support: supports
  summary: The active record selects the unspecified rifamycin family with manual
    curation. The SV record remains distinct.
- evidence_id: xanthine
  kind: record_content
  reference: data/ingredients/mapped/Xanthine.yaml
  snapshot_sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
  locator: Current ontology_mapping with method correction tracked in MIM issue 1258,
    following the representation decision in 760
  accessed_at: '2026-12-09T16:47:20Z'
  support: supports
  summary: The current record distinguishes CAS cross-reference history from deliberate
    selection of the 9H ingredient representation and preserves the generic concept
    for unqualified names.
- evidence_id: source-review
  kind: prior_review
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
  snapshot_sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
  locator: Rifamycin and Xanthine scope rows, with the earlier Xanthine method corrected
    in owner history
  accessed_at: '2026-12-09T16:47:30Z'
  support: context_only
  summary: The original scope review distinguishes the rifamycin family from the SV
    material and the xanthine parent from its 9H child. Its earlier wording about
    CAS is superseded by the Xanthine owner correction.
- evidence_id: scoped-statements
  kind: database
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
  snapshot_sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
  locator: chebi.db terms CHEBI:26580, CHEBI:29673, CHEBI:15318 and CHEBI:17712; selected
    statement hash b8e0a6eddb99cd7d39fe82d30de881de88024df780ffc1e14db9ac6ca27c22f7
  accessed_at: '2026-12-09T16:48:10Z'
  support: supports
  summary: The retained primary database statements establish the family and child
    relationship for SV and the child relationship of 9H-xanthine to generic xanthine.
- evidence_id: primary-ontology
  kind: database
  reference: KG-Microbe data/raw/chebi.db
  snapshot_sha256: 081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7
  locator: statements for CHEBI:26580, CHEBI:29673, CHEBI:15318, CHEBI:17712 and CHEBI:48517,
    inspecting rdfs:label, rdfs:subClassOf, oio:hasDbXref and xanthine synonym assertions
  accessed_at: '2026-12-09T16:48:44Z'
  support: supports
  summary: Read-only lookup independently confirms the two explicit parent-child relations,
    the additional 7H-xanthine child, its shared name and CAS, and the individual
    SV CAS.
assessments:
- assessment_id: rifamycin-chemical-scope
  area: identity
  topic: Retain family scope in a future generated comment
  outcome: supported
  target_ids:
  - rifamycin-comment
  evidence_ids:
  - selection
  - decisions
  - rifamycin
  - source-review
  - scoped-statements
  - primary-ontology
  summary: 'Recommended wording for source curation: This record denotes the rifamycins
    family (CHEBI:26580). A particular member and a single CAS number are unspecified.
    Rifamycin SV is a separate member (CHEBI:29673). The recommendation excludes source-observation
    claims and does not reinstate the superseded NCIT:C29406 mapping.'
  dimensions:
  - name: canonical_preimage_sha256
    value: 89f3855653136871b8c583c5eddcfd50b7fbbec9dd857da5b760640d96fc0905
    definition: Complete original withheld row 2459
    evidence_ids:
    - selection
    - decisions
  - name: generated_sha256
    value: d744a88fcbf09463eb4bc4f7c085051cd7760e1dff5287dc6f3ce94216d6ac36
    definition: Complete generated row 2769 with empty comment
    evidence_ids:
    - selection
  - name: previous_proposal_sha256
    value: 6883f520aabafdcc24e30e2f746520e66b1c9e14393f59dda3ce3d5a1d945c7b
    definition: Previous complete proposal with retained historical wording
    evidence_ids:
    - selection
- assessment_id: xanthine-chemical-scope
  area: identity
  topic: Qualify the selected tautomer representation
  outcome: supported
  target_ids:
  - xanthine-comment
  evidence_ids:
  - selection
  - decisions
  - xanthine
  - scoped-statements
  - primary-ontology
  summary: 'Recommended wording for source curation: This ingredient record uses the
    9H-xanthine representation (CHEBI:17712). CAS 69-89-6 and the name xanthine are
    shared with 7H-xanthine (CHEBI:48517). Unqualified xanthine is represented by
    the parent CHEBI:15318. The source name, CAS and standard InChI do not establish
    the tautomer supplied.'
  dimensions:
  - name: canonical_preimage_sha256
    value: f411fced45a95702d0d844dc45bb02f766f03284054d634acaf3e1c2ffa71b9e
    definition: Complete original withheld row 2961
    evidence_ids:
    - selection
    - decisions
  - name: generated_sha256
    value: 9dc9e9af9f7bcc9069adcbcb5893f6b591de972df39cd34fb03975b5b27816b6
    definition: Complete generated row 3334 with empty comment
    evidence_ids:
    - selection
  - name: previous_proposal_sha256
    value: c86db5d9c42cca2d0776e965c04320c1dabe73a29ea8371f85c1e96f1389e5b9
    definition: Previous complete proposal with retained historical wording
    evidence_ids:
    - selection
findings: []
actions: []
limitations:
- These are recommended chemical-scope statements. Neither proposed text occurs in
  the two historical generated comments. The selector cannot originate either new
  statement.
- The generic family and the 9H ingredient representation are the respective limits
  of the chemical assessment. It supplies no authority for specific source occurrences,
  for a family CAS, or for a globally resolving CAS, alias or typed identifier across
  xanthine tautomers.
- Keep both original negative decisions and complete prior wording in history. Any
  future candidate must originate through a maintained source and generator pathway
  and undergo fresh review of its complete row, including aliases, method and confidence.
```
