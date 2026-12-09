# Independent primary review of the Ristocetin B documentary registry row

- Review: 20261209T231145Z-ristocetin-b-registry-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T23:08:00Z
- Finished UTC: 2026-12-09T23:11:45Z
- Reviewer: Codex /root/xanthine_primary, independent primary material identity reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The original KG declaration explicitly names Ristocetin B under the retained local identifier. The original MIM import records creation from that exact KG handle, and the frozen permanent owner retains it as MIM:0002208. All 13 proposed fields are consistent with this documentary registry assertion. MappingReview describes evaluation of the already specified pair and is admitted by SSSOM 1.0. Optional confidence, aliases and validation stamp are empty. No parent, structure, source occurrence, graph or production approval is transferred from this assessment, and both historical release holds remain unchanged.

## Scope And Provenance

All 13 fields of the distinct proposed registry row, including exact owner and original documentary provenance.

Selection: proposed_row in reports/ristocetin_registry_identity_20261209/proposal.json at bca2d50df926ba95be2161402dea5434dcc3c6dd.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base bca2d50df926ba95be2161402dea5434dcc3c6dd.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| ristocetin-b-proposed-full-row | reports/ristocetin_registry_identity_20261209/proposal.json # proposed_row; all 13 fields | snapshot_row | Ristocetin B documentary registry assertion |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Independently authenticate exact full row, owner and original material source chain | passed | True | ristocetin-b-proposed-full-row | The physical JSON and TSV agree on all 13 fields, exact original Git objects match the declared hashes, the permanent owner is unique and active, and all original archive manifest members match. The unchanged exact pair occurs in the distinct November and December inputs with their separate expected digests. |
| Reproduce the proposal through its ordinary source-specific preparer in check mode | passed | True | ristocetin-b-proposed-full-row | The exact JSON, TSV and provenance file reproduce from the actual selected original inputs without changes. |
| Native strict validation of the exact maintained owner | passed | True | ristocetin-b-proposed-full-row | One physical owner validated with zero errors. Structural validity is not approval of its excluded chemical or biological claims. |
| Native inspection binds exact target, canonical owner and all examined source files | passed | True | ristocetin-b-proposed-full-row | The full proposal and canonical owner are explicit source.inputs. The eight retained private source files, schema, identity registry, native preparer and review helpers are also hashed. Native capture preceded the scientific decision. |
| Lint the source inspection, review binding and native admission helpers | passed | True | ristocetin-b-proposed-full-row | All three helpers passed; no material or release record was modified. |

## Scientific And Domain Assessments

### subject_id, subject_label, predicate_id, object_id, object_label and object_source

identity: supported. Targets: ristocetin-b-proposed-full-row.

The explicit original KG material declaration, original import and frozen permanent owner identify the same local Ristocetin B concept. Both labels retain the B factor. exactMatch expresses that registry identity and kgm:compound identifies the correct local namespace. No generic parent is represented as the identical factor.

### mapping_justification and mapping_date

provenance: supported. Targets: ristocetin-b-proposed-full-row.

MappingReview accurately describes checking the already specified pair against the original documentary chain. It does not claim human curation or an exhaustive ontology search. The December 9 date describes this new reviewed assertion, not the original KG declaration or MIM import.

### source and comment

grounding: supported. Targets: ristocetin-b-proposed-full-row.

The two immutable source URLs point to the actual original KG declaration and original MIM import; line 72 is exact. The comment accurately states declaration, import and retention on the permanent owner. A later import-back is not used as independent evidence, and no unrelated chemical citation is inherited.

### confidence, other and validation_method

quantity: supported. Targets: ristocetin-b-proposed-full-row.

All three fields are physically empty. The new assertion carries no numerical calibration claim, parent-derived alias or process-string synonym, and no inherited manual validation stamp. These empty fields do not validate any removed historical payload.

### Independent primary decision for the complete exact row

evidence: supported. Targets: ristocetin-b-proposed-full-row.

