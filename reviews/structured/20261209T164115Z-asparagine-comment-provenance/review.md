# L-asparagine monohydrate registry comments on two diagnostic rows

- Review: 20261209T164115Z-asparagine-comment-provenance
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T16:36:53Z
- Finished UTC: 2026-12-09T16:41:15Z
- Reviewer: Codex, independent MIM material and mapping reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The two old comments call NCIT:C87433 a broader parent. The current owner and original NCIt concept identify the precise L monohydrate. The old local-identifier comment also calls the KG-Microbe object primary. It was present in a historical KG-Microbe import, but the maintained owner selects NCIT:C87433. Each newer comment accurately describes preservation of a pre-existing object during generation. The assessment is confined to that provenance field.

## Scope And Provenance

Comment wording for the CAS and KG-local exact-match diagnostics for MIM:0001410.

Selection: Canonical positions 1570 and 1571 in the bound 17-case selection. Both sibling NCIt rows were examined to delineate the change.
Coverage: full; 2 reviewed / 2 in the declared population.
Source: git_commit at Git base a61317dce40759b9964153eaca58290c3f9e73f9.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| cas-comment | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json # all_subject_rows, MIM:0001410, canonical 1570, generated 1771 | snapshot_row | CAS 5794-13-8 preservation comment |
| kg-comment | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json # all_subject_rows, MIM:0001410, canonical 1571, generated 1772 | snapshot_row | KG-Microbe local-object preservation comment |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| L stereochemistry and the monohydrate form | passed | True | cas-comment, kg-comment | The original NCI concept record and the native CAS lookup identify the L monohydrate. Its non-isomeric SMILES alone cannot establish stereochemistry. |
| Four original, proposed or removed rows | passed | True | cas-comment, kg-comment | I checked complete row fields and SHA-256 values for both diagnostics and both NCIt siblings. Each proposed edit changes only the comment relative to the prior publication proposal, preserving the unioned source field. |
| Historical KG-Microbe object and current source of authority | passed | True | kg-comment | The historical unified row imports the local object from a MIM-reviewed product. The current owner selects NCIT:C87433 and its legacy identifiers omit the local object. |

## Scientific And Domain Assessments

### Comment on retained CAS registry object

provenance: supported. Targets: cas-comment.

The CAS number matches independently documented chemical identity. Retention of that registry object under the stable MIM subject describes what generation did. The old comment incorrectly called the exact NCIt hydrate a parent. The row's method, confidence, predicate and release disposition receive no vote from this comment assessment.

### Comment on retained KG-Microbe local object

provenance: supported. Targets: kg-comment.

The local slug appears in the old mappings. The diagnostic comment may report that preservation. The obsolete broad-parent and local-primary phrases contradict the current owner. The available KG-Microbe assertion inherits MIM provenance and grants no new independent owner link or release vote.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| selection | reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json; all_subject_rows for MIM:0001410, original 1569–1571 and generation 1770–1772 | supports | Both registry comments were joined to superseded descriptions of the NCIt target. The prospective row retains the prior proposal's other fields, including its historical source citations. |
| owner | data/ingredients/mapped/L-Asparagine_Monohydrate.yaml; identifier, ontology_mapping, chemical_properties, legacy_identifiers and curation history | supports | NCIT:C87433 is primary. The owner preserves cas:5794-13-8 as a chemical property and old identifier. Its structured CAS lookup explicitly supersedes the former stem-substring parent interpretation. |
| evs | https://api-evsrest.nci.nih.gov/api/v1/concept/ncit/C87433; NCI Thesaurus 26.11e, C87433 official concept, NCI synonym, CAS_Registry and molecular formula | supports | The active concept carries the L-Asparagine Monohydrate synonym, CAS 5794-13-8 and C4H8N2O3.H2O. These discriminate the exact hydrate from a generic asparagine parent. |
| kg-input | KG-Microbe mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz in the original Claw generation closure; Original physical lines 591075 and 591371 for the MIM slug, reviewed-input manifest b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703 | context_only | Both historical KG-Microbe mappings derive from a reviewed MIM import. They establish prior object presence. Reimport of the same assertions provides no independent chemical evidence for the KG-local row. |
| decisions | reports/successor_sssom_20261208/mapping-review.json; Current candidate complete row dispositions at 1569, 1570 and 1571 | context_only | All three original canonical rows are withheld. The two registry-object comments cannot authorize active mappings. The broad NCIt row and generated exact NCIt replacement remain separate decisions. |

## Limits And Additional Notes

