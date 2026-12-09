# Primary review of the existing corrected Ardacin B full row

- Review: 20261209T221202Z-ardacin-existing-full-row-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T22:01:00Z
- Finished UTC: 2026-12-09T22:12:02Z
- Reviewer: Codex /root/xanthine_primary, primary chemical reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The local Ardacin B identifier existed before MIM imported it, and the original import preserves that specific identity. The cited primary literature supports a distinct B factor, the aridicin-to-ardacin name change and glycopeptide classification. The corrected comment preserves that local identity alongside a generic parent without equating factor B with the parent or a complex. The inherited 0.99 is supportable only as the documented fixed native registry-row grade, not a measured probability. NCIT and backfill credits are superseded history, not present identity authorities. All historical holds remain in force.

## Scope And Provenance

Complete 13-field existing corrected registry row 429 and its identity, comment, grading and provenance

Selection: corrections[0].corrected_row at MIM 116c30c8fc7ac1e7f46528969066fad2d322a344
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 116c30c8fc7ac1e7f46528969066fad2d322a344.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| ardacin-existing-full-row | reports/successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json # corrections[0].corrected_row; canonical_position=429; all 13 fields | snapshot_row | Existing corrected Ardacin B registry row 429 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Authenticate all 13 fields, owner and pre-import registry declarations | passed | True | ardacin-existing-full-row | Exact full-row and owner hashes match. Both pinned KG tables independently retain the same material name and local identifier. The namespace declaration predates the original MIM import, which predates the KG import-back commit. The candidate's original WITHHOLD remains unchanged. |
| Native capture of the exact target and physically retained review inputs | passed | True | ardacin-existing-full-row | The native inspector captured the target JSON, maintained owner, rules, original Git captures, helper, strict receipt and both private PDFs before the final judgment. |
| Strict native validation of the maintained owner | passed | True | ardacin-existing-full-row | One owner validated with zero schema errors. Structural validity is separate from the scientific assessment. |
| Physically inspect both cited primary PDFs and the public ChEBI class | passed | True | ardacin-existing-full-row | Anonymous downloads yielded genuine PDF files. Sitrin Table 1 on printed page 565 and Chung Figure 1 and renaming footnote on printed page 652 were rendered and visually inspected. Current ChEBI identifies CHEBI:24396 as glycopeptide. |
| Reproduce the historical NCIT and OLS API responses | unavailable | False | ardacin-existing-full-row | Original OLS response bytes were not available in the reviewed checkout. The NCIT token is used solely as recorded superseded provenance, not as present scientific evidence. |
| Corpus synchronization and production release qualification | not_applicable | False | ardacin-existing-full-row | This review changes no owner, mapping, archive or release enrollment. |

## Scientific And Domain Assessments

### Subject, object, labels, predicate and object_source

identity: supported. Targets: ardacin-existing-full-row.

MIM:0000376 and the independently pre-existing kgmicrobe.compound:ardacin_b represent the same retained distinct B-factor concept. The name and registry namespace are correct. This supports the bounded exact registry assertion without equating factor B with generic Ardacin or its parent class.

### Generic parent wording and factor boundary

scope: supported. Targets: ardacin-existing-full-row.

The corrected comment accurately retains the local B identity alongside parent CHEBI:24396. The parent is a class, not the exact target of this row. Neither an Ardacin complex nor a supplied product is asserted equivalent.

### Numeric confidence 0.99 and mapping_justification

quantity: supported. Targets: ardacin-existing-full-row.

The published 0.99 is reproducible as the fixed native registry-row grade. I support it only in that defined process meaning. It is not a 99-percent empirical probability, a purity value or evidence that the original LOW ontology search became reliable. ManualMappingCuration denotes the declared registry-curation method and does not imply a human performed this automated export.

### Every source token and mapping_date

provenance: supported. Targets: ardacin-existing-full-row.

The KG placeholder credit records the imported local identity. NCIT label-exact and backfill_parent_terms record a superseded parent step and are not current B-factor authorities. The two papers support distinct-factor nomenclature and classification. The captured-OLS credit is owner history; the original API bytes were not independently recovered. stable_id_adoption and the November 10 date are administrative provenance. These credits are not independent votes and the later KG import-back is not corroboration.

### other and validation_method

