# Primary assessment of the December 9 Ardacin B registry identity row

- Review: 20261209T222004Z-ardacin-identity-full-row-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T22:16:00Z
- Finished UTC: 2026-12-09T22:20:04Z
- Reviewer: Codex /root/xanthine_primary, primary material identity reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The original KG declaration names Ardacin B under kgmicrobe.compound:ardacin_b. The original MIM import copies that identifier and material name, and the frozen current owner retains it with active permanent ID MIM:0000376. These directly inspected original records support this narrow registry identity assertion. The two explicit source citations and comment accurately describe the chain. Confidence is empty, and no generic-parent claim or prior validation stamp is carried into the new row. Both historical release holds remain unchanged.

## Scope And Provenance

Complete 13-field December 9 registry identity proposal

Selection: proposed_row in reports/ardacin_registry_identity_20261209/proposal.json at 89cb43e510825dc29036997f95c29eb7f5bd8979
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 89cb43e510825dc29036997f95c29eb7f5bd8979.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| ardacin-identity-full-row | reports/ardacin_registry_identity_20261209/proposal.json # proposed_row; all 13 fields | snapshot_row | December 9 Ardacin B registry identity proposal |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Independently authenticate the exact row and original material identity chain | passed | True | ardacin-identity-full-row | The complete 13-field JSON equals the physical TSV including trailing empty fields. Raw Git objects match their pinned digests, the actual declaration is uniquely at line 79, and the original MIM owner retains the same B-factor identifier. The active mint entry is unique. Every selected December archive member matches its manifest. |
| Repeat the native proposal preparation in read-only check mode against original physical inputs | passed | True | ardacin-identity-full-row | The normal producer independently reproduced all three proposal outputs byte for byte from original Git objects, the original generated row and the actual December withheld table. No output was rewritten. |
| Native inspector binds exact target and the retained evidence inputs | passed | True | ardacin-identity-full-row | The native inspector captured the proposed JSON, physical TSV, provenance, maintained owner, ID ledgers, original captures, native tables, semantics and helper in source.inputs before the decision. |
| Production publication and graph qualification | not_applicable | False | ardacin-identity-full-row | This scientific review changes no release decision or graph input and grants no production approval. |

## Scientific And Domain Assessments

### subject_id, subject_label, object_id, object_label, object_source and predicate_id

identity: supported. Targets: ardacin-identity-full-row.

The original KG material declaration and its explicit MIM import identify the same retained Ardacin B factor. The capitalized labels preserve that name. The object_source correctly names the local compound registry, and exactMatch expresses the supported registry identity without equating a specific factor with a generic parent or complex.

### source, comment, mapping_date and mapping_justification

provenance: supported. Targets: ardacin-identity-full-row.

Both source URLs identify the original immutable inputs directly. The comment accurately describes declaration, import and retention. December 9 records preparation of this distinct assertion, not the historical import date or an experiment date. ManualMappingCuration accurately reflects the explicit reviewed documentary choice and does not assert a human performed it. No later import-back is counted as an independent source.

### confidence, other and validation_method

quantity: supported. Targets: ardacin-identity-full-row.

All three fields are empty. The row makes no numerical confidence claim and adds no synonym payload or inherited validation stamp. The physical TSV retains both final empty fields and agrees with the JSON.

### Complete exact-row primary disposition

evidence: supported. Targets: ardacin-identity-full-row.