- Canonical row 1569, SHA-256 4905ff15b8fcacb51823c3868e38daae013d92afdb9fe985e01cc9f8693c22d7, asserted an NCIt broad match and is absent from the generated rows. Its release hold still applies.
- Generated row 1770, SHA-256 de58eaf82a7ccee313a7d4dd964dde464e555fdefd2f03226a68d80d6be75f3e, newly asserts the NCIt exact match. It has no canonical preimage and needs independent full-row review.
- This assessment supplies zero full-row or release votes. The historical method, confidence, date and source fields carry their original provenance.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T164115Z-asparagine-comment-provenance
repository: CultureBotAI/MediaIngredientMech
kind: batch
title: L-asparagine monohydrate registry comments on two diagnostic rows
started_at: '2026-12-09T16:36:53Z'
finished_at: '2026-12-09T16:41:15Z'
reviewer:
  identity: Codex, independent MIM material and mapping reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author the 17-case selection, the MIM owner or the
    proposed selector change. I reviewed the complete original and generated sibling
    rows, the maintained owner, the original NCI EVS concept, and the historical KG-Microbe
    mapping input.
skill: lbnl-mech-record-review, native owner and original nomenclature authority
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Retaining the generated preservation comment on each diagnostic row
  is supported. Both current release holds apply.
summary: The two old comments call NCIT:C87433 a broader parent. The current owner
  and original NCIt concept identify the precise L monohydrate. The old local-identifier
  comment also calls the KG-Microbe object primary. It was present in a historical
  KG-Microbe import, but the maintained owner selects NCIT:C87433. Each newer comment
  accurately describes preservation of a pre-existing object during generation. The
  assessment is confined to that provenance field.
source:
  state: git_commit
  git_revision: a61317dce40759b9964153eaca58290c3f9e73f9
  inputs:
  - path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
    sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
    role: target
  - path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    sha256: 82f9cbcd49b0c111ef6c9dc9a156bdb80e5ea9dc14228e85cf883439e0e3d388
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
scope:
  description: Comment wording for the CAS and KG-local exact-match diagnostics for
    MIM:0001410.
  selection: Canonical positions 1570 and 1571 in the bound 17-case selection. Both
    sibling NCIt rows were examined to delineate the change.
  coverage: full
  population_size: 2
  reviewed_target_ids:
  - cas-comment
  - kg-comment
  exclusions:
  - target: Current row acceptance and full publication
    reason: The existing WITHHOLD decisions and ordinary publication review govern
      all active assertions.
  - target: Removed and new NCIt rows
    reason: Each has a distinct predicate and its own disposition or review requirement.
targets:
- target_id: cas-comment
  path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  kind: snapshot_row
  label: CAS 5794-13-8 preservation comment
  selector: all_subject_rows, MIM:0001410, canonical 1570, generated 1771
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    role: Maintained material owner
- target_id: kg-comment
  path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  kind: snapshot_row
  label: KG-Microbe local-object preservation comment
  selector: all_subject_rows, MIM:0001410, canonical 1571, generated 1772
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    role: Maintained material owner
checks:
- check_id: chemical-material
  name: L stereochemistry and the monohydrate form
  status: passed
  required: true
  target_ids:
  - cas-comment
  - kg-comment
  evidence_ids:
  - owner
  - evs
  summary: The original NCI concept record and the native CAS lookup identify the
    L monohydrate. Its non-isomeric SMILES alone cannot establish stereochemistry.
- check_id: exact-siblings
  name: Four original, proposed or removed rows
  status: passed
  required: true
  target_ids:
  - cas-comment
  - kg-comment
  evidence_ids:
  - selection
  - decisions
  summary: I checked complete row fields and SHA-256 values for both diagnostics and
    both NCIt siblings. Each proposed edit changes only the comment relative to the
    prior publication proposal, preserving the unioned source field.
- check_id: local-scope
  name: Historical KG-Microbe object and current source of authority
  status: passed
  required: true
  target_ids:
  - kg-comment
  evidence_ids:
  - kg-input
  - owner
  summary: The historical unified row imports the local object from a MIM-reviewed
    product. The current owner selects NCIT:C87433 and its legacy identifiers omit
    the local object.
evidence:
- evidence_id: selection
  kind: record_content
  reference: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
  locator: all_subject_rows for MIM:0001410, original 1569–1571 and generation 1770–1772
  snapshot_sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
  accessed_at: '2026-12-09T16:40:00Z'
  support: supports
  summary: Both registry comments were joined to superseded descriptions of the NCIt
    target. The prospective row retains the prior proposal's other fields, including
    its historical source citations.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
  locator: identifier, ontology_mapping, chemical_properties, legacy_identifiers and
    curation history
  snapshot_sha256: 82f9cbcd49b0c111ef6c9dc9a156bdb80e5ea9dc14228e85cf883439e0e3d388
  accessed_at: '2026-12-09T16:40:00Z'
  support: supports
  summary: NCIT:C87433 is primary. The owner preserves cas:5794-13-8 as a chemical
    property and old identifier. Its structured CAS lookup explicitly supersedes the
    former stem-substring parent interpretation.