Support all 13 fields of ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0 in the exact pinned proposal JSON. The support is documentary local material registry identity. It does not approve original rows, parent assertions or unreviewed owner claims, and it changes no release decisions or source bindings.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| physical | reports/ristocetin_primary_1963/inspection.json | supports | Exact proposal JSON SHA ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee, TSV SHA 35641d21a960b1d61513a9b7077a3164c7804375fc0fae8eb49b0eaa9e8ecb9d and complete-row SHA ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0 were independently recomputed. The receipt inventories all eight retained private input files and their SHA256 values. |
| declaration | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L72; Line 72; chemical_name, ontology_id, ontology_name and category only; private kg-declaration.tsv | supports | The April 14 original KG declaration explicitly assigns kgmicrobe.compound:ristocetin_b to ristocetin B as a material entity. The B-factor qualification is present in both names; no parent or separate factor is substituted. |
| original-import | https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ristocetin_B.yaml; identifier, preferred_term and CREATED_FROM_KGM_PLACEHOLDER event; private original-mim-owner.yaml | supports | The April 25 MIM import explicitly retains the same identifier and Ristocetin B label and records creation from that KG placeholder. This establishes documentary continuity independently of later MIM-to-KG imports. |
| owner | data/ingredients/mapped/Ristocetin_B.yaml; identifier, preferred_term and mim_id; data/ids/mim_id_registry.tsv and lifecycle file | supports | The frozen owner retains the exact local identifier for Ristocetin B with permanent MIM:0002208. Its mint is uniquely active and has no lifecycle replacement entry. The subject is read from the maintained owner and permanent registry, not inferred from its filename. |
| method-definition | https://mapping-commons.github.io/semantic-mapping-vocabulary/; MappingReview definition, distinct from ManualMappingCuration; private semapv.html | supports | MappingReview evaluates an already determined candidate. Its definition does not require human performance; the human reviewer in its example is illustrative. The proposed activity is the examination of this already specified registry pair against original documents. |
| method-guidance | https://mapping-commons.github.io/sssom/1.0/mapping-justifications/; Mapping review section; private sssom-guidance.html | supports | SSSOM permits evaluation of a specified mapping as an independent justification without claiming an exhaustive search for alternatives or the best mapping. That is the actual activity assessed here. |
| method-schema | https://mapping-commons.github.io/sssom/1.0/mapping_justification/; SSSOM 1.0 mapping_justification regex and any_of; private sssom-slot.html | supports | semapv:MappingReview is explicitly admitted in the 1.0 slot constraint. The method describes an activity rather than a claim of human approval or a chemical confidence score. |
| semantics | MAPPING_SEMANTICS.md | supports | A retained local registry identifier can form an exact identity row independently from a broader ontology parent. That identity does not transfer evidence for the parent's structure or other properties to a particular factor. |
| historical | reports/ristocetin_registry_identity_20261209/provenance.json and the exact original December archive; Generated November registry preimage; December ledger positions 2465 and 2466 | context_only | November registry row 35156ec2 and December registry row 45bf121e are distinct full rows. December parent 6d5ea5b4 and registry 45bf121e both remain WITHHOLD. All original archive members pass their hashes; no original row or decision is changed. |

## Limits And Additional Notes

- This is a primary agent-authored scientific assessment of the new complete row. The independent skeptical role and paired native release qualification remain separate.
- No CAS, molecular formula, structure, supplied preparation, purity, salt form, generic-complex identity or other-factor equivalence is established by the registry chain.
- Historical owner concerns, including parent-derived chemical fields and the original process-string payload, retain their prior holds. They are not repaired by omission from this distinct row.
- No source occurrence, organism, recipe, graph-output or production approval is granted. Native schema validity and helper success are not scientific evidence by themselves.
- Private original source bytes are retained at every source.inputs path and enumerated by digest in the public inspection receipt for reproducible admission checks; they are not republished as source content.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T231145Z-ristocetin-b-registry-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent primary review of the Ristocetin B documentary registry row
started_at: '2026-12-09T23:08:00Z'
finished_at: '2026-12-09T23:11:45Z'
reviewer:
  identity: Codex /root/xanthine_primary, independent primary material identity reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author the candidate, frozen owner, original KG declaration
    or original MIM import. I independently extracted and examined their exact physical
    bytes, recomputed the full-row digests and inspected the authoritative method
    definitions. I have not read or used the skeptical scientific verdict as evidence.
    My diagnostic helper reproduces inputs rather than generating the scientific decision.