nomenclature: supported. Targets: ardacin-existing-full-row.

Both fields are empty. No unsafe synonym or old validation stamp is exported. The owner separately retains aridicin B as a sourced synonym, but this particular row does not publish it in other. An empty validation stamp makes no claim of completed downstream validation.

### Complete existing full-row primary decision and preserved holds

evidence: supported. Targets: ardacin-existing-full-row.

I support all 13 fields under the explicit registry-grade and historical-source meanings above. This decision covers only hash 78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37. It does not clear the original WITHHOLD, grant production admission or transfer to a different dated successor.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| physical | reports/ardacin_existing_primary_20261209/inspection.json | supports | Authenticated complete corrected row, exact owner, actual Git captures, material-only declaration fields, dates, source tokens and unchanged historical hold. |
| declaration | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv; Line 79, chemical_name, ontology_id, ontology_name and category only; corroborated at 08ac8a0c32542706ddfaedf0101b19c25bebfbd7 | supports | The actual April 14 KG table already declares Ardacin B as kgmicrobe.compound:ardacin_b. The declaration predates MIM's April 25 import. Predicate and other biological assertions from this table are excluded from this assessment. |
| original-import | https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml; identifier, preferred_term, placeholder mapping and CREATED_FROM_KGM_PLACEHOLDER event | supports | MIM originally imported the existing local identifier with label Ardacin B. Its LOW OLS lookup grade concerns ontology candidates, not a measured probability of the local identifier. The later KG import-back is not an independent identity witness. |
| owner | data/ingredients/mapped/Ardacin_B.yaml; Complete record and curation history | supports | Permanent MIM:0000376 retains the original local identifier. The owner distinguishes factor B and records glycopeptide as its asymmetric parent. It explicitly supersedes the NCIT parent evidence and excludes supplied preparation, purity and exact complex identity claims. |
| sitrin | https://doi.org/10.7164/antibiotics.38.561; Printed page 565, Table 1 and chemical-class conclusion; PDF page 5 visually inspected | supports | The paper distinguishes A, B and C as separate factors. Table 1 gives factor B empirical formula C82H84N8O30Cl4 and supports the glycopeptide classification. No preparation or biological claims are adopted. |
| chung | https://doi.org/10.7164/antibiotics.39.652; Printed page 652, Figure 1 and renaming footnote; PDF page 1 visually inspected | supports | The first-page footnote records the aridicin-to-ardacin name change. Figure 1 distinguishes the B factor from A and C. The review uses only nomenclature and chemical identity information from this paper. |
| glycopeptide | https://www.ebi.ac.uk/chebi/CHEBI:24396; Identifier, canonical label and class definition | supports | CHEBI:24396 is the generic glycopeptide class. This supports the parent label and specificity distinction, without turning that class into an exact identifier for Ardacin B. |
| semantics | MAPPING_SEMANTICS.md; Section 2 registry/identity pattern and published other semantics | supports | An actual local registry identity can have an exact row independently of an asymmetric generic parent. The other field carries genuine synonyms, not notes or identity evidence. Neither registry syntax nor a permanent MIM ID grants source or release approval. |
| generator | https://github.com/CultureBotAI/culturebotai-claw/blob/54054de9b7b5cd60650dc65939a4f87edf542867/scripts/build_mim_ingredient_sssom.py; Registry dual-emission block, source aggregation and mapping-date rules | supports | The registry block fixes confidence at 0.99 and justification at ManualMappingCuration, inherits the parent's assembled source/date fields, and emits an empty validation stamp. This explains the fields as native policy and history, not as independently measured chemical certainty. |

## Limits And Additional Notes

