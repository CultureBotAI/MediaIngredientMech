# Correction: withhold the original Ardacin B row's mapping method

- Review: 20261209T222845Z-ardacin-original-method-withhold
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T22:28:45Z
- Finished UTC: 2026-12-09T22:28:45Z
- Reviewer: Codex independent skeptical material-identity reviewer (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

WITHHOLD the complete original row because its human-performed mapping-method provenance is not established. The named-material registry identity remains supported. This append-only correction retracts my first full-row SUPPORT and its incorrect claim that ManualMappingCuration does not imply human-only provenance; the first pair remains immutable.

## Scope And Provenance

Full 13-field candidate, including exact material identity and method provenance.

Selection: reports/ardacin_registry_identity_20261209/proposal.json#proposed_row; 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 7d5f8ab08a6ca65c110bef7df878092ff5b6e873.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| registry-row | reports/ardacin_registry_identity_20261209/proposal.json # proposed_row | snapshot_row | Ardacin B complete registry identity row |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Original immutable evidence and full-row recheck | passed | True | registry-row | Reopened every recorded original Git blob, checked original authority bytes, exact candidate TSV/JSON and full-row digest, unchanged owner and empty ancillary fields. |
| Release admission | not_applicable | False | registry-row | No release enrollment, graph write or source binding. |

## Scientific And Domain Assessments

### Declared local named-material identity

identity: supported. Targets: registry-row.

The producer's declaration predates MIM's explicit import of the same named B-component handle. The unique permanent owner retains that exact identifier. This is an evidenced same-material registry lineage, not a label-only or generic-parent inference. These original bytes were rechecked in this assessment; no prior scientific vote determines the conclusion.

### Complete-row disposition including method

provenance: concern. Targets: registry-row.

WITHHOLD the complete exact candidate. WITHHOLD: semapv:ManualMappingCuration has a human-performed definition in SEMAPV. The new candidate and its current judgments are agent-authored, with no documented human mapping judgment. Broader SSSOM narrative wording and a repository grading convention cannot establish that provenance. My first review's contrary statement was incorrect.

### Individual assessment of all 13 fields

provenance: concern. Targets: registry-row.

All identifiers, labels, predicate, method, provenance, date, confidence, comment and empty ancillary fields were reassessed for the selected bytes.

subject_id: MIM:0000376 identifies the single active maintained Ardacin B owner; the original mint and lifecycle evidence were reopened.
subject_label: Ardacin B retains the specific B component in the original import and permanent record.
predicate_id: skos:exactMatch is supported at the declared local named-material scope. It does not assert exact identity to a generic complex or to a parent class.
object_id: kgmicrobe.compound:ardacin_b is the exact independently originating KG declaration and the exact imported/retained MIM identifier.
object_label: Ardacin B preserves the original declared ardacin B designation, with only initial capitalization differing.
object_source: kgm:compound is the local registry source used for this preserved compound handle.
mapping_justification: WITHHOLD: semapv:ManualMappingCuration has a human-performed definition in SEMAPV. The new candidate and its current judgments are agent-authored, with no documented human mapping judgment. Broader SSSOM narrative wording and a repository grading convention cannot establish that provenance. My first review's contrary statement was incorrect.
source: Both exact commit locators and their original bytes were reopened. They substantiate the local declaration and explicit import; the proposal separately pins the unchanged permanent owner.
mapping_date: 2026-12-09 records the present re-evaluation, without asserting that the original declaration or import occurred then.
confidence: Empty, so no calibrated probability is asserted or inherited.
comment: The narrow declaration/import/retention chain is supported by original evidence. It does not certify unrelated owner or source annotations.
other: Empty; no synonym or additional identity payload is introduced.
validation_method: Empty; no historical validation stamp is inherited. The new review remains separately attributed.

## Findings

### human-method-not-established: Original candidate overstates human mapping-method provenance

major / open / confirmed; issue key: ardacin-manual-method-1954.

ManualMappingCuration has a human-performed term definition, while this new assertion is agent-authored. My initial review incorrectly discounted that definition. The material identity itself is still supported.

## Recommended Actions And Acceptance Checks

### review-honest-method-successor

Retain this exact full-row hold and independently assess any separately authored method successor.

- Select a method whose definition matches the actual agent process.
- Give the successor its own complete-row digest and independent full-row assessments.
- Retain the original candidate, first pair and historical release holds.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| candidate | reports/ardacin_registry_identity_20261209/proposal.json | supports | Complete native target, not a digest-only record; all 13 fields are explicitly assessed. |
| identity | reports/ardacin_registry_skeptic_20261209/evidence.json | supports | Independent original KG declarations and MIM import/current owner with exact file digests; scientific votes are not identity evidence. |
| method | reports/ardacin_registry_skeptic_20261209/method-authority.json | refutes | Pinned original SEMAPV and SSSOM definitions distinguish human-performed manual curation from reviewing an existing specified mapping. The conflicting broader narrative wording is explicitly retained. |
| owner | data/ingredients/mapped/Ardacin_B.yaml | supports | The frozen permanent owner still carries the same specific name and local identifier. |
| earlier-error | reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.yaml | context_only | Retained erroneous first full-row SUPPORT; used only to identify this review correction, never to establish scientific identity or method correctness. |
| repository-convention | src/mediaingredientmech/sssom_grading.py | context_only | The writer maps nonlexical judgment grades to ManualMappingCuration; this implementation convention does not prove a human performed the new mapping review. |

## Limits And Additional Notes

- This is the same independent skeptic, not a second reviewer independent of the first skeptic pair.
- Only the named local material identity and complete row metadata are assessed; unrelated chemical-parent or source claims are not recertified.
- Method choice describes the actual specified-pair review. It does not assert human curation, a calibrated confidence, or selection of the best ontology target among alternatives.
- Original candidate, first review and historical release holds remain unchanged. No release or source admission is performed.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T222845Z-ardacin-original-method-withhold
kind: record
repository: CultureBotAI/MediaIngredientMech
title: 'Correction: withhold the original Ardacin B row''s mapping method'
started_at: '2026-12-09T22:28:45Z'
finished_at: '2026-12-09T22:28:45Z'
reviewer:
  identity: Codex independent skeptical material-identity reviewer
  kind: agent
  model: GPT-Rosalind
  independence: independent
  independence_basis: Did not author either candidate. Independently read original
    material and method authorities. This is the same skeptic correcting an earlier
    own method assessment, not an additional independent reviewer; no primary or historical
    vote is used as evidence of correctness.
skill: .claude/skills/review-sssom-output/SKILL.md
completion: completed
verdict: needs_curation
native_verdict: WITHHOLD complete proposed row 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6;
  SUPPORT named-material registry identity only
scientific_review: true
summary: WITHHOLD the complete original row because its human-performed mapping-method
  provenance is not established. The named-material registry identity remains supported.
  This append-only correction retracts my first full-row SUPPORT and its incorrect
  claim that ManualMappingCuration does not imply human-only provenance; the first
  pair remains immutable.
source:
  git_revision: 7d5f8ab08a6ca65c110bef7df878092ff5b6e873
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: conf/record_review.yaml
    sha256: 07a8fa6d17ee664c7a2bc2d5b5821bd106f6aa454299b4f3e0440176876cd82e
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/Ardacin_B.yaml
    sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
    role: context
  - path: docs/record-review-profile.md
    sha256: da17e2048a13514a422bc94bd2f8d48943cffc5689b96e3f07da26423248d1a7
    role: context
  - path: reports/ardacin_registry_identity_20261209/candidate-row.tsv
    sha256: 3d9e8488f3eb119248a84ad62ea97d71cbdcf2dff56db0a70c818aa3228dc835
    role: context
  - path: reports/ardacin_registry_identity_20261209/proposal.json
    sha256: efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d
    role: target
  - path: reports/ardacin_registry_skeptic_20261209/evidence.json
    sha256: 7bedea20238ed1a0caf8f598bc2af0be5a0dd97de3cd3fa2c5c071bfd8144fcf
    role: context
  - path: reports/ardacin_registry_skeptic_20261209/method-authority.json
    sha256: 4902c611ade130bb2aae53dd8fbb92a9596267c7d3aa104b6aa3e823fe54a881
    role: context
  - path: reports/ardacin_registry_skeptic_20261209/owner-strict.tsv
    sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
    role: context
  - path: reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.md
    sha256: c7ad2d42a1b23b2568df4785c9ee91425238b7af2fa73d67c92fd9843fa13013
    role: context
  - path: reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.yaml
    sha256: 30d63ca6d12d17b74679f8fe435c60e23424555b48cf6383876830d39d3d7141
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/capture_ardacin_method_authority.py
    sha256: 28e6ec6fbda6bd05f0a3b695153014470f49359b77fae2ba53b371013b444f1d
    role: context
  - path: scripts/adhoc/save_ardacin_method_successor.py
    sha256: b885abb717ad016da8fe165bd5466baf0da44ab60e7c9464735a53a9b0611c3e
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
  - path: src/mediaingredientmech/sssom_grading.py
    sha256: 20990cc1285000213201b3b0b2419c6251f450c3ffb175c235f53314ccc3d11c
    role: context
targets:
- target_id: registry-row
  kind: snapshot_row
  path: reports/ardacin_registry_identity_20261209/proposal.json
  selector: proposed_row
  label: Ardacin B complete registry identity row
  semantic_digest:
    algorithm: sha256
    sha256: 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
    description: Native payload_sha256 over all 13 proposed_row string fields.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Ardacin_B.yaml
    role: Maintained permanent material owner
scope:
  description: Full 13-field candidate, including exact material identity and method
    provenance.
  selection: reports/ardacin_registry_identity_20261209/proposal.json#proposed_row;
    03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - registry-row
  exclusions:
  - target: Historical release decisions and old candidate admissions
    reason: Preserved. A new judgment does not enroll or publish a row.
  - target: Parent, structure, purity, roles, organisms, occurrences, preparations
      and conditions
    reason: Outside the local material-identity assertion and its row provenance.
checks:
- check_id: original-material-and-method-recheck
  name: Original immutable evidence and full-row recheck
  status: passed
  required: true
  summary: Reopened every recorded original Git blob, checked original authority bytes,
    exact candidate TSV/JSON and full-row digest, unchanged owner and empty ancillary
    fields.
  command: PYTHONPATH=src:. python scripts/adhoc/save_ardacin_method_successor.py
    --decision original-hold --kg <pinned KG checkout>
  exit_code: 0
  target_ids:
  - registry-row
  evidence_ids:
  - candidate
  - identity
  - method
  - owner
- check_id: release-admission
  name: Release admission
  status: not_applicable
  required: false
  summary: No release enrollment, graph write or source binding.
  target_ids:
  - registry-row
evidence:
- evidence_id: candidate
  reference: reports/ardacin_registry_identity_20261209/proposal.json
  kind: record_content
  support: supports
  summary: Complete native target, not a digest-only record; all 13 fields are explicitly
    assessed.
  accessed_at: '2026-12-09T22:28:45Z'
  snapshot_sha256: efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d
- evidence_id: identity
  reference: reports/ardacin_registry_skeptic_20261209/evidence.json
  kind: primary_source
  support: supports
  summary: Independent original KG declarations and MIM import/current owner with
    exact file digests; scientific votes are not identity evidence.
  accessed_at: '2026-12-09T22:28:45Z'
  snapshot_sha256: 7bedea20238ed1a0caf8f598bc2af0be5a0dd97de3cd3fa2c5c071bfd8144fcf
- evidence_id: method
  reference: reports/ardacin_registry_skeptic_20261209/method-authority.json
  kind: authority
  support: refutes
  summary: Pinned original SEMAPV and SSSOM definitions distinguish human-performed
    manual curation from reviewing an existing specified mapping. The conflicting
    broader narrative wording is explicitly retained.
  accessed_at: '2026-12-09T22:28:45Z'
  snapshot_sha256: 4902c611ade130bb2aae53dd8fbb92a9596267c7d3aa104b6aa3e823fe54a881
- evidence_id: owner
  reference: data/ingredients/mapped/Ardacin_B.yaml
  kind: record_content
  support: supports
  summary: The frozen permanent owner still carries the same specific name and local
    identifier.
  accessed_at: '2026-12-09T22:28:45Z'
  snapshot_sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
- evidence_id: earlier-error
  reference: reviews/structured/20261209T221913Z-ardacin-registry-skeptic/review.yaml
  kind: prior_review
  support: context_only
  summary: Retained erroneous first full-row SUPPORT; used only to identify this review
    correction, never to establish scientific identity or method correctness.
  accessed_at: '2026-12-09T22:28:45Z'
  snapshot_sha256: 30d63ca6d12d17b74679f8fe435c60e23424555b48cf6383876830d39d3d7141
- evidence_id: repository-convention
  reference: src/mediaingredientmech/sssom_grading.py
  kind: record_content
  support: context_only
  summary: The writer maps nonlexical judgment grades to ManualMappingCuration; this
    implementation convention does not prove a human performed the new mapping review.
  accessed_at: '2026-12-09T22:28:45Z'
  snapshot_sha256: 20990cc1285000213201b3b0b2419c6251f450c3ffb175c235f53314ccc3d11c
assessments:
- assessment_id: material-identity
  area: identity
  topic: Declared local named-material identity
  outcome: supported
  summary: The producer's declaration predates MIM's explicit import of the same named
    B-component handle. The unique permanent owner retains that exact identifier.
    This is an evidenced same-material registry lineage, not a label-only or generic-parent
    inference. These original bytes were rechecked in this assessment; no prior scientific
    vote determines the conclusion.
  target_ids:
  - registry-row
  evidence_ids:
  - candidate
  - identity
  - owner
- assessment_id: disposition
  area: provenance
  topic: Complete-row disposition including method
  outcome: concern
  summary: 'WITHHOLD the complete exact candidate. WITHHOLD: semapv:ManualMappingCuration
    has a human-performed definition in SEMAPV. The new candidate and its current
    judgments are agent-authored, with no documented human mapping judgment. Broader
    SSSOM narrative wording and a repository grading convention cannot establish that
    provenance. My first review''s contrary statement was incorrect.'
  target_ids:
  - registry-row
  evidence_ids:
  - candidate
  - identity
  - method
  - owner
  dimensions:
  - name: candidate_disposition
    value: WITHHOLD
    definition: Applies to this complete 13-field digest only; no release permission
      is implied.
    evidence_ids:
    - candidate
    - method
  - name: predicate_semantics
    value: skos
    definition: Same named material at the preserved B-component/local-registry scope.
    evidence_ids:
    - identity
    - candidate
- assessment_id: all-fields
  area: provenance
  topic: Individual assessment of all 13 fields
  outcome: concern
  summary: All identifiers, labels, predicate, method, provenance, date, confidence,
    comment and empty ancillary fields were reassessed for the selected bytes.
  details: 'subject_id: MIM:0000376 identifies the single active maintained Ardacin
    B owner; the original mint and lifecycle evidence were reopened.

    subject_label: Ardacin B retains the specific B component in the original import
    and permanent record.

    predicate_id: skos:exactMatch is supported at the declared local named-material
    scope. It does not assert exact identity to a generic complex or to a parent class.

    object_id: kgmicrobe.compound:ardacin_b is the exact independently originating
    KG declaration and the exact imported/retained MIM identifier.

    object_label: Ardacin B preserves the original declared ardacin B designation,
    with only initial capitalization differing.

    object_source: kgm:compound is the local registry source used for this preserved
    compound handle.

    mapping_justification: WITHHOLD: semapv:ManualMappingCuration has a human-performed
    definition in SEMAPV. The new candidate and its current judgments are agent-authored,
    with no documented human mapping judgment. Broader SSSOM narrative wording and
    a repository grading convention cannot establish that provenance. My first review''s
    contrary statement was incorrect.

    source: Both exact commit locators and their original bytes were reopened. They
    substantiate the local declaration and explicit import; the proposal separately
    pins the unchanged permanent owner.

    mapping_date: 2026-12-09 records the present re-evaluation, without asserting
    that the original declaration or import occurred then.

    confidence: Empty, so no calibrated probability is asserted or inherited.

    comment: The narrow declaration/import/retention chain is supported by original
    evidence. It does not certify unrelated owner or source annotations.

    other: Empty; no synonym or additional identity payload is introduced.

    validation_method: Empty; no historical validation stamp is inherited. The new
    review remains separately attributed.'
  target_ids:
  - registry-row
  evidence_ids:
  - candidate
  - identity
  - method
  - owner
findings:
- finding_id: human-method-not-established
  issue_key: ardacin-manual-method-1954
  category: provenance
  severity: major
  status: open
  certainty: confirmed
  title: Original candidate overstates human mapping-method provenance
  description: ManualMappingCuration has a human-performed term definition, while
    this new assertion is agent-authored. My initial review incorrectly discounted
    that definition. The material identity itself is still supported.
  target_ids:
  - registry-row
  field_paths:
  - proposed_row.mapping_justification
  evidence_ids:
  - method
  - candidate
  - earlier-error
  ownership_note: The candidate author owns new method metadata; this skeptic owns
    correcting the first review. Historical rows and immutable pairs are preserved.
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1954
actions:
- action_id: review-honest-method-successor
  description: Retain this exact full-row hold and independently assess any separately
    authored method successor.
  finding_ids:
  - human-method-not-established
  target_ids:
  - registry-row
  ownership_note: Candidate author and independent reviewer; no release mutation here.
  acceptance_checks:
  - Select a method whose definition matches the actual agent process.
  - Give the successor its own complete-row digest and independent full-row assessments.
  - Retain the original candidate, first pair and historical release holds.
related_reviews:
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T221913Z-ardacin-registry-skeptic
  relationship: Corrects the earlier complete-row method judgment; original pair is
    retained. Chemical identity rests on independently reopened originals.
limitations:
- This is the same independent skeptic, not a second reviewer independent of the first
  skeptic pair.
- Only the named local material identity and complete row metadata are assessed; unrelated
  chemical-parent or source claims are not recertified.
- Method choice describes the actual specified-pair review. It does not assert human
  curation, a calibrated confidence, or selection of the best ontology target among
  alternatives.
- Original candidate, first review and historical release holds remain unchanged.
  No release or source admission is performed.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1954
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1949
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1951
tags:
- ardacin-b
- independent-skeptic
- mapping-method
- material-only
- append-only-correction
```