skill: lbnl-mech-record-review with native MIM review-sssom-output
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORTED for the complete proposed row ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0
  at bca2d50df926ba95be2161402dea5434dcc3c6dd, limited to documentary local Ristocetin
  B registry identity.
summary: The original KG declaration explicitly names Ristocetin B under the retained
  local identifier. The original MIM import records creation from that exact KG handle,
  and the frozen permanent owner retains it as MIM:0002208. All 13 proposed fields
  are consistent with this documentary registry assertion. MappingReview describes
  evaluation of the already specified pair and is admitted by SSSOM 1.0. Optional
  confidence, aliases and validation stamp are empty. No parent, structure, source
  occurrence, graph or production approval is transferred from this assessment, and
  both historical release holds remain unchanged.
scope:
  description: All 13 fields of the distinct proposed registry row, including exact
    owner and original documentary provenance.
  selection: proposed_row in reports/ristocetin_registry_identity_20261209/proposal.json
    at bca2d50df926ba95be2161402dea5434dcc3c6dd.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - ristocetin-b-proposed-full-row
  exclusions:
  - target: Original November row and December parent and registry rows
    reason: Their exact digests and both WITHHOLD decisions are verified and retained;
      this new assertion does not reinterpret or approve their bytes.
  - target: Generic Ristocetin complex or other factors, CAS, molecular structure,
      purity, salt and supplied preparation
    reason: The local registry declaration does not independently establish these
      separate chemical claims. Existing owner-level concerns remain outside this
      mapping-only proposal.
  - target: Source-coordinate crosswalks, organism associations, recipes, graph output
      and production
    reason: These require separate evidence and authorization and are not assessed
      by this registry review.
checks:
- check_id: original-physical-sources
  name: Independently authenticate exact full row, owner and original material source
    chain
  status: passed
  required: true
  target_ids:
  - ristocetin-b-proposed-full-row
  command: python scripts/adhoc/inspect_ristocetin_primary_sources.py --kg ../kgm-nacl-open-coverage-20261209
    --generation ../claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated/candidate.sssom.tsv
    --archive ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
    --authorities ../mim-ardacin-mapping-primary-1954/.temp/ardacin-mapping-primary
  exit_code: 0
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - historical
  - method-definition
  - method-schema
  summary: The physical JSON and TSV agree on all 13 fields, exact original Git objects
    match the declared hashes, the permanent owner is unique and active, and all original
    archive manifest members match. The unchanged exact pair occurs in the distinct
    November and December inputs with their separate expected digests.
- check_id: native-preparer
  name: Reproduce the proposal through its ordinary source-specific preparer in check
    mode
  status: passed
  required: true
  target_ids:
  - ristocetin-b-proposed-full-row
  command: python scripts/adhoc/prepare_ristocetin_registry_row.py . ../kgm-nacl-open-coverage-20261209
    . ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
    ../claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated/candidate.sssom.tsv
    reports/ristocetin_registry_identity_20261209 --check
  exit_code: 0
  evidence_ids:
  - physical
  - historical
  summary: The exact JSON, TSV and provenance file reproduce from the actual selected
    original inputs without changes.
- check_id: owner-schema
  name: Native strict validation of the exact maintained owner
  status: passed
  required: true
  target_ids:
  - ristocetin-b-proposed-full-row
  command: python scripts/validate_strict.py data/ingredients/mapped/Ristocetin_B.yaml
  exit_code: 0
  evidence_ids:
  - owner
  summary: One physical owner validated with zero errors. Structural validity is not
    approval of its excluded chemical or biological claims.