- The 0.99 field is endorsed solely as a documented native process grade. No calibrated probability, confidence interval, purity or empirical uncertainty was established.
- NCIT/backfill credits are retained historical provenance. Their superseded parent assertion is not revived, and the original OLS response bytes were not recovered.
- The cited papers support material nomenclature and class membership only within this review. No organism, recipe, experimental operation or production-attribution claim is assessed.
- The raw KG declaration has broader fields, but only its material name, local identifier and category are used. The later KG reimport is explicitly excluded as an independent witness.
- CAS, complete stereostructure, supplied preparation, factor purity and exact equivalence to a generic Ardacin concept remain unverified.
- Shared-library status and exact DOI catalog lookups returned no cached PDF. The two verified public PDFs remain private; this task's external writes are limited to the user's repository review artifacts.
- The existing candidate, maintained owner, source archives, December WITHHOLD and all enrollment decisions remain unchanged. No other candidate inherits this review.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T221202Z-ardacin-existing-full-row-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary review of the existing corrected Ardacin B full row
started_at: '2026-12-09T22:01:00Z'
finished_at: '2026-12-09T22:12:02Z'
reviewer:
  identity: Codex /root/xanthine_primary, primary chemical reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author the existing owner, corrected row, KG declaration
    or MIM import. I independently inspected their physical bytes, chronology, native
    generator and both cited primary PDFs. No other Ardacin full-row review informed
    this judgment.
skill: lbnl-mech-record-review with native MIM review-sssom-output
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORTED for existing full row 78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37
  under native registry-grade and historical-source semantics only. This is not a
  release disposition or a review of a later successor.
summary: The local Ardacin B identifier existed before MIM imported it, and the original
  import preserves that specific identity. The cited primary literature supports a
  distinct B factor, the aridicin-to-ardacin name change and glycopeptide classification.
  The corrected comment preserves that local identity alongside a generic parent without
  equating factor B with the parent or a complex. The inherited 0.99 is supportable
  only as the documented fixed native registry-row grade, not a measured probability.
  NCIT and backfill credits are superseded history, not present identity authorities.
  All historical holds remain in force.
scope:
  description: Complete 13-field existing corrected registry row 429 and its identity,
    comment, grading and provenance
  selection: corrections[0].corrected_row at MIM 116c30c8fc7ac1e7f46528969066fad2d322a344
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - ardacin-existing-full-row
  exclusions:
  - target: Later identity-only successor or any different row bytes
    reason: Requires a separate assessment of its exact physical target.
  - target: Organism associations, recipes, production attribution and graph admission
    reason: Only material identity and mapping provenance are assessed.
  - target: Supplier preparation, purity, CAS identity, stereostructure and exact
      mapping to generic Ardacin
    reason: No such identity claim is established or authorized by this registry row.
checks:
- check_id: physical-inputs
  name: Authenticate all 13 fields, owner and pre-import registry declarations
  status: passed
  required: true
  target_ids:
  - ardacin-existing-full-row
  command: python scripts/adhoc/inspect_ardacin_existing_full_row.py --kg-root ../kgm-nacl-open-coverage-20261209
    --claw-root ../claw-reviewed-primary-methods-2144
  exit_code: 0
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  summary: Exact full-row and owner hashes match. Both pinned KG tables independently
    retain the same material name and local identifier. The namespace declaration
    predates the original MIM import, which predates the KG import-back commit. The
    candidate's original WITHHOLD remains unchanged.
- check_id: native-inspection
  name: Native capture of the exact target and physically retained review inputs
  status: passed
  required: true
  target_ids:
  - ardacin-existing-full-row
  command: python scripts/record_review.py inspect --targets .temp/ardacin-existing-primary/targets.yaml
    with the 12 explicit context inputs listed in source.inputs
  exit_code: 0
  evidence_ids:
  - physical
  summary: The native inspector captured the target JSON, maintained owner, rules,
    original Git captures, helper, strict receipt and both private PDFs before the
    final judgment.
- check_id: strict-owner
  name: Strict native validation of the maintained owner
  status: passed
  required: true
  target_ids:
  - ardacin-existing-full-row
  command: python scripts/validate_strict.py data/ingredients/mapped/Ardacin_B.yaml
    --out .temp/ardacin-existing-primary/strict-errors.tsv
  exit_code: 0
  evidence_ids:
  - owner
  summary: One owner validated with zero schema errors. Structural validity is separate
    from the scientific assessment.
- check_id: primary-chemistry
  name: Physically inspect both cited primary PDFs and the public ChEBI class
  status: passed
  required: true
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - sitrin
  - chung
  - glycopeptide
  summary: Anonymous downloads yielded genuine PDF files. Sitrin Table 1 on printed
    page 565 and Chung Figure 1 and renaming footnote on printed page 652 were rendered
    and visually inspected. Current ChEBI identifies CHEBI:24396 as glycopeptide.
