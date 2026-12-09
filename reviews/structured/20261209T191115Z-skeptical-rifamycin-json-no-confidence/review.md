# Independent skeptical review of the exact historical Rifamycin JSON proposal

- Review: 20261209T191115Z-skeptical-rifamycin-json-no-confidence
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T19:10:58Z
- Finished UTC: 2026-12-09T19:11:15Z
- Reviewer: Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

SUPPORT the exact 13-field historical row cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb and the chemical identity/provenance of owner data/ingredients/mapped/Rifamycin.yaml at 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b. The owner explicitly denotes the rifamycins family, matching CHEBI:26580 at the same scope. The comment preserves the distinction from rifamycin SV. Every source credit is traceable historical provenance, including a dependent MIM-to-KG-to-MIM credit. Manual method and the latest curation date are supported. Empty optional confidence asserts no numerical certainty. This observation authorizes no release, promotion, source identity binding, biological claim, or automatic review enrollment.

## Scope And Provenance

One exact historical chemical mapping and its maintained owner, limited to identity and metadata provenance.

Selection: User-selected candidate at commit 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b, subject MIM:0002202, predicate skos:exactMatch, object CHEBI:26580, and full canonical JSON row digest cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb. Both the generated candidate and its owner are assessed as two surfaces of one assertion.
Coverage: full; 2 reviewed / 2 in the declared population.
Source: git_commit at Git base 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| rifamycin-full-row | reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json # $.proposed_row; subject_id=MIM:0002202; predicate_id=skos:exactMatch; object_id=CHEBI:26580; full-row sha256=cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb | snapshot_row | Historical JSON proposal containing the complete 13-field Rifamycin row |
| rifamycin-owner | data/ingredients/mapped/Rifamycin.yaml # mim_id=MIM:0002202 | maintained | Rifamycin family owner at immutable revision 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Native exact input inspection | passed | True | rifamycin-full-row, rifamycin-owner | Captured the exact candidate, owner and context hashes at 661541ce before final judgment; historical Git checks will revalidate them on save. |
| Independent full-row and source trace | passed | True | rifamycin-full-row, rifamycin-owner | 13 fields, six source tokens, actual owner, original generator/input, both historical packages, raw chemical tokens and ontology relationship all verified. |
| Native strict owner validation | passed | True | rifamycin-owner | One owner validated, zero ERROR rows. |
| Direct ontology label and graph check | passed | True | rifamycin-full-row, rifamycin-owner | Inspected local ChEBI nodes/edge and authoritative live pages. Family and SV member remain distinct. |
| Whole-corpus release validation | not_applicable | False | rifamycin-full-row, rifamycin-owner | No corpus edits or release decision in this two-target historical audit. |

## Scientific And Domain Assessments

### Same-scope family identity and distinct SV member

identity: supported. Targets: rifamycin-full-row, rifamycin-owner.

The permanent registry binds MIM:0002202 to Rifamycin, and the individual owner equals its aggregate entry. Its explicit recorded scope is the rifamycins family, not an identified member. CHEBI:26580 has canonical label rifamycins and an incoming subclass edge from CHEBI:29673 rifamycin SV. The source token rifamycin is lexically ambiguous because it is also used for SV in chemical naming. Exact identity is justified here by the owner's explicit family definition and contextual curation, not by that string alone. No member CAS, molecular formula, charge or stereochemical identity is asserted for the family.

### Complete source field traced without treating inherited credits as independent science

provenance: supported. Targets: rifamycin-full-row, rifamycin-owner.

All six tokens reproduce the inspected historical producer and inputs. MIM:microbedecoder identifies the retained input source whose three selected chemical tokens are unqualified rifamycin. The chemical-scope-review path identifies the contextual family assignment. MIM:curator=codex_postadoption_source_proposal credits the latest recorded method-proposal actor. The independent metabolite dictionary token resolves to CHEBI:26580 rifamycin and separately CHEBI:29673 rifamycin sv at KG revision f10fb390. The manifest b02a9244 credit is the earlier MIM package imported into KG, verified from the original CI artifact. The native_ontology:chebi credit identifies ontology enrichment. The source-index code unions tokens by object ID, including its closeMatch name row. These tokens are accurate provenance credits, not six independent confirmations.

