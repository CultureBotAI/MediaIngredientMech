# Independent skeptical assessment of the Ardacin B local-registry identity row

- Review: 20261209T221913Z-ardacin-registry-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T22:17:48Z
- Finished UTC: 2026-12-09T22:19:13Z
- Reviewer: Codex independent skeptical material-identity reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

SUPPORT the complete 13-field proposal connecting MIM:0000376 to kgmicrobe.compound:ardacin_b. The original KG producer explicitly assigned the named Ardacin B material that handle before MIM imported it. The import, retained local identifier and unique permanent owner form an evidenced identity chain. Both sides preserve the specific B component; this row does not assert identity to a generic Ardacin complex. The new provenance, date, empty confidence and narrow comment are supported at this scope. Historical holds remain unchanged.

## Scope And Provenance

One complete 13-field local-registry identity proposal and the evidence needed to assess it.

Selection: 89cb43e510825dc29036997f95c29eb7f5bd8979:reports/ardacin_registry_identity_20261209/proposal.json#proposed_row; complete native payload digest 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 89cb43e510825dc29036997f95c29eb7f5bd8979.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| registry-row | reports/ardacin_registry_identity_20261209/proposal.json # proposed_row | snapshot_row | Ardacin B registry identity: complete 13-field candidate |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Independent original declaration and import readback | passed | True | registry-row | Reopened original Git blobs, confirmed one declaration at line 79, inspected native declaration consumption and namespace migration, checked unique permanent owner/mint, and compared all candidate fields. |
| Strict validation of the frozen owner | passed | True | registry-row | One maintained owner, zero strict errors. This is structural validation, not scientific approval of its unrelated claims. |
| Release admission | not_applicable | False | registry-row | Assessment only; no enrollment, replacement release input or graph output is authored. |

## Scientific And Domain Assessments

### Named-material identity and exact local-registry predicate

identity: supported. Targets: registry-row.

SUPPORT. The independent producer declaration is stronger than a shared label or a downstream copy of MIM: KG assigned the exact handle to Ardacin B, and MIM explicitly imported and retained that handle. The permanent subject resolves uniquely to that imported owner. The selected predicate expresses the same named local material at the preserved B-component scope. The absence of an independently recertified molecular structure does not turn this particular registry-lineage assertion into a generic-parent or mixture assertion.

### All 13 proposed SSSOM fields

provenance: supported. Targets: registry-row.

The complete row has been assessed: identifiers, labels, predicate, object source, method, original evidence, new curation date, empty confidence, narrow comment and empty ancillary payloads are coherent.

subject_id: MIM:0000376 resolves uniquely to the pinned Ardacin B owner, has one active mint row and no terminal lifecycle event.
subject_label: Ardacin B equals the import and permanent-owner preferred term and preserves the B component boundary.
predicate_id: skos:exactMatch is warranted for the explicitly declared local material identifier retained by this owner. It does not map the component to a generic complex or chemical parent.
object_id: kgmicrobe.compound:ardacin_b is an original KG declaration, preceded by KGM:ardacin_b and preserved by the typed namespace migration. The MIM import explicitly records that same handle.
object_label: Ardacin B differs from the original declared ardacin B only in initial capitalization; the distinguishing B component designation is unchanged.
object_source: kgm:compound identifies the local compound registry in the repository's established SSSOM convention. It is not presented as ChEBI or NCIT authority.
mapping_justification: semapv:ManualMappingCuration describes the new explicitly authored mapping decision and its selected original evidence. The helper assembles the reviewed fields; this value does not imply human-only review, independent chemical structure determination or a lookup into an external ontology.
source: Both commit-pinned locators were reopened: the original KG table's exact line 79 and the first MIM owner import. They independently support the declaration and import steps of the comment. The frozen current owner is additionally pinned by the proposal and this assessment.
mapping_date: 2026-12-09 is the date of this newly prepared assertion, consistent with the proposal commit. It is not claimed to be the original declaration or import date.
confidence: Empty: no numerical calibration or probability is supplied by the original identifier chain, and none is asserted by this candidate.
comment: Each clause is supported: KG declared the local identifier; MIM imported it; the exact permanent owner still retains it. It makes no parent, role, source-occurrence, purity or validation claim.
other: Empty: no additional synonym or auxiliary payload requires identity authorization.
validation_method: Empty: no prior validation stamp or historical review is inherited. This new native review is a separate artifact.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| candidate | reports/ardacin_registry_identity_20261209/proposal.json; proposed_row | supports | Exact complete row; independently parsed TSV and structured JSON agree in all 13 fields and match the requested semantic digest. |
| originals | reports/ardacin_registry_skeptic_20261209/evidence.json; original_git_inputs; material_declaration; imported_material; chronology | supports | Original KG declaration and native namespace/consumer establish the local named material before the MIM import. The trace retains immutable Git pins, full-file digests and material-only projections; no historical vote supplies this identity judgment. |
| owner | data/ingredients/mapped/Ardacin_B.yaml; mim_id; identifier; preferred_term; retained import history | supports | The frozen permanent owner has the same named B component and the exact identifier it explicitly imported; proposal and current review-base bytes are identical. |
| mint | data/ids/mim_id_registry.tsv; MIM:0000376 | supports | The permanent identifier has one active mint row labeled Ardacin B. Minting alone is not scientific identity evidence; it resolves the subject of the separately evidenced chain. |
| lifecycle | data/ids/mim_id_lifecycle.tsv; MIM:0000376 | supports | The complete pinned lifecycle ledger contains no terminal event for this permanent subject. |
| semantics | MAPPING_SEMANTICS.md; Sections 1 and 2, own-identifier and registry-row contract | supports | An independently evidenced retained local primary has its own exact registry row; the permanent identity and any asymmetric ontology assertion remain separate claims. |
| strict | reports/ardacin_registry_skeptic_20261209/owner-strict.tsv; IngredientRecord | supports | Persisted header-only strict-validation output: no errors for the one owner. |