- check_id: native-source-capture
  name: Native inspection binds exact target, canonical owner and all examined source
    files
  status: passed
  required: true
  target_ids:
  - ristocetin-b-proposed-full-row
  evidence_ids:
  - physical
  - owner
  summary: The full proposal and canonical owner are explicit source.inputs. The eight
    retained private source files, schema, identity registry, native preparer and
    review helpers are also hashed. Native capture preceded the scientific decision.
- check_id: helper-lint
  name: Lint the source inspection, review binding and native admission helpers
  status: passed
  required: true
  target_ids:
  - ristocetin-b-proposed-full-row
  command: ruff check scripts/adhoc/inspect_ristocetin_primary_sources.py scripts/adhoc/bind_ristocetin_primary_review.py
    scripts/adhoc/check_ristocetin_primary_admission.py
  exit_code: 0
  evidence_ids:
  - physical
  summary: All three helpers passed; no material or release record was modified.
evidence:
- evidence_id: physical
  kind: validation
  reference: reports/ristocetin_primary_1963/inspection.json
  snapshot_sha256: 18abfc298d1153a34e0426cadb1f15a0119fe94058067b4cd077bcf7b0f53560
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: Exact proposal JSON SHA ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee,
    TSV SHA 35641d21a960b1d61513a9b7077a3164c7804375fc0fae8eb49b0eaa9e8ecb9d and complete-row
    SHA ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0 were independently
    recomputed. The receipt inventories all eight retained private input files and
    their SHA256 values.
- evidence_id: declaration
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L72
  snapshot_sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
  locator: Line 72; chemical_name, ontology_id, ontology_name and category only; private
    kg-declaration.tsv
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: The April 14 original KG declaration explicitly assigns kgmicrobe.compound:ristocetin_b
    to ristocetin B as a material entity. The B-factor qualification is present in
    both names; no parent or separate factor is substituted.
- evidence_id: original-import
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ristocetin_B.yaml
  snapshot_sha256: 6daaeb6340a6f3a329c1d4e31d28e389d5a6f4d7ce83b811b79513c32806812f
  locator: identifier, preferred_term and CREATED_FROM_KGM_PLACEHOLDER event; private
    original-mim-owner.yaml
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: The April 25 MIM import explicitly retains the same identifier and Ristocetin
    B label and records creation from that KG placeholder. This establishes documentary
    continuity independently of later MIM-to-KG imports.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Ristocetin_B.yaml
  snapshot_sha256: cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c
  locator: identifier, preferred_term and mim_id; data/ids/mim_id_registry.tsv and
    lifecycle file
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: The frozen owner retains the exact local identifier for Ristocetin B with
    permanent MIM:0002208. Its mint is uniquely active and has no lifecycle replacement
    entry. The subject is read from the maintained owner and permanent registry, not
    inferred from its filename.
- evidence_id: method-definition
  kind: authority
  reference: https://mapping-commons.github.io/semantic-mapping-vocabulary/
  snapshot_sha256: 7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d
  locator: MappingReview definition, distinct from ManualMappingCuration; private
    semapv.html
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: MappingReview evaluates an already determined candidate. Its definition
    does not require human performance; the human reviewer in its example is illustrative.
    The proposed activity is the examination of this already specified registry pair
    against original documents.
- evidence_id: method-guidance
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/mapping-justifications/
  snapshot_sha256: c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4
  locator: Mapping review section; private sssom-guidance.html
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: SSSOM permits evaluation of a specified mapping as an independent justification
    without claiming an exhaustive search for alternatives or the best mapping. That
    is the actual activity assessed here.