### Full row, manual method, date and intentionally absent numerical confidence

representation: supported. Targets: rifamycin-full-row, rifamycin-owner.

The JSON and TSV contain the same 13 string fields and reproduce the requested digest. Subject and object IDs, labels, exact predicate and ChEBI source match the actual owner and ontology. The manual justification reflects recorded contextual curation, not superseded lexical evidence. The date 2026-11-12 is the latest valid owner curation-history date, including the method proposal, and does not assert that the family mapping was first decided then. The two changes from the original generated row are the explicit chemical-scope comment and removal of its deterministic 0.9. The SSSOM confidence slot is optional. Its empty value is scientifically honest and introduces no substitute score. The empty other field assigns no CAS or extra alias; empty validation_method carries no inherited approval stamp. The literal source field remains intact.

The exact reviewed row is: {"comment": "This record denotes the rifamycins family (CHEBI:26580). A particular member and a single CAS number are unspecified. Rifamycin SV is a separate member (CHEBI:29673).", "confidence": "", "mapping_date": "2026-11-12", "mapping_justification": "semapv:ManualMappingCuration", "object_id": "CHEBI:26580", "object_label": "rifamycins", "object_source": "obo:chebi.owl", "other": "", "predicate_id": "skos:exactMatch", "source": "MIM:microbedecoder&#124;MIM:reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md&#124;MIM:curator=codex_postadoption_source_proposal&#124;kgm:independent:metabolite_json:metabolite_mapping.json&#124;kgm:mediaingredientmech_reviewed[manifest=b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703]&#124;kgm:native_ontology:chebi", "subject_id": "MIM:0002202", "subject_label": "Rifamycin", "validation_method": ""}

### Historical scientific support without new release or source-identity authority

scope: supported. Targets: rifamycin-full-row, rifamycin-owner.

