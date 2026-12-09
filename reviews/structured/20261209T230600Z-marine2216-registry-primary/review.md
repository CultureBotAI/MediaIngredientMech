# Marine Broth 2216 original registry identity and mapping-method review

- Review: 20261209T230600Z-marine2216-registry-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T22:59:00Z
- Finished UTC: 2026-12-09T23:06:00Z
- Reviewer: Codex /root/xanthine_primary, primary material identity reviewer (independent)
- Completion: completed
- Verdict: needs_curation
- Scientific review: true

## Summary

The original MIM mint, frozen permanent owner and manufacturer's product identity support the retained local Marine Broth 2216 concept and catalogue 279110 alias. They do not establish a human-performed mapping activity. ManualMappingCuration and the inherited manual stamp therefore remain unsupported. The later KG table is an import from MIM; the independent original KG material tables use a different local identifier. Neither source is reinterpreted as an independent original declaration of the held object. The original row and WITHHOLD disposition remain unchanged.

## Scope And Provenance

Material identity and actual method provenance of one complete physical held row; no replacement row or release decision.

Selection: Frozen position 1805 at MIM 783620bbf7b891aca8e849891b40f255c98f6e98, captured without alteration in historical-row.json.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 783620bbf7b891aca8e849891b40f255c98f6e98.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| marine2216-original-row-1805 | reports/marine2216_registry_identity_1960/historical-row.json # historical_row; all 13 fields; original position 1805 | snapshot_row | Frozen Marine Broth 2216 registry row 1805 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Authenticate exact original row, maintained owner, archive and independent material tables | passed | True | marine2216-original-row-1805 | All 13 row fields reproduce, the semantic row digest agrees with the December decision, the original archive contains the identical withheld row and all manifest member digests pass. The maintained owner is exactly the review's frozen input. |
| Reproduce the selected original manufacturer capture and identify the catalogue entry | passed | True | marine2216-original-row-1805 | The live anonymous download matches the previously recorded PDF SHA exactly. The page 2 Availability entry confirms the product label and 279110. Authority captures and original KG import bytes match retained hashes. The sandbox's initial DNS refusal was resolved by an authorized read-only network retry. |
| Capture exact target and owner explicitly as native source inputs | passed | True | marine2216-original-row-1805 | The native inspector captured the complete original-row JSON, explicit canonical owner, original raw sources, method authorities, frozen review evidence, schema and reproducibility helpers before this decision. |
| Static validation of the three evidence and binding helpers | passed | True | marine2216-original-row-1805 | The three saved provenance helpers passed the repository linter. |

## Scientific And Domain Assessments

### subject, object, labels, exactMatch and local registry scope

identity: supported. Targets: marine2216-original-row-1805.

The exact MIM minting declaration, active permanent owner and catalogue identity support one local whole-product concept. This supports the retained subject-object identity as a MIM registry declaration; it does not claim a pre-MIM original KG declaration, pure-chemical equivalence or identity with another product.

### Four pipe-delimited catalogue and raw-name aliases in other

identity: supported. Targets: marine2216-original-row-1805.

All four retained tokens name the same Marine Broth 2216 product, using the recorded BD/Difco attribution, spacing or abbreviation, and catalogue 279110. The specific catalogue number is directly verified. No token denotes a separate material or supplies a KG identifier.

### Source identity and circular import provenance

grounding: supported. Targets: marine2216-original-row-1805.

The exact held object originates in the captured MIM declaration. The later KG table imports that declaration back. The independent original KG handle is retained as different and is not substituted. This documentary distinction prevents a circular source claim.

### mapping_justification, source and validation_method

provenance: concern. Targets: marine2216-original-row-1805.

The original row attributes manual mapping curation and carries a manual stamp, but the actual retained provenance only demonstrates a script-generated declaration and agent-attributed changes. The source tokens identify historical curation actions without proving the human activity required by the method term. The 2026-08-30 date corresponds to recorded alias curation and does not repair that gap.

### Primary disposition of the unchanged physical row

evidence: concern. Targets: marine2216-original-row-1805.