All 13 fields are supported within this material-only registry scope. This decision applies only to row 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6 in proposal.json at 89cb43e510825dc29036997f95c29eb7f5bd8979. Historical parent and registry WITHHOLD decisions remain intact, and a separate skeptical assessment and native release decisions remain necessary.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| physical | reports/ardacin_identity_primary_1949/inspection.json | supports | Independent complete-row authentication and material-only extraction from actual original inputs. Exact JSON SHA efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d and row SHA 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6. |
| declaration | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L79; Line 79, chemical_name, ontology_id, ontology_name and category | supports | The April 14 original KG table declares the local Ardacin B material. Only its material identity fields are used. Other fields of the raw table do not acquire approval from this review. |
| original-import | https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml; identifier, preferred_term and CREATED_FROM_KGM_PLACEHOLDER history | supports | The April 25 import copies kgmicrobe.compound:ardacin_b and Ardacin B into the MIM record. Failed or low-confidence ontology candidates are distinct from this directly traceable local material identity. |
| owner | data/ingredients/mapped/Ardacin_B.yaml; Full frozen owner with permanent ID, retained identifier, exact preferred name and identity history | supports | The current frozen record preserves the same distinct factor-B concept and local identifier as the original import. MIM:0000376 is its permanent owner. Its chemical-class and source limitations are not broadened by the proposed registry row. |
| registry | data/ids/mim_id_registry.tsv and data/ids/mim_id_lifecycle.tsv; Unique active MIM:0000376 mint entry and lifecycle input | supports | The physical mint ledger has one active MIM:0000376 entry for Ardacin B. The review uses the frozen owner's explicit permanent ID rather than deriving a subject from a label or filename. |
| historical | reports/ardacin_registry_identity_20261209/provenance.json; Actual original generated row 448 and December held rows 428 and 429, independently reproduced with the native --check route | context_only | The original generated row digest c2b7d2c95fb03ae977fc564677db260cd3b919fe090e7872e761c17b3975a31a and both held-row digests are preserved. The proposed change affects exactly source, comment, mapping_date and confidence. Neither held assertion changes disposition. |
| semantics | MAPPING_SEMANTICS.md; Section 2 registry identity and the distinction from ontology and source assertions | supports | A real retained KG registry identity may be the object of an exact mapping separately from the owner's ontology parent. Registry syntax alone does not authorize source or graph claims. |

## Limits And Additional Notes

- This is one primary scientific assessment of the exact new full row. It supplies no review vote for the older row or any altered successor.
- The accepted identity is the documentary local material concept. No CAS identity, supplier preparation, purity, complete stereostructure or generic-complex equivalence is inferred.
- Raw source predicates, organism associations, recipes, production attribution and graph admission are outside the assessed scope.
- The original historical owner and archive are immutable inputs. No release hold, source binding, global selection or production artifact was changed.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T222004Z-ardacin-identity-full-row-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary assessment of the December 9 Ardacin B registry identity row
started_at: '2026-12-09T22:16:00Z'
finished_at: '2026-12-09T22:20:04Z'
reviewer:
  identity: Codex /root/xanthine_primary, primary material identity reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author this proposal, its owner, the original declaration
    or the import. I separately reopened this exact new JSON and TSV, fetched the
    original Git objects locally, compared their material fields and checked the frozen
    owner and mint entry. My prior assessment of a different row is not reused as
    evidence for this decision. No skeptical review informed this assessment.
skill: lbnl-mech-record-review with native MIM review-sssom-output
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORTED for the exact complete row 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
  at source 89cb43e510825dc29036997f95c29eb7f5bd8979. Registry material identity only;
  no release disposition, source-occurrence qualification or graph approval.
summary: The original KG declaration names Ardacin B under kgmicrobe.compound:ardacin_b.
  The original MIM import copies that identifier and material name, and the frozen
  current owner retains it with active permanent ID MIM:0000376. These directly inspected
  original records support this narrow registry identity assertion. The two explicit
  source citations and comment accurately describe the chain. Confidence is empty,
  and no generic-parent claim or prior validation stamp is carried into the new row.
  Both historical release holds remain unchanged.
scope:
  description: Complete 13-field December 9 registry identity proposal
  selection: proposed_row in reports/ardacin_registry_identity_20261209/proposal.json
    at 89cb43e510825dc29036997f95c29eb7f5bd8979
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - ardacin-identity-full-row
  exclusions:
  - target: Existing corrected row 78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37
    reason: Independently reviewed in a separate immutable bundle; its numeric grade
      and source credits are not part of this target.
  - target: Generic ontology parents, Ardacin complex equivalence, CAS, preparation,
      purity and complete stereostructure
    reason: This row states only the identity between the local KG declaration and
      retained MIM owner.
  - target: Organism associations, recipes, production attribution, source occurrences
      and graph admission
    reason: No such claims are established or authorized by the registry assertion.
checks:
- check_id: independent-physical-check
  name: Independently authenticate the exact row and original material identity chain
  status: passed
  required: true
  target_ids:
  - ardacin-identity-full-row
  command: python scripts/adhoc/inspect_ardacin_identity_primary.py --kg-root ../kgm-nacl-open-coverage-20261209
    --generation ../claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated/candidate.sssom.tsv
    --archive ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
  exit_code: 0
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - registry
  - historical
  summary: The complete 13-field JSON equals the physical TSV including trailing empty
    fields. Raw Git objects match their pinned digests, the actual declaration is
    uniquely at line 79, and the original MIM owner retains the same B-factor identifier.
    The active mint entry is unique. Every selected December archive member matches
    its manifest.