The older b02a9244 package contains the family row under MIM:Rifamycin. Its payload agrees with the original numeric-subject SSSOM except for subject_id. The later supplied archive 1e535716 has a different manifest, 9948440d, and keeps the current owner row in its withheld file. Both facts are retained. This SUPPORT is a new independent scientific observation on the exact selected row, not adoption of either historical release status and not permission to promote.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| candidate | reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json; $.proposed_row; all 13 fields; SHA256 cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb | supports | All 13 fields inspected and matched to JSON. Full canonical row digest cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb |
| owner | data/ingredients/mapped/Rifamycin.yaml | supports | Full owner read. Explicit family scope, contextual curation, 2026-11-12 method proposal and permanent identity. Aggregate equality and active registry confirmed. |
| source-tokens | microbedecoder_database.zip#database.csv and reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json; database.csv sha256=0c6ff730a108720a5d6972400f2bccf2eca8621713b62736abdf5df0fb188c95; source IDs 16969, 13220, 166282 | supports | Raw archive scanned for exact semicolon-delimited rifamycin tokens in the two named source columns. All three source IDs and selected fields agree with the stored extraction. Chemical tokens remain unspecified by member or CAS. |
| ontology | KG-Microbe/data/transformed/ontologies/chebi_nodes.tsv and chebi_edges.tsv; CHEBI:26580; CHEBI:29673; CHEBI:29673 biolink:subclass_of CHEBI:26580 | supports | CHEBI:26580 is rifamycins. CHEBI:29673 is rifamycin SV, with an explicit subclass edge to CHEBI:26580. Only SV carries CAS 6998-60-3 in these selected nodes. Node SHA256 c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152; edge SHA256 9a74dd1a3d92a5f82fd7361c58d1ba971abde1f8ebb5c8f2ed0c77990544e1e1 |
| live-chebi | https://www.ebi.ac.uk/chebi/CHEBI:26580 and https://www.ebi.ac.uk/chebi/CHEBI:29673; Names and ontology relations only | supports | Authoritative pages independently opened. Family/member graph and labels agree. Bare rifamycin occurs as a name at both scopes, reinforcing that explicit owner scope matters. |
| semantics | MAPPING_SEMANTICS.md | supports | Sections 0 and 1 separate grounding method from exact predicate and require matched chemical scope. |
| producer | CultureBotAI/culturebotai-claw scripts/build_mim_ingredient_sssom.py and scripts/kgm_unified_mappings.py; _join_sources; _mapping_date; parent_row construction; load_kgm_entity_index | supports | Original source bytes checked against the generation manifest. Inspected source join, object-ID source union, latest valid date, manual-method choice, own-identifier exact predicate and blank validation-method construction. Main producer SHA256 5ffb658e85089d90fe5108385e755b1722a6a4b23d85266ed7193795bfa545c0; source index SHA256 bdcec27470bf7d9ce52ec969fa6cddd35eec966ac7bd9f30def86fa91c36db24; physical manifest SHA256 86754be99eaf3b0d6f2f74c4e1720c842a8a2d6bbad631fb7b5c0bde057ce0e6 |
| kg-input | KG f10fb3909ed32898a54176ca77e509a950d16b84 original unified SSSOM and metabolite_mapping.json | supports | Read all three original object CHEBI:26580 rows and reconstructed their union of source tokens. Git dictionary distinguishes rifamycin and rifamycin sv. Dictionary SHA256 8eba07ebf75c6b4019992df77c5a40842dbfe710d8e1e68b7ea7e838cd61bc10 |
| historical-package | https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/41900248437/artifacts/13355994910; ingredient_mappings.sssom.tsv subject_id=MIM:Rifamycin; full-row SHA256 f0f4f6ef74a10427e2c3aa8ed12e2d2b37f4c08d5e0236e9010631731a6803c0 | supports | Original CI manifest b02a9244 and all three file hashes independently checked against the immutable KG import pin. The supported legacy row MIM:Rifamycin maps the family and matches the original numeric-subject row in every other field. This is dependent historical feedback provenance. |
| paired-archive | mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz | supports | Later archive has manifest 9948440d and the selected owner's row only in withheld_mappings.sssom.tsv. Its row digest is 89f3855653136871b8c583c5eddcfd50b7fbbec9dd857da5b760640d96fc0905. This is distinct from the b02a9244 provenance package. |
| original-sssom | claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-mim/mappings/ingredient_mappings.sssom.tsv; subject_id=MIM:0002202 | supports | Physical original SSSOM verified against the generator manifest. The family row carries manual curation dated 2026-09-23, before the later method-proposal date. |
| confidence-schema | sssom_schema/schema/sssom_schema.yaml; slots.confidence | supports | Installed SSSOM schema describes confidence as a 0-to-1 confidence/probability score and does not require the slot. Candidate leaves it empty. |
| trace | reports/rifamycin_skeptic_20261209/trace.json | supports | Final independently implemented trace completed successfully and persisted the full row, artifact hashes, source credits and ontology witnesses. No prospective review was an input. |

## Limits And Additional Notes

- The assessment is restricted to chemical concept identity and metadata provenance. It does not reassess biological claims in historical comments or infer any property for every family member.
- The ontology graph files were independently inspected and hashed on M1. They are corroborating ontology evidence, not claimed to be hashed inputs of the original historical generator. Live ChEBI pages are current corroboration only.
- The label rifamycin alone is insufficient to distinguish family and SV. This support requires the unchanged explicit family scope of the hashed owner.
- The numeric 0.9 and earlier 0.99 values were not calibrated or endorsed. This decision applies only to the candidate whose confidence is empty.
- No human approval, source binding, scientific status promotion, review-ledger admission or release permission is implied. No corpus, original bundle, mapping table or release ledger was changed.
- Whole-corpus validation was outside this two-target audit. Native strict validation and direct ontology ID/label/graph inspection covered the selected owner.
- Formal native inspection and review assembly began at the recorded started_at after preliminary source discovery. This reviewer did not use prospective primary-review content.
- Existing raw evidence and original CI members were reused. No paid research, publisher text acquisition, external messaging or email disclosure occurred.
- The native reader at MIM 2763d3296e80a0e27c70a0ed6bfe7e1e01740261, src/mediaingredientmech/primary_mapping_methods.py::_reviewer, requires the proposal JSON path and literal algorithm sha256. That contract was independently read. The JSON bytes and all 13 fields were independently reassessed against the existing exact trace and hash-bound owner. The same SUPPORT decision applies, with the same scientific and release limits. No prospective primary-review content was used.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Independent skeptical review of the exact historical Rifamycin JSON proposal
started_at: '2026-12-09T19:10:58Z'
reviewer:
  identity: Codex Rosalind independent skeptical reviewer, task /root/rifamycin_skeptic
  kind: agent
  model: GPT-Rosalind (runtime-declared identity); xhigh reasoning requested by the
    user; deployment SKU not exposed
  independence: independent
  independence_basis: A distinct delegated reviewer assessed this row from the immutable
    candidate, its actual owner and original source artifacts. No prospective primary
    review was read. Candidate JSON references to older review hashes were treated
    only as provenance pointers, not verdicts. The coordinating agent supplied the
    location of the original historical CI artifact after an evidence-location request;
    this reviewer independently verified its hashes and selected row.