Retain WITHHOLD for the original full row. Positive documentary identity does not validate its unsupported method field. The empty comment adds no further claim; confidence 0.9 is retained without approval or calibration. A distinct new assertion would require truthful activity attribution and complete source-linked review before any enrollment.

## Findings

### unsupported-manual-attribution: Original manual-method assertion lacks demonstrated human performance

major / open / confirmed; issue key: marine2216-row1805-manual-method-1964.

The captured chain does not demonstrate the human-performed mapping activity explicitly required by ManualMappingCuration. The minting script's fixed method and llm_assisted=False values cannot supply that evidence. The local material identity may be sound while the unchanged full row remains unsuitable for positive admission.

## Recommended Actions And Acceptance Checks

### retain-hold-and-separate-assertion

Preserve the original row and hold. If a successor is prepared, describe the actual documented review activity, cite the MIM mint and product identity without claiming independent KG origin, and assess every new field independently.

- Exact new complete-row JSON, semantic digest and maintained owner must be explicit native inputs.
- New method and source claims must match the actual performed activity and source chain.
- Do not copy confidence 0.9 without evidence for its stated interpretation; an optional blank score is a distinct assertion.
- Do not replace ingredient:difco_marine_broth_2216 or claim a source-coordinate binding without independent crosswalk authority.
- Preserve original archive, original full row, all holds and separate issue 1208.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| physical | reports/marine2216_registry_identity_1960/material-inspection.json; original_decision, row_sha256, frozen_owner_sha256 and material-only projections | supports | Exact row digest 73e176187d416f9bb0655587e0d96ec43152439cd4d4b097cef4f8310f1f9709; original WITHHOLD and unchanged archive 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9. No release decision is added. |
| original-mint | https://github.com/CultureBotAI/MediaIngredientMech/blob/268c03c9b95006b5ae17e2ffc91d6d31f7a02104/scripts/add_culturemech_gap_labels.py; MINT entry for Marine broth 2216, evidence() and history(); original-owner.yaml at the same revision | supports | The script explicitly assigns the exact local identifier to this product, providing a documentary minting link rather than a slug guess. Its generic evidence and history helpers hard-code MANUAL_CURATION and llm_assisted=False. Those program constants do not demonstrate human performance of the mapping activity. |
| owner | data/ingredients/mapped/Marine_Broth_2216.yaml; identifier, preferred_term, mim_id, ontology_mapping and typed synonyms; active registry entry at data/ids/mim_id_registry.tsv line 1606 | supports | The frozen maintained owner explicitly retains MIM:0001605 and kgmicrobe.ingredient:marine_broth_2216 for the named whole product. The permanent mint is active, with no lifecycle replacement entry. The current mapping evidence is labelled LLM_SUGGESTION and points to the manufacturer manual. |
| catalogue | https://cdn.media.interlabdist.com.br/uploads/2021/01/Marine-2216-Agar-e-Broth.pdf; Manufacturer-authored Difco manual, page 2, Availability; private manufacturer-manual.pdf and public source-receipt.json | supports | The product entry pairs Difco Marine Broth 2216 with catalogue 279110. The capture is byte-identical to the source recorded in issue 1208, but only the product identity is evaluated here. It does not declare a KG or MIM identifier. |
| original-kg | .temp/marine2216-identity/compound_mappings_strict.tsv and compound_mappings_strict_hydrate.tsv; Material identity columns for the three Difco Marine Broth 2216 source labels | context_only | Original tables SHA 7e100314f1a62f675154aef7537be5b72ed2db9fbb8e8b1785198103aff31c71 and d2bc349ae31990cf54ef308a14826c756be0e0ee874d35a0a6068d75ef04b3a3 preserve ingredient:difco_marine_broth_2216 with original_only status and no matching method. This differs from the held object. No automatic equivalence or replacement is inferred. |
| import-back | https://github.com/Knowledge-Graph-Hub/kg-microbe/commit/808da4aa2e70413bfafb1bbf1ba2e0e88e35d7ec; mappings/culturebotai_reviewed_ingredients.tsv and original commit message | context_only | The original import message names MIM ab6cc8c3 and UNIFIED_INGREDIENT_MAPPING.tsv as the source. Matching rows place the retained local handle in mim_id while kg_microbe_node_id is empty. This is an import-back, not independent origin evidence for that registry handle. |
| method | https://mapping-commons.github.io/semantic-mapping-vocabulary/; ManualMappingCuration definition; physically retained semapv.html | refutes | ManualMappingCuration is defined as a human-performed activity. A script-generated constant, a false llm_assisted flag or an agent-authored review is insufficient proof of that activity. This is a missing attribution basis, not proof that no human ever considered this product. |
| semantics | MAPPING_SEMANTICS.md; Registry identity rules and distinct source/method provenance requirements | supports | The maintained identifier supports a local exact identity claim separately from ontology matching. Published other tokens are subject aliases, not comments or crosswalk instructions. Registry syntax alone does not establish independent external authority. |

