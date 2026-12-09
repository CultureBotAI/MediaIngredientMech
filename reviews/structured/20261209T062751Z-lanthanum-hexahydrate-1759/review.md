# Lanthanum nitrate hexahydrate and the exact MeSH concept registry scope

- Review: 20261209T062751Z-lanthanum-hexahydrate-1759
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T06:15:07Z
- Finished UTC: 2026-12-09T06:27:51Z
- Reviewer: Codex lanthanum_scope (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The owner denotes La(NO3)3·6H2O, CAS 10277-43-7. NLM's edition-verified 2026 browser directly assigns that CAS to M0313204. Together with independent PubChem and supplier identity evidence, this supports the existing exact MeSH concept mapping despite its lanthanide wording. The raw RDF's parent relatedRegistryNumber links alone are insufficient. Preserve the exact concept, canonical label and current owner. This review does not restore a canonical row, approve a source binding or change native scientific/release status.

## Scope And Provenance

Material-level identity, supplied form, native chemical properties, synonyms, exact external mapping and complete recovered row for one current December owner.

Selection: Exactly MIM:0002830 at candidate f06fe05523e04c7473bc5c274531ef243f9207d7, assigned under issue 1759.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base f06fe05523e04c7473bc5c274531ef243f9207d7.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| MIM:0002830 | data/ingredients/mapped/LaNO33_X_6_H2O.yaml | maintained | lanthanum(III) nitrate hexahydrate |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| native-inspect | passed | True | MIM:0002830 | The exact owner was resolved and source bytes captured before assessment. Final inspection added all bounded source reports. |
| strict-schema | passed | True | MIM:0002830 | One file scanned, zero schema errors. |
| term-label | passed | True | MIM:0002830 | Validation passed after allowing access to the existing uv cache. The first sandbox attempt failed on cache access. The successful run acquired its own mesh adapter and is not the frozen scientific authority. |
| m5-one-material | passed | True | MIM:0002830 | One-material canary retained every direct/incoming triple for six named MeSH resources and all 13 historical row fields. M5 and returned report hashes matched. |
| native-and-browser | passed | True | MIM:0002830 | Individual and aggregate owner agree semantically. Current canonical SSSOM has zero rows for the subject. The official HTML identifies edition 2026 and directly associates M0313204 with CAS10277-43-7. |

## Scientific And Domain Assessments

### Exact metal, nitrate stoichiometry and hydration

identity: supported. Targets: MIM:0002830.

Retain the distinct lanthanum(III) nitrate hexahydrate owner and CAS10277-43-7. Its 1:3:6 component counts, native formula, mass and InChI are mutually consistent. Generic nitrate, other lanthanides, ions and other hydrates cannot replace the material.

### Concept-level exact mapping despite a misleading preferred label

grounding: supported. Targets: MIM:0002830.

Recommend retaining skos:exactMatch to mesh:M0313204 with CAS_RN_LOOKUP and explicit NLM2026 browser evidence. The direct CAS assignment plus independent material checks supports lanthanum specificity. Preserve the source label; do not substitute C016534, M0066608 or lexical term T343204.

### Full owner and historical row claims

provenance: supported. Targets: MIM:0002830.

Raw and rejected formula labels retain their distinct provenance. The native record preserves the correct material form and does not attribute the supplier to its source. All historical row fields were read; its confidence and validation state are historical metadata, not a new numerical confidence estimate or release authorization.

### Scientific support versus operational promotion

scope: supported. Targets: MIM:0002830.

The current canonical row is absent. This source-level conclusion does not authorize row restoration, source binding, endpoint substitution or release. The exact MeSH concept must be emitted and checked in the applicable native successor path, including complete-row review and all current holds.

## Findings

### F1: Native notes call the broader MeSH resource a descriptor

minor / open / confirmed; issue key: lanthanum-mesh-resource-terminology-1759.

The notes say 'broader descriptor'. The linked C016534 is an SCR_Chemical, with preferred concept M0066608. This wording should be qualified when the evidence is next curated. It does not invalidate the independently supported exact M0313204 material mapping.

Disposition: Retain under the existing source-scope review issue. This PR saves the scientific assessment and makes no corpus edit.

## Recommended Actions And Acceptance Checks

### retain-qualified-recommendation

Carry this scientific recommendation into the current native row-review workflow while preserving all existing operational holds. Keep the exact concept target and direct 2026 registry evidence. During authorized curation, replace broader descriptor wording with the precise SCR/concept distinction. Leave the native record and release surfaces unchanged in this PR.

- Any future row restores the same complete reviewed owner and exact target, retains source qualification and passes current native row-review gates.
- The emitted endpoint expands to http://id.nlm.nih.gov/mesh/M0313204 and resolves to the concept, not its SCR or lexical term.
- Any source-to-MIM binding receives its own complete occurrence/source review.

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| E-owner | data/ingredients/mapped/LaNO33_X_6_H2O.yaml | supports | Read the whole current native record, matching aggregate entry, registry status and canonical row inventory. |
| E-rdf | reports/lanthanum_scope_1759/mesh-and-historical-row.json; mesh.triples; archive SHA256 6997c24530cfbc698690e3d85ba5436e5ee56708f7f77073cbf8f502f3de7c5e | supports | Pinned MeSH2026 RDF defines M0313204 as Concept and T343204 as its preferred Term. Parent M0066608 carries related CAS numbers. No direct registry field is present on M0313204 in this raw representation. |
| E-browser | https://meshb-prev.nlm.nih.gov/record/ui?ui=C016534; HTML heading and cp_1_1 concept panel; exact bounded excerpt in current-owner-and-nlm-2026.json | supports | The actual 2026 browser directly assigns Registry Numbers10277-43-7 to Concept UI M0313204. This is a concept-level registry assertion, separate from parent related numbers and the containing SCR. Edition was verified in the HTML heading and NLM's prior-edition link. |
| E-pubchem | https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/16211478/property/MolecularFormula,MolecularWeight,InChI,InChIKey/JSON | supports | CID16211478 gives H12LaN3O15, 433.01 and the complete La.3NO3.6H2O InChI, matching the native formula, mass and structure. Charge balance and component counts support the distinct hexahydrate. |
| E-supplier | https://www.sigmaaldrich.com/US/en/substance/lanthanumiiinitratehexahydrate4330110277437; Tavily advanced full-page extraction, successful substance page, 2026-12-09 UTC | supports | Inspected Sigma substance record associates lanthanum(III) nitrate hexahydrate, La(NO3)3·6H2O, CAS10277-43-7 and 433.01. Product331937 appears in its product list. Supplier identity comparison only, not original procurement attribution. |
| E-cas | https://commonchemistry.cas.org/detail?cas_rn=10277-43-7; Full-page extraction, CAS name and registry number; CC BY-NC4.0 oracle-only use | supports | CAS Common Chemistry names the registered substance lanthanum nitrate hexahydrate. Its rendered component/property payload conflicts with the ionic hexahydrate representation, so it was used only to check registry identity. No CAS structures or properties were imported. |
| E-mediadive | reports/lanthanum_scope_1759/mediadive-1586.json; Catalogue SHA256 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb; data[id=1586] | supports | The shared, verified ingredient catalogue has name La(NO3)3 x 6 H2O and CAS10277-43-7 for1586. Its separate fractional formula is inconsistent with that name and was not adopted as structure evidence. |
| E-chebi | reports/lanthanum_scope_1759/chebi-target-search.json | context_only | No candidate returned by the stated CAS-value, full-InChIKey-value or lanthanum/lanthanide nitrate text queries in the retained M5 ChEBI database. |
| E-historical | reports/lanthanum_scope_1759/mesh-and-historical-row.json; historical_intake.rows[0] | context_only | Inspected all13 columns of the recovered historical exact row, including original date2026-11-10, confidence0.9, source tokens and La(NO3)3 x 6 H2O&#124;CAS:10277-43-7 payload. Historical support is not a current installation approval. |

## Limits And Additional Notes

- Scientific identity review only. No native status, source binding, canonical assertion, graph endpoint or release was changed.
- NLM2026 RDF and browser expose different registry detail. Parent relatedRegistryNumber alone is insufficient. The source-qualified conclusion depends on the preserved edition-verified browser evidence.
- The MediaDive fractional formula and CAS rendered component/property data are inconsistent with the distinct ionic hydrate. They were not imported. This does not imply a defect in the checked native PubChem structure.
- The retained ChEBI query is bounded to the recorded snapshot and fields. No global claim that a more recent term does not exist is made.
- No crystallographic coordination, polymorph, purity, batch composition, organism, recipe or growth claim was reviewed. None is asserted by this recommendation.
- The original task's inspection checkpoint supplies started_at. Evidence accessed_at timestamps mark final reinspection while authoring, not provider retrieval times.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T062751Z-lanthanum-hexahydrate-1759
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Lanthanum nitrate hexahydrate and the exact MeSH concept registry scope
started_at: '2026-12-09T06:15:07Z'
finished_at: '2026-12-09T06:27:51Z'
reviewer:
  identity: Codex lanthanum_scope
  kind: agent
  model: GPT-Rosalind
  independence: independent
  independence_basis: Fresh material assessment by an agent that did not author the
    historical owner or mapping. The review re-read native data, complete historical
    row, original MeSH RDF, actual 2026 browser record, and independent chemical sources.
skill: .claude/skills/curate-yaml-record/SKILL.md; lbnl-mech-record-review; shared-literature
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Exact material mapping scientifically supported with source qualification;
  operational promotion not performed
summary: The owner denotes La(NO3)3·6H2O, CAS 10277-43-7. NLM's edition-verified 2026
  browser directly assigns that CAS to M0313204. Together with independent PubChem
  and supplier identity evidence, this supports the existing exact MeSH concept mapping
  despite its lanthanide wording. The raw RDF's parent relatedRegistryNumber links
  alone are insufficient. Preserve the exact concept, canonical label and current
  owner. This review does not restore a canonical row, approve a source binding or
  change native scientific/release status.
source:
  git_revision: f06fe05523e04c7473bc5c274531ef243f9207d7
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/LaNO33_X_6_H2O.yaml
    sha256: b996ec953a6868e87448c4be6043f51c15e4861a2bd37aec578782ef041316db
    role: target
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/lanthanum_scope_1759/chebi-target-search.json
    sha256: fd5d5fb639a2edf37ec0aa255ebb73b530405d017dd91712f04bf21f620dc317
    role: context
  - path: reports/lanthanum_scope_1759/current-owner-and-nlm-2026.json
    sha256: 4b97e6672ad75e3955967e53b0af7901d39215e332774b489643cabf0fb4731f
    role: context
  - path: reports/lanthanum_scope_1759/mediadive-1586.json
    sha256: caa08d226e63ad05da10e3f85e2a1d9346131277586082c77896cbb1dd5749ff
    role: context
  - path: reports/lanthanum_scope_1759/mesh-and-historical-row.json
    sha256: 3fbf0d4024a29f76bc99b20a5323d281d903430b7b4a998ca7610ae778963561
    role: context
  - path: reports/lanthanum_scope_1759/pubchem-16211478.json
    sha256: 482bc3910bab95f66e5c8138d7acf37d2a35726a9923366b29d48ef479a67d18
    role: context
  - path: reports/successor_sssom_20261208/primary-grounding-intake/owners.tsv
    sha256: eeeef3175c9f913c6f58ba31193dcf4682bf06bb352e22c307617b4176471e06
    role: context
  - path: src/mediaingredientmech/schema/mediaingredientmech.yaml
    sha256: 5d23a1fe91588652321f36317c8894b6699e002e122915e9d1e59d7f3c3e2cfb
    role: context
targets:
- target_id: MIM:0002830
  path: data/ingredients/mapped/LaNO33_X_6_H2O.yaml
  label: lanthanum(III) nitrate hexahydrate
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/LaNO33_X_6_H2O.yaml
    role: Maintained native chemical identity record
scope:
  description: Material-level identity, supplied form, native chemical properties,
    synonyms, exact external mapping and complete recovered row for one current December
    owner.
  selection: Exactly MIM:0002830 at candidate f06fe05523e04c7473bc5c274531ef243f9207d7,
    assigned under issue 1759.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - MIM:0002830
  exclusions:
  - target: Recipe occurrences, organism/growth claims, global source-to-MIM bindings
      and release promotion
    reason: Outside the assigned material review. No complete source-occurrence or
      native operational acceptance review was performed.
checks:
- check_id: native-inspect
  name: native-inspect
  status: passed
  required: true
  summary: The exact owner was resolved and source bytes captured before assessment.
    Final inspection added all bounded source reports.
  target_ids:
  - MIM:0002830
  command: .venv/bin/python scripts/record_review.py inspect --targets .temp/lanthanum-1759/targets.yaml
    --input MAPPING_SEMANTICS.md --input reports/successor_sssom_20261208/primary-grounding-intake/owners.tsv
  exit_code: 0
  expected_exit_code: 0
  evidence_ids:
  - E-owner
- check_id: strict-schema
  name: strict-schema
  status: passed
  required: true
  summary: One file scanned, zero schema errors.
  target_ids:
  - MIM:0002830
  command: /Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.venv/bin/python
    scripts/validate_strict.py data/ingredients/mapped/LaNO33_X_6_H2O.yaml --workers
    1 --out .temp/lanthanum-1759/strict.tsv
  exit_code: 0
  expected_exit_code: 0
  evidence_ids:
  - E-owner
- check_id: term-label
  name: term-label
  status: passed
  required: true
  summary: Validation passed after allowing access to the existing uv cache. The first
    sandbox attempt failed on cache access. The successful run acquired its own mesh
    adapter and is not the frozen scientific authority.
  target_ids:
  - MIM:0002830
  command: just validate-terms data/ingredients/mapped/LaNO33_X_6_H2O.yaml
  exit_code: 0
  expected_exit_code: 0
  evidence_ids:
  - E-rdf
  - E-browser
- check_id: m5-one-material
  name: m5-one-material
  status: passed
  required: true
  summary: One-material canary retained every direct/incoming triple for six named
    MeSH resources and all 13 historical row fields. M5 and returned report hashes
    matched.
  target_ids:
  - MIM:0002830
  command: python3 scripts/adhoc/inspect_lanthanum_scope_1759.py --mesh data/raw/mesh2026.nt.gz
    --intake historical-intake.tsv --output mesh-and-historical-row.json (absolute
    M5 paths recorded in reports/lanthanum_scope_1759/README.md)
  exit_code: 0
  expected_exit_code: 0
  evidence_ids:
  - E-rdf
  - E-historical
- check_id: native-and-browser
  name: native-and-browser
  status: passed
  required: true
  summary: Individual and aggregate owner agree semantically. Current canonical SSSOM
    has zero rows for the subject. The official HTML identifies edition 2026 and directly
    associates M0313204 with CAS10277-43-7.
  target_ids:
  - MIM:0002830
  command: .venv/bin/python scripts/adhoc/inspect_lanthanum_scope_1759.py --native-root
    . --nlm-html .temp/lanthanum-1759/nlm-browser-2026-C016534.html --output reports/lanthanum_scope_1759/current-owner-and-nlm-2026.json
  exit_code: 0
  expected_exit_code: 0
  evidence_ids:
  - E-owner
  - E-browser
evidence:
- evidence_id: E-owner
  kind: record_content
  reference: data/ingredients/mapped/LaNO33_X_6_H2O.yaml
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: Read the whole current native record, matching aggregate entry, registry
    status and canonical row inventory.
  snapshot_sha256: b996ec953a6868e87448c4be6043f51c15e4861a2bd37aec578782ef041316db
- evidence_id: E-rdf
  kind: authority
  reference: reports/lanthanum_scope_1759/mesh-and-historical-row.json
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: Pinned MeSH2026 RDF defines M0313204 as Concept and T343204 as its preferred
    Term. Parent M0066608 carries related CAS numbers. No direct registry field is
    present on M0313204 in this raw representation.
  locator: mesh.triples; archive SHA256 6997c24530cfbc698690e3d85ba5436e5ee56708f7f77073cbf8f502f3de7c5e
  snapshot_sha256: 3fbf0d4024a29f76bc99b20a5323d281d903430b7b4a998ca7610ae778963561
- evidence_id: E-browser
  kind: authority
  reference: https://meshb-prev.nlm.nih.gov/record/ui?ui=C016534
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: The actual 2026 browser directly assigns Registry Numbers10277-43-7 to
    Concept UI M0313204. This is a concept-level registry assertion, separate from
    parent related numbers and the containing SCR. Edition was verified in the HTML
    heading and NLM's prior-edition link.
  locator: HTML heading and cp_1_1 concept panel; exact bounded excerpt in current-owner-and-nlm-2026.json
  snapshot_sha256: 2bbbf5024dfe31640984abbe5b1f721ef1a5edcdf4bdc25ad6d73a7771a8284b
- evidence_id: E-pubchem
  kind: database
  reference: https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/16211478/property/MolecularFormula,MolecularWeight,InChI,InChIKey/JSON
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: CID16211478 gives H12LaN3O15, 433.01 and the complete La.3NO3.6H2O InChI,
    matching the native formula, mass and structure. Charge balance and component
    counts support the distinct hexahydrate.
  snapshot_sha256: 482bc3910bab95f66e5c8138d7acf37d2a35726a9923366b29d48ef479a67d18
- evidence_id: E-supplier
  kind: database
  reference: https://www.sigmaaldrich.com/US/en/substance/lanthanumiiinitratehexahydrate4330110277437
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: Inspected Sigma substance record associates lanthanum(III) nitrate hexahydrate,
    La(NO3)3·6H2O, CAS10277-43-7 and 433.01. Product331937 appears in its product
    list. Supplier identity comparison only, not original procurement attribution.
  locator: Tavily advanced full-page extraction, successful substance page, 2026-12-09
    UTC
  snapshot_sha256: 56614a9c59c5846d3fc19d78cd59674c5fcf0c9af30497c6c2223ded3e9883f9
- evidence_id: E-cas
  kind: authority
  reference: https://commonchemistry.cas.org/detail?cas_rn=10277-43-7
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: CAS Common Chemistry names the registered substance lanthanum nitrate hexahydrate.
    Its rendered component/property payload conflicts with the ionic hexahydrate representation,
    so it was used only to check registry identity. No CAS structures or properties
    were imported.
  locator: Full-page extraction, CAS name and registry number; CC BY-NC4.0 oracle-only
    use
  snapshot_sha256: 56614a9c59c5846d3fc19d78cd59674c5fcf0c9af30497c6c2223ded3e9883f9
- evidence_id: E-mediadive
  kind: database
  reference: reports/lanthanum_scope_1759/mediadive-1586.json
  accessed_at: '2026-12-09T06:27:51Z'
  support: supports
  summary: The shared, verified ingredient catalogue has name La(NO3)3 x 6 H2O and
    CAS10277-43-7 for1586. Its separate fractional formula is inconsistent with that
    name and was not adopted as structure evidence.
  locator: Catalogue SHA256 2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb;
    data[id=1586]
  snapshot_sha256: caa08d226e63ad05da10e3f85e2a1d9346131277586082c77896cbb1dd5749ff
- evidence_id: E-chebi
  kind: search
  reference: reports/lanthanum_scope_1759/chebi-target-search.json
  accessed_at: '2026-12-09T06:27:51Z'
  support: context_only
  summary: No candidate returned by the stated CAS-value, full-InChIKey-value or lanthanum/lanthanide
    nitrate text queries in the retained M5 ChEBI database.
  snapshot_sha256: fd5d5fb639a2edf37ec0aa255ebb73b530405d017dd91712f04bf21f620dc317
  search_scope: Read-only SQLite queries across statements in the complete selected
    chebi.db file, SHA256081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7.
    Exact SQL and values retained. Independent of gitignore. Other releases and unindexed
    fields were not searched.
- evidence_id: E-historical
  kind: prior_review
  reference: reports/lanthanum_scope_1759/mesh-and-historical-row.json
  accessed_at: '2026-12-09T06:27:51Z'
  support: context_only
  summary: Inspected all13 columns of the recovered historical exact row, including
    original date2026-11-10, confidence0.9, source tokens and La(NO3)3 x 6 H2O|CAS:10277-43-7
    payload. Historical support is not a current installation approval.
  locator: historical_intake.rows[0]
  snapshot_sha256: 3fbf0d4024a29f76bc99b20a5323d281d903430b7b4a998ca7610ae778963561
assessments:
- assessment_id: A-material
  area: identity
  topic: Exact metal, nitrate stoichiometry and hydration
  outcome: supported
  summary: Retain the distinct lanthanum(III) nitrate hexahydrate owner and CAS10277-43-7.
    Its 1:3:6 component counts, native formula, mass and InChI are mutually consistent.
    Generic nitrate, other lanthanides, ions and other hydrates cannot replace the
    material.
  target_ids:
  - MIM:0002830
  evidence_ids:
  - E-owner
  - E-pubchem
  - E-supplier
  - E-cas
  - E-mediadive
  dimensions:
  - name: chemical_triage_status
    value: CAS identity resolved; no ChEBI candidate under retained-snapshot queries
    definition: Bounded chemical authority result, without global absence or structure
      transfer from CAS.
    evidence_ids:
    - E-cas
    - E-chebi
  - name: license_guard
    value: CURATE_ONLY_CAS_NC; no CAS structure import
    definition: CAS name/RN served as a read-only oracle. Native properties were checked
      against PubChem and supplier identity.
    evidence_ids:
    - E-cas
    - E-pubchem
- assessment_id: A-mapping
  area: grounding
  topic: Concept-level exact mapping despite a misleading preferred label
  outcome: supported
  summary: Recommend retaining skos:exactMatch to mesh:M0313204 with CAS_RN_LOOKUP
    and explicit NLM2026 browser evidence. The direct CAS assignment plus independent
    material checks supports lanthanum specificity. Preserve the source label; do
    not substitute C016534, M0066608 or lexical term T343204.
  target_ids:
  - MIM:0002830
  evidence_ids:
  - E-rdf
  - E-browser
  - E-cas
  - E-supplier
  - E-pubchem
  dimensions:
  - name: target_iri
    value: http://id.nlm.nih.gov/mesh/M0313204
    definition: Stable target expansion in current canonical SSSOM curie_map. Frozen
      evidence subject adds /2026/ before M0313204.
    evidence_ids:
    - E-owner
    - E-rdf
- assessment_id: A-provenance
  area: provenance
  topic: Full owner and historical row claims
  outcome: supported
  summary: Raw and rejected formula labels retain their distinct provenance. The native
    record preserves the correct material form and does not attribute the supplier
    to its source. All historical row fields were read; its confidence and validation
    state are historical metadata, not a new numerical confidence estimate or release
    authorization.
  target_ids:
  - MIM:0002830
  evidence_ids:
  - E-owner
  - E-historical
  - E-mediadive
- assessment_id: A-operational
  area: scope
  topic: Scientific support versus operational promotion
  outcome: supported
  summary: The current canonical row is absent. This source-level conclusion does
    not authorize row restoration, source binding, endpoint substitution or release.
    The exact MeSH concept must be emitted and checked in the applicable native successor
    path, including complete-row review and all current holds.
  target_ids:
  - MIM:0002830
  evidence_ids:
  - E-owner
  - E-rdf
  - E-historical
findings:
- finding_id: F1
  issue_key: lanthanum-mesh-resource-terminology-1759
  category: nomenclature
  severity: minor
  status: open
  certainty: confirmed
  title: Native notes call the broader MeSH resource a descriptor
  description: The notes say 'broader descriptor'. The linked C016534 is an SCR_Chemical,
    with preferred concept M0066608. This wording should be qualified when the evidence
    is next curated. It does not invalidate the independently supported exact M0313204
    material mapping.
  target_ids:
  - MIM:0002830
  field_paths:
  - notes
  evidence_ids:
  - E-owner
  - E-rdf
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/LaNO33_X_6_H2O.yaml
    role: Maintained native chemical identity record
  disposition_reason: Retain under the existing source-scope review issue. This PR
    saves the scientific assessment and makes no corpus edit.
  external_issues:
  - https://github.com/CultureBotAI/MediaIngredientMech/issues/1759
actions:
- action_id: retain-qualified-recommendation
  description: Carry this scientific recommendation into the current native row-review
    workflow while preserving all existing operational holds. Keep the exact concept
    target and direct 2026 registry evidence. During authorized curation, replace
    broader descriptor wording with the precise SCR/concept distinction. Leave the
    native record and release surfaces unchanged in this PR.
  finding_ids:
  - F1
  target_ids:
  - MIM:0002830
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/LaNO33_X_6_H2O.yaml
    role: Maintained native chemical identity record
  acceptance_checks:
  - Any future row restores the same complete reviewed owner and exact target, retains
    source qualification and passes current native row-review gates.
  - The emitted endpoint expands to http://id.nlm.nih.gov/mesh/M0313204 and resolves
    to the concept, not its SCR or lexical term.
  - Any source-to-MIM binding receives its own complete occurrence/source review.
limitations:
- Scientific identity review only. No native status, source binding, canonical assertion,
  graph endpoint or release was changed.
- NLM2026 RDF and browser expose different registry detail. Parent relatedRegistryNumber
  alone is insufficient. The source-qualified conclusion depends on the preserved
  edition-verified browser evidence.
- The MediaDive fractional formula and CAS rendered component/property data are inconsistent
  with the distinct ionic hydrate. They were not imported. This does not imply a defect
  in the checked native PubChem structure.
- The retained ChEBI query is bounded to the recorded snapshot and fields. No global
  claim that a more recent term does not exist is made.
- No crystallographic coordination, polymorph, purity, batch composition, organism,
  recipe or growth claim was reviewed. None is asserted by this recommendation.
- The original task's inspection checkpoint supplies started_at. Evidence accessed_at
  timestamps mark final reinspection while authoring, not provider retrieval times.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1759
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1755
- reports/lanthanum_scope_1759/README.md
tags:
- chemical-identity
- lanthanum
- hydrate
- mesh-concept
- no-promotion
```