skill: lbnl-mech-record-review with the native audit-only curate-yaml-record and record-review
  contract
completion: completed
verdict: pass_with_limitations
native_verdict: SUPPORT
scientific_review: true
summary: SUPPORT the exact 13-field historical row cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
  and the chemical identity/provenance of owner data/ingredients/mapped/Rifamycin.yaml
  at 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b. The owner explicitly denotes the rifamycins
  family, matching CHEBI:26580 at the same scope. The comment preserves the distinction
  from rifamycin SV. Every source credit is traceable historical provenance, including
  a dependent MIM-to-KG-to-MIM credit. Manual method and the latest curation date
  are supported. Empty optional confidence asserts no numerical certainty. This observation
  authorizes no release, promotion, source identity binding, biological claim, or
  automatic review enrollment.
scope:
  description: One exact historical chemical mapping and its maintained owner, limited
    to identity and metadata provenance.
  selection: User-selected candidate at commit 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b,
    subject MIM:0002202, predicate skos:exactMatch, object CHEBI:26580, and full canonical
    JSON row digest cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb.
    Both the generated candidate and its owner are assessed as two surfaces of one
    assertion.
  coverage: full
  population_size: 2
  reviewed_target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  exclusions:
  - target: Biological claims, organism guidance, source-to-MIM identities and source
      occurrence semantics beyond the literal chemical token
    reason: The requested review is chemical identity and identifier metadata only.
  - target: Whole successor release, validation stamps, publication and automatic
      ledger enrollment
    reason: An individual historical scientific observation does not decide these
      independent gates.
  - target: Other MIM records and earlier numerical-confidence candidates
    reason: The explicit SV sibling is chemical-boundary context only. This verdict
      covers only the named no-confidence row.
checks:
- check_id: native-inspect
  name: Native exact input inspection
  status: passed
  required: true
  summary: Captured the exact candidate, owner and context hashes at 661541ce before
    final judgment; historical Git checks will revalidate them on save.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  command: python scripts/record_review.py inspect --targets .temp/rifamycin-skeptic/targets.yaml
    with the 11 recorded context inputs
  exit_code: 0
  evidence_ids:
  - candidate
  - owner
- check_id: independent-trace
  name: Independent full-row and source trace
  status: passed
  required: true
  summary: 13 fields, six source tokens, actual owner, original generator/input, both
    historical packages, raw chemical tokens and ontology relationship all verified.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  command: python scripts/adhoc/trace_rifamycin_skeptical_row.py with paths recorded
    in records/rifamycin-skeptic-2026-12-09.md
  exit_code: 0
  evidence_ids:
  - trace
- check_id: native-strict
  name: Native strict owner validation
  status: passed
  required: true
  summary: One owner validated, zero ERROR rows.
  target_ids:
  - rifamycin-owner
  command: python scripts/validate_strict.py data/ingredients/mapped/Rifamycin.yaml
    --out .temp/rifamycin-skeptic/strict.tsv
  exit_code: 0
  evidence_ids:
  - owner
- check_id: ontology-check
  name: Direct ontology label and graph check
  status: passed
  required: true
  summary: Inspected local ChEBI nodes/edge and authoritative live pages. Family and
    SV member remain distinct.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  evidence_ids:
  - ontology
  - live-chebi
