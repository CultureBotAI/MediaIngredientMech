# Primary hold assessment for L-asparagine monohydrate registry row 1571

- Review: 20261209T213549Z-l-asparagine-registry-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T21:28:35Z
- Finished UTC: 2026-12-09T21:35:49Z
- Reviewer: Codex primary material-identity reviewer (self_review)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

Keep the original row and native registry proposal withheld. NCIT:C87433 supports the exact L-asparagine monohydrate form owned by MIM:0001410, but does not authenticate the separate KG-local handle. The inspected KG mapping evidence derives from the original MIM assertion, and the proposed full row retains stale parent wording. A corrected 13-field registry candidate is not warranted on the present evidence.

## Scope And Provenance

One existing registry assertion and the chemical identity of its one maintained owner.

Selection: Canonical held row 1571 and the exact full native proposal at a61317d; owner NCIT comparison is a distinct target.
Coverage: full; 2 reviewed / 2 in the declared population.
Source: working_tree at Git base a61317dce40759b9964153eaca58290c3f9e73f9.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| registry-row-1571 | reports/l_asparagine_registry_1883/row-evidence.json # $.native_registry_proposal | snapshot_row | Complete native registry proposal for held row 1571 |
| hydrate-owner | data/ingredients/mapped/L-Asparagine_Monohydrate.yaml | maintained | MIM:0001410 chemical form compared with NCIT:C87433 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Original full-row and authority readback | passed | True | registry-row-1571, hydrate-owner | Physical original generation, selected release, historical/current owner, authority and six named KG tables were reopened and hashed. |
| Maintained owner strict validation | passed | True | hydrate-owner | One owner, zero errors. |
| Native release admission | not_applicable | False | registry-row-1571 | No corrected candidate or release input is authored; no exporter admission is attempted. |

## Scientific And Domain Assessments

### Chemical form at the NCIT scope

identity: supported. Targets: hydrate-owner.

CAS 5794-13-8, the explicit NCI L-monohydrate synonym and formula identify the same hydrated material as the owner. The formula C4H8N2O3.H2O equals the owner's C4H10N2O4. The owner preserves L stereochemistry in its InChI; non-isomeric SMILES alone would be insufficient. This finding does not approve any complete NCIT SSSOM row or owner roles.

### Local registry assertion

identity: concern. Targets: registry-row-1571.

WITHHOLD. The prior MIM assertion and its KG imports cannot independently authenticate the local handle. NCIT identity evidence addresses a different object. The native proposal also retains obsolete parent wording. No replacement registry candidate is justified until the precise local handle has source identity evidence.

### All 13 SSSOM fields and historical method

provenance: concern. Targets: registry-row-1571.

The complete row was assessed, including identity, method, source, date, confidence, comment, CAS payload and absent validation receipt.

subject_id: MIM:0001410 is the stable maintained material owner; supported.
subject_label: L-Asparagine monohydrate agrees with the owner and NCIT chemical form; supported.
predicate_id: skos:exactMatch requires the separate KG object to denote this exact substance; not established.
object_id: kgmicrobe.compound:l-asparagine_monohydrate is observed in dependent mapping rows, without independent handle identity evidence in the inspected scope.
object_label: The matching label is lexical evidence, insufficient to authenticate the local object.
object_source: kgm:compound names the intended registry source; it is not a source declaration for this particular handle.
mapping_justification: semapv:ManualMappingCuration is inherited registry-row provenance, not proof of an authenticated local object. The owner's CAS_RN_LOOKUP concerns NCIT separately.
source: Union of historical MIM credits and current owner credits is traceable but dependent. The OLS URL concerns NCIT:C87433, not KG-local identity.
mapping_date: 2026-11-10 follows stable-ID adoption; no independent KG-handle verification on that date is established.
confidence: Inherited 0.99 is not endorsed or recalibrated by this assessment; its empirical calibration is not established.
comment: The retained broadMatch-subject and parent-NCIT wording conflicts with the verified exact hydrate concept. The appended registry-preservation sentence does not repair it.
other: CAS:5794-13-8 agrees with the verified material, but cannot independently prove the separate KG handle denotes that material.
validation_method: Empty in the native proposal; supplies no validation receipt and must not be read as an independent check.

## Findings

### unverified-registry-handle: Inspected KG handle evidence is MIM-dependent

major / open / confirmed; issue key: l-asparagine-registry-handle-1944.

The two KG mapping tables repeat or derive from MIM. No independently originating exact-handle identity declaration was established in this bounded evidence set. The gap, rather than a claim that the handle is false, prevents lifting the existing hold.