## Limits And Additional Notes

- Support is scoped to the declared named material and retained local identifier. It does not validate unrelated contextual annotations in the original KG record or the whole MIM owner.
- No molecular structure, empirical formula, parent relation, supplier purity or biological activity is inferred from the local handle.
- The original import record explicitly records its source and identifier, but this review does not rerun the 2026 import or certify any original occurrence.
- Historical generated and withheld rows were read only to identify preserved history. Their scientific votes were not reused, superseded or closed.
- This native bundle does not enroll or publish the new candidate. The ordinary independent-pair and release machinery remains necessary for any later use.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T221913Z-ardacin-registry-skeptic
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Independent skeptical assessment of the Ardacin B local-registry identity row
started_at: '2026-12-09T22:17:48Z'
finished_at: '2026-12-09T22:19:13Z'
reviewer:
  identity: Codex independent skeptical material-identity reviewer
  kind: agent
  model: GPT-Rosalind
  independence: independent
  independence_basis: Did not author the candidate. Independently reopened original
    KG declarations, namespace entries and consumer code, original MIM import, frozen
    owner and permanent-ID ledgers. Authored this judgment without using a primary
    assessment or historical vote as its scientific basis.
skill: .claude/skills/review-sssom-output/SKILL.md
completion: completed
verdict: pass_with_limitations
native_verdict: SUPPORT exact complete proposed registry-identity row; preserve historical
  holds
scientific_review: true
summary: SUPPORT the complete 13-field proposal connecting MIM:0000376 to kgmicrobe.compound:ardacin_b.
  The original KG producer explicitly assigned the named Ardacin B material that handle
  before MIM imported it. The import, retained local identifier and unique permanent
  owner form an evidenced identity chain. Both sides preserve the specific B component;
  this row does not assert identity to a generic Ardacin complex. The new provenance,
  date, empty confidence and narrow comment are supported at this scope. Historical
  holds remain unchanged.
source:
  git_revision: 89cb43e510825dc29036997f95c29eb7f5bd8979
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
  - path: reports/ardacin_registry_identity_20261209/provenance.json
    sha256: 0c29afbbcd5c17c2855a821ca5e3119b9e4717c72216285f7c2c11c5b8746618
    role: context
  - path: reports/ardacin_registry_skeptic_20261209/evidence.json
    sha256: 7bedea20238ed1a0caf8f598bc2af0be5a0dd97de3cd3fa2c5c071bfd8144fcf
    role: context
  - path: reports/ardacin_registry_skeptic_20261209/input-inspection.json
    sha256: 7ea8d0ad6a108e6265e4bc451e1ab384461cf02591bcb95022cef52807013106
    role: context
  - path: reports/ardacin_registry_skeptic_20261209/owner-strict.tsv
    sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/inspect_ardacin_registry_skeptic.py
    sha256: 2dc1ab7563233e7e842b4472fa40835cdf07e7927dbc360f42c08a3ce8bcc8c9
    role: context
  - path: scripts/adhoc/save_ardacin_registry_skeptic.py
    sha256: 2efd01ab62091aa2a649b3ab13a64246282123d151683e5f1d5fb902d4f1cdac
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
targets:
- kind: snapshot_row
  label: 'Ardacin B registry identity: complete 13-field candidate'
  owner_paths:
  - path: data/ingredients/mapped/Ardacin_B.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: Maintained permanent material owner
  path: reports/ardacin_registry_identity_20261209/proposal.json
  selector: proposed_row
  semantic_digest:
    algorithm: sha256
    description: Native payload_sha256 of all 13 proposed_row string fields.
    sha256: 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
  target_id: registry-row