- check_id: whole-release
  name: Whole-corpus release validation
  status: not_applicable
  required: false
  summary: No corpus edits or release decision in this two-target historical audit.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
evidence:
- evidence_id: candidate
  kind: record_content
  reference: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: All 13 fields inspected and matched to JSON. Full canonical row digest
    cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
  snapshot_sha256: b6069404e39d8003856e501c7fff7f52a89311475b535ab41d994d016f77bb23
  locator: $.proposed_row; all 13 fields; SHA256 cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Rifamycin.yaml
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Full owner read. Explicit family scope, contextual curation, 2026-11-12
    method proposal and permanent identity. Aggregate equality and active registry
    confirmed.
  snapshot_sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
- evidence_id: source-tokens
  kind: primary_source
  reference: microbedecoder_database.zip#database.csv and reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Raw archive scanned for exact semicolon-delimited rifamycin tokens in the
    two named source columns. All three source IDs and selected fields agree with
    the stored extraction. Chemical tokens remain unspecified by member or CAS.
  snapshot_sha256: b56da1f59051884eb6531ecda8ee5e93240ac1caca520c954c33b633ea1aea4e
  locator: database.csv sha256=0c6ff730a108720a5d6972400f2bccf2eca8621713b62736abdf5df0fb188c95;
    source IDs 16969, 13220, 166282
- evidence_id: ontology
  kind: database
  reference: KG-Microbe/data/transformed/ontologies/chebi_nodes.tsv and chebi_edges.tsv
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: CHEBI:26580 is rifamycins. CHEBI:29673 is rifamycin SV, with an explicit
    subclass edge to CHEBI:26580. Only SV carries CAS 6998-60-3 in these selected
    nodes. Node SHA256 c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152;
    edge SHA256 9a74dd1a3d92a5f82fd7361c58d1ba971abde1f8ebb5c8f2ed0c77990544e1e1
  snapshot_sha256: 9a74dd1a3d92a5f82fd7361c58d1ba971abde1f8ebb5c8f2ed0c77990544e1e1
  locator: CHEBI:26580; CHEBI:29673; CHEBI:29673 biolink:subclass_of CHEBI:26580
- evidence_id: live-chebi
  kind: database
  reference: https://www.ebi.ac.uk/chebi/CHEBI:26580 and https://www.ebi.ac.uk/chebi/CHEBI:29673
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Authoritative pages independently opened. Family/member graph and labels
    agree. Bare rifamycin occurs as a name at both scopes, reinforcing that explicit
    owner scope matters.
  locator: Names and ontology relations only
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Sections 0 and 1 separate grounding method from exact predicate and require
    matched chemical scope.
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
- evidence_id: producer
  kind: record_content
  reference: CultureBotAI/culturebotai-claw scripts/build_mim_ingredient_sssom.py
    and scripts/kgm_unified_mappings.py
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Original source bytes checked against the generation manifest. Inspected
    source join, object-ID source union, latest valid date, manual-method choice,
    own-identifier exact predicate and blank validation-method construction. Main
    producer SHA256 5ffb658e85089d90fe5108385e755b1722a6a4b23d85266ed7193795bfa545c0;
    source index SHA256 bdcec27470bf7d9ce52ec969fa6cddd35eec966ac7bd9f30def86fa91c36db24;
    physical manifest SHA256 86754be99eaf3b0d6f2f74c4e1720c842a8a2d6bbad631fb7b5c0bde057ce0e6
  snapshot_sha256: 5ffb658e85089d90fe5108385e755b1722a6a4b23d85266ed7193795bfa545c0
  locator: _join_sources; _mapping_date; parent_row construction; load_kgm_entity_index
- evidence_id: kg-input
  kind: record_content
  reference: KG f10fb3909ed32898a54176ca77e509a950d16b84 original unified SSSOM and
    metabolite_mapping.json
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Read all three original object CHEBI:26580 rows and reconstructed their
    union of source tokens. Git dictionary distinguishes rifamycin and rifamycin sv.
    Dictionary SHA256 8eba07ebf75c6b4019992df77c5a40842dbfe710d8e1e68b7ea7e838cd61bc10
  snapshot_sha256: f1314a41ede9b143c595399ada5178e52306364e69b467810cf71e7cdc4be23d