- evidence_id: method-schema
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/mapping_justification/
  snapshot_sha256: 7d25fff24e21b49c31855e40b64043e6afaeb8bc2400c563e50bd7f8a71cf69d
  locator: SSSOM 1.0 mapping_justification regex and any_of; private sssom-slot.html
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: semapv:MappingReview is explicitly admitted in the 1.0 slot constraint.
    The method describes an activity rather than a claim of human approval or a chemical
    confidence score.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  accessed_at: '2026-12-09T23:11:45Z'
  support: supports
  summary: A retained local registry identifier can form an exact identity row independently
    from a broader ontology parent. That identity does not transfer evidence for the
    parent's structure or other properties to a particular factor.
- evidence_id: historical
  kind: prior_review
  reference: reports/ristocetin_registry_identity_20261209/provenance.json and the
    exact original December archive
  locator: Generated November registry preimage; December ledger positions 2465 and
    2466
  accessed_at: '2026-12-09T23:11:45Z'
  support: context_only
  summary: November registry row 35156ec2 and December registry row 45bf121e are distinct
    full rows. December parent 6d5ea5b4 and registry 45bf121e both remain WITHHOLD.
    All original archive members pass their hashes; no original row or decision is
    changed.
assessments:
- assessment_id: local-material-identity
  area: identity
  topic: subject_id, subject_label, predicate_id, object_id, object_label and object_source
  outcome: supported
  target_ids:
  - ristocetin-b-proposed-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  - semantics
  summary: The explicit original KG material declaration, original import and frozen
    permanent owner identify the same local Ristocetin B concept. Both labels retain
    the B factor. exactMatch expresses that registry identity and kgm:compound identifies
    the correct local namespace. No generic parent is represented as the identical
    factor.
- assessment_id: activity-and-date
  area: provenance
  topic: mapping_justification and mapping_date
  outcome: supported
  target_ids:
  - ristocetin-b-proposed-full-row
  evidence_ids:
  - physical
  - method-definition
  - method-guidance
  - method-schema
  summary: MappingReview accurately describes checking the already specified pair
    against the original documentary chain. It does not claim human curation or an
    exhaustive ontology search. The December 9 date describes this new reviewed assertion,
    not the original KG declaration or MIM import.
- assessment_id: original-sources-and-comment
  area: grounding
  topic: source and comment
  outcome: supported
  target_ids:
  - ristocetin-b-proposed-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  summary: The two immutable source URLs point to the actual original KG declaration
    and original MIM import; line 72 is exact. The comment accurately states declaration,
    import and retention on the permanent owner. A later import-back is not used as
    independent evidence, and no unrelated chemical citation is inherited.
- assessment_id: optional-fields
  area: quantity
  topic: confidence, other and validation_method
  outcome: supported
  target_ids:
  - ristocetin-b-proposed-full-row
  evidence_ids:
  - physical
  - semantics
  summary: All three fields are physically empty. The new assertion carries no numerical
    calibration claim, parent-derived alias or process-string synonym, and no inherited
    manual validation stamp. These empty fields do not validate any removed historical
    payload.
- assessment_id: disposition
  area: evidence
  topic: Independent primary decision for the complete exact row
  outcome: supported
  target_ids:
  - ristocetin-b-proposed-full-row
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - method-definition
  - method-guidance
  - method-schema
  - semantics
  - historical
  summary: Support all 13 fields of ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0
    in the exact pinned proposal JSON. The support is documentary local material registry
    identity. It does not approve original rows, parent assertions or unreviewed owner
    claims, and it changes no release decisions or source bindings.
findings: []
actions: []
limitations:
- This is a primary agent-authored scientific assessment of the new complete row.
  The independent skeptical role and paired native release qualification remain separate.
- No CAS, molecular formula, structure, supplied preparation, purity, salt form, generic-complex
  identity or other-factor equivalence is established by the registry chain.
- Historical owner concerns, including parent-derived chemical fields and the original
  process-string payload, retain their prior holds. They are not repaired by omission
  from this distinct row.
- No source occurrence, organism, recipe, graph-output or production approval is granted.
  Native schema validity and helper success are not scientific evidence by themselves.