## Limits And Additional Notes

- This is one primary observation; it is not a second independent vote or a release input.
- No comprehensive historical-human-communications search was performed. The activity finding is limited to the physically captured source chain.
- Prior work was checked in all-state GitHub case searches and bounded ignore-independent local report/capture searches; no universal absence of previous work is claimed.
- Source files stay private. Only material identity projections, hashes and review judgments are published. The selected literature catalog had no matching source; no Drive publication was performed under the explicit task scope.
- No organism, culture, recipe, composition, graph-output or production assertion is evaluated or authorized. The different native KG identifier remains unchanged.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T230600Z-marine2216-registry-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Marine Broth 2216 original registry identity and mapping-method review
started_at: '2026-12-09T22:59:00Z'
finished_at: '2026-12-09T23:06:00Z'
reviewer:
  identity: Codex /root/xanthine_primary, primary material identity reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author the frozen owner, original SSSOM row, original
    minting script or prior reviews. I independently read their physical bytes, the
    original KG material tables and the selected manufacturer's product availability
    entry. I authored the reproducible evidence projection for this assessment; it
    does not create a replacement mapping or supply an independent second vote.
skill: lbnl-mech-record-review with native MIM review-sssom-output
completion: completed
verdict: needs_curation
scientific_review: true
native_verdict: WITHHOLD unchanged full row 73e176187d416f9bb0655587e0d96ec43152439cd4d4b097cef4f8310f1f9709;
  documentary local whole-product identity supported within the declared scope.
summary: The original MIM mint, frozen permanent owner and manufacturer's product
  identity support the retained local Marine Broth 2216 concept and catalogue 279110
  alias. They do not establish a human-performed mapping activity. ManualMappingCuration
  and the inherited manual stamp therefore remain unsupported. The later KG table
  is an import from MIM; the independent original KG material tables use a different
  local identifier. Neither source is reinterpreted as an independent original declaration
  of the held object. The original row and WITHHOLD disposition remain unchanged.
scope:
  description: Material identity and actual method provenance of one complete physical
    held row; no replacement row or release decision.
  selection: Frozen position 1805 at MIM 783620bbf7b891aca8e849891b40f255c98f6e98,
    captured without alteration in historical-row.json.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - marine2216-original-row-1805
  exclusions:
  - target: Numeric calibration of inherited confidence 0.9
    reason: The number was physically checked and retained; this identity/method assessment
      does not establish a probability or approve its reuse.
  - target: Formulation and ingredient classification
    reason: Separate existing issue 1208; no composition, recipe, operating or organism
      claim is reassessed here.
  - target: External ontology equivalence, source-coordinate crosswalks and KG output
    reason: A local whole-product registry identity does not establish these additional
      assertions.
checks:
- check_id: physical-originals
  name: Authenticate exact original row, maintained owner, archive and independent
    material tables
  status: passed
  required: true
  target_ids:
  - marine2216-original-row-1805
  command: python scripts/adhoc/inspect_marine2216_registry_identity.py --archive
    ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
    --kg ../kgm-nacl-open-coverage-20261209 --raw ../../records/m5-kgm-all-source-vocabulary-20261207/common-producer-m1-2009/data/raw
  exit_code: 0
  evidence_ids:
  - physical
  - original-mint
  - owner
  - original-kg
  summary: All 13 row fields reproduce, the semantic row digest agrees with the December
    decision, the original archive contains the identical withheld row and all manifest
    member digests pass. The maintained owner is exactly the review's frozen input.
