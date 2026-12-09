# Primary chemical and provenance review of the complete historical Xanthine candidate

- Review: 20261209T191653Z-xanthine-full-row-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T19:13:17Z
- Finished UTC: 2026-12-09T19:16:53Z
- Reviewer: Codex /root/xanthine_primary, independent primary chemical reviewer (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The complete candidate is chemically coherent within MIM's explicit representation convention. Its comment correctly states that the shared name, CAS and Standard InChI do not identify a supplied tautomer. All six chemical name tokens occur on ChEBI:17712; the seventh token is the documented CAS display annotation, shared with ChEBI:48517. Neither the related names nor the CAS is a unique tautomer key. The 0.9 value reproduces MIM's deterministic MANUAL_CURATION grade and is accepted only in that native meaning. It is not an experimentally established probability or evidence of improvement over the archival 0.8. Historical source tokens are traceable and do not constitute independent corroboration. The original December WITHHOLD decision remains intact.

## Scope And Provenance

All 13 fields of one historical Xanthine proposal, with owner, chemical form, aliases, sources, comment and grade

Selection: Exact proposed_row in the 8f5732360 candidate; no sampled fields or abbreviated TSV
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 8f57323607c98b8b5dc6b2e16cf5657e93489d80.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| xanthine-full-row | reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json # proposed_row; all 13 fields; generated position 3334; original held canonical position 2961 | snapshot_row | MIM:0002647 Xanthine exact mapping to CHEBI:17712 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Authenticate full candidate, original generation, owner and both archive lineages | passed | True | xanthine-full-row | All 13 fields and the final empty TSV cell match. Only comment changes from the original generated row. All archive member hashes and the selected row hashes match. Individual and aggregate owners agree. The persisted report was reopened and compared with the expected data. |
| Read primary 3-star ChEBI records and compare exact form, aliases and shared identifiers | passed | True | xanthine-full-row | The object is the neutral 9H representation, a distinct tautomer from 7H, with generic parent CHEBI:15318. All six chemical aliases occur on the object record; their historical exact/related predicates were read separately. Shared CAS, name, formula and Standard InChI are not unique tautomer evidence. |
| Native strict validation of the exact maintained owner | passed | True | xanthine-full-row | One record validated; zero schema errors. This is a structural check only. |
| Inspect native grading, source construction, administrative date and scoped consumer | passed | True | xanthine-full-row | MANUAL_CURATION produces ManualMappingCuration and 0.9; Rule D explains the own-identifier exactMatch. The date and curator token derive from stable-ID adoption. The b02 manifest is physically authenticated. The scoped KG implementation keeps explicit MIM and generic-name routes distinct. |
| CAS Common Chemistry public detail access | unavailable | False | xanthine-full-row | The public detail page could not be read by the web tool. No CAS structure or licensed CAS content was copied. The reviewed claim is the directly verified ChEBI cross-reference sharing, not a unique CAS Registry identity. |
| Corpus synchronization, full release tests and KG installation qualification | not_applicable | False | xanthine-full-row | No corpus, mapping, generator behavior, enrollment or release file changes are part of this review. |

## Scientific And Domain Assessments

### subject_id, subject_label, predicate_id, object_id, object_label and object_source

identity: supported. Targets: xanthine-full-row.

MIM:0002647 is the inspected owner. Xanthine is its retained display label; the explicit object CHEBI:17712 and canonical label 9H-xanthine identify the chosen neutral representation. obo:chebi.owl correctly names its ontology. The own-identifier exactMatch is supportable for this scoped MIM concept. It does not equate CHEBI:17712 with CHEBI:48517 or CHEBI:15318, identify a salt/hydrate, or prove a physical tautomer-pure material.

### Every pipe-delimited other token and the distinction between annotation and identity

nomenclature: supported. Targets: xanthine-full-row.

KEEP the six source-attested conventional chemical names as searchable annotations on this selected representation. 3,9-dihydro-1H-purine-2,6-dione is the IUPAC name and has an exact historical ontology synonym assertion. 9H-purine-2,6-(1H,3H)-dione explicitly names the selected tautomer. The remaining conventional names and Xan are historically related ChEBI synonyms; their presence does not make them unique reverse-lookup keys or establish tautomer purity. CAS:69-89-6 is also KEEP as the documented shared display registry annotation. It is not a typed equivalence or independent CAS-to-tautomer selection. The comment states this ambiguity.

The other field is active published synonym content rather than a notes field, so all seven tokens were individually inspected. The names are preserved at the MIM representational scope already stated by the owner; I do not endorse upgrading ChEBI related-synonym predicates to exact chemical equivalences or using any shared alias alone to ground a new source occurrence. The six lexical tokens and their actual ChEBI source categories are enumerated in the inspection report.

### mapping_justification and confidence

quantity: supported. Targets: xanthine-full-row.

ManualMappingCuration correctly represents deliberate nonlexical choice, including disclosed LLM assistance, without asserting human verification. The numerical 0.9 is reproducible as the native MANUAL_CURATION fallback grade. I accept that defined process grade, not a 90-percent empirical likelihood. The archival 0.8 and generated 0.9 do not demonstrate greater chemical certainty, new CAS specificity or an independent scientific update.

### source, mapping_date and validation_method with full-row lineage

provenance: supported. Targets: xanthine-full-row.

All six source tokens are retained provenance with distinct meanings: PubChem records the historical acquisition; the scope report records the earlier convention; issue 1258 records the method correction; stable_id_adoption is the last administrative curator; b02 identifies the authenticated older KG package; native_ontology:chebi identifies ontology enrichment. They are not six independent chemical witnesses. The PubChem token has no CID in this row and is not relied on as unique present-day tautomer evidence. The date 2026-11-10 is the latest administrative history date, not a chemical experiment date. Empty validation_method truthfully avoids carrying the older 2026-09-23 validation stamp onto a new candidate. The candidate is a comment-only change relative to its authentic generated predecessor.

### Every statement in the proposed comment

scope: supported. Targets: xanthine-full-row.

The comment correctly identifies the selected 9H representation, the CAS and name shared with 7H, and the generic parent for unqualified xanthine. The actual ChEBI structure fields establish why Standard InChI agreement cannot prove the supplied tautomer here. The wording removes the obsolete unique-CAS-grounding implication without changing the chosen representation.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| physical | reports/xanthine_primary_1903/inspection.json | supports | Reproducible authentication and comparison of the complete row, retained inputs, aliases and chemical identifiers. |
| owner | data/ingredients/mapped/Xanthine.yaml; Full record, ontology_mapping evidence, synonyms, chemical_properties and entire curation_history | supports | The permanent MIM owner explicitly chooses the 9H representation by manual scope review while preserving the earlier CAS lookup as history. Its final event is administrative stable-ID adoption on 2026-11-10. The matching aggregate record is byte-content equivalent after YAML parsing. |
| chebi-9h | https://www.ebi.ac.uk/chebi/backend/api/public/compound/17712/; ascii_name, stars, names, chemical_data, default_structure, CAS and outgoing_relations | supports | 3-star neutral 9H-xanthine, formula C5H4N4O2; all six chemical names in the row are present. CAS 69-89-6 is a registry cross-reference. The term is a child of CHEBI:15318 and a tautomer of CHEBI:48517. |
| chebi-7h | https://www.ebi.ac.uk/chebi/backend/api/public/compound/48517/; ascii_name, names, chemical_data, default_structure, CAS and outgoing_relations | supports | 3-star 7H-xanthine shares the Xanthine name, CAS 69-89-6, formula, charge, Standard InChI, InChIKey and stored SMILES with the 9H record, while ChEBI explicitly distinguishes the positional tautomers. Structure-string equality therefore cannot choose the supplied tautomer in this case. |
| chebi-parent | https://www.ebi.ac.uk/chebi/backend/api/public/compound/15318/; ascii_name, default_structure and incoming is-a relations | supports | Generic xanthine has no default structure and is the parent of both 9H and 7H terms. |
| historical-ontology | reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json; chebi.db.terms.CHEBI:17712 | supports | The retained ontology has 3,9-dihydro-1H-purine-2,6-dione as an exact synonym; it also appears as related. The other five chemical tokens occur as related synonyms. Those ontology predicates are preserved in this assessment and are not converted into evidence for unique tautomer identity. |
| semantics | MAPPING_SEMANTICS.md and docs/INGREDIENT_SCOPE_PROFILE.md at 8f5732360; Section 0, exactMatch, Rule D, CAS display annotation and Xanthine scope example | supports | The own-identifier mapping is exact for the reviewed ingredient concept. Uppercase CAS in other is a display string, not a CURIE or same-as claim. The explicit Xanthine scope example retains 9H as the MIM representation while preserving the generic concept and independent occurrence scope. |
| grading | src/mediaingredientmech/sssom_grading.py; CONFIDENCE_OTHER, confidence_for, justification_for and module rationale | supports | Native policy deterministically emits 0.9 and ManualMappingCuration for MANUAL_CURATION. It supplies no measured probability. |
| builder | https://github.com/CultureBotAI/culturebotai-claw/blob/54054de9b7b5cd60650dc65939a4f87edf542867/scripts/build_mim_ingredient_sssom.py; Row construction, own-identifier Rule D, other and CAS construction, source/date generation | supports | Local pinned code confirms the numeric default, manual method, retained own-identifier exactMatch, active synonym channel, CAS display token and intentionally empty validation stamp. This is provenance, not a chemistry experiment. |
| kg-scope | https://github.com/Knowledge-Graph-Hub/kg-microbe/commit/5adb47dc8cd1f711c1c25d43c77affe19e4fe024; ingredient_identity.accepted_name_scope; mappings/ingredient_name_scopes.tsv; focused test definitions | supports | Pinned local code accepts only the explicit MIM:Xanthine or MIM:0002647 route to CHEBI:17712 while the generic name resolves to CHEBI:15318. The CAS route is expressly a reviewed representation convention without tautomer-purity or parent-child equivalence. Code and test definitions were read; this review does not claim an executed KG installation qualification. |
| archives | reports/xanthine_primary_1903/inspection.json; old_kg_row, old_kg_manifest_sha256, december_held_row and december_decision | context_only | The actual b02 package contains the same aliases and a historical 0.8 row. The December row is withheld for its obsolete CAS-grounded comment after the owner's method correction. The candidate's 0.9 comes from regeneration, not this old review. Manifest membership proves lineage, not independent chemical confirmation or permission to transfer an earlier disposition. |
| method-issue | https://github.com/CultureBotAI/MediaIngredientMech/issues/1258; Full issue body read with gh issue view 1258 | context_only | The issue identifies the shared-CAS defect in CAS_RN_LOOKUP and explicitly preserves the selected 9H representation and qualified registry annotation. This corroborates the provenance of the manual correction; current chemical support comes from the ChEBI records rather than the issue's prior verdict. |

## Limits And Additional Notes

- This is one primary agent scientific decision on one exact historical row, not a human review or a decision about the current entire corpus.
- Related synonyms, the shared CAS and Standard InChI establish annotation compatibility only; none uniquely identifies a supplied tautomer. Scope must survive any downstream use.
- Confidence 0.9 is endorsed solely as the documented native process grade. No calibration, measured uncertainty, tautomer composition or statistical probability was established.
- The historical PubChem acquisition was not independently reconstructed to a specific CID; its source token is historical provenance, and it is not the basis of the current chemical assessment.
- CAS Common Chemistry could not be read. ChEBI directly supplies the cross-reference-sharing evidence required for this bounded claim.
- KG source and focused test definitions were inspected at 5adb47dc8; this review does not attest that a production consumer or installed environment was executed or qualified.
- Shared-literature status and exact artifact lookup were checked; no verified cached artifact path was returned. Primary ChEBI captures are preserved privately with hashes. They were not published through Drive because this task permits external writes only to the user's MIM PR/issues.
- The original December WITHHOLD row, candidate files, owner, historical archives and active enrollment index were not changed. Separate skeptical and release decisions remain necessary.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T191653Z-xanthine-full-row-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary chemical and provenance review of the complete historical Xanthine
  candidate
started_at: '2026-12-09T19:13:17Z'
finished_at: '2026-12-09T19:16:53Z'
reviewer:
  identity: Codex /root/xanthine_primary, independent primary chemical reviewer
  kind: agent
  independence: independent
  independence_basis: I did not author the owner, candidate, scope wording, archived
    decisions or KG policy. I inspected the original complete row, owner, archives
    and primary ChEBI records independently. No other full-row reviewer's conclusions
    informed this decision.
skill: LBNL Mech record review with the MIM review-sssom-output contract and shared-literature
  lookup
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORTED for the complete 13-field candidate with row SHA256 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991
  as the intentionally selected MIM 9H-xanthine representation, under the documented
  annotation and native grading semantics. This supplies one primary scientific assessment,
  not a release, installation or source-occurrence decision.
summary: The complete candidate is chemically coherent within MIM's explicit representation
  convention. Its comment correctly states that the shared name, CAS and Standard
  InChI do not identify a supplied tautomer. All six chemical name tokens occur on
  ChEBI:17712; the seventh token is the documented CAS display annotation, shared
  with ChEBI:48517. Neither the related names nor the CAS is a unique tautomer key.
  The 0.9 value reproduces MIM's deterministic MANUAL_CURATION grade and is accepted
  only in that native meaning. It is not an experimentally established probability
  or evidence of improvement over the archival 0.8. Historical source tokens are traceable
  and do not constitute independent corroboration. The original December WITHHOLD
  decision remains intact.
source:
  git_revision: 8f57323607c98b8b5dc6b2e16cf5657e93489d80
  state: git_commit
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: authority
  - path: data/curated/mapped_ingredients.yaml
    sha256: 8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863
    role: synchronized owner
  - path: data/ingredients/mapped/Xanthine.yaml
    sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
    role: maintained owner
  - path: docs/INGREDIENT_SCOPE_PROFILE.md
    sha256: 82729da420d79ceb2a1313580089866a6ed6ff06dd70f317ac61fce17433c642
    role: scope authority
  - path: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
    sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
    role: historical ontology statements
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json
    sha256: 9bcd0673169f585529047a5e5ee03a35afa176d5012cc7834a4b196c446c3d22
    role: complete candidate
  - path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.tsv
    sha256: 4c6bfb897bb280f963701e986e2c1a4007cdfe82ebe84eaf0b752f7b43f95bd6
    role: physical candidate TSV
  - path: src/mediaingredientmech/sssom_grading.py
    sha256: 20990cc1285000213201b3b0b2419c6251f450c3ffb175c235f53314ccc3d11c
    role: numeric grade and mapping-method definition
scope:
  description: All 13 fields of one historical Xanthine proposal, with owner, chemical
    form, aliases, sources, comment and grade
  selection: Exact proposed_row in the 8f5732360 candidate; no sampled fields or abbreviated
    TSV
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - xanthine-full-row
  exclusions:
  - target: Production publication, installation and release enrollment
    reason: Separate technical, skeptical and release decisions are required; original
      holds remain unchanged.
  - target: Source occurrence identity and biological or organism claims
    reason: This review assesses the ordinary chemical representation and mapping
      provenance only.
targets:
- target_id: xanthine-full-row
  kind: snapshot_row
  path: reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json
  label: MIM:0002647 Xanthine exact mapping to CHEBI:17712
  selector: proposed_row; all 13 fields; generated position 3334; original held canonical
    position 2961
  semantic_digest:
    algorithm: sha256
    sha256: 167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991
    description: Complete row serialized as sorted-key compact UTF-8 JSON with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Xanthine.yaml
    role: Maintained identity, scope, method and alias owner
  - repository: CultureBotAI/culturebotai-claw
    path: scripts/build_mim_ingredient_sssom.py
    role: Generated-row producer
checks:
- check_id: physical-row
  name: Authenticate full candidate, original generation, owner and both archive lineages
  status: passed
  required: true
  target_ids:
  - xanthine-full-row
  command: python scripts/adhoc/inspect_xanthine_primary_1903.py --generated ../claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated/candidate.sssom.tsv
    --archive ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
    --old-kg ../mim-reviewed-comment-confidence-1910/.temp/confidence-review/original-kg-41900248437
    --kg-root ../kgm-xanthine-stable-scope-20261205 --claw-root ../claw-reviewed-primary-methods-2144
    --chebi-dir .temp/xanthine-primary-1903 --output reports/xanthine_primary_1903/inspection.json
  exit_code: 0
  evidence_ids:
  - physical
  - owner
  - archives
  summary: All 13 fields and the final empty TSV cell match. Only comment changes
    from the original generated row. All archive member hashes and the selected row
    hashes match. Individual and aggregate owners agree. The persisted report was
    reopened and compared with the expected data.
- check_id: chemical-identity
  name: Read primary 3-star ChEBI records and compare exact form, aliases and shared
    identifiers
  status: passed
  required: true
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - chebi-9h
  - chebi-7h
  - chebi-parent
  - historical-ontology
  - semantics
  summary: The object is the neutral 9H representation, a distinct tautomer from 7H,
    with generic parent CHEBI:15318. All six chemical aliases occur on the object
    record; their historical exact/related predicates were read separately. Shared
    CAS, name, formula and Standard InChI are not unique tautomer evidence.
- check_id: owner-strict
  name: Native strict validation of the exact maintained owner
  status: passed
  required: true
  target_ids:
  - xanthine-full-row
  command: python scripts/validate_strict.py data/ingredients/mapped/Xanthine.yaml
  exit_code: 0
  evidence_ids:
  - owner
  summary: One record validated; zero schema errors. This is a structural check only.
- check_id: method-grade-provenance
  name: Inspect native grading, source construction, administrative date and scoped
    consumer
  status: passed
  required: true
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - grading
  - builder
  - kg-scope
  - owner
  - method-issue
  - archives
  summary: MANUAL_CURATION produces ManualMappingCuration and 0.9; Rule D explains
    the own-identifier exactMatch. The date and curator token derive from stable-ID
    adoption. The b02 manifest is physically authenticated. The scoped KG implementation
    keeps explicit MIM and generic-name routes distinct.
- check_id: cas-oracle
  name: CAS Common Chemistry public detail access
  status: unavailable
  required: false
  target_ids:
  - xanthine-full-row
  summary: The public detail page could not be read by the web tool. No CAS structure
    or licensed CAS content was copied. The reviewed claim is the directly verified
    ChEBI cross-reference sharing, not a unique CAS Registry identity.
- check_id: full-release-suite
  name: Corpus synchronization, full release tests and KG installation qualification
  status: not_applicable
  required: false
  target_ids:
  - xanthine-full-row
  summary: No corpus, mapping, generator behavior, enrollment or release file changes
    are part of this review.
evidence:
- evidence_id: physical
  kind: validation
  reference: reports/xanthine_primary_1903/inspection.json
  snapshot_sha256: a4f8914d298559b328c93ad6359d8c6c8e43d4cac87e58c7beb09c24330a98d9
  accessed_at: '2026-12-09T19:16:53Z'
  support: supports
  summary: Reproducible authentication and comparison of the complete row, retained
    inputs, aliases and chemical identifiers.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Xanthine.yaml
  snapshot_sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
  locator: Full record, ontology_mapping evidence, synonyms, chemical_properties and
    entire curation_history
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: The permanent MIM owner explicitly chooses the 9H representation by manual
    scope review while preserving the earlier CAS lookup as history. Its final event
    is administrative stable-ID adoption on 2026-11-10. The matching aggregate record
    is byte-content equivalent after YAML parsing.
- evidence_id: chebi-9h
  kind: database
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/17712/
  snapshot_sha256: 2aa1bf444738308831318e577ae7e6a0fed981702348d6ccc35ae3eb06f44e60
  locator: ascii_name, stars, names, chemical_data, default_structure, CAS and outgoing_relations
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: 3-star neutral 9H-xanthine, formula C5H4N4O2; all six chemical names in
    the row are present. CAS 69-89-6 is a registry cross-reference. The term is a
    child of CHEBI:15318 and a tautomer of CHEBI:48517.
- evidence_id: chebi-7h
  kind: database
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/48517/
  snapshot_sha256: b6c12c0f7b903706701f57b7291e6dd4fc3e7f886127d77ee8092729f45e0cc5
  locator: ascii_name, names, chemical_data, default_structure, CAS and outgoing_relations
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: 3-star 7H-xanthine shares the Xanthine name, CAS 69-89-6, formula, charge,
    Standard InChI, InChIKey and stored SMILES with the 9H record, while ChEBI explicitly
    distinguishes the positional tautomers. Structure-string equality therefore cannot
    choose the supplied tautomer in this case.
- evidence_id: chebi-parent
  kind: database
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/15318/
  snapshot_sha256: ebfd4d3083325632f86320f5e553629153c6a7214211f036981e897ebf6ec537
  locator: ascii_name, default_structure and incoming is-a relations
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: Generic xanthine has no default structure and is the parent of both 9H
    and 7H terms.
- evidence_id: historical-ontology
  kind: database
  reference: reports/sssom_completion_20260921/mapping_review/chemical-scope-ontology-evidence.json
  snapshot_sha256: 4e3c3b691aac234d837d187100d0cea546210c3205e9a5cd78c4e43b39b4159c
  locator: chebi.db.terms.CHEBI:17712
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: The retained ontology has 3,9-dihydro-1H-purine-2,6-dione as an exact synonym;
    it also appears as related. The other five chemical tokens occur as related synonyms.
    Those ontology predicates are preserved in this assessment and are not converted
    into evidence for unique tautomer identity.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md and docs/INGREDIENT_SCOPE_PROFILE.md at 8f5732360
  locator: Section 0, exactMatch, Rule D, CAS display annotation and Xanthine scope
    example
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: The own-identifier mapping is exact for the reviewed ingredient concept.
    Uppercase CAS in other is a display string, not a CURIE or same-as claim. The
    explicit Xanthine scope example retains 9H as the MIM representation while preserving
    the generic concept and independent occurrence scope.
- evidence_id: grading
  kind: authority
  reference: src/mediaingredientmech/sssom_grading.py
  snapshot_sha256: 20990cc1285000213201b3b0b2419c6251f450c3ffb175c235f53314ccc3d11c
  locator: CONFIDENCE_OTHER, confidence_for, justification_for and module rationale
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: Native policy deterministically emits 0.9 and ManualMappingCuration for
    MANUAL_CURATION. It supplies no measured probability.
- evidence_id: builder
  kind: authority
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/54054de9b7b5cd60650dc65939a4f87edf542867/scripts/build_mim_ingredient_sssom.py
  snapshot_sha256: e5571d3bf5b29003324559dbe33abadc08978a6db8140a880ffa05f201b28462
  locator: Row construction, own-identifier Rule D, other and CAS construction, source/date
    generation
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: Local pinned code confirms the numeric default, manual method, retained
    own-identifier exactMatch, active synonym channel, CAS display token and intentionally
    empty validation stamp. This is provenance, not a chemistry experiment.
- evidence_id: kg-scope
  kind: authority
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/commit/5adb47dc8cd1f711c1c25d43c77affe19e4fe024
  locator: ingredient_identity.accepted_name_scope; mappings/ingredient_name_scopes.tsv;
    focused test definitions
  accessed_at: '2026-12-09T19:13:17Z'
  support: supports
  summary: Pinned local code accepts only the explicit MIM:Xanthine or MIM:0002647
    route to CHEBI:17712 while the generic name resolves to CHEBI:15318. The CAS route
    is expressly a reviewed representation convention without tautomer-purity or parent-child
    equivalence. Code and test definitions were read; this review does not claim an
    executed KG installation qualification.
- evidence_id: archives
  kind: prior_review
  reference: reports/xanthine_primary_1903/inspection.json
  snapshot_sha256: a4f8914d298559b328c93ad6359d8c6c8e43d4cac87e58c7beb09c24330a98d9
  locator: old_kg_row, old_kg_manifest_sha256, december_held_row and december_decision
  accessed_at: '2026-12-09T19:16:53Z'
  support: context_only
  summary: The actual b02 package contains the same aliases and a historical 0.8 row.
    The December row is withheld for its obsolete CAS-grounded comment after the owner's
    method correction. The candidate's 0.9 comes from regeneration, not this old review.
    Manifest membership proves lineage, not independent chemical confirmation or permission
    to transfer an earlier disposition.
- evidence_id: method-issue
  kind: prior_review
  reference: https://github.com/CultureBotAI/MediaIngredientMech/issues/1258
  locator: Full issue body read with gh issue view 1258
  accessed_at: '2026-12-09T19:13:17Z'
  support: context_only
  summary: The issue identifies the shared-CAS defect in CAS_RN_LOOKUP and explicitly
    preserves the selected 9H representation and qualified registry annotation. This
    corroborates the provenance of the manual correction; current chemical support
    comes from the ChEBI records rather than the issue's prior verdict.
assessments:
- assessment_id: identity-and-form
  area: identity
  topic: subject_id, subject_label, predicate_id, object_id, object_label and object_source
  outcome: supported
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - owner
  - chebi-9h
  - chebi-7h
  - chebi-parent
  - semantics
  - kg-scope
  summary: MIM:0002647 is the inspected owner. Xanthine is its retained display label;
    the explicit object CHEBI:17712 and canonical label 9H-xanthine identify the chosen
    neutral representation. obo:chebi.owl correctly names its ontology. The own-identifier
    exactMatch is supportable for this scoped MIM concept. It does not equate CHEBI:17712
    with CHEBI:48517 or CHEBI:15318, identify a salt/hydrate, or prove a physical
    tautomer-pure material.
  dimensions:
  - name: chemical_triage_status
    value: CHEBI_PROTONATION_OR_TAUTOMER_VARIANT
    definition: ChEBI distinguishes the 9H and 7H tautomers despite identical Standard
      InChI and InChIKey in these records.
    evidence_ids:
    - chebi-9h
    - chebi-7h
  - name: license_guard
    value: CC_BY_4_0_CHEBI_SAFE
    definition: Chemical verification uses public ChEBI evidence; no CAS Common Chemistry
      structures or synonyms were copied.
    evidence_ids:
    - chebi-9h
    - chebi-7h
    - chebi-parent
- assessment_id: aliases-and-cas
  area: nomenclature
  topic: Every pipe-delimited other token and the distinction between annotation and
    identity
  outcome: supported
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - chebi-9h
  - chebi-7h
  - historical-ontology
  - semantics
  - kg-scope
  - physical
  summary: KEEP the six source-attested conventional chemical names as searchable
    annotations on this selected representation. 3,9-dihydro-1H-purine-2,6-dione is
    the IUPAC name and has an exact historical ontology synonym assertion. 9H-purine-2,6-(1H,3H)-dione
    explicitly names the selected tautomer. The remaining conventional names and Xan
    are historically related ChEBI synonyms; their presence does not make them unique
    reverse-lookup keys or establish tautomer purity. CAS:69-89-6 is also KEEP as
    the documented shared display registry annotation. It is not a typed equivalence
    or independent CAS-to-tautomer selection. The comment states this ambiguity.
  details: The other field is active published synonym content rather than a notes
    field, so all seven tokens were individually inspected. The names are preserved
    at the MIM representational scope already stated by the owner; I do not endorse
    upgrading ChEBI related-synonym predicates to exact chemical equivalences or using
    any shared alias alone to ground a new source occurrence. The six lexical tokens
    and their actual ChEBI source categories are enumerated in the inspection report.
- assessment_id: method-and-number
  area: quantity
  topic: mapping_justification and confidence
  outcome: supported
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - owner
  - method-issue
  - grading
  - builder
  - archives
  summary: ManualMappingCuration correctly represents deliberate nonlexical choice,
    including disclosed LLM assistance, without asserting human verification. The
    numerical 0.9 is reproducible as the native MANUAL_CURATION fallback grade. I
    accept that defined process grade, not a 90-percent empirical likelihood. The
    archival 0.8 and generated 0.9 do not demonstrate greater chemical certainty,
    new CAS specificity or an independent scientific update.
  metrics:
  - name: Published native confidence grade
    value: 0.9
    unit: dimensionless native policy score
    definition: Deterministic CONFIDENCE_OTHER for MANUAL_CURATION; not a calibrated
      probability or purity measurement.
    minimum: 0.0
    maximum: 1.0
- assessment_id: complete-provenance
  area: provenance
  topic: source, mapping_date and validation_method with full-row lineage
  outcome: supported
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - physical
  - archives
  - owner
  - method-issue
  - grading
  - builder
  - kg-scope
  summary: 'All six source tokens are retained provenance with distinct meanings:
    PubChem records the historical acquisition; the scope report records the earlier
    convention; issue 1258 records the method correction; stable_id_adoption is the
    last administrative curator; b02 identifies the authenticated older KG package;
    native_ontology:chebi identifies ontology enrichment. They are not six independent
    chemical witnesses. The PubChem token has no CID in this row and is not relied
    on as unique present-day tautomer evidence. The date 2026-11-10 is the latest
    administrative history date, not a chemical experiment date. Empty validation_method
    truthfully avoids carrying the older 2026-09-23 validation stamp onto a new candidate.
    The candidate is a comment-only change relative to its authentic generated predecessor.'
- assessment_id: chemical-comment
  area: scope
  topic: Every statement in the proposed comment
  outcome: supported
  target_ids:
  - xanthine-full-row
  evidence_ids:
  - owner
  - chebi-9h
  - chebi-7h
  - chebi-parent
  - semantics
  summary: The comment correctly identifies the selected 9H representation, the CAS
    and name shared with 7H, and the generic parent for unqualified xanthine. The
    actual ChEBI structure fields establish why Standard InChI agreement cannot prove
    the supplied tautomer here. The wording removes the obsolete unique-CAS-grounding
    implication without changing the chosen representation.
findings: []
actions: []
limitations:
- This is one primary agent scientific decision on one exact historical row, not a
  human review or a decision about the current entire corpus.
- Related synonyms, the shared CAS and Standard InChI establish annotation compatibility
  only; none uniquely identifies a supplied tautomer. Scope must survive any downstream
  use.
- Confidence 0.9 is endorsed solely as the documented native process grade. No calibration,
  measured uncertainty, tautomer composition or statistical probability was established.
- The historical PubChem acquisition was not independently reconstructed to a specific
  CID; its source token is historical provenance, and it is not the basis of the current
  chemical assessment.
- CAS Common Chemistry could not be read. ChEBI directly supplies the cross-reference-sharing
  evidence required for this bounded claim.
- KG source and focused test definitions were inspected at 5adb47dc8; this review
  does not attest that a production consumer or installed environment was executed
  or qualified.
- Shared-literature status and exact artifact lookup were checked; no verified cached
  artifact path was returned. Primary ChEBI captures are preserved privately with
  hashes. They were not published through Drive because this task permits external
  writes only to the user's MIM PR/issues.
- The original December WITHHOLD row, candidate files, owner, historical archives
  and active enrollment index were not changed. Separate skeptical and release decisions
  remain necessary.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1903
- https://www.ebi.ac.uk/chebi/CHEBI:17712
- https://www.ebi.ac.uk/chebi/CHEBI:48517
- https://www.ebi.ac.uk/chebi/CHEBI:15318
tags:
- xanthine
- primary-review
- full-row
- chemical-scope
- historical-candidate
```