- evidence_id: evs
  kind: authority
  reference: https://api-evsrest.nci.nih.gov/api/v1/concept/ncit/C87433
  locator: NCI Thesaurus 26.11e, C87433 official concept, NCI synonym, CAS_Registry
    and molecular formula
  snapshot_sha256: 7befcfcd48cd30dbae385a195da5f3d2b935bf859a7e9a47dbdf407d46a31261
  accessed_at: '2026-12-09T16:36:53Z'
  support: supports
  summary: The active concept carries the L-Asparagine Monohydrate synonym, CAS 5794-13-8
    and C4H8N2O3.H2O. These discriminate the exact hydrate from a generic asparagine
    parent.
- evidence_id: kg-input
  kind: record_content
  reference: KG-Microbe mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz in
    the original Claw generation closure
  locator: Original physical lines 591075 and 591371 for the MIM slug, reviewed-input
    manifest b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703
  snapshot_sha256: f1314a41ede9b143c595399ada5178e52306364e69b467810cf71e7cdc4be23d
  accessed_at: '2026-12-09T16:37:44Z'
  support: context_only
  summary: Both historical KG-Microbe mappings derive from a reviewed MIM import.
    They establish prior object presence. Reimport of the same assertions provides
    no independent chemical evidence for the KG-local row.
- evidence_id: decisions
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: Current candidate complete row dispositions at 1569, 1570 and 1571
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
  accessed_at: '2026-12-09T16:41:10Z'
  support: context_only
  summary: All three original canonical rows are withheld. The two registry-object
    comments cannot authorize active mappings. The broad NCIt row and generated exact
    NCIt replacement remain separate decisions.
assessments:
- assessment_id: cas-provenance
  area: provenance
  topic: Comment on retained CAS registry object
  outcome: supported
  target_ids:
  - cas-comment
  evidence_ids:
  - selection
  - owner
  - evs
  - kg-input
  - decisions
  summary: The CAS number matches independently documented chemical identity. Retention
    of that registry object under the stable MIM subject describes what generation
    did. The old comment incorrectly called the exact NCIt hydrate a parent. The row's
    method, confidence, predicate and release disposition receive no vote from this
    comment assessment.
  dimensions:
  - name: canonical_preimage_sha256
    value: f346b5b864d0260d2ede2fd7452d55e1fc559a2c4585e24edb4e92b06f08860d
    definition: Original full row 1570
    evidence_ids:
    - selection
  - name: generated_sha256
    value: 9cd37369ba4e352c1dea6c2a9330c4c848000956329d27a319152176c44c170f
    definition: Generated full row 1771
    evidence_ids:
    - selection
  - name: previous_proposal_sha256
    value: 29aefaff61d9d981fa09353876a0be3737a6a078571fc72d308c8af81f6d6f84
    definition: Full native proposal including joined historical comment
    evidence_ids:
    - selection
  - name: comment_only_proposal_sha256
    value: 09242d0197f80ff0a1f95a524c039a5c8ac438aeb78f83c46cdc26081db55a30
    definition: Same full proposal with only the generated comment
    evidence_ids:
    - selection
- assessment_id: kg-provenance
  area: provenance
  topic: Comment on retained KG-Microbe local object
  outcome: supported
  target_ids:
  - kg-comment
  evidence_ids:
  - selection
  - owner
  - kg-input
  - decisions
  summary: The local slug appears in the old mappings. The diagnostic comment may
    report that preservation. The obsolete broad-parent and local-primary phrases
    contradict the current owner. The available KG-Microbe assertion inherits MIM
    provenance and grants no new independent owner link or release vote.
  dimensions:
  - name: canonical_preimage_sha256
    value: 343ca3013b5a3bd866b1db113569e94da93ff9e2deacf2a8205baa3dfcdc23e2
    definition: Original full row 1571
    evidence_ids:
    - selection
  - name: generated_sha256
    value: 007b244a22dd030a7ffa27077a55f07aadb76ca7a316648470b8a2c01fb12439
    definition: Generated full row 1772
    evidence_ids:
    - selection
  - name: previous_proposal_sha256
    value: 3592f9cc7482a42f6ecae5677a3af15e4d5a832981aea1906d6692d5a9714ea7
    definition: Full native proposal including joined historical comment
    evidence_ids:
    - selection
  - name: comment_only_proposal_sha256
    value: b949409ddd3302483366c104f688c2d954d04d0f6b575fe9afbd006b54dfb667
    definition: Same full proposal with only the generated comment
    evidence_ids:
    - selection
findings: []
actions: []
limitations:
- Canonical row 1569, SHA-256 4905ff15b8fcacb51823c3868e38daae013d92afdb9fe985e01cc9f8693c22d7,
  asserted an NCIt broad match and is absent from the generated rows. Its release
  hold still applies.
- Generated row 1770, SHA-256 de58eaf82a7ccee313a7d4dd964dde464e555fdefd2f03226a68d80d6be75f3e,
  newly asserts the NCIt exact match. It has no canonical preimage and needs independent
  full-row review.
- This assessment supplies zero full-row or release votes. The historical method,
  confidence, date and source fields carry their original provenance.
```