- check_id: product-capture
  name: Reproduce the selected original manufacturer capture and identify the catalogue
    entry
  status: passed
  required: true
  target_ids:
  - marine2216-original-row-1805
  command: python scripts/adhoc/capture_marine2216_identity_sources.py --authority-root
    ../mim-ardacin-mapping-primary-1954/.temp/ardacin-mapping-primary --kg ../kgm-nacl-open-coverage-20261209
  exit_code: 0
  evidence_ids:
  - catalogue
  - method
  - import-back
  summary: The live anonymous download matches the previously recorded PDF SHA exactly.
    The page 2 Availability entry confirms the product label and 279110. Authority
    captures and original KG import bytes match retained hashes. The sandbox's initial
    DNS refusal was resolved by an authorized read-only network retry.
- check_id: native-inspection
  name: Capture exact target and owner explicitly as native source inputs
  status: passed
  required: true
  target_ids:
  - marine2216-original-row-1805
  evidence_ids:
  - physical
  - owner
  summary: The native inspector captured the complete original-row JSON, explicit
    canonical owner, original raw sources, method authorities, frozen review evidence,
    schema and reproducibility helpers before this decision.
- check_id: helper-lint
  name: Static validation of the three evidence and binding helpers
  status: passed
  required: true
  target_ids:
  - marine2216-original-row-1805
  command: ruff check scripts/adhoc/inspect_marine2216_registry_identity.py scripts/adhoc/capture_marine2216_identity_sources.py
    scripts/adhoc/bind_marine2216_primary_review.py
  exit_code: 0
  evidence_ids:
  - physical
  summary: The three saved provenance helpers passed the repository linter.
evidence:
- evidence_id: physical
  kind: validation
  reference: reports/marine2216_registry_identity_1960/material-inspection.json
  locator: original_decision, row_sha256, frozen_owner_sha256 and material-only projections
  accessed_at: '2026-12-09T23:03:24Z'
  support: supports
  summary: Exact row digest 73e176187d416f9bb0655587e0d96ec43152439cd4d4b097cef4f8310f1f9709;
    original WITHHOLD and unchanged archive 1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9.
    No release decision is added.
- evidence_id: original-mint
  kind: primary_source
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/268c03c9b95006b5ae17e2ffc91d6d31f7a02104/scripts/add_culturemech_gap_labels.py
  snapshot_sha256: a99d3b5b09026fe984f31fb3c55bfedb69cc142c5371de355cea8f886b559d24
  locator: MINT entry for Marine broth 2216, evidence() and history(); original-owner.yaml
    at the same revision
  accessed_at: '2026-12-09T23:03:24Z'
  support: supports
  summary: The script explicitly assigns the exact local identifier to this product,
    providing a documentary minting link rather than a slug guess. Its generic evidence
    and history helpers hard-code MANUAL_CURATION and llm_assisted=False. Those program
    constants do not demonstrate human performance of the mapping activity.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Marine_Broth_2216.yaml
  snapshot_sha256: 3cd52c7a08ad6e8d1584aec281c5d1b6138bee02e3954bb86d40733449d542a4
  locator: identifier, preferred_term, mim_id, ontology_mapping and typed synonyms;
    active registry entry at data/ids/mim_id_registry.tsv line 1606
  accessed_at: '2026-12-09T23:03:24Z'
  support: supports
  summary: The frozen maintained owner explicitly retains MIM:0001605 and kgmicrobe.ingredient:marine_broth_2216
    for the named whole product. The permanent mint is active, with no lifecycle replacement
    entry. The current mapping evidence is labelled LLM_SUGGESTION and points to the
    manufacturer manual.