scope:
  description: One complete 13-field local-registry identity proposal and the evidence
    needed to assess it.
  selection: 89cb43e510825dc29036997f95c29eb7f5bd8979:reports/ardacin_registry_identity_20261209/proposal.json#proposed_row;
    complete native payload digest 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - registry-row
  exclusions:
  - target: Historical canonical rows 428 and 429 and their existing release decisions
    reason: Preserved as historical WITHHOLD inputs; this is a new content-bound candidate
      assessment, not a replacement release decision.
  - target: Chemical parent mappings, structures, formula, purity, roles and whole-owner
      approval
    reason: These independent assertions are not carried by this registry row and
      are not recertified.
  - target: Organism associations, source coordinates, observations, preparations
      and conditions
    reason: Outside material-identity and row-provenance scope.
checks:
- check_id: independent-originals
  name: Independent original declaration and import readback
  status: passed
  required: true
  summary: Reopened original Git blobs, confirmed one declaration at line 79, inspected
    native declaration consumption and namespace migration, checked unique permanent
    owner/mint, and compared all candidate fields.
  command: PYTHONPATH=src:. python scripts/adhoc/inspect_ardacin_registry_skeptic.py
    --kg <pinned KG checkout> --generation <original native candidate> --withheld
    <original withheld table>
  exit_code: 0
  target_ids:
  - registry-row
  evidence_ids:
  - originals
  - candidate
  - owner
  - mint
  - lifecycle
- check_id: owner-schema
  name: Strict validation of the frozen owner
  status: passed
  required: true
  summary: One maintained owner, zero strict errors. This is structural validation,
    not scientific approval of its unrelated claims.
  command: PYTHONPATH=src:. python scripts/validate_strict.py data/ingredients/mapped/Ardacin_B.yaml
    --out reports/ardacin_registry_skeptic_20261209/owner-strict.tsv
  exit_code: 0
  target_ids:
  - registry-row
  evidence_ids:
  - strict
- check_id: release-admission
  name: Release admission
  status: not_applicable
  required: false
  summary: Assessment only; no enrollment, replacement release input or graph output
    is authored.
  target_ids:
  - registry-row
evidence:
- evidence_id: candidate
  reference: reports/ardacin_registry_identity_20261209/proposal.json
  kind: record_content
  support: supports
  locator: proposed_row
  summary: Exact complete row; independently parsed TSV and structured JSON agree
    in all 13 fields and match the requested semantic digest.
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d
- evidence_id: originals
  reference: reports/ardacin_registry_skeptic_20261209/evidence.json
  kind: primary_source
  support: supports
  locator: original_git_inputs; material_declaration; imported_material; chronology
  summary: Original KG declaration and native namespace/consumer establish the local
    named material before the MIM import. The trace retains immutable Git pins, full-file
    digests and material-only projections; no historical vote supplies this identity
    judgment.
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: 7bedea20238ed1a0caf8f598bc2af0be5a0dd97de3cd3fa2c5c071bfd8144fcf
- evidence_id: owner
  reference: data/ingredients/mapped/Ardacin_B.yaml
  kind: record_content
  support: supports
  locator: mim_id; identifier; preferred_term; retained import history
  summary: The frozen permanent owner has the same named B component and the exact
    identifier it explicitly imported; proposal and current review-base bytes are
    identical.
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
- evidence_id: mint
  reference: data/ids/mim_id_registry.tsv
  kind: record_content
  support: supports
  locator: MIM:0000376
  summary: The permanent identifier has one active mint row labeled Ardacin B. Minting
    alone is not scientific identity evidence; it resolves the subject of the separately
    evidenced chain.
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
- evidence_id: lifecycle
  reference: data/ids/mim_id_lifecycle.tsv
  kind: record_content
  support: supports
  locator: MIM:0000376
  summary: The complete pinned lifecycle ledger contains no terminal event for this
    permanent subject.
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
- evidence_id: semantics
  reference: MAPPING_SEMANTICS.md
  kind: authority
  support: supports
  locator: Sections 1 and 2, own-identifier and registry-row contract
  summary: An independently evidenced retained local primary has its own exact registry
    row; the permanent identity and any asymmetric ontology assertion remain separate
    claims.
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
- evidence_id: strict
  reference: reports/ardacin_registry_skeptic_20261209/owner-strict.tsv
  kind: validation
  support: supports
  locator: IngredientRecord
  summary: 'Persisted header-only strict-validation output: no errors for the one
    owner.'
  accessed_at: '2026-12-09T22:19:13Z'
  snapshot_sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