- check_id: original-ols
  name: Reproduce the historical NCIT and OLS API responses
  status: unavailable
  required: false
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - owner
  - generator
  summary: Original OLS response bytes were not available in the reviewed checkout.
    The NCIT token is used solely as recorded superseded provenance, not as present
    scientific evidence.
- check_id: full-release
  name: Corpus synchronization and production release qualification
  status: not_applicable
  required: false
  target_ids:
  - ardacin-existing-full-row
  summary: This review changes no owner, mapping, archive or release enrollment.
evidence:
- evidence_id: physical
  kind: validation
  reference: reports/ardacin_existing_primary_20261209/inspection.json
  snapshot_sha256: 7d2492d56ec3b436fdcda2d24f0a92e6388322ac2abe617ce66f3101590308a4
  accessed_at: '2026-12-09T22:12:02Z'
  support: supports
  summary: Authenticated complete corrected row, exact owner, actual Git captures,
    material-only declaration fields, dates, source tokens and unchanged historical
    hold.
- evidence_id: declaration
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv
  snapshot_sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
  locator: Line 79, chemical_name, ontology_id, ontology_name and category only; corroborated
    at 08ac8a0c32542706ddfaedf0101b19c25bebfbd7
  accessed_at: '2026-12-09T22:01:00Z'
  support: supports
  summary: The actual April 14 KG table already declares Ardacin B as kgmicrobe.compound:ardacin_b.
    The declaration predates MIM's April 25 import. Predicate and other biological
    assertions from this table are excluded from this assessment.
- evidence_id: original-import
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ardacin_B.yaml
  snapshot_sha256: 5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c
  locator: identifier, preferred_term, placeholder mapping and CREATED_FROM_KGM_PLACEHOLDER
    event
  accessed_at: '2026-12-09T22:01:00Z'
  support: supports
  summary: MIM originally imported the existing local identifier with label Ardacin
    B. Its LOW OLS lookup grade concerns ontology candidates, not a measured probability
    of the local identifier. The later KG import-back is not an independent identity
    witness.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Ardacin_B.yaml
  snapshot_sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
  locator: Complete record and curation history
  accessed_at: '2026-12-09T22:01:00Z'
  support: supports
  summary: Permanent MIM:0000376 retains the original local identifier. The owner
    distinguishes factor B and records glycopeptide as its asymmetric parent. It explicitly
    supersedes the NCIT parent evidence and excludes supplied preparation, purity
    and exact complex identity claims.
- evidence_id: sitrin
  kind: primary_source
  reference: https://doi.org/10.7164/antibiotics.38.561
  snapshot_sha256: 0c503774aa4daa58e71f7d2c259215c6306c6b74b77dd3c1b7faca92ac8d81c9
  locator: Printed page 565, Table 1 and chemical-class conclusion; PDF page 5 visually
    inspected
  accessed_at: '2026-12-09T22:10:00Z'
  support: supports
  summary: The paper distinguishes A, B and C as separate factors. Table 1 gives factor
    B empirical formula C82H84N8O30Cl4 and supports the glycopeptide classification.
    No preparation or biological claims are adopted.
- evidence_id: chung
  kind: primary_source
  reference: https://doi.org/10.7164/antibiotics.39.652
  snapshot_sha256: c0f09e4750cdeef0c3e046cef83e942789acf1497b7de9c08786c897c83dd9d8
  locator: Printed page 652, Figure 1 and renaming footnote; PDF page 1 visually inspected
  accessed_at: '2026-12-09T22:11:00Z'
  support: supports
  summary: The first-page footnote records the aridicin-to-ardacin name change. Figure
    1 distinguishes the B factor from A and C. The review uses only nomenclature and
    chemical identity information from this paper.
- evidence_id: glycopeptide
  kind: database
  reference: https://www.ebi.ac.uk/chebi/CHEBI:24396
  locator: Identifier, canonical label and class definition
  accessed_at: '2026-12-09T22:10:00Z'
  support: supports
  summary: CHEBI:24396 is the generic glycopeptide class. This supports the parent
    label and specificity distinction, without turning that class into an exact identifier
    for Ardacin B.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
  locator: Section 2 registry/identity pattern and published other semantics
  accessed_at: '2026-12-09T22:01:00Z'
  support: supports
  summary: An actual local registry identity can have an exact row independently of
    an asymmetric generic parent. The other field carries genuine synonyms, not notes
    or identity evidence. Neither registry syntax nor a permanent MIM ID grants source
    or release approval.