- check_id: ordinary-proposal-check
  name: Repeat the native proposal preparation in read-only check mode against original
    physical inputs
  status: passed
  required: true
  target_ids:
  - ardacin-identity-full-row
  command: python scripts/adhoc/prepare_ardacin_registry_row.py . ../kgm-nacl-open-coverage-20261209
    .temp/ardacin-identity-primary/native-generation.tsv .temp/ardacin-identity-primary/withheld_mappings.sssom.tsv
    reports/ardacin_registry_identity_20261209 --check
  exit_code: 0
  evidence_ids:
  - physical
  - historical
  summary: The normal producer independently reproduced all three proposal outputs
    byte for byte from original Git objects, the original generated row and the actual
    December withheld table. No output was rewritten.
- check_id: native-inspection
  name: Native inspector binds exact target and the retained evidence inputs
  status: passed
  required: true
  target_ids:
  - ardacin-identity-full-row
  evidence_ids:
  - physical
  summary: The native inspector captured the proposed JSON, physical TSV, provenance,
    maintained owner, ID ledgers, original captures, native tables, semantics and
    helper in source.inputs before the decision.
- check_id: release-checks
  name: Production publication and graph qualification
  status: not_applicable
  required: false
  target_ids:
  - ardacin-identity-full-row
  summary: This scientific review changes no release decision or graph input and grants
    no production approval.
evidence:
- evidence_id: physical
  kind: validation
  reference: reports/ardacin_identity_primary_1949/inspection.json
  snapshot_sha256: 99ecc26613fbd723fef88f0501c09a202f3ab4a23701465ef0031a4ba549e02c
  accessed_at: '2026-12-09T22:20:04Z'
  support: supports
  summary: Independent complete-row authentication and material-only extraction from
    actual original inputs. Exact JSON SHA efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d
    and row SHA 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6.
- evidence_id: declaration
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L79
  snapshot_sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
  locator: Line 79, chemical_name, ontology_id, ontology_name and category
  accessed_at: '2026-12-09T22:20:00Z'
  support: supports
  summary: The April 14 original KG table declares the local Ardacin B material. Only
    its material identity fields are used. Other fields of the raw table do not acquire
    approval from this review.
- evidence_id: original-import
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml
  snapshot_sha256: 5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c
  locator: identifier, preferred_term and CREATED_FROM_KGM_PLACEHOLDER history
  accessed_at: '2026-12-09T22:20:00Z'
  support: supports
  summary: The April 25 import copies kgmicrobe.compound:ardacin_b and Ardacin B into
    the MIM record. Failed or low-confidence ontology candidates are distinct from
    this directly traceable local material identity.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Ardacin_B.yaml
  snapshot_sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
  locator: Full frozen owner with permanent ID, retained identifier, exact preferred
    name and identity history
  accessed_at: '2026-12-09T22:20:00Z'
  support: supports
  summary: The current frozen record preserves the same distinct factor-B concept
    and local identifier as the original import. MIM:0000376 is its permanent owner.
    Its chemical-class and source limitations are not broadened by the proposed registry
    row.
- evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv and data/ids/mim_id_lifecycle.tsv
  locator: Unique active MIM:0000376 mint entry and lifecycle input
  accessed_at: '2026-12-09T22:20:00Z'
  support: supports
  summary: The physical mint ledger has one active MIM:0000376 entry for Ardacin B.
    The review uses the frozen owner's explicit permanent ID rather than deriving
    a subject from a label or filename.
- evidence_id: historical
  kind: prior_review
  reference: reports/ardacin_registry_identity_20261209/provenance.json
  locator: Actual original generated row 448 and December held rows 428 and 429, independently
    reproduced with the native --check route
  accessed_at: '2026-12-09T22:20:04Z'
  support: context_only
  summary: The original generated row digest c2b7d2c95fb03ae977fc564677db260cd3b919fe090e7872e761c17b3975a31a
    and both held-row digests are preserved. The proposed change affects exactly source,
    comment, mapping_date and confidence. Neither held assertion changes disposition.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  locator: Section 2 registry identity and the distinction from ontology and source
    assertions
  accessed_at: '2026-12-09T22:20:00Z'
  support: supports
  summary: A real retained KG registry identity may be the object of an exact mapping
    separately from the owner's ontology parent. Registry syntax alone does not authorize
    source or graph claims.