assessments:
- assessment_id: disposition
  area: identity
  topic: Named-material identity and exact local-registry predicate
  outcome: supported
  summary: 'SUPPORT. The independent producer declaration is stronger than a shared
    label or a downstream copy of MIM: KG assigned the exact handle to Ardacin B,
    and MIM explicitly imported and retained that handle. The permanent subject resolves
    uniquely to that imported owner. The selected predicate expresses the same named
    local material at the preserved B-component scope. The absence of an independently
    recertified molecular structure does not turn this particular registry-lineage
    assertion into a generic-parent or mixture assertion.'
  target_ids:
  - registry-row
  evidence_ids:
  - candidate
  - originals
  - owner
  - mint
  - lifecycle
  - semantics
  dimensions:
  - name: candidate_disposition
    value: SUPPORT
    definition: Scientific judgment applies only to the exact complete proposed row
      digest, without release admission.
    evidence_ids:
    - candidate
    - originals
  - name: predicate_semantics
    value: skos
    definition: Reviewed named-material equivalence between the permanent subject
      and its explicitly declared local registry object.
    evidence_ids:
    - semantics
    - originals
- assessment_id: full-row-provenance
  area: provenance
  topic: All 13 proposed SSSOM fields
  outcome: supported
  summary: 'The complete row has been assessed: identifiers, labels, predicate, object
    source, method, original evidence, new curation date, empty confidence, narrow
    comment and empty ancillary payloads are coherent.'
  details: 'subject_id: MIM:0000376 resolves uniquely to the pinned Ardacin B owner,
    has one active mint row and no terminal lifecycle event.

    subject_label: Ardacin B equals the import and permanent-owner preferred term
    and preserves the B component boundary.

    predicate_id: skos:exactMatch is warranted for the explicitly declared local material
    identifier retained by this owner. It does not map the component to a generic
    complex or chemical parent.

    object_id: kgmicrobe.compound:ardacin_b is an original KG declaration, preceded
    by KGM:ardacin_b and preserved by the typed namespace migration. The MIM import
    explicitly records that same handle.

    object_label: Ardacin B differs from the original declared ardacin B only in initial
    capitalization; the distinguishing B component designation is unchanged.

    object_source: kgm:compound identifies the local compound registry in the repository''s
    established SSSOM convention. It is not presented as ChEBI or NCIT authority.

    mapping_justification: semapv:ManualMappingCuration describes the new explicitly
    authored mapping decision and its selected original evidence. The helper assembles
    the reviewed fields; this value does not imply human-only review, independent
    chemical structure determination or a lookup into an external ontology.

    source: Both commit-pinned locators were reopened: the original KG table''s exact
    line 79 and the first MIM owner import. They independently support the declaration
    and import steps of the comment. The frozen current owner is additionally pinned
    by the proposal and this assessment.

    mapping_date: 2026-12-09 is the date of this newly prepared assertion, consistent
    with the proposal commit. It is not claimed to be the original declaration or
    import date.

    confidence: Empty: no numerical calibration or probability is supplied by the
    original identifier chain, and none is asserted by this candidate.

    comment: Each clause is supported: KG declared the local identifier; MIM imported
    it; the exact permanent owner still retains it. It makes no parent, role, source-occurrence,
    purity or validation claim.

    other: Empty: no additional synonym or auxiliary payload requires identity authorization.

    validation_method: Empty: no prior validation stamp or historical review is inherited.
    This new native review is a separate artifact.'
  target_ids:
  - registry-row
  evidence_ids:
  - candidate
  - originals
  - owner
  - mint
  - lifecycle
  - semantics
findings: []
actions: []
limitations:
- Support is scoped to the declared named material and retained local identifier.
  It does not validate unrelated contextual annotations in the original KG record
  or the whole MIM owner.
- No molecular structure, empirical formula, parent relation, supplier purity or biological
  activity is inferred from the local handle.
- The original import record explicitly records its source and identifier, but this
  review does not rerun the 2026 import or certify any original occurrence.
- Historical generated and withheld rows were read only to identify preserved history.
  Their scientific votes were not reused, superseded or closed.
- This native bundle does not enroll or publish the new candidate. The ordinary independent-pair
  and release machinery remains necessary for any later use.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1949
tags:
- ardacin-b
- independent-skeptic
- registry-identity
- complete-sssom-row
- material-only
```
