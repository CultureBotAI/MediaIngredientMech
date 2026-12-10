# Primary scientific source identity: frozen BacDive (-)-quinic acid

- Review: 20261210T005911Z-bacdive-quinic-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-10T00:58:32Z
- Finished UTC: 2026-12-10T00:59:11Z
- Reviewer: GPT-Rosalind primary agent /root/xanthine_primary (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

Support the exact declared source entity as the same material as MIM:0000002. All96 frozen typed source occurrences explicitly name (-)-quinic acid and carry native CHEBI:17521; every opaque coordinate and item was reopened and matched. The current owner and authoritative ChEBI record agree in the full stereochemical structure and neutral acid form. Preserve the94 historical writer observations and2 non-emitting fields as separate accounting. This review creates no binding, releases no external hold and certifies no graph output.

## Scope And Provenance

One original source entity and all96 captured typed material occurrences, present maintained owner, chemical structure and exact external chemistry. Source identity is limited to the declared frozen material scope.

Selection: Exact native inspection source-1, source position1, bacdive.material-label:%28-%29-quinic%20acid, full payload digest9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base d0054f16c9b62bd7eeff0dbfc13bfe37820717f7.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| source-1 | reports/bacdive_quinic_source_review_20261209/nodes.tsv # {"source_id":"bacdive.material-label:%28-%29-quinic%20acid","source_position":1} | snapshot_row | bacdive.material-label:%28-%29-quinic%20acid |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| One original material field readback | passed | True | source-1 | One actual source coordinate matched the whole-parent, field and item hashes; the nonempty canary receipt was read back. |
| Complete selected original material readback | passed | True | source-1 | All96 distinct coordinates in95 original parent records reproduced; complete typed-field scan found96 exact pairs, zero label-only and zero ID-only conflicts. |
| Stereochemistry and frozen source context | passed | True | source-1 | Exact full InChI, isomeric SMILES, formula and charge agree; all four immutable KG evidence pins and the96/94/2 accounting match. |
| Native snapshot and explicit inputs | passed | True | source-1 | Native record_review.inspect captured the exact snapshot target and the five required source/owner/ledger pins plus actual reviewed evidence. |

## Scientific And Domain Assessments

### Complete frozen source entity to current material owner

identity: supported. Targets: source-1.

The entire declared entity denotes neutral (-)-quinic acid at the same stereochemical specificity as MIM:0000002. Support is grounded in actual original label/identifier pairs, complete coordinate reconciliation and independent structural agreement, with no residual conflict in this scope.

Preserve the negative optical-rotation qualifier and stereochemical layers. Do not broaden to unspecified quinic acid, the positive enantiomer, quinate, a salt, a mixture or a preparation. The two non-emitting source fields remain chemically identifiable and in the complete96-field target; identity does not assert an eligible biological predicate for them.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| original-fields | reports/bacdive_quinic_source_review_20261209/primary-evidence.json | supports | Independently reopened original source SHA57344e55…; every one of 96 captured typed fields matches the original whole-parent, field and whole-item hashes and the exact literal (-)-quinic acid / native17521 pair. No label-only or ID-only conflict was found within the complete frozen typed-field scan. |
| chebi-structure | reports/bacdive_quinic_source_review_20261209/primary-chebi-17521.json | supports | Official ChEBI through OLS identifies CHEBI:17521 as the negative enantiomer of quinic acid, net charge zero, C7H12O6, and supplies the exact stereochemical InChI and isomeric SMILES held by the current owner. |
| context-readback | reports/bacdive_quinic_source_review_20261209/primary-context.json | supports | Exact owner/database structure equality and immutable KG namespace/readback inputs were checked independently. All 96 source coordinates agree; the historical writer accounts for94 events and2 fields without an eligible predicate. That writer was not rerun in this assessment. |
| original-provenance | reports/bacdive_quinic_source_review_20261209/source-evidence.json | context_only | Frozen upstream KG commit, source digest, namespace and complete opaque coordinate accounting supplied with the unsigned request. |
| owner | data/ingredients/mapped/(-)-quinic_Acid.yaml | supports | Current maintained owner MIM:0000002, its explicit stereochemistry, CHEBI:17521 identifier, mapping status and retained provenance were read. |
| external-chemistry | mappings/ingredient_mappings.sssom.tsv | supports | Physical row2 is MIM:0000002 skos:exactMatch CHEBI:17521. Its chemical scope agrees with the owner and captured ChEBI structure. Historical0.99 and accumulated source/method credits are retained context, not new calibration or authorship claims from this assessment. |
| registry | data/ids/mim_id_registry.tsv | supports | Current permanent-owner registry bytes are explicitly captured for native identity admission. |
| lifecycle | data/ids/mim_id_lifecycle.tsv | supports | Current lifecycle bytes are explicitly captured; this review does not allocate or retire an identity. |

## Limits And Additional Notes

- The declared frozen typed source fields are fully covered; this is not a claim about every context or future version of the provider database.
- Source annotations identify a material concept; batch composition, enantiomeric purity, stock preparation and physical sample characterization were not measured or inferred.
- The existing SSSOM chemical subject-predicate-object is supported here. Its historical0.99 is not a newly calibrated probability, and inherited method/source credits are not re-certified by this source-identity decision.
- The94/2 writer accounting is independently verified against immutable retained evidence; no writer or graph production run was performed in this review.
- No skeptical report was read. Native paired export, independent second review and all later consumer/release gates remain separate.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
actions: []
assessments:
- area: identity
  assessment_id: identity-1
  details: Preserve the negative optical-rotation qualifier and stereochemical layers.
    Do not broaden to unspecified quinic acid, the positive enantiomer, quinate, a
    salt, a mixture or a preparation. The two non-emitting source fields remain chemically
    identifiable and in the complete96-field target; identity does not assert an eligible
    biological predicate for them.
  dimensions:
  - definition: All96 physical typed fields captured for this exact frozen source
      entity, including two without a writer predicate.
    evidence_ids:
    - original-fields
    - context-readback
    name: source_identity_scope
    value: all_source_occurrences
  - definition: Positive scientific source identity at the declared material scope;
      separate from external release and graph admission.
    evidence_ids:
    - original-fields
    - chebi-structure
    - owner
    name: source_identity_disposition
    value: same_material
  - definition: Full stereochemical InChI and isomeric SMILES equality to CHEBI:17521;
      formulaC7H12O6 and formal charge0 also agree.
    evidence_ids:
    - chebi-structure
    - context-readback
    name: chemical_triage_status
    value: CHEBI_EXACT_MATCH
  - definition: Reviewed matching material scope; no inference of owl:sameAs, generic-parent
      equivalence or subclass relations.
    evidence_ids:
    - owner
    - external-chemistry
    name: predicate_semantics
    value: skos
  evidence_ids:
  - original-fields
  - chebi-structure
  - context-readback
  - owner
  - external-chemistry
  - registry
  - lifecycle
  outcome: supported
  summary: The entire declared entity denotes neutral (-)-quinic acid at the same
    stereochemical specificity as MIM:0000002. Support is grounded in actual original
    label/identifier pairs, complete coordinate reconciliation and independent structural
    agreement, with no residual conflict in this scope.
  target_ids:
  - source-1
  topic: Complete frozen source entity to current material owner
checks:
- check_id: original-canary
  command: python scripts/adhoc/review_bacdive_quinic_primary_20261209.py canary
  evidence_ids:
  - original-fields
  exit_code: 0
  expected_exit_code: 0
  name: One original material field readback
  required: true
  status: passed
  summary: One actual source coordinate matched the whole-parent, field and item hashes;
    the nonempty canary receipt was read back.
  target_ids:
  - source-1
- check_id: original-full
  command: python scripts/adhoc/review_bacdive_quinic_primary_20261209.py audit
  evidence_ids:
  - original-fields
  exit_code: 0
  expected_exit_code: 0
  name: Complete selected original material readback
  required: true
  status: passed
  summary: All96 distinct coordinates in95 original parent records reproduced; complete
    typed-field scan found96 exact pairs, zero label-only and zero ID-only conflicts.
  target_ids:
  - source-1
- check_id: chemical-context
  command: python scripts/adhoc/review_bacdive_quinic_primary_20261209.py context
  evidence_ids:
  - chebi-structure
  - context-readback
  exit_code: 0
  expected_exit_code: 0
  name: Stereochemistry and frozen source context
  required: true
  status: passed
  summary: Exact full InChI, isomeric SMILES, formula and charge agree; all four immutable
    KG evidence pins and the96/94/2 accounting match.
  target_ids:
  - source-1
- check_id: native-inspection
  command: python scripts/adhoc/review_bacdive_quinic_primary_20261209.py inspect
  evidence_ids:
  - owner
  - registry
  - lifecycle
  exit_code: 0
  expected_exit_code: 0
  name: Native snapshot and explicit inputs
  required: true
  status: passed
  summary: Native record_review.inspect captured the exact snapshot target and the
    five required source/owner/ledger pins plus actual reviewed evidence.
  target_ids:
  - source-1
completion: completed
evidence:
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: original-fields
  kind: primary_source
  reference: reports/bacdive_quinic_source_review_20261209/primary-evidence.json
  snapshot_sha256: 60e6be377e046c0c7a345e72e03b66ef84ad13f0786aa16a358ed1e56016b7fd
  summary: Independently reopened original source SHA57344e55…; every one of 96 captured
    typed fields matches the original whole-parent, field and whole-item hashes and
    the exact literal (-)-quinic acid / native17521 pair. No label-only or ID-only
    conflict was found within the complete frozen typed-field scan.
  support: supports
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: chebi-structure
  kind: database
  reference: reports/bacdive_quinic_source_review_20261209/primary-chebi-17521.json
  snapshot_sha256: 0eb0fa7e9ba4b9e7c213a7eac0123ce9d0c9d0c0c393ea0188a003647eb7066c
  summary: Official ChEBI through OLS identifies CHEBI:17521 as the negative enantiomer
    of quinic acid, net charge zero, C7H12O6, and supplies the exact stereochemical
    InChI and isomeric SMILES held by the current owner.
  support: supports
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: context-readback
  kind: validation
  reference: reports/bacdive_quinic_source_review_20261209/primary-context.json
  snapshot_sha256: 5ecbe45bc7cf9348f1b6200d4f81fa03ebc4230f06e9f14c2ea18575ac8d15a5
  summary: Exact owner/database structure equality and immutable KG namespace/readback
    inputs were checked independently. All 96 source coordinates agree; the historical
    writer accounts for94 events and2 fields without an eligible predicate. That writer
    was not rerun in this assessment.
  support: supports
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: original-provenance
  kind: record_content
  reference: reports/bacdive_quinic_source_review_20261209/source-evidence.json
  snapshot_sha256: 1ecb622965c16ba9b7bdba09ce0b5fb500293c1b3e80337387baa3951eacfe3b
  summary: Frozen upstream KG commit, source digest, namespace and complete opaque
    coordinate accounting supplied with the unsigned request.
  support: context_only
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/(-)-quinic_Acid.yaml
  snapshot_sha256: ea2fef442cbfaa19e1a1dae2d201521e988a554894d25f8d5359940beac6288b
  summary: Current maintained owner MIM:0000002, its explicit stereochemistry, CHEBI:17521
    identifier, mapping status and retained provenance were read.
  support: supports
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: external-chemistry
  kind: record_content
  reference: mappings/ingredient_mappings.sssom.tsv
  snapshot_sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  summary: Physical row2 is MIM:0000002 skos:exactMatch CHEBI:17521. Its chemical
    scope agrees with the owner and captured ChEBI structure. Historical0.99 and accumulated
    source/method credits are retained context, not new calibration or authorship
    claims from this assessment.
  support: supports
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: registry
  kind: authority
  reference: data/ids/mim_id_registry.tsv
  snapshot_sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  summary: Current permanent-owner registry bytes are explicitly captured for native
    identity admission.
  support: supports
- accessed_at: '2026-12-10T00:59:11Z'
  evidence_id: lifecycle
  kind: authority
  reference: data/ids/mim_id_lifecycle.tsv
  snapshot_sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  summary: Current lifecycle bytes are explicitly captured; this review does not allocate
    or retire an identity.
  support: supports
findings: []
finished_at: '2026-12-10T00:59:11Z'
kind: record
limitations:
- The declared frozen typed source fields are fully covered; this is not a claim about
  every context or future version of the provider database.
- Source annotations identify a material concept; batch composition, enantiomeric
  purity, stock preparation and physical sample characterization were not measured
  or inferred.
- The existing SSSOM chemical subject-predicate-object is supported here. Its historical0.99
  is not a newly calibrated probability, and inherited method/source credits are not
  re-certified by this source-identity decision.
- The94/2 writer accounting is independently verified against immutable retained evidence;
  no writer or graph production run was performed in this review.
- No skeptical report was read. Native paired export, independent second review and
  all later consumer/release gates remain separate.
links:
- https://www.ebi.ac.uk/chebi/CHEBI:17521
- https://www.ebi.ac.uk/ols4/api/ontologies/chebi/terms/http%253A%252F%252Fpurl.obolibrary.org%252Fobo%252FCHEBI_17521
native_verdict: same_material
repository: CultureBotAI/MediaIngredientMech
review_id: 20261210T005911Z-bacdive-quinic-primary
reviewer:
  identity: GPT-Rosalind primary agent /root/xanthine_primary
  independence: independent
  independence_basis: Separate from the unsigned packet author and skeptical reviewer.
    I independently read the original material fields, current owner and official
    chemical record; no skeptical review was read or copied. Prior computational coverage
    inspection supplies no vote.
  kind: agent
  model: GPT-Rosalind
schema_version: 1.0.0
scientific_review: true
scope:
  coverage: full
  description: One original source entity and all96 captured typed material occurrences,
    present maintained owner, chemical structure and exact external chemistry. Source
    identity is limited to the declared frozen material scope.
  exclusions:
  - reason: They are outside this one-entity scientific assessment; corpus membership
      is independently checked by the native unsigned request.
    target: Other source entities and corpus owners
  - reason: No such claims are assessed or authorized by material identity.
    target: Organism associations, biological activity, preparations and graph publication
  population_size: 1
  reviewed_target_ids:
  - source-1
  selection: Exact native inspection source-1, source position1, bacdive.material-label:%28-%29-quinic%20acid,
    full payload digest9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7.
skill: lbnl-mech-record-review; curate-yaml-record; native source identity contract
source:
  git_revision: d0054f16c9b62bd7eeff0dbfc13bfe37820717f7
  inputs:
  - path: data/ids/mim_id_lifecycle.tsv
    role: context
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
  - path: data/ids/mim_id_registry.tsv
    role: context
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
  - path: data/ingredients/mapped/(-)-quinic_Acid.yaml
    role: context
    sha256: ea2fef442cbfaa19e1a1dae2d201521e988a554894d25f8d5359940beac6288b
  - path: mappings/ingredient_mappings.sssom.tsv
    role: context
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
  - path: reports/bacdive_quinic_source_review_20261209/nodes.tsv
    role: target
    sha256: 23d587ad8fdb7673a1c68dfc5187aeabbe7019e2ff73cb43f2f815deab2c30fb
  - path: reports/bacdive_quinic_source_review_20261209/occurrences.tsv
    role: context
    sha256: 57af26d52777af9b9cb345354d764bcc220b6410c113b330b700545b1711ead2
  - path: reports/bacdive_quinic_source_review_20261209/primary-chebi-17521.json
    role: context
    sha256: 0eb0fa7e9ba4b9e7c213a7eac0123ce9d0c9d0c0c393ea0188a003647eb7066c
  - path: reports/bacdive_quinic_source_review_20261209/primary-context.json
    role: context
    sha256: 5ecbe45bc7cf9348f1b6200d4f81fa03ebc4230f06e9f14c2ea18575ac8d15a5
  - path: reports/bacdive_quinic_source_review_20261209/primary-evidence.json
    role: context
    sha256: 60e6be377e046c0c7a345e72e03b66ef84ad13f0786aa16a358ed1e56016b7fd
  - path: reports/bacdive_quinic_source_review_20261209/source-evidence.json
    role: context
    sha256: 1ecb622965c16ba9b7bdba09ce0b5fb500293c1b3e80337387baa3951eacfe3b
  - path: reports/bacdive_quinic_source_review_20261209/source-roles.tsv
    role: context
    sha256: db86b91781230e75ff42120738aa8232002060ae6f88fa93a3a9f33fc1d96f1d
  - path: scripts/adhoc/review_bacdive_quinic_primary_20261209.py
    role: context
    sha256: 50f083332c298afd24a2aa786cd9b409346a758a9d8f04d82876b503fb9db03a
  state: working_tree
started_at: '2026-12-10T00:58:32Z'
summary: Support the exact declared source entity as the same material as MIM:0000002.
  All96 frozen typed source occurrences explicitly name (-)-quinic acid and carry
  native CHEBI:17521; every opaque coordinate and item was reopened and matched. The
  current owner and authoritative ChEBI record agree in the full stereochemical structure
  and neutral acid form. Preserve the94 historical writer observations and2 non-emitting
  fields as separate accounting. This review creates no binding, releases no external
  hold and certifies no graph output.
targets:
- kind: snapshot_row
  label: bacdive.material-label:%28-%29-quinic%20acid
  owner_paths:
  - path: data/ingredients/mapped/(-)-quinic_Acid.yaml
    repository: CultureBotAI/MediaIngredientMech
    role: proposed source identity owner
  path: reports/bacdive_quinic_source_review_20261209/nodes.tsv
  selector: '{"source_id":"bacdive.material-label:%28-%29-quinic%20acid","source_position":1}'
  semantic_digest:
    algorithm: mim-source-identity-sha256-v1
    description: Entire source row, all exact occurrences, proposed owner bytes, mapping
      status and holds
    sha256: 9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7
  target_id: source-1
title: 'Primary scientific source identity: frozen BacDive (-)-quinic acid'
verdict: pass_with_limitations
```