### stale-parent-comment: Native proposal preserves obsolete parent wording

major / open / confirmed; issue key: l-asparagine-parent-comment-1883.

The full native proposal still describes a broadMatch subject and parent NCIT:C87433, although the authoritative concept matches the exact hydrate. Appending the preservation comment does not remove the contradictory wording.

## Recommended Actions And Acceptance Checks

### authenticate-before-candidate

Retain the hold and obtain exact KG-local identity evidence before authoring a corrected full row.

- Pin an actual KG handle declaration or original source identity and its material semantics.
- Independently reassess all 13 fields of any new candidate, preserving the historical hold and sibling holds.
- Do not infer source-coordinate or organism claims from material identity.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| full-rows | reports/l_asparagine_registry_1883/row-evidence.json; withheld_canonical_row; historical_generated_row; native_registry_proposal; archived_sibling_holds | supports | Reopened all 13 fields from the physical original generation and original selected release. Canonical positions 1569, 1570 and 1571 remain WITHHOLD. The historical generation owner has the same bytes as the prospective maintained owner. |
| owner | data/ingredients/mapped/L-Asparagine_Monohydrate.yaml; MIM:0001410 | supports | The complete owner records NCIT:C87433, CAS 5794-13-8, C4H10N2O4, water-containing stereochemical InChI, and the L-monohydrate name. Its non-isomeric SMILES alone cannot establish L stereochemistry. |
| ncit | reports/l_asparagine_registry_1883/ncit-material-identity.json; NCIT:C87433, version 26.11e | supports | The retained original EVS response is active Asparagine Monohydrate, with CAS 5794-13-8, formula C4H8N2O3.H2O and the NCI FULL_SYN L-Asparagine Monohydrate. These establish hydrate identity at the NCIT scope; this synonym is not asserted to be an OWL exactSynonym. |
| kg-handle | reports/l_asparagine_registry_1883/row-evidence.json; kg_material_search | unknown | Both complete pinned KG mapping tables contain the local handle only in MIM-derived material rows. The three unified rows all cite the same reviewed-MIM manifest. The four named complete local node tables have no exact ID row. This bounded absence does not establish that the handle never existed. |
| strict | reports/l_asparagine_registry_1883/owner-strict.tsv; IngredientRecord | supports | The documented strict validator checked the one maintained owner with zero errors. |

## Limits And Additional Notes

- The four explicitly named local node files are a bounded observation, not coverage of all historical KG graphs or proof of nonexistence.
- The NCIT response is a retained 2026-12-09 original whose SHA-256 matches the shared catalog; catalog get failed, so no new shared retrieval or publication is claimed.
- The current pinned NCIT concept does not establish when historical curators verified it, or independently calibrate the inherited confidence value.
- The old and proposed full-row holds remain. No primary_mapping_methods adapter, paired review, release manifest, source binding, or graph write is produced.
- This is primary authorship; a separate skeptical review must not attribute independence to this author over these own findings.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T213549Z-l-asparagine-registry-primary
kind: batch
repository: CultureBotAI/MediaIngredientMech
title: Primary hold assessment for L-asparagine monohydrate registry row 1571
started_at: '2026-12-09T21:28:35Z'
finished_at: '2026-12-09T21:35:49Z'
reviewer:
  identity: Codex primary material-identity reviewer
  kind: agent
  model: GPT-Rosalind
  independence: self_review
  independence_basis: Authored this primary assessment and its evidence trace. This
    is not a second independent review or an approval of a self-authored corrected
    candidate; no candidate is created.
skill: .claude/skills/review-yaml-record/SKILL.md
completion: completed
verdict: needs_curation
native_verdict: WITHHOLD registry row 1571; SUPPORT separate NCIT hydrate identity
  only
scientific_review: true
summary: Keep the original row and native registry proposal withheld. NCIT:C87433
  supports the exact L-asparagine monohydrate form owned by MIM:0001410, but does
  not authenticate the separate KG-local handle. The inspected KG mapping evidence
  derives from the original MIM assertion, and the proposed full row retains stale
  parent wording. A corrected 13-field registry candidate is not warranted on the
  present evidence.