- evidence_id: historical-package
  kind: record_content
  reference: https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/41900248437/artifacts/13355994910
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Original CI manifest b02a9244 and all three file hashes independently checked
    against the immutable KG import pin. The supported legacy row MIM:Rifamycin maps
    the family and matches the original numeric-subject row in every other field.
    This is dependent historical feedback provenance.
  snapshot_sha256: b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703
  locator: ingredient_mappings.sssom.tsv subject_id=MIM:Rifamycin; full-row SHA256
    f0f4f6ef74a10427e2c3aa8ed12e2d2b37f4c08d5e0236e9010631731a6803c0
- evidence_id: paired-archive
  kind: record_content
  reference: mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Later archive has manifest 9948440d and the selected owner's row only in
    withheld_mappings.sssom.tsv. Its row digest is 89f3855653136871b8c583c5eddcfd50b7fbbec9dd857da5b760640d96fc0905.
    This is distinct from the b02a9244 provenance package.
  snapshot_sha256: 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9
- evidence_id: original-sssom
  kind: record_content
  reference: claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-mim/mappings/ingredient_mappings.sssom.tsv
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Physical original SSSOM verified against the generator manifest. The family
    row carries manual curation dated 2026-09-23, before the later method-proposal
    date.
  snapshot_sha256: 3d9f1ac412209266034319542f225918b78b4e6a8e0658b53ee0689b4fb4dafe
  locator: subject_id=MIM:0002202
- evidence_id: confidence-schema
  kind: authority
  reference: sssom_schema/schema/sssom_schema.yaml
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Installed SSSOM schema describes confidence as a 0-to-1 confidence/probability
    score and does not require the slot. Candidate leaves it empty.
  snapshot_sha256: dde9bd0aa706715859999685d58634cf26893f499523326f7e28fb3e11252ae1
  locator: slots.confidence
- evidence_id: trace
  kind: validation
  reference: reports/rifamycin_skeptic_20261209/trace.json
  accessed_at: '2026-12-09T19:11:15Z'
  support: supports
  summary: Final independently implemented trace completed successfully and persisted
    the full row, artifact hashes, source credits and ontology witnesses. No prospective
    review was an input.
  snapshot_sha256: 6f006e093cb53dd5d0a18529db6db031f547b85156e3fe6c4fc3de8af28ec88e
assessments:
- assessment_id: exact-owner-and-family
  area: identity
  topic: Same-scope family identity and distinct SV member
  outcome: supported
  summary: The permanent registry binds MIM:0002202 to Rifamycin, and the individual
    owner equals its aggregate entry. Its explicit recorded scope is the rifamycins
    family, not an identified member. CHEBI:26580 has canonical label rifamycins and
    an incoming subclass edge from CHEBI:29673 rifamycin SV. The source token rifamycin
    is lexically ambiguous because it is also used for SV in chemical naming. Exact
    identity is justified here by the owner's explicit family definition and contextual
    curation, not by that string alone. No member CAS, molecular formula, charge or
    stereochemical identity is asserted for the family.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  evidence_ids:
  - owner
  - source-tokens
  - ontology
  - live-chebi
  - semantics
  dimensions:
  - name: predicate_semantics
    value: skos
    definition: Reviewed matching scope between the explicitly family-level MIM concept
      and the ChEBI family; no owl:sameAs or member identity inference.
    evidence_ids:
    - owner
    - ontology
    - semantics
  - name: chemical_triage_status
    value: EXPLICIT_FAMILY_SCOPE_WITH_DISTINCT_MEMBER
    definition: Ontology class identity, so a monomer InChIKey exact-match rubric
      does not apply.
    evidence_ids:
    - owner
    - ontology
    - live-chebi
  - name: license_guard
    value: PUBLIC_CHEBI_METADATA_ONLY
    definition: No CAS Common Chemistry content or licensed publisher text was acquired
      or copied.
    evidence_ids:
    - ontology
    - live-chebi