- evidence_id: catalogue
  kind: primary_source
  reference: https://cdn.media.interlabdist.com.br/uploads/2021/01/Marine-2216-Agar-e-Broth.pdf
  snapshot_sha256: de2504598b1133074ba2239c045958e9a6564dc1b2a2d8f13ab4bac99233199f
  locator: Manufacturer-authored Difco manual, page 2, Availability; private manufacturer-manual.pdf
    and public source-receipt.json
  accessed_at: '2026-12-09T23:03:07Z'
  support: supports
  summary: The product entry pairs Difco Marine Broth 2216 with catalogue 279110.
    The capture is byte-identical to the source recorded in issue 1208, but only the
    product identity is evaluated here. It does not declare a KG or MIM identifier.
- evidence_id: original-kg
  kind: primary_source
  reference: .temp/marine2216-identity/compound_mappings_strict.tsv and compound_mappings_strict_hydrate.tsv
  locator: Material identity columns for the three Difco Marine Broth 2216 source
    labels
  accessed_at: '2026-12-09T23:03:24Z'
  support: context_only
  summary: Original tables SHA 7e100314f1a62f675154aef7537be5b72ed2db9fbb8e8b1785198103aff31c71
    and d2bc349ae31990cf54ef308a14826c756be0e0ee874d35a0a6068d75ef04b3a3 preserve
    ingredient:difco_marine_broth_2216 with original_only status and no matching method.
    This differs from the held object. No automatic equivalence or replacement is
    inferred.
- evidence_id: import-back
  kind: primary_source
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/commit/808da4aa2e70413bfafb1bbf1ba2e0e88e35d7ec
  snapshot_sha256: 832dcda804efb66c0a4224b3c359091760e1c0df3f00a0582c33f0b3f538372f
  locator: mappings/culturebotai_reviewed_ingredients.tsv and original commit message
  accessed_at: '2026-12-09T23:03:24Z'
  support: context_only
  summary: The original import message names MIM ab6cc8c3 and UNIFIED_INGREDIENT_MAPPING.tsv
    as the source. Matching rows place the retained local handle in mim_id while kg_microbe_node_id
    is empty. This is an import-back, not independent origin evidence for that registry
    handle.
- evidence_id: method
  kind: authority
  reference: https://mapping-commons.github.io/semantic-mapping-vocabulary/
  snapshot_sha256: 7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d
  locator: ManualMappingCuration definition; physically retained semapv.html
  accessed_at: '2026-12-09T23:01:00Z'
  support: refutes
  summary: ManualMappingCuration is defined as a human-performed activity. A script-generated
    constant, a false llm_assisted flag or an agent-authored review is insufficient
    proof of that activity. This is a missing attribution basis, not proof that no
    human ever considered this product.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md
  locator: Registry identity rules and distinct source/method provenance requirements
  accessed_at: '2026-12-09T23:03:24Z'
  support: supports
  summary: The maintained identifier supports a local exact identity claim separately
    from ontology matching. Published other tokens are subject aliases, not comments
    or crosswalk instructions. Registry syntax alone does not establish independent
    external authority.
assessments:
- assessment_id: local-whole-product
  area: identity
  topic: subject, object, labels, exactMatch and local registry scope
  outcome: supported
  target_ids:
  - marine2216-original-row-1805
  evidence_ids:
  - original-mint
  - owner
  - catalogue
  - semantics
  summary: The exact MIM minting declaration, active permanent owner and catalogue
    identity support one local whole-product concept. This supports the retained subject-object
    identity as a MIM registry declaration; it does not claim a pre-MIM original KG
    declaration, pure-chemical equivalence or identity with another product.
- assessment_id: published-aliases
  area: identity
  topic: Four pipe-delimited catalogue and raw-name aliases in other
  outcome: supported
  target_ids:
  - marine2216-original-row-1805
  evidence_ids:
  - owner
  - catalogue
  - semantics
  summary: All four retained tokens name the same Marine Broth 2216 product, using
    the recorded BD/Difco attribution, spacing or abbreviation, and catalogue 279110.
    The specific catalogue number is directly verified. No token denotes a separate
    material or supplies a KG identifier.