source:
  git_revision: a61317dce40759b9964153eaca58290c3f9e73f9
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: conf/record_review.yaml
    sha256: 07a8fa6d17ee664c7a2bc2d5b5821bd106f6aa454299b4f3e0440176876cd82e
    role: context
  - path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    sha256: 82f9cbcd49b0c111ef6c9dc9a156bdb80e5ea9dc14228e85cf883439e0e3d388
    role: target
  - path: docs/record-review-profile.md
    sha256: da17e2048a13514a422bc94bd2f8d48943cffc5689b96e3f07da26423248d1a7
    role: context
  - path: docs/record-reviews.md
    sha256: 452a19ab688276747b7c4308523a14d4d99c1c39ef6909ae8a90b85b7a9b3e9b
    role: context
  - path: reports/l_asparagine_registry_1883/held-row.tsv
    sha256: ceaf87ca8b0e61e3a2dcb715f666a389c4fa5fc8fe5c2844251c4ca8abcf53f0
    role: context
  - path: reports/l_asparagine_registry_1883/native-proposal.tsv
    sha256: 5afd6c6899d877c77406b5f6a0032bb940cfba32dcfcd669713f19c816207886
    role: context
  - path: reports/l_asparagine_registry_1883/ncit-material-identity.json
    sha256: e0d35668b2a7a56db8df8703ec1338eda3f97be3946ac6e52d285b5bfff76fe6
    role: context
  - path: reports/l_asparagine_registry_1883/owner-strict.tsv
    sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
    role: context
  - path: reports/l_asparagine_registry_1883/row-evidence.json
    sha256: 3ea002b3e26337790fcc80545f1058fd43bd34ecd0413550180b0d6226ae2966
    role: target
  - path: reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json
    sha256: 4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/inspect_l_asparagine_registry_1883.py
    sha256: 8994af02f7aec69f2cbc4112738d892bd6d368cc176ae56075da2d5eae6e2680
    role: context
  - path: scripts/adhoc/save_l_asparagine_held_review.py
    sha256: 6c9b84f4fd106933857f6a044c3265221bbe2a2ca01047c2807513a6868e9d06
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
targets:
- target_id: registry-row-1571
  path: reports/l_asparagine_registry_1883/row-evidence.json
  label: Complete native registry proposal for held row 1571
  kind: snapshot_row
  selector: $.native_registry_proposal
  semantic_digest:
    algorithm: sha256
    sha256: 3592f9cc7482a42f6ecae5677a3af15e4d5a832981aea1906d6692d5a9714ea7
    description: SHA-256 of sorted-key compact UTF-8 JSON for all 13 SSSOM fields,
      ensure_ascii=false.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    role: maintained material owner
- target_id: hydrate-owner
  path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
  label: MIM:0001410 chemical form compared with NCIT:C87433
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    role: maintained material owner
scope:
  description: One existing registry assertion and the chemical identity of its one
    maintained owner.
  selection: Canonical held row 1571 and the exact full native proposal at a61317d;
    owner NCIT comparison is a distinct target.
  coverage: full
  population_size: 2
  reviewed_target_ids:
  - registry-row-1571
  - hydrate-owner
  exclusions:
  - target: Other release rows, including sibling rows 1569 and 1570
    reason: Existing WITHHOLD decisions are preserved; no full-row admission for those
      siblings is assessed.
  - target: Source occurrences, coordinates, organism associations, recipes and conditions
    reason: Outside material-identity and row-provenance scope.
checks:
- check_id: original-trace
  name: Original full-row and authority readback
  status: passed
  required: true
  summary: Physical original generation, selected release, historical/current owner,
    authority and six named KG tables were reopened and hashed.
  command: scripts/adhoc/inspect_l_asparagine_registry_1883.py (input paths and hashes
    in row-evidence.json)
  exit_code: 0
  target_ids:
  - registry-row-1571
  - hydrate-owner
  evidence_ids:
  - full-rows
  - owner
  - ncit
  - kg-handle
- check_id: owner-strict
  name: Maintained owner strict validation
  status: passed
  required: true
  summary: One owner, zero errors.
  command: scripts/validate_strict.py data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
    --out reports/l_asparagine_registry_1883/owner-strict.tsv
  exit_code: 0
  target_ids:
  - hydrate-owner
  evidence_ids:
  - strict
- check_id: binding-admission
  name: Native release admission
  status: not_applicable
  required: false
  summary: No corrected candidate or release input is authored; no exporter admission
    is attempted.
  target_ids:
  - registry-row-1571
evidence:
- evidence_id: full-rows
  reference: reports/l_asparagine_registry_1883/row-evidence.json
  kind: primary_source
  support: supports
  locator: withheld_canonical_row; historical_generated_row; native_registry_proposal;
    archived_sibling_holds
  summary: Reopened all 13 fields from the physical original generation and original
    selected release. Canonical positions 1569, 1570 and 1571 remain WITHHOLD. The
    historical generation owner has the same bytes as the prospective maintained owner.
  accessed_at: '2026-12-09T21:35:49Z'
  snapshot_sha256: 3ea002b3e26337790fcc80545f1058fd43bd34ecd0413550180b0d6226ae2966