- assessment_id: six-source-credits
  area: provenance
  topic: Complete source field traced without treating inherited credits as independent
    science
  outcome: supported
  summary: All six tokens reproduce the inspected historical producer and inputs.
    MIM:microbedecoder identifies the retained input source whose three selected chemical
    tokens are unqualified rifamycin. The chemical-scope-review path identifies the
    contextual family assignment. MIM:curator=codex_postadoption_source_proposal credits
    the latest recorded method-proposal actor. The independent metabolite dictionary
    token resolves to CHEBI:26580 rifamycin and separately CHEBI:29673 rifamycin sv
    at KG revision f10fb390. The manifest b02a9244 credit is the earlier MIM package
    imported into KG, verified from the original CI artifact. The native_ontology:chebi
    credit identifies ontology enrichment. The source-index code unions tokens by
    object ID, including its closeMatch name row. These tokens are accurate provenance
    credits, not six independent confirmations.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  evidence_ids:
  - owner
  - source-tokens
  - producer
  - kg-input
  - historical-package
  - ontology
- assessment_id: all-thirteen-fields
  area: representation
  topic: Full row, manual method, date and intentionally absent numerical confidence
  outcome: supported
  summary: The JSON and TSV contain the same 13 string fields and reproduce the requested
    digest. Subject and object IDs, labels, exact predicate and ChEBI source match
    the actual owner and ontology. The manual justification reflects recorded contextual
    curation, not superseded lexical evidence. The date 2026-11-12 is the latest valid
    owner curation-history date, including the method proposal, and does not assert
    that the family mapping was first decided then. The two changes from the original
    generated row are the explicit chemical-scope comment and removal of its deterministic
    0.9. The SSSOM confidence slot is optional. Its empty value is scientifically
    honest and introduces no substitute score. The empty other field assigns no CAS
    or extra alias; empty validation_method carries no inherited approval stamp. The
    literal source field remains intact.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  evidence_ids:
  - candidate
  - owner
  - producer
  - confidence-schema
  - source-tokens
  details: 'The exact reviewed row is: {"comment": "This record denotes the rifamycins
    family (CHEBI:26580). A particular member and a single CAS number are unspecified.
    Rifamycin SV is a separate member (CHEBI:29673).", "confidence": "", "mapping_date":
    "2026-11-12", "mapping_justification": "semapv:ManualMappingCuration", "object_id":
    "CHEBI:26580", "object_label": "rifamycins", "object_source": "obo:chebi.owl",
    "other": "", "predicate_id": "skos:exactMatch", "source": "MIM:microbedecoder|MIM:reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md|MIM:curator=codex_postadoption_source_proposal|kgm:independent:metabolite_json:metabolite_mapping.json|kgm:mediaingredientmech_reviewed[manifest=b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703]|kgm:native_ontology:chebi",
    "subject_id": "MIM:0002202", "subject_label": "Rifamycin", "validation_method":
    ""}'
- assessment_id: historical-observation-boundary
  area: scope
  topic: Historical scientific support without new release or source-identity authority
  outcome: supported
  summary: The older b02a9244 package contains the family row under MIM:Rifamycin.
    Its payload agrees with the original numeric-subject SSSOM except for subject_id.
    The later supplied archive 1e535716 has a different manifest, 9948440d, and keeps
    the current owner row in its withheld file. Both facts are retained. This SUPPORT
    is a new independent scientific observation on the exact selected row, not adoption
    of either historical release status and not permission to promote.
  target_ids:
  - rifamycin-full-row
  - rifamycin-owner
  evidence_ids:
  - historical-package
  - paired-archive
  - candidate
  - original-sssom
findings: []
actions: []
limitations:
- The assessment is restricted to chemical concept identity and metadata provenance.
  It does not reassess biological claims in historical comments or infer any property
  for every family member.
- The ontology graph files were independently inspected and hashed on M1. They are
  corroborating ontology evidence, not claimed to be hashed inputs of the original
  historical generator. Live ChEBI pages are current corroboration only.
- The label rifamycin alone is insufficient to distinguish family and SV. This support
  requires the unchanged explicit family scope of the hashed owner.
- The numeric 0.9 and earlier 0.99 values were not calibrated or endorsed. This decision
  applies only to the candidate whose confidence is empty.
- No human approval, source binding, scientific status promotion, review-ledger admission
  or release permission is implied. No corpus, original bundle, mapping table or release
  ledger was changed.