- assessment_id: independent-kg-source
  area: grounding
  topic: Source identity and circular import provenance
  outcome: supported
  target_ids:
  - marine2216-original-row-1805
  evidence_ids:
  - original-mint
  - original-kg
  - import-back
  summary: The exact held object originates in the captured MIM declaration. The later
    KG table imports that declaration back. The independent original KG handle is
    retained as different and is not substituted. This documentary distinction prevents
    a circular source claim.
- assessment_id: actual-activity
  area: provenance
  topic: mapping_justification, source and validation_method
  outcome: concern
  target_ids:
  - marine2216-original-row-1805
  evidence_ids:
  - original-mint
  - owner
  - method
  summary: The original row attributes manual mapping curation and carries a manual
    stamp, but the actual retained provenance only demonstrates a script-generated
    declaration and agent-attributed changes. The source tokens identify historical
    curation actions without proving the human activity required by the method term.
    The 2026-08-30 date corresponds to recorded alias curation and does not repair
    that gap.
- assessment_id: disposition
  area: evidence
  topic: Primary disposition of the unchanged physical row
  outcome: concern
  target_ids:
  - marine2216-original-row-1805
  evidence_ids:
  - physical
  - original-mint
  - owner
  - catalogue
  - original-kg
  - import-back
  - method
  - semantics
  summary: Retain WITHHOLD for the original full row. Positive documentary identity
    does not validate its unsupported method field. The empty comment adds no further
    claim; confidence 0.9 is retained without approval or calibration. A distinct
    new assertion would require truthful activity attribution and complete source-linked
    review before any enrollment.
findings:
- finding_id: unsupported-manual-attribution
  issue_key: marine2216-row1805-manual-method-1964
  category: provenance
  severity: major
  status: open
  certainty: confirmed
  title: Original manual-method assertion lacks demonstrated human performance
  description: The captured chain does not demonstrate the human-performed mapping
    activity explicitly required by ManualMappingCuration. The minting script's fixed
    method and llm_assisted=False values cannot supply that evidence. The local material
    identity may be sound while the unchanged full row remains unsuitable for positive
    admission.
  target_ids:
  - marine2216-original-row-1805
  field_paths:
  - mapping_justification
  - validation_method
  evidence_ids:
  - original-mint
  - owner
  - method
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Marine_Broth_2216.yaml
    role: Maintained identity and provenance owner
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1964
actions:
- action_id: retain-hold-and-separate-assertion
  description: Preserve the original row and hold. If a successor is prepared, describe
    the actual documented review activity, cite the MIM mint and product identity
    without claiming independent KG origin, and assess every new field independently.
  finding_ids:
  - unsupported-manual-attribution
  target_ids:
  - marine2216-original-row-1805
  ownership_note: Proposal author and separate scientific reviewers; no publication
    or curation is performed by this review.
  acceptance_checks:
  - Exact new complete-row JSON, semantic digest and maintained owner must be explicit
    native inputs.
  - New method and source claims must match the actual performed activity and source
    chain.
  - Do not copy confidence 0.9 without evidence for its stated interpretation; an
    optional blank score is a distinct assertion.
  - Do not replace ingredient:difco_marine_broth_2216 or claim a source-coordinate
    binding without independent crosswalk authority.
  - Preserve original archive, original full row, all holds and separate issue 1208.
limitations:
- This is one primary observation; it is not a second independent vote or a release
  input.
- No comprehensive historical-human-communications search was performed. The activity
  finding is limited to the physically captured source chain.
- Prior work was checked in all-state GitHub case searches and bounded ignore-independent
  local report/capture searches; no universal absence of previous work is claimed.
- Source files stay private. Only material identity projections, hashes and review
  judgments are published. The selected literature catalog had no matching source;
  no Drive publication was performed under the explicit task scope.