- Private original source bytes are retained at every source.inputs path and enumerated
  by digest in the public inspection receipt for reproducible admission checks; they
  are not republished as source content.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1963
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1960
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1188
tags:
- ristocetin-b
- primary-review
- registry-identity
- full-row
- mapping-review
- historical-holds-retained
source:
  git_revision: bca2d50df926ba95be2161402dea5434dcc3c6dd
  state: working_tree
  inputs:
  - path: .temp/ristocetin-primary/kg-declaration.tsv
    sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
    role: context
  - path: .temp/ristocetin-primary/mapping-dispositions.tsv
    sha256: 0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61
    role: context
  - path: .temp/ristocetin-primary/native-generation.tsv
    sha256: a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670
    role: context
  - path: .temp/ristocetin-primary/original-mim-owner.yaml
    sha256: 6daaeb6340a6f3a329c1d4e31d28e389d5a6f4d7ce83b811b79513c32806812f
    role: context
  - path: .temp/ristocetin-primary/semapv.html
    sha256: 7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d
    role: context
  - path: .temp/ristocetin-primary/sssom-guidance.html
    sha256: c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4
    role: context
  - path: .temp/ristocetin-primary/sssom-slot.html
    sha256: 7d25fff24e21b49c31855e40b64043e6afaeb8bc2400c563e50bd7f8a71cf69d
    role: context
  - path: .temp/ristocetin-primary/withheld_mappings.sssom.tsv
    sha256: 7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e
    role: context
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Ristocetin_B.yaml
    sha256: cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c
    role: context
  - path: reports/ristocetin_primary_1963/inspection.json
    sha256: 18abfc298d1153a34e0426cadb1f15a0119fe94058067b4cd077bcf7b0f53560
    role: context
  - path: reports/ristocetin_registry_identity_20261209/proposal.json
    sha256: ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee
    role: target
  - path: reports/ristocetin_registry_identity_20261209/proposal.tsv
    sha256: 35641d21a960b1d61513a9b7077a3164c7804375fc0fae8eb49b0eaa9e8ecb9d
    role: context
  - path: reports/ristocetin_registry_identity_20261209/provenance.json
    sha256: ca868f0e7a7791110d1d2629b03f86e4e2ba3b7e54da1fb10f9b1b44cae8bcb0
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/bind_ristocetin_primary_review.py
    sha256: f0581d3e93971318cc0166b51cd50a11a4ef1654231464516fffaa987869f938
    role: context
  - path: scripts/adhoc/check_ristocetin_primary_admission.py
    sha256: 14725da66db8dca6e554cd69629123fc828aceb7b10f955c7ebcdcea42924baf
    role: context
  - path: scripts/adhoc/inspect_ristocetin_primary_sources.py
    sha256: c5fd5609a395a8bac250db9fc7f8528d119a2d3435e97835c949b8f4eae39e7c
    role: context
  - path: scripts/adhoc/prepare_ardacin_registry_row.py
    sha256: acd62b026e8eeb2c1e9d604dc44e4e670e38e2f9dc5cf09aa741b13af739f65e
    role: context
  - path: scripts/adhoc/prepare_ristocetin_registry_row.py
    sha256: aef8c58f2f1b1247b7f224b5895010f27e50fa95870e787a1fc671c5655fc81c
    role: context
  - path: src/mediaingredientmech/schema/mediaingredientmech.yaml
    sha256: 5d23a1fe91588652321f36317c8894b6699e002e122915e9d1e59d7f3c3e2cfb
    role: context
targets:
- target_id: ristocetin-b-proposed-full-row
  kind: snapshot_row
  path: reports/ristocetin_registry_identity_20261209/proposal.json
  label: Ristocetin B documentary registry assertion
  selector: proposed_row; all 13 fields
  semantic_digest:
    algorithm: sha256
    sha256: ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0
    description: Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Ristocetin_B.yaml
    role: Maintained material identity owner
```