assessments:
- assessment_id: material-identity
  area: identity
  topic: subject_id, subject_label, object_id, object_label, object_source and predicate_id
  outcome: supported
  target_ids:
  - ardacin-identity-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  - registry
  - semantics
  summary: The original KG material declaration and its explicit MIM import identify
    the same retained Ardacin B factor. The capitalized labels preserve that name.
    The object_source correctly names the local compound registry, and exactMatch
    expresses the supported registry identity without equating a specific factor with
    a generic parent or complex.
- assessment_id: row-provenance
  area: provenance
  topic: source, comment, mapping_date and mapping_justification
  outcome: supported
  target_ids:
  - ardacin-identity-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  - physical
  - historical
  summary: Both source URLs identify the original immutable inputs directly. The comment
    accurately describes declaration, import and retention. December 9 records preparation
    of this distinct assertion, not the historical import date or an experiment date.
    ManualMappingCuration accurately reflects the explicit reviewed documentary choice
    and does not assert a human performed it. No later import-back is counted as an
    independent source.
- assessment_id: optional-fields
  area: quantity
  topic: confidence, other and validation_method
  outcome: supported
  target_ids:
  - ardacin-identity-full-row
  evidence_ids:
  - physical
  - historical
  - semantics
  summary: All three fields are empty. The row makes no numerical confidence claim
    and adds no synonym payload or inherited validation stamp. The physical TSV retains
    both final empty fields and agrees with the JSON.
- assessment_id: disposition
  area: evidence
  topic: Complete exact-row primary disposition
  outcome: supported
  target_ids:
  - ardacin-identity-full-row
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - registry
  - semantics
  - historical
  summary: All 13 fields are supported within this material-only registry scope. This
    decision applies only to row 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
    in proposal.json at 89cb43e510825dc29036997f95c29eb7f5bd8979. Historical parent
    and registry WITHHOLD decisions remain intact, and a separate skeptical assessment
    and native release decisions remain necessary.
findings: []
actions: []
limitations:
- This is one primary scientific assessment of the exact new full row. It supplies
  no review vote for the older row or any altered successor.
- The accepted identity is the documentary local material concept. No CAS identity,
  supplier preparation, purity, complete stereostructure or generic-complex equivalence
  is inferred.
- Raw source predicates, organism associations, recipes, production attribution and
  graph admission are outside the assessed scope.
- The original historical owner and archive are immutable inputs. No release hold,
  source binding, global selection or production artifact was changed.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1949
- https://github.com/CultureBotAI/MediaIngredientMech/blob/89cb43e510825dc29036997f95c29eb7f5bd8979/reports/ardacin_registry_identity_20261209/proposal.json
tags:
- ardacin-b
- primary-review
- full-row
- registry-identity
- independent-review
source:
  git_revision: 89cb43e510825dc29036997f95c29eb7f5bd8979
  state: working_tree
  inputs:
  - path: .temp/ardacin-identity-primary/kg-declaration.tsv
    sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
    role: context
  - path: .temp/ardacin-identity-primary/native-generation.tsv
    sha256: a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670
    role: context
  - path: .temp/ardacin-identity-primary/original-mim-owner.yaml
    sha256: 5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c
    role: context
  - path: .temp/ardacin-identity-primary/withheld_mappings.sssom.tsv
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
  - path: data/ingredients/mapped/Ardacin_B.yaml
    sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
    role: context
  - path: reports/ardacin_identity_primary_1949/inspection.json
    sha256: 99ecc26613fbd723fef88f0501c09a202f3ab4a23701465ef0031a4ba549e02c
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
  - path: scripts/adhoc/inspect_ardacin_identity_primary.py
    sha256: 66a4720a96d6bd9af88022791a2a91746cbba78b86c9cdddc2d47a508180f374
    role: context
targets:
- target_id: ardacin-identity-full-row
  kind: snapshot_row
  path: reports/ardacin_registry_identity_20261209/proposal.json
  label: December 9 Ardacin B registry identity proposal
  selector: proposed_row; all 13 fields
  semantic_digest:
    algorithm: sha256
    sha256: 03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6
    description: Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Ardacin_B.yaml
    role: Maintained material identity owner
```