- evidence_id: owner
  reference: data/ingredients/mapped/L-Asparagine_Monohydrate.yaml
  kind: record_content
  support: supports
  locator: MIM:0001410
  summary: The complete owner records NCIT:C87433, CAS 5794-13-8, C4H10N2O4, water-containing
    stereochemical InChI, and the L-monohydrate name. Its non-isomeric SMILES alone
    cannot establish L stereochemistry.
  accessed_at: '2026-12-09T21:35:49Z'
  snapshot_sha256: 82f9cbcd49b0c111ef6c9dc9a156bdb80e5ea9dc14228e85cf883439e0e3d388
- evidence_id: ncit
  reference: reports/l_asparagine_registry_1883/ncit-material-identity.json
  kind: authority
  support: supports
  locator: NCIT:C87433, version 26.11e
  summary: The retained original EVS response is active Asparagine Monohydrate, with
    CAS 5794-13-8, formula C4H8N2O3.H2O and the NCI FULL_SYN L-Asparagine Monohydrate.
    These establish hydrate identity at the NCIT scope; this synonym is not asserted
    to be an OWL exactSynonym.
  accessed_at: '2026-12-09T21:35:49Z'
  snapshot_sha256: e0d35668b2a7a56db8df8703ec1338eda3f97be3946ac6e52d285b5bfff76fe6
- evidence_id: kg-handle
  reference: reports/l_asparagine_registry_1883/row-evidence.json
  kind: search
  support: unknown
  locator: kg_material_search
  summary: Both complete pinned KG mapping tables contain the local handle only in
    MIM-derived material rows. The three unified rows all cite the same reviewed-MIM
    manifest. The four named complete local node tables have no exact ID row. This
    bounded absence does not establish that the handle never existed.
  accessed_at: '2026-12-09T21:35:49Z'
  snapshot_sha256: 3ea002b3e26337790fcc80545f1058fd43bd34ecd0413550180b0d6226ae2966
  search_scope: 'Exact handle ID in six complete named physical tables, including
    ignored inputs: two pinned KG mapping tables plus local mediadive, metatraits,
    microbedecoder and metatraits_gtdb nodes.tsv. Paths, hashes, row counts and matching
    chemical rows are retained. This is not an all-history KG search.'
- evidence_id: strict
  reference: reports/l_asparagine_registry_1883/owner-strict.tsv
  kind: validation
  support: supports
  locator: IngredientRecord
  summary: The documented strict validator checked the one maintained owner with zero
    errors.
  accessed_at: '2026-12-09T21:35:49Z'
  snapshot_sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
assessments:
- assessment_id: hydrate-identity
  area: identity
  topic: Chemical form at the NCIT scope
  outcome: supported
  summary: CAS 5794-13-8, the explicit NCI L-monohydrate synonym and formula identify
    the same hydrated material as the owner. The formula C4H8N2O3.H2O equals the owner's
    C4H10N2O4. The owner preserves L stereochemistry in its InChI; non-isomeric SMILES
    alone would be insufficient. This finding does not approve any complete NCIT SSSOM
    row or owner roles.
  target_ids:
  - hydrate-owner
  evidence_ids:
  - owner
  - ncit
  - full-rows
- assessment_id: disposition
  area: identity
  topic: Local registry assertion
  outcome: concern
  summary: WITHHOLD. The prior MIM assertion and its KG imports cannot independently
    authenticate the local handle. NCIT identity evidence addresses a different object.
    The native proposal also retains obsolete parent wording. No replacement registry
    candidate is justified until the precise local handle has source identity evidence.
  target_ids:
  - registry-row-1571
  evidence_ids:
  - full-rows
  - kg-handle
  - ncit
  dimensions:
  - name: predicate_semantics
    value: skos
    definition: Exact identity must hold for the selected local object.
    evidence_ids:
    - full-rows
  - name: candidate_disposition
    value: WITHHOLD
    definition: Applies only to the exact full 13-field native registry proposal.
    evidence_ids:
    - full-rows
    - kg-handle
  - name: corrected_candidates_created
    value: '0'
    definition: No chemically under-supported replacement row is proposed.
    evidence_ids:
    - kg-handle