- evidence_id: generator
  kind: authority
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/54054de9b7b5cd60650dc65939a4f87edf542867/scripts/build_mim_ingredient_sssom.py
  snapshot_sha256: e5571d3bf5b29003324559dbe33abadc08978a6db8140a880ffa05f201b28462
  locator: Registry dual-emission block, source aggregation and mapping-date rules
  accessed_at: '2026-12-09T22:01:00Z'
  support: supports
  summary: The registry block fixes confidence at 0.99 and justification at ManualMappingCuration,
    inherits the parent's assembled source/date fields, and emits an empty validation
    stamp. This explains the fields as native policy and history, not as independently
    measured chemical certainty.
assessments:
- assessment_id: identity
  area: identity
  topic: Subject, object, labels, predicate and object_source
  outcome: supported
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - declaration
  - original-import
  - owner
  - semantics
  - sitrin
  - chung
  summary: MIM:0000376 and the independently pre-existing kgmicrobe.compound:ardacin_b
    represent the same retained distinct B-factor concept. The name and registry namespace
    are correct. This supports the bounded exact registry assertion without equating
    factor B with generic Ardacin or its parent class.
- assessment_id: chemical-comment
  area: scope
  topic: Generic parent wording and factor boundary
  outcome: supported
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - owner
  - sitrin
  - chung
  - glycopeptide
  - semantics
  summary: The corrected comment accurately retains the local B identity alongside
    parent CHEBI:24396. The parent is a class, not the exact target of this row. Neither
    an Ardacin complex nor a supplied product is asserted equivalent.
  dimensions:
  - name: chemical_triage_status
    value: distinct_congener_local_registry_identity
    definition: Factor B remains separate from A, C, the antibiotic complex and the
      generic glycopeptide class.
    evidence_ids:
    - sitrin
    - chung
    - glycopeptide
- assessment_id: native-grade
  area: quantity
  topic: Numeric confidence 0.99 and mapping_justification
  outcome: supported
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - generator
  - semantics
  - original-import
  summary: The published 0.99 is reproducible as the fixed native registry-row grade.
    I support it only in that defined process meaning. It is not a 99-percent empirical
    probability, a purity value or evidence that the original LOW ontology search
    became reliable. ManualMappingCuration denotes the declared registry-curation
    method and does not imply a human performed this automated export.
  metrics:
  - name: Published native registry grade
    value: 0.99
    unit: dimensionless native policy score
    definition: Fixed registry-row export grade, without statistical calibration or
      empirical chemical uncertainty measurement.
    minimum: 0
    maximum: 1
- assessment_id: provenance
  area: provenance
  topic: Every source token and mapping_date
  outcome: supported
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - generator
  - sitrin
  - chung
  summary: The KG placeholder credit records the imported local identity. NCIT label-exact
    and backfill_parent_terms record a superseded parent step and are not current
    B-factor authorities. The two papers support distinct-factor nomenclature and
    classification. The captured-OLS credit is owner history; the original API bytes
    were not independently recovered. stable_id_adoption and the November 10 date
    are administrative provenance. These credits are not independent votes and the
    later KG import-back is not corroboration.
- assessment_id: empty-fields
  area: nomenclature
  topic: other and validation_method
  outcome: supported
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - physical
  - owner
  - generator
  - semantics
  summary: Both fields are empty. No unsafe synonym or old validation stamp is exported.
    The owner separately retains aridicin B as a sourced synonym, but this particular
    row does not publish it in other. An empty validation stamp makes no claim of
    completed downstream validation.
- assessment_id: disposition
  area: evidence
  topic: Complete existing full-row primary decision and preserved holds
  outcome: supported
  target_ids:
  - ardacin-existing-full-row
  evidence_ids:
  - physical
  - declaration
  - original-import
  - owner
  - sitrin
  - chung
  - semantics
  - generator
  summary: I support all 13 fields under the explicit registry-grade and historical-source
    meanings above. This decision covers only hash 78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37.
    It does not clear the original WITHHOLD, grant production admission or transfer
    to a different dated successor.
