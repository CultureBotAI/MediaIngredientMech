# Independent source identity: all 96 frozen BacDive (-)-quinic acid positions

- Review: 20261210T010241Z-bacdive-quinic-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-10T00:50:38Z
- Finished UTC: 2026-12-10T01:02:41Z
- Reviewer: codex:/root/nacl_successor_skeptic (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

SUPPORT same_material for bacdive.material-label:%28-%29-quinic%20acid to permanent MIM:0000002, at the exact 96-occurrence native target. Every selected original typed field pairs the literal (-)-quinic acid with ChEBI 17521. The current owner and the independently retrieved three-star ChEBI authority agree in full stereochemical InChI, SMILES, formula and neutral charge. This is a material-designation identity review, without organism associations, experimental interpretation or graph-production acceptance.

## Scope And Provenance

One KG-Microbe-defined BacDive material spelling, including all 96 captured original typed material positions, the current permanent MIM owner and its exact existing 13-field chemical row.

Selection: Native source_position 1, source-1, semantic mim-source-identity-sha256-v1 digest 9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base d0054f16c9b62bd7eeff0dbfc13bfe37820717f7.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| source-1 | reports/bacdive_quinic_source_review_20261209/nodes.tsv # {"source_id":"bacdive.material-label:%28-%29-quinic%20acid","source_position":1} | snapshot_row | bacdive.material-label:%28-%29-quinic%20acid |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Exactly one original typed field reopened | passed | True | source-1 | Persisted one-field receipt was reread before cohort execution; original source hash, complete parent/item commitments and exact material pair agreed. |
| Complete original material cohort reopened | passed | True | source-1 | All 96 coordinates across 95 parent digests matched. The complete typed-field scan found zero label-only or identifier-only cases. Original bytes were hashed before and after. Captured writer coverage reconciled as 94 plus 2 without predicates; writer was not rerun. |
| Current owner versus independently captured chemical authority | passed | True | source-1 | Owner and fresh ChEBI JSON match full InChI and stereochemical SMILES; C7H12O6, neutral charge, 3-star CHEBI:17521. The complete 13-field row was reopened with native read_sssom and row_sha256. |
| Native exact target and five required input pins | passed | True | source-1 | Native inspect captured current inputs. The original native payload digest was recomputed; source row, all occurrences, both ID ledgers and owner hashes match the frozen target. |
| Optional independent MOL-to-InChI calculation | unavailable | False | source-1 | RDKit is absent from both existing selected Python environments. No package was installed. Chemical comparison instead uses the authority's actual captured standard InChI and SMILES, with unmodified chemical-only MOL retained as corroboration. |

## Scientific And Domain Assessments

### Complete source-entity material identity

identity: supported. Targets: source-1.

same_material: the source designation and every captured typed occurrence denote the same neutral (−)-quinic acid as MIM:0000002.

The original label explicitly supplies the negative optical-rotation stereodescriptor and its paired native identifier is ChEBI:17521 in all 96 positions. That authority specifies the (−)-enantiomer and matches the owner's entire stereochemical InChI, not merely connectivity or formula. I therefore find no generic-quinic-acid, opposite-enantiomer, salt or conjugate-base collapse. The 94/2 writer partition reflects predicate eligibility, not a chemical disagreement: the two non-emitted positions retain the same verified material identity. The evidence establishes the identity of the dataset's material designation, not analytical certification of experimental specimens or any strain-specific association.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| original-fields | reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json; original_field_canary and original_field_cohort.selected[0:96] | supports | Independently streamed the hash-pinned original BacDive file through the ordinary typed material locator. Only material labels, chemical IDs and opaque parent/item/coordinate commitments are exported; all 96 positions agree and no typed label/ID conflicts were found. |
| chemical-authority | reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json; chemical_authority | supports | Fresh ChEBI CHEBI:17521 JSON material-only projection and original MOL; exact neutral (−)-quinic acid structure. Full InChIKey AAWZDTNXLSGCEK-WYWMIBKRSA-N. The opposite enantiomer has the /m0/s1 layer; quinate carries -1 charge and is outside this identity. |
| owner | data/ingredients/mapped/(-)-quinic_Acid.yaml; mim_id, identifier, preferred_term, ontology_mapping, chemical_properties | supports | Current permanent MIM:0000002 is the neutral stereospecific (−)-quinic acid; full structure agrees with the independent ChEBI authority. Historical occurrence statistics and curation votes were not interpreted as source-identity proof. |
| external-row | reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json; native_external_assertion.complete_row (all 13 fields, physical position 2) | supports | The unchanged MIM:0000002 skos:exactMatch CHEBI:17521 row has digest dd5def43b995bbdc92c7800557c0f1edfabfa82cf6ce07dad78933183aaa3ead. Its LexicalMatching method, 0.99 confidence, dates and provenance remain historical row metadata, not the method or certainty of this new source review. |
| namespace | reports/bacdive_quinic_source_review_20261209/source-evidence.json; kg_commit, kg_prefix_base, source_iri, selected_catalogue | supports | The selected KG-Microbe a91475679 namespace declares a project-owned exact-spelling URL. It does not claim to be a BacDive-issued accession. The frozen source spelling, native chemical ID and current owner agree; percent encoding preserves the original literal. |

## Limits And Additional Notes

- Material identity of the explicit source designation is assessed; experimental specimen purity, absolute stereochemical measurement and physical supply form were not measured.
- Original fields were independently reopened on M1. The historical ordinary writer was not rerun; its exact captured 94/2 material-only partition was reconciled with the complete original coordinate set.
- The optional MOL-to-InChI recalculation was unavailable. The actual ChEBI standard InChI and stereochemical SMILES were retrieved and compared exactly to the owner instead.
- This working-tree review pins actual input bytes and base commit; it does not claim those new evidence bytes were committed before the native save.
- The 13-field external row remains separately governed. Its prior review, numerical confidence and method were not adopted as this review's scientific judgment.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261210T010241Z-bacdive-quinic-skeptic
kind: record
repository: CultureBotAI/MediaIngredientMech
title: 'Independent source identity: all 96 frozen BacDive (-)-quinic acid positions'
started_at: '2026-12-10T00:50:38Z'
finished_at: '2026-12-10T01:02:41Z'
reviewer:
  identity: codex:/root/nacl_successor_skeptic
  kind: agent
  model: GPT-Rosalind (system-identified model; xhigh review requested)
  independence: independent
  independence_basis: 'This agent did not author the quinic source request or primary
    scientific assessment. I reopened the frozen originals and authority and authored
    this judgment independently. My earlier technical #1985 review supplied no scientific
    vote. Historical external-row dispositions were treated only as retained provenance,
    not as evidence deciding this source identity.'
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
native_verdict: same_material
scientific_review: true
summary: SUPPORT same_material for bacdive.material-label:%28-%29-quinic%20acid to
  permanent MIM:0000002, at the exact 96-occurrence native target. Every selected
  original typed field pairs the literal (-)-quinic acid with ChEBI 17521. The current
  owner and the independently retrieved three-star ChEBI authority agree in full stereochemical
  InChI, SMILES, formula and neutral charge. This is a material-designation identity
  review, without organism associations, experimental interpretation or graph-production
  acceptance.
source:
  git_revision: d0054f16c9b62bd7eeff0dbfc13bfe37820717f7
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ids/mim_id_lifecycle.tsv
    sha256: 58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2
    role: context
  - path: data/ids/mim_id_registry.tsv
    sha256: 94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7
    role: context
  - path: data/ingredients/mapped/(-)-quinic_Acid.yaml
    sha256: ea2fef442cbfaa19e1a1dae2d201521e988a554894d25f8d5359940beac6288b
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/bacdive_quinic_source_review_20261209/nodes.tsv
    sha256: 23d587ad8fdb7673a1c68dfc5187aeabbe7019e2ff73cb43f2f815deab2c30fb
    role: target
  - path: reports/bacdive_quinic_source_review_20261209/occurrences.tsv
    sha256: 57af26d52777af9b9cb345354d764bcc220b6410c113b330b700545b1711ead2
    role: context
  - path: reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json
    sha256: 40363bcc2fdb311cd4109dc952059c7990c18cee51304b6ef76b603771194433
    role: context
  - path: reports/bacdive_quinic_source_review_20261209/source-evidence.json
    sha256: 1ecb622965c16ba9b7bdba09ce0b5fb500293c1b3e80337387baa3951eacfe3b
    role: context
  - path: reports/bacdive_quinic_source_review_20261209/source-roles.tsv
    sha256: db86b91781230e75ff42120738aa8232002060ae6f88fa93a3a9f33fc1d96f1d
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/review_bacdive_quinic_identity_skeptic_20261210.py
    sha256: 5f03e4ebd32b8c3710acf03b2c99e0759de9568ca717355b0d3e04bec5190c4a
    role: context
  - path: scripts/record_review.py
    sha256: 95a4ec41e38ec47ba3578e76838c46a0adbf47e49ad3636524735d08cfcb1c4d
    role: context
  - path: src/mediaingredientmech/export/source_bindings.py
    sha256: 976390ba33e1364d9d2d26b227a5519548e64e73ede9593964e487538c5cd562
    role: context
scope:
  description: One KG-Microbe-defined BacDive material spelling, including all 96
    captured original typed material positions, the current permanent MIM owner and
    its exact existing 13-field chemical row.
  selection: Native source_position 1, source-1, semantic mim-source-identity-sha256-v1
    digest 9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - source-1
  exclusions:
  - target: Organisms, observations, media, conditions and growth predicates
    reason: Only the material designation at each opaque source coordinate was assessed.
  - target: Other spellings, other materials and future source versions
    reason: This decision binds the selected frozen source entity and its exact captured
      occurrence population.
  - target: Production graph and release enrollment
    reason: A native scientific report alone grants neither publication nor consumer
      admission.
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
checks:
- check_id: original-canary
  name: Exactly one original typed field reopened
  status: passed
  required: true
  target_ids:
  - source-1
  command: review_bacdive_quinic_identity_skeptic_20261210.py original --first (exact
    paths retained in helper and private canary)
  exit_code: 0
  summary: Persisted one-field receipt was reread before cohort execution; original
    source hash, complete parent/item commitments and exact material pair agreed.
  evidence_ids:
  - original-fields
- check_id: original-cohort
  name: Complete original material cohort reopened
  status: passed
  required: true
  target_ids:
  - source-1
  command: review_bacdive_quinic_identity_skeptic_20261210.py original --canary .temp/bacdive-quinic-skeptic-20261210/original-canary.json
    (full 96-position scope)
  exit_code: 0
  summary: All 96 coordinates across 95 parent digests matched. The complete typed-field
    scan found zero label-only or identifier-only cases. Original bytes were hashed
    before and after. Captured writer coverage reconciled as 94 plus 2 without predicates;
    writer was not rerun.
  evidence_ids:
  - original-fields
- check_id: chemical-form
  name: Current owner versus independently captured chemical authority
  status: passed
  required: true
  target_ids:
  - source-1
  command: review_bacdive_quinic_identity_skeptic_20261210.py context --staging .temp/bacdive-quinic-skeptic-20261210
    --output reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json --structure-retrieved-at
    2026-12-10T00:55:52Z
  exit_code: 0
  summary: Owner and fresh ChEBI JSON match full InChI and stereochemical SMILES;
    C7H12O6, neutral charge, 3-star CHEBI:17521. The complete 13-field row was reopened
    with native read_sssom and row_sha256.
  evidence_ids:
  - chemical-authority
  - owner
  - external-row
- check_id: native-target
  name: Native exact target and five required input pins
  status: passed
  required: true
  target_ids:
  - source-1
  command: scripts/record_review.py inspect --targets .temp/bacdive-quinic-skeptic-20261210/targets.json
    --input <five native source-review inputs and selected scientific evidence>
  exit_code: 0
  summary: Native inspect captured current inputs. The original native payload digest
    was recomputed; source row, all occurrences, both ID ledgers and owner hashes
    match the frozen target.
  evidence_ids:
  - original-fields
  - owner
  - namespace
- check_id: mol-recalculation
  name: Optional independent MOL-to-InChI calculation
  status: unavailable
  required: false
  target_ids:
  - source-1
  summary: RDKit is absent from both existing selected Python environments. No package
    was installed. Chemical comparison instead uses the authority's actual captured
    standard InChI and SMILES, with unmodified chemical-only MOL retained as corroboration.
  evidence_ids:
  - chemical-authority
evidence:
- evidence_id: original-fields
  kind: primary_source
  reference: reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json
  locator: original_field_canary and original_field_cohort.selected[0:96]
  accessed_at: '2026-12-10T01:02:41Z'
  support: supports
  summary: Independently streamed the hash-pinned original BacDive file through the
    ordinary typed material locator. Only material labels, chemical IDs and opaque
    parent/item/coordinate commitments are exported; all 96 positions agree and no
    typed label/ID conflicts were found.
  snapshot_sha256: 40363bcc2fdb311cd4109dc952059c7990c18cee51304b6ef76b603771194433
- evidence_id: chemical-authority
  kind: database
  reference: reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json
  locator: chemical_authority
  accessed_at: '2026-12-10T01:02:41Z'
  support: supports
  summary: Fresh ChEBI CHEBI:17521 JSON material-only projection and original MOL;
    exact neutral (−)-quinic acid structure. Full InChIKey AAWZDTNXLSGCEK-WYWMIBKRSA-N.
    The opposite enantiomer has the /m0/s1 layer; quinate carries -1 charge and is
    outside this identity.
  snapshot_sha256: 40363bcc2fdb311cd4109dc952059c7990c18cee51304b6ef76b603771194433
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/(-)-quinic_Acid.yaml
  locator: mim_id, identifier, preferred_term, ontology_mapping, chemical_properties
  accessed_at: '2026-12-10T01:02:41Z'
  support: supports
  summary: Current permanent MIM:0000002 is the neutral stereospecific (−)-quinic
    acid; full structure agrees with the independent ChEBI authority. Historical occurrence
    statistics and curation votes were not interpreted as source-identity proof.
  snapshot_sha256: ea2fef442cbfaa19e1a1dae2d201521e988a554894d25f8d5359940beac6288b
- evidence_id: external-row
  kind: record_content
  reference: reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json
  locator: native_external_assertion.complete_row (all 13 fields, physical position
    2)
  accessed_at: '2026-12-10T01:02:41Z'
  support: supports
  summary: The unchanged MIM:0000002 skos:exactMatch CHEBI:17521 row has digest dd5def43b995bbdc92c7800557c0f1edfabfa82cf6ce07dad78933183aaa3ead.
    Its LexicalMatching method, 0.99 confidence, dates and provenance remain historical
    row metadata, not the method or certainty of this new source review.
  snapshot_sha256: 40363bcc2fdb311cd4109dc952059c7990c18cee51304b6ef76b603771194433
- evidence_id: namespace
  kind: authority
  reference: reports/bacdive_quinic_source_review_20261209/source-evidence.json
  locator: kg_commit, kg_prefix_base, source_iri, selected_catalogue
  accessed_at: '2026-12-10T01:02:41Z'
  support: supports
  summary: The selected KG-Microbe a91475679 namespace declares a project-owned exact-spelling
    URL. It does not claim to be a BacDive-issued accession. The frozen source spelling,
    native chemical ID and current owner agree; percent encoding preserves the original
    literal.
  snapshot_sha256: 1ecb622965c16ba9b7bdba09ce0b5fb500293c1b3e80337387baa3951eacfe3b
assessments:
- assessment_id: disposition
  area: identity
  topic: Complete source-entity material identity
  outcome: supported
  target_ids:
  - source-1
  evidence_ids:
  - original-fields
  - chemical-authority
  - owner
  - external-row
  - namespace
  summary: 'same_material: the source designation and every captured typed occurrence
    denote the same neutral (−)-quinic acid as MIM:0000002.'
  details: 'The original label explicitly supplies the negative optical-rotation stereodescriptor
    and its paired native identifier is ChEBI:17521 in all 96 positions. That authority
    specifies the (−)-enantiomer and matches the owner''s entire stereochemical InChI,
    not merely connectivity or formula. I therefore find no generic-quinic-acid, opposite-enantiomer,
    salt or conjugate-base collapse. The 94/2 writer partition reflects predicate
    eligibility, not a chemical disagreement: the two non-emitted positions retain
    the same verified material identity. The evidence establishes the identity of
    the dataset''s material designation, not analytical certification of experimental
    specimens or any strain-specific association.'
  dimensions:
  - name: source_identity_scope
    value: all_source_occurrences
    definition: All 96 captured original positions in the exact native target; no
      sampling.
    evidence_ids:
    - original-fields
  - name: source_identity_disposition
    value: same_material
    definition: Independent scientific support for this source material designation
      to permanent MIM:0000002.
    evidence_ids:
    - original-fields
    - chemical-authority
    - owner
    - external-row
    - namespace
  - name: chemical_form
    value: neutral_minus_quinic_acid
    definition: The (−)-enantiomer, C7H12O6, net charge 0; the opposite enantiomer
      and quinate are excluded.
    evidence_ids:
    - chemical-authority
    - owner
  - name: publication_scope
    value: scientific_candidate_only
    definition: No production binding, external mapping replacement or graph admission
      is performed.
    evidence_ids:
    - namespace
    - external-row
findings: []
actions: []
limitations:
- Material identity of the explicit source designation is assessed; experimental specimen
  purity, absolute stereochemical measurement and physical supply form were not measured.
- Original fields were independently reopened on M1. The historical ordinary writer
  was not rerun; its exact captured 94/2 material-only partition was reconciled with
  the complete original coordinate set.
- The optional MOL-to-InChI recalculation was unavailable. The actual ChEBI standard
  InChI and stereochemical SMILES were retrieved and compared exactly to the owner
  instead.
- This working-tree review pins actual input bytes and base commit; it does not claim
  those new evidence bytes were committed before the native save.
- The 13-field external row remains separately governed. Its prior review, numerical
  confidence and method were not adopted as this review's scientific judgment.
links:
- https://www.ebi.ac.uk/chebi/CHEBI:17521
- https://www.ebi.ac.uk/chebi/CHEBI:36124
- https://www.ebi.ac.uk/chebi/CHEBI:29751
tags:
- source-identity
- bacdive
- quinic-acid
- independent-skeptic
- material-only
```