- assessment_id: full-row-provenance
  area: provenance
  topic: All 13 SSSOM fields and historical method
  outcome: concern
  summary: The complete row was assessed, including identity, method, source, date,
    confidence, comment, CAS payload and absent validation receipt.
  details: 'subject_id: MIM:0001410 is the stable maintained material owner; supported.

    subject_label: L-Asparagine monohydrate agrees with the owner and NCIT chemical
    form; supported.

    predicate_id: skos:exactMatch requires the separate KG object to denote this exact
    substance; not established.

    object_id: kgmicrobe.compound:l-asparagine_monohydrate is observed in dependent
    mapping rows, without independent handle identity evidence in the inspected scope.

    object_label: The matching label is lexical evidence, insufficient to authenticate
    the local object.

    object_source: kgm:compound names the intended registry source; it is not a source
    declaration for this particular handle.

    mapping_justification: semapv:ManualMappingCuration is inherited registry-row
    provenance, not proof of an authenticated local object. The owner''s CAS_RN_LOOKUP
    concerns NCIT separately.

    source: Union of historical MIM credits and current owner credits is traceable
    but dependent. The OLS URL concerns NCIT:C87433, not KG-local identity.

    mapping_date: 2026-11-10 follows stable-ID adoption; no independent KG-handle
    verification on that date is established.

    confidence: Inherited 0.99 is not endorsed or recalibrated by this assessment;
    its empirical calibration is not established.

    comment: The retained broadMatch-subject and parent-NCIT wording conflicts with
    the verified exact hydrate concept. The appended registry-preservation sentence
    does not repair it.

    other: CAS:5794-13-8 agrees with the verified material, but cannot independently
    prove the separate KG handle denotes that material.

    validation_method: Empty in the native proposal; supplies no validation receipt
    and must not be read as an independent check.'
  target_ids:
  - registry-row-1571
  evidence_ids:
  - full-rows
  - kg-handle
  - ncit
  - owner
findings:
- finding_id: unverified-registry-handle
  issue_key: l-asparagine-registry-handle-1944
  category: provenance
  severity: major
  status: open
  certainty: confirmed
  title: Inspected KG handle evidence is MIM-dependent
  description: The two KG mapping tables repeat or derive from MIM. No independently
    originating exact-handle identity declaration was established in this bounded
    evidence set. The gap, rather than a claim that the handle is false, prevents
    lifting the existing hold.
  target_ids:
  - registry-row-1571
  field_paths:
  - object_id
  - predicate_id
  - source
  - mapping_justification
  ownership_note: The maintained MIM owner is named on the target. Independent identity
    of this local handle belongs to the KG producer/registry contract, not the MIM-imported
    mappings.
  evidence_ids:
  - kg-handle
  - full-rows
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1944
- finding_id: stale-parent-comment
  issue_key: l-asparagine-parent-comment-1883
  category: consistency
  severity: major
  status: open
  certainty: confirmed
  title: Native proposal preserves obsolete parent wording
  description: The full native proposal still describes a broadMatch subject and parent
    NCIT:C87433, although the authoritative concept matches the exact hydrate. Appending
    the preservation comment does not remove the contradictory wording.
  target_ids:
  - registry-row-1571
  field_paths:
  - comment
  evidence_ids:
  - full-rows
  - ncit
  - owner
  ownership_note: The native reviewed-SSSOM proposal inherits historical registry
    comments. Corrected comment provenance must be authored alongside any future complete
    candidate, while preserving the maintained owner.
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1883
actions:
- action_id: authenticate-before-candidate
  description: Retain the hold and obtain exact KG-local identity evidence before
    authoring a corrected full row.
  finding_ids:
  - unverified-registry-handle
  - stale-parent-comment
  target_ids:
  - registry-row-1571
  ownership_note: A future registry correction needs the KG producer/registry identity
    contract plus the maintained MIM owner; generated release rows are not edited
    here.
  acceptance_checks:
  - Pin an actual KG handle declaration or original source identity and its material
    semantics.
  - Independently reassess all 13 fields of any new candidate, preserving the historical
    hold and sibling holds.
  - Do not infer source-coordinate or organism claims from material identity.
limitations:
- The four explicitly named local node files are a bounded observation, not coverage
  of all historical KG graphs or proof of nonexistence.
- The NCIT response is a retained 2026-12-09 original whose SHA-256 matches the shared
  catalog; catalog get failed, so no new shared retrieval or publication is claimed.
- The current pinned NCIT concept does not establish when historical curators verified
  it, or independently calibrate the inherited confidence value.
- The old and proposed full-row holds remain. No primary_mapping_methods adapter,
  paired review, release manifest, source binding, or graph write is produced.
- This is primary authorship; a separate skeptical review must not attribute independence
  to this author over these own findings.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1883
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1944
- https://api-evsrest.nci.nih.gov/api/v1/concept/ncit/C87433
tags:
- l-asparagine-monohydrate
- registry-row
- primary-review
- withhold
- material-only
```