- Whole-corpus validation was outside this two-target audit. Native strict validation
  and direct ontology ID/label/graph inspection covered the selected owner.
notes:
- Formal native inspection and review assembly began at the recorded started_at after
  preliminary source discovery. This reviewer did not use prospective primary-review
  content.
- Existing raw evidence and original CI members were reused. No paid research, publisher
  text acquisition, external messaging or email disclosure occurred.
- The native reader at MIM 2763d3296e80a0e27c70a0ed6bfe7e1e01740261, src/mediaingredientmech/primary_mapping_methods.py::_reviewer,
  requires the proposal JSON path and literal algorithm sha256. That contract was
  independently read. The JSON bytes and all 13 fields were independently reassessed
  against the existing exact trace and hash-bound owner. The same SUPPORT decision
  applies, with the same scientific and release limits. No prospective primary-review
  content was used.
tags:
- chemical-identity
- historical-row
- independent-skeptic
- rifamycin
- no-confidence
- no-release-approval
review_id: 20261209T191115Z-skeptical-rifamycin-json-no-confidence
finished_at: '2026-12-09T19:11:15Z'
source:
  git_revision: 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b
  state: git_commit
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/curated/mapped_ingredients.yaml
    sha256: 8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Rifamycin.yaml
    sha256: 95de5c13d56b7bc6d3629a193f41565c81e23941e4cdc68e143973db0b86f38a
    role: target
  - path: data/ingredients/mapped/Rifamycin_Sv.yaml
    sha256: 47f608c6002207d719f7f2988a477a2d50fb848c0f67b42ef5c89369ab2a17ed
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-review.md
    sha256: 2640ed96433d8a134385d15fa39a7a3149042882305aefcbb62b884bad23bc52
    role: context
  - path: reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json
    sha256: 9fb5e074cc0f093922be16555ff427fc7b59ef1a7f29f001fc20e7fd823b8cbd
    role: context
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json
    sha256: b6069404e39d8003856e501c7fff7f52a89311475b535ab41d994d016f77bb23
    role: target
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.tsv
    sha256: 7766aa427c09a5d1d25cb5992ac3924dabb844a7b91e3e14ed9201f75837e785
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: src/mediaingredientmech/schema/mediaingredientmech.yaml
    sha256: 5d23a1fe91588652321f36317c8894b6699e002e122915e9d1e59d7f3c3e2cfb
    role: context
  snapshot_id: immutable MIM candidate 661541ce and exact owner
targets:
- target_id: rifamycin-full-row
  path: reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json
  selector: $.proposed_row; subject_id=MIM:0002202; predicate_id=skos:exactMatch;
    object_id=CHEBI:26580; full-row sha256=cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
  label: Historical JSON proposal containing the complete 13-field Rifamycin row
  kind: snapshot_row
  semantic_digest:
    algorithm: sha256
    sha256: cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb
    description: SHA-256 of JSON encoding of all 13 string fields with sorted keys,
      ensure_ascii false, separators comma and colon.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Rifamycin.yaml
    role: Maintained chemical identity and provenance owner
  - repository: CultureBotAI/MediaIngredientMech
    path: data/curated/mapped_ingredients.yaml
    role: Synchronized aggregate owner selected by mim_id=MIM:0002202
  - repository: CultureBotAI/culturebotai-claw
    path: scripts/build_mim_ingredient_sssom.py
    role: Historical SSSOM producer; exact source bytes pinned separately in evidence
- target_id: rifamycin-owner
  path: data/ingredients/mapped/Rifamycin.yaml
  selector: mim_id=MIM:0002202
  label: Rifamycin family owner at immutable revision 661541cea3a7ffe5cb9cd409be1683a20fdc0a8b
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Rifamycin.yaml
    role: Maintained record
  - repository: CultureBotAI/MediaIngredientMech
    path: data/curated/mapped_ingredients.yaml
    role: Synchronized aggregate selected by mim_id=MIM:0002202
related_reviews:
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T190545Z-skeptical-rifamycin-no-confidence
  relationship: Separate JSON-target observation for the identical full row. Preserves
    the earlier TSV-target review without amendment, supersession or automatic enrollment.
```