findings: []
actions: []
limitations:
- The 0.99 field is endorsed solely as a documented native process grade. No calibrated
  probability, confidence interval, purity or empirical uncertainty was established.
- NCIT/backfill credits are retained historical provenance. Their superseded parent
  assertion is not revived, and the original OLS response bytes were not recovered.
- The cited papers support material nomenclature and class membership only within
  this review. No organism, recipe, experimental operation or production-attribution
  claim is assessed.
- The raw KG declaration has broader fields, but only its material name, local identifier
  and category are used. The later KG reimport is explicitly excluded as an independent
  witness.
- CAS, complete stereostructure, supplied preparation, factor purity and exact equivalence
  to a generic Ardacin concept remain unverified.
- Shared-library status and exact DOI catalog lookups returned no cached PDF. The
  two verified public PDFs remain private; this task's external writes are limited
  to the user's repository review artifacts.
- The existing candidate, maintained owner, source archives, December WITHHOLD and
  all enrollment decisions remain unchanged. No other candidate inherits this review.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/commit/116c30c8fc7ac1e7f46528969066fad2d322a344
- https://doi.org/10.7164/antibiotics.38.561
- https://doi.org/10.7164/antibiotics.39.652
- https://www.ebi.ac.uk/chebi/CHEBI:24396
tags:
- ardacin-b
- primary-review
- full-row
- historical-candidate
- material-identity
source:
  git_revision: 116c30c8fc7ac1e7f46528969066fad2d322a344
  state: working_tree
  inputs:
  - path: .temp/ardacin-existing-primary/evidence/chung-1986.pdf
    sha256: c0f09e4750cdeef0c3e046cef83e942789acf1497b7de9c08786c897c83dd9d8
    role: context
  - path: .temp/ardacin-existing-primary/evidence/kg-declaration.tsv
    sha256: ccd2e7510f347ac6986898ce62a0c732f542fbc05cafe24e5c1f6be166672f6e
    role: context
  - path: .temp/ardacin-existing-primary/evidence/kg-namespace-introduction.tsv
    sha256: 9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4
    role: context
  - path: .temp/ardacin-existing-primary/evidence/original-mim-owner.yaml
    sha256: 5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c
    role: context
  - path: .temp/ardacin-existing-primary/evidence/retained-builder.py
    sha256: e5571d3bf5b29003324559dbe33abadc08978a6db8140a880ffa05f201b28462
    role: context
  - path: .temp/ardacin-existing-primary/evidence/sitrin-1985.pdf
    sha256: 0c503774aa4daa58e71f7d2c259215c6306c6b74b77dd3c1b7faca92ac8d81c9
    role: context
  - path: .temp/ardacin-existing-primary/strict.log
    sha256: c1d5f340b4d34754ab1292576eaa7646a8cf5493df4bb8902d6e6b8a7cc7067c
    role: context
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/Ardacin_B.yaml
    sha256: 985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a
    role: context
  - path: reports/ardacin_existing_primary_20261209/inspection.json
    sha256: 7d2492d56ec3b436fdcda2d24f0a92e6388322ac2abe617ce66f3101590308a4
    role: context
  - path: reports/successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json
    sha256: 0994dd0a83b7007af54d84f36ac83ebbd61b2a4c6cdc132151fc2e632f1848c3
    role: target
  - path: scripts/adhoc/inspect_ardacin_existing_full_row.py
    sha256: 750b712304cb9e00c83e292d64bc1e3eaff2ae73481f6720dafa7b2d1aca0a86
    role: context
  - path: src/mediaingredientmech/sssom_grading.py
    sha256: 20990cc1285000213201b3b0b2419c6251f450c3ffb175c235f53314ccc3d11c
    role: context
targets:
- target_id: ardacin-existing-full-row
  kind: snapshot_row
  path: reports/successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json
  label: Existing corrected Ardacin B registry row 429
  selector: corrections[0].corrected_row; canonical_position=429; all 13 fields
  semantic_digest:
    algorithm: sha256
    sha256: 78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37
    description: Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Ardacin_B.yaml
    role: Maintained identity and provenance owner
  - repository: CultureBotAI/culturebotai-claw
    path: scripts/build_mim_ingredient_sssom.py
    role: SSSOM registry-row generator
```