- No organism, culture, recipe, composition, graph-output or production assertion
  is evaluated or authorized. The different native KG identifier remains unchanged.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1960
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1964
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1208
tags:
- marine-broth-2216
- primary-review
- registry-identity
- method-provenance
- original-hold-retained
source:
  git_revision: 783620bbf7b891aca8e849891b40f255c98f6e98
  state: working_tree
  inputs:
  - path: .temp/marine2216-identity/compound_mappings_strict.tsv
    sha256: 7e100314f1a62f675154aef7537be5b72ed2db9fbb8e8b1785198103aff31c71
    role: context
  - path: .temp/marine2216-identity/compound_mappings_strict_hydrate.tsv
    sha256: d2bc349ae31990cf54ef308a14826c756be0e0ee874d35a0a6068d75ef04b3a3
    role: context
  - path: .temp/marine2216-identity/frozen-mappings.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: .temp/marine2216-identity/manufacturer-manual.pdf
    sha256: de2504598b1133074ba2239c045958e9a6564dc1b2a2d8f13ab4bac99233199f
    role: context
  - path: .temp/marine2216-identity/original-kg-import-message.txt
    sha256: 5ed48f93a1185c7db7c9f8252b01631f7c84bef3dcf1ea1d439e39315998ff83
    role: context
  - path: .temp/marine2216-identity/original-kg-import.tsv
    sha256: 832dcda804efb66c0a4224b3c359091760e1c0df3f00a0582c33f0b3f538372f
    role: context
  - path: .temp/marine2216-identity/original-mint.py
    sha256: a99d3b5b09026fe984f31fb3c55bfedb69cc142c5371de355cea8f886b559d24
    role: context
  - path: .temp/marine2216-identity/original-owner.yaml
    sha256: 4c8e3974e423806ef2b48155c85788bec7b394f4dc974966721ed1ee2e91901f
    role: context
  - path: .temp/marine2216-identity/semapv.html
    sha256: 7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d
    role: context
  - path: .temp/marine2216-identity/sssom-guidance.html
    sha256: c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4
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
  - path: data/ingredients/mapped/Marine_Broth_2216.yaml
    sha256: 3cd52c7a08ad6e8d1584aec281c5d1b6138bee02e3954bb86d40733449d542a4
    role: context
  - path: reports/marine2216_registry_identity_1960/historical-row.json
    sha256: 0b108f8565fd148f77118d77f7676237eb1f0bbad0dfff6df4808bd4312e828d
    role: target
  - path: reports/marine2216_registry_identity_1960/material-inspection.json
    sha256: 9d6362013d46dceb17d354b301f604a2696057ec34e7e8a2bec4c3de31514026
    role: context
  - path: reports/marine2216_registry_identity_1960/source-receipt.json
    sha256: 35c4206f53aea7c77d642c9c8ba8c46e50964b011d981a0cd4f9323e1820a6e9
    role: context
  - path: reports/successor_sssom_20261208/evidence/rows-018.json
    sha256: 9cb7dbc5895011a13a161d6b2fa5dcb678954b5c0bfba9f2a82168e8759dca85
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: schema/record_review.yaml
    sha256: 229baf9b69118a1fe318e4c31085c0820e4e3d1365e7b04d6ace451b7c35f9bb
    role: context
  - path: scripts/adhoc/bind_marine2216_primary_review.py
    sha256: 2781894dd75e8cf1b6f477f1166a035ce08736d7d7b74263e2396daceac51b09
    role: context
  - path: scripts/adhoc/capture_marine2216_identity_sources.py
    sha256: 45c6cff276c333e7b2c40fabfbc2bd4367e45ee430d6af2da9222d6fa9eaf813
    role: context
  - path: scripts/adhoc/inspect_marine2216_registry_identity.py
    sha256: 3359fe38ae8dd2337fcb25af1a05eb1316c8b9f510b871cf2b8a19b319c355df
    role: context
targets:
- target_id: marine2216-original-row-1805
  kind: snapshot_row
  path: reports/marine2216_registry_identity_1960/historical-row.json
  label: Frozen Marine Broth 2216 registry row 1805
  selector: historical_row; all 13 fields; original position 1805
  semantic_digest:
    algorithm: sha256
    sha256: 73e176187d416f9bb0655587e0d96ec43152439cd4d4b097cef4f8310f1f9709
    description: Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Marine_Broth_2216.yaml
    role: Maintained whole-product identity owner
```
