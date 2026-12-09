# Bounded original BacDive acetone material review

- Review: 20261209T211250Z-bacdive-acetone-material
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T21:07:25.417244Z
- Finished UTC: 2026-12-09T21:12:50Z
- Reviewer: Codex independent source-material skeptic (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The 10 listed original acetone fields and catalogue material identify the same chemical as permanent MIM:0000256. The native writer preserved CHEBI:15347 on 10 scoped field replays. Keep the inventory-key source proposal withheld: namespace authority and native coordinate admission remain unresolved.

## Scope And Provenance

One permanent owner and one original BacDive material proposal.

Selection: Exact key bacdive.material-label:acetone in the frozen 131 proposals; current owner revision 783620bbf7b891aca8e849891b40f255c98f6e98. Population counts this declared one-owner review; other proposal materials were not assessed.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| acetone-material | data/ingredients/mapped/Acetone.yaml | maintained | MIM:0000256 acetone; bounded original BacDive material identity |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Original-field/native-writer canary | passed | True | acetone-material | One endpoint persisted and reopened before the cohort. |
| Bounded same-material native replay | passed | True | acetone-material | All 10 original acetone fields reopened; 10 chemical endpoints. |
| Current owner strict validation | passed | True | acetone-material | One owner, zero errors. Initial --report typo exited 2; corrected documented --out passed. |
| Whole-source and finalized-graph admission | unavailable | False | acetone-material | Existing KG #2002 namespace and #2007 occurrence obligations remain. No source exporter, graph build, or production enrollment was attempted. |
| External ontology and corpus release gates | not_applicable | False | acetone-material | The frozen supported MIM-to-CHEBI row is preserved as context. No new ontology assertion, owner edit, or full-corpus curation is proposed. |

## Scientific And Domain Assessments

### Original typed acetone material and the permanent owner

identity: supported. Targets: acetone-material.

Acetone's literal original label and native chemical identifier agree across the selected original fields and independent catalogue. The owner is the same single unsubstituted ketone; neither a hydrate, salt, stereoisomer, nor mixture identity is asserted. This is a chemical-material finding only; it cannot supply the missing source namespace or graph provenance.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| owner | data/ingredients/mapped/Acetone.yaml; MIM:0000256 | supports | The complete current owner denotes acetone: CAS 67-64-1, C3H6O, CC(C)=O, and propan-2-one synonym. The original owner revision is retained separately; only appended history and inventory category changed. |
| original-readback | reports/bacdive_acetone_material_20261209/cohort.json; material.catalogue_material; selected original field and whole-item hashes | supports | Reopened the frozen catalogue and all 10 exact acetone fields with native CHEBI:15347. All literal-label/native-ID occurrences agree. The receipt pins the actual external original files without copying their biological contents into this review. |
| canary | reports/bacdive_acetone_material_20261209/canary.json; selected[0] | supports | One untouched original field serialized one native CHEBI:15347 endpoint; its persisted receipt was reopened before the same-path ten-field replay. |
| writer | reports/bacdive_acetone_material_20261209/cohort.json; serialized_material_endpoints | supports | The ordinary dict-capable native writer serialized 10 of 10 selected fields to CHEBI:15347. Graph rows existed only in memory. This is single-field transport evidence, not a finalized graph or native source-identity admission. |
| capability | reports/bacdive_acetone_material_20261209/source-capabilities.json; KG #2042 prefix declarations and fixed material observer | context_only | The authoritative selected prefix maps do not declare bacdive.material-label; the observer's literal selection is quinic acid. Acetone produced zero native material-coordinate events. |
| schema | reports/bacdive_acetone_material_20261209/owner-strict.tsv; IngredientRecord | supports | The documented strict validator examined one current owner with zero errors. |

## Limits And Additional Notes

- Chemical material support is not an exporter-compatible whole-source vote and creates no accepted binding.
- The source key is an inventory spelling key, not a BacDive provider accession; its namespace authority remains unresolved (KG #2002).
- Native coordinate observation currently enrolls quinic acid only (KG #2007/#2042). The acetone writer replay produced zero such events.
- Source receipt binds complete original parent/item hashes; no original biological payloads or transient graph rows are exported.
- The native review captures local receipts whose original external paths/hashes were freshly checked; it does not embed the full provider dataset.
- Current external mapping support is the pre-existing frozen release decision, not a new ontology review. No literature or chemical service was acquired.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T211250Z-bacdive-acetone-material
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Bounded original BacDive acetone material review
started_at: '2026-12-09T21:07:25.417244Z'
finished_at: '2026-12-09T21:12:50Z'
reviewer:
  identity: Codex independent source-material skeptic
  kind: agent
  model: GPT-Rosalind
  independence: independent
  independence_basis: Separately reopened frozen originals, literal source identity,
    historical/current owners and genuine native writer on an isolated branch. Prior
    proposals were leads whose pins and material fields were independently checked.
skill: .claude/skills/review-yaml-record/SKILL.md
completion: completed
verdict: pass_with_limitations
native_verdict: SUPPORT bounded acetone material identity; WITHHOLD source binding
scientific_review: true
summary: 'The 10 listed original acetone fields and catalogue material identify the
  same chemical as permanent MIM:0000256. The native writer preserved CHEBI:15347
  on 10 scoped field replays. Keep the inventory-key source proposal withheld: namespace
  authority and native coordinate admission remain unresolved.'
source:
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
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
  - path: data/ingredients/mapped/Acetone.yaml
    sha256: 33f976bf04cb3d8901583674615dc46392f4ec866f224aafaea3140b0065d973
    role: target
  - path: docs/SOURCE_IDENTITY_CANDIDATES.md
    sha256: a707e9067333989902bd403f2ef669c2394f167555df0a4c5d9fa9969e7b1f7f
    role: context
  - path: docs/record-review-profile.md
    sha256: da17e2048a13514a422bc94bd2f8d48943cffc5689b96e3f07da26423248d1a7
    role: context
  - path: docs/record-reviews.md
    sha256: 452a19ab688276747b7c4308523a14d4d99c1c39ef6909ae8a90b85b7a9b3e9b
    role: context
  - path: reports/bacdive_acetone_material_20261209/canary.json
    sha256: cc598c00c53601ae871120fa4bf51e8a9d7a5aa81fa9efbcd177a7551c5be2d8
    role: context
  - path: reports/bacdive_acetone_material_20261209/cohort.json
    sha256: 6dbb7ae582b52a651dd03c6dbf30508129eba4267b4975a4ebae24e5fdb26b3c
    role: context
  - path: reports/bacdive_acetone_material_20261209/owner-strict.tsv
    sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
    role: context
  - path: reports/bacdive_acetone_material_20261209/source-capabilities.json
    sha256: 6f8ebda2c5edd602c8d054212c9da295e30b660dc35fa7cb5f4b2ce5ac2b9e58
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/review_bacdive_acetone_source.py
    sha256: b0f295b70109f760afac88440ac2a83830aa147e10c8e969d3adcfd958a13e6a
    role: context
  - path: scripts/adhoc/save_bacdive_acetone_review.py
    sha256: a882ecaa82fbc6d762090ca8b846063fb7a21fde552266a9eb12f9227174ba15
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
targets:
- target_id: acetone-material
  path: data/ingredients/mapped/Acetone.yaml
  label: MIM:0000256 acetone; bounded original BacDive material identity
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Acetone.yaml
    role: maintained ingredient owner
scope:
  description: One permanent owner and one original BacDive material proposal.
  selection: Exact key bacdive.material-label:acetone in the frozen 131 proposals;
    current owner revision 783620bbf7b891aca8e849891b40f255c98f6e98. Population counts
    this declared one-owner review; other proposal materials were not assessed.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - acetone-material
  exclusions:
  - target: Other 130 proposal keys and other source field classes
    reason: Outside one-material scope.
  - target: Biological associations, conditions, preparations and graph admission
    reason: Not assessed or retained.
checks:
- check_id: original-canary
  name: Original-field/native-writer canary
  status: passed
  required: true
  summary: One endpoint persisted and reopened before the cohort.
  command: scripts/adhoc/review_bacdive_acetone_source.py canary (exact input/runtime
    pins in receipt)
  exit_code: 0
  target_ids:
  - acetone-material
  evidence_ids:
  - canary
- check_id: original-cohort
  name: Bounded same-material native replay
  status: passed
  required: true
  summary: All 10 original acetone fields reopened; 10 chemical endpoints.
  command: scripts/adhoc/review_bacdive_acetone_source.py cohort (same canary runtime/helper/inputs)
  exit_code: 0
  target_ids:
  - acetone-material
  evidence_ids:
  - original-readback
  - writer
- check_id: owner-strict
  name: Current owner strict validation
  status: passed
  required: true
  summary: One owner, zero errors. Initial --report typo exited 2; corrected documented
    --out passed.
  command: scripts/validate_strict.py data/ingredients/mapped/Acetone.yaml --out reports/bacdive_acetone_material_20261209/owner-strict.tsv
  exit_code: 0
  target_ids:
  - acetone-material
  evidence_ids:
  - schema
- check_id: source-admission
  name: Whole-source and finalized-graph admission
  status: unavailable
  required: false
  summary: 'Existing KG #2002 namespace and #2007 occurrence obligations remain. No
    source exporter, graph build, or production enrollment was attempted.'
  target_ids:
  - acetone-material
  evidence_ids:
  - capability
- check_id: external-grounding
  name: External ontology and corpus release gates
  status: not_applicable
  required: false
  summary: The frozen supported MIM-to-CHEBI row is preserved as context. No new ontology
    assertion, owner edit, or full-corpus curation is proposed.
  target_ids:
  - acetone-material
evidence:
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Acetone.yaml
  locator: MIM:0000256
  accessed_at: '2026-12-09T21:12:50Z'
  support: supports
  summary: 'The complete current owner denotes acetone: CAS 67-64-1, C3H6O, CC(C)=O,
    and propan-2-one synonym. The original owner revision is retained separately;
    only appended history and inventory category changed.'
  snapshot_sha256: 33f976bf04cb3d8901583674615dc46392f4ec866f224aafaea3140b0065d973
- evidence_id: original-readback
  kind: primary_source
  reference: reports/bacdive_acetone_material_20261209/cohort.json
  locator: material.catalogue_material; selected original field and whole-item hashes
  accessed_at: '2026-12-09T21:12:50Z'
  support: supports
  summary: Reopened the frozen catalogue and all 10 exact acetone fields with native
    CHEBI:15347. All literal-label/native-ID occurrences agree. The receipt pins the
    actual external original files without copying their biological contents into
    this review.
  snapshot_sha256: 6dbb7ae582b52a651dd03c6dbf30508129eba4267b4975a4ebae24e5fdb26b3c
- evidence_id: canary
  kind: validation
  reference: reports/bacdive_acetone_material_20261209/canary.json
  locator: selected[0]
  accessed_at: '2026-12-09T21:12:50Z'
  support: supports
  summary: One untouched original field serialized one native CHEBI:15347 endpoint;
    its persisted receipt was reopened before the same-path ten-field replay.
  snapshot_sha256: cc598c00c53601ae871120fa4bf51e8a9d7a5aa81fa9efbcd177a7551c5be2d8
- evidence_id: writer
  kind: validation
  reference: reports/bacdive_acetone_material_20261209/cohort.json
  locator: serialized_material_endpoints
  accessed_at: '2026-12-09T21:12:50Z'
  support: supports
  summary: The ordinary dict-capable native writer serialized 10 of 10 selected fields
    to CHEBI:15347. Graph rows existed only in memory. This is single-field transport
    evidence, not a finalized graph or native source-identity admission.
  snapshot_sha256: 6dbb7ae582b52a651dd03c6dbf30508129eba4267b4975a4ebae24e5fdb26b3c
- evidence_id: capability
  kind: record_content
  reference: reports/bacdive_acetone_material_20261209/source-capabilities.json
  locator: 'KG #2042 prefix declarations and fixed material observer'
  accessed_at: '2026-12-09T21:12:50Z'
  support: context_only
  summary: The authoritative selected prefix maps do not declare bacdive.material-label;
    the observer's literal selection is quinic acid. Acetone produced zero native
    material-coordinate events.
  snapshot_sha256: 6f8ebda2c5edd602c8d054212c9da295e30b660dc35fa7cb5f4b2ce5ac2b9e58
- evidence_id: schema
  kind: validation
  reference: reports/bacdive_acetone_material_20261209/owner-strict.tsv
  locator: IngredientRecord
  accessed_at: '2026-12-09T21:12:50Z'
  support: supports
  summary: The documented strict validator examined one current owner with zero errors.
  snapshot_sha256: 4ccba8b77ce80cf210105b5284b5953747729aba576ccdeecb81f7db84eb721b
assessments:
- assessment_id: material-identity
  area: identity
  topic: Original typed acetone material and the permanent owner
  outcome: supported
  target_ids:
  - acetone-material
  evidence_ids:
  - owner
  - original-readback
  - canary
  - writer
  - capability
  - schema
  summary: Acetone's literal original label and native chemical identifier agree across
    the selected original fields and independent catalogue. The owner is the same
    single unsubstituted ketone; neither a hydrate, salt, stereoisomer, nor mixture
    identity is asserted. This is a chemical-material finding only; it cannot supply
    the missing source namespace or graph provenance.
  dimensions:
  - name: material_identity_scope
    value: listed_original_typed_fields
    definition: Exact original fields in the hashed source receipt only.
    evidence_ids:
    - original-readback
  - name: source_binding_disposition
    value: WITHHOLD
    definition: Inventory namespace and ordinary coordinate admission are unresolved.
    evidence_ids:
    - capability
  - name: accepted_source_bindings
    value: '0'
    definition: No native source binding was created.
    evidence_ids:
    - capability
  metrics:
  - name: original acetone fields
    value: 10
    unit: fields
    definition: Fields matching both literal acetone and original CHEBI:15347.
  - name: serialized chemical endpoints
    value: 10
    unit: endpoints
    denominator: 10
    definition: Ordinary single-field replay before graph deduplication.
findings: []
actions: []
limitations:
- Chemical material support is not an exporter-compatible whole-source vote and creates
  no accepted binding.
- 'The source key is an inventory spelling key, not a BacDive provider accession;
  its namespace authority remains unresolved (KG #2002).'
- 'Native coordinate observation currently enrolls quinic acid only (KG #2007/#2042).
  The acetone writer replay produced zero such events.'
- Source receipt binds complete original parent/item hashes; no original biological
  payloads or transient graph rows are exported.
- The native review captures local receipts whose original external paths/hashes were
  freshly checked; it does not embed the full provider dataset.
- Current external mapping support is the pre-existing frozen release decision, not
  a new ontology review. No literature or chemical service was acquired.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1757
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002
- https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2007
tags:
- bacdive
- acetone
- material-only
- source-proposal-withheld
```
