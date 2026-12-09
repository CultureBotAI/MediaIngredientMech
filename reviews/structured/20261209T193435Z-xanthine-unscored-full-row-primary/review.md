# Primary review of the separate Xanthine row with confidence unasserted

- Review: 20261209T193435Z-xanthine-unscored-full-row-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T19:30:32Z
- Finished UTC: 2026-12-09T19:34:35Z
- Reviewer: Codex /root/xanthine_primary, successor preparer and primary chemical reviewer (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The new row preserves the agreed 9H representation, exact scoped predicate, chemical comment, seven annotations, manual method, date and source provenance. Its only difference from the original full proposal is the empty optional confidence field. I support this successor without interpreting a method-category default as a numerical correctness assertion. My earlier qualified pass on the original native grade and the independent skeptical hold are retained with distinct hashes. This review neither rewrites those judgments nor changes the original December WITHHOLD disposition.

## Scope And Provenance

Complete new 13-field Xanthine candidate and its unchanged maintained chemical owner

Selection: Exact proposed_row in reports/xanthine_unscored_1921/xanthine-no-confidence.json
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base cc0a69bad16396ed5ad57b0c5be3cf687e320237.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| xanthine-unscored-full-row | reports/xanthine_unscored_1921/xanthine-no-confidence.json # proposed_row; MIM:0002647 skos:exactMatch CHEBI:17712; all 13 fields | snapshot_row | MIM:0002647 exact scoped 9H representation with confidence unasserted |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| One real archived input through the existing proposal contract and physical row validation | passed | True | xanthine-unscored-full-row | The existing prepare routine reproduced the original JSON and TSV from the actual archived generation and release. Both original review bundles and their historical source inputs verified. The new physical TSV reopened as exactly one 13-field row. Only confidence changed from the original proposal; comment and confidence are the explicit delta from the original generation. Output hashes and the unchanged original proposal were rechecked. |
| Native target and owner byte inspection | passed | True | xanthine-unscored-full-row | New target, physical TSV, receipt, unchanged owner and scientific context were hashed at the exact committed source. |
| Strict validation of the unchanged owner | passed | True | xanthine-unscored-full-row | One file scanned, zero errors. |
| Read the physical successor, primary ontology evidence and confidence-slot definition | passed | True | xanthine-unscored-full-row | Every row field is assessed below; the only newly removed assertion is the numeric score. |

## Scientific And Domain Assessments

### subject_id, subject_label, predicate_id, object_id, object_label and object_source

identity: supported. Targets: xanthine-unscored-full-row.

MIM:0002647 and Xanthine identify the unchanged owner. CHEBI:17712 and 9H-xanthine correctly name its intentionally retained neutral representation in ChEBI. The scoped own-identifier exactMatch is supported. It does not merge the 7H tautomer or generic CHEBI:15318 parent, identify a salt or hydrate, or prove the physical form supplied by an unqualified source occurrence.

### Complete comment and all seven other tokens

representation: supported. Targets: xanthine-unscored-full-row.

The unchanged comment accurately states the selected representation, shared CAS/name, generic parent and absence of supplied-tautomer proof. All six chemical names remain source-attested annotations: 2,6-dihydroxypurine; 2,6-dioxo-1,2,3,6-tetrahydropurine; 3,9-dihydro-1H-purine-2,6-dione; 9H-purine-2,6-(1H,3H)-dione; Xan; purine-2(3H),6(1H)-dione. The IUPAC 3,9 name has historical exact-synonym support; related names are not upgraded to unique tautomer evidence. CAS:69-89-6 remains the documented shared display annotation. The active other channel retains these limited annotation meanings.

### All source tokens, mapping_justification, mapping_date and validation_method

provenance: supported. Targets: xanthine-unscored-full-row.

ManualMappingCuration truthfully describes the disclosed nonlexical agent scope judgment without claiming human approval. The four MIM source tokens retain PubChem acquisition history, the older chemical-scope report, issue 1258 and the stable_id_adoption actor. The two KG tokens retain the physically authenticated b02 package and native ChEBI enrichment. Those are dependent provenance, not six independent scientific witnesses. The 2026-11-10 date is administrative owner history. Empty validation_method carries no renewed stamp. Every field is unchanged from the inspected predecessor, while the complete new row and physical artifact have distinct verified hashes.

### Empty optional confidence and preserved disagreement

evidence: supported. Targets: xanthine-unscored-full-row.

I support leaving confidence unasserted. This is neither a zero score nor a replacement numerical estimate. The original deterministic grade explains how 0.9 was emitted, but the new assertion needs no claim that this value quantifies correctness. Omitting it avoids the disputed interpretation while retaining the supported chemistry and evidence. I do not require empirical calibration of all future estimates or conclude that 0.9 was numerically false. The original primary and skeptical judgments remain explicit historical records.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| proposal | reports/xanthine_unscored_1921/xanthine-no-confidence.json; proposed_row, previous_proposal and previous_full_row_reviews | supports | Complete new assertion with empty confidence; exact predecessor and both original judgments are preserved as separate references. |
| canary | reports/xanthine_unscored_1921/replay-receipt.json | supports | Authentic input and persisted output checks passed. No enrollment or release decisions were made; the two-review activation gate was not executed. |
| owner | data/ingredients/mapped/Xanthine.yaml | supports | Same complete owner as the original reviews; explicit manual 9H representation, generic-name limits, chemistry and historical source credits remain unchanged. |
| chebi-9h | https://www.ebi.ac.uk/chebi/backend/api/public/compound/17712/ | supports | Retained primary capture identifies neutral 9H-xanthine, its six row names, CAS annotation and generic parent. |
| chebi-7h | https://www.ebi.ac.uk/chebi/backend/api/public/compound/48517/ | supports | The distinct 7H tautomer shares CAS 69-89-6, the Xanthine name and Standard InChI; these are not unique supplied-tautomer evidence. |
| chebi-parent | https://www.ebi.ac.uk/chebi/backend/api/public/compound/15318/ | supports | Generic xanthine is the parent of both positional tautomers and has no default structure. |
| original-chemistry | reports/xanthine_primary_1903/inspection.json | supports | Source hashes, primary chemical comparisons, complete alias list, original archive and b02 KG package verification are unchanged and remain applicable to the 12 retained fields. |
| semantics | MAPPING_SEMANTICS.md and docs/INGREDIENT_SCOPE_PROFILE.md at cc0a69bad; Scoped exactMatch, own-identifier Rule D, upper-case CAS display annotation and Xanthine example | supports | Explicit MIM representation identity and shared display annotations are distinct from globally unique chemical or source-occurrence identity. |
| confidence-slot | https://mapping-commons.github.io/sssom/1.0/confidence/; Slot definition and LinkML source read directly in this review | supports | The optional field denotes confidence or probability that a match is correct. It does not require empirical calibration. Leaving it empty makes no numerical correctness claim. |
| originals | https://github.com/CultureBotAI/MediaIngredientMech/pull/1921 and https://github.com/CultureBotAI/MediaIngredientMech/pull/1923; Original primary at 9af10f85b and original skeptic at 3295f193; exact paths and both bundle hashes embedded in the new proposal | context_only | The original primary accepted 0.9 only as a native method-category grade. The independent skeptic withheld the same complete row because the exported slot lacked a defensible numerical correctness-confidence interpretation. Its issue 1922 permits a distinct candidate with the optional field unasserted. Both reports are retained; neither is silently rewritten as agreement. |
| contract | https://github.com/CultureBotAI/MediaIngredientMech/blob/1d20fd4448fc61f10b62c106cd1b0337804605d2/src/mediaingredientmech/primary_mapping_methods.py; UNSCORED_COMMENT_SCOPE, prospective_edit_fields_from_generation and complete-row checks | supports | Existing v3 scope names the comment addition and confidence removal. This proposal uses its exact scope and field list without changing an active index or invoking the two-review enrollment gate. |

## Limits And Additional Notes

- Primary self-review of a separately prepared successor; an independent skeptical review of these exact new bytes is still required.
- The original proposal and issue 1922 remain historical records. This review does not close the issue, retire its original finding or change its target's WITHHOLD disposition.
- Shared CAS, conventional names and Standard InChI do not establish a unique physical tautomer or resolve source occurrences outside the explicit MIM scope.
- ChEBI evidence and original archive captures are reused with their exact verified hashes; no new claim of CAS registry uniqueness or newly acquired physical material evidence is made.
- The first preparation canary used a release-set reader on the header-plus-row proposal TSV and failed its expected metadata requirement. That attempt is retained privately. The corrected same-input canary uses the established proposal-row parsing contract and passed after reopening every output.
- This proposal names the existing v3 scope but does not install v3 code, modify active enrollment, execute a two-review activation gate, or change production release files.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T193435Z-xanthine-unscored-full-row-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary review of the separate Xanthine row with confidence unasserted
started_at: '2026-12-09T19:30:32Z'
finished_at: '2026-12-09T19:34:35Z'
reviewer:
  identity: Codex /root/xanthine_primary, successor preparer and primary chemical
    reviewer
  kind: agent
  independence: self_review
  independence_basis: I prepared this successor after my original primary review and
    the separate skeptical review were committed. I preserve their disagreement. This
    is an explicitly attributed primary assessment of my prepared successor, not an
    independent skeptical vote. Chemical evidence was independently read for the original
    primary review and is reassessed against the complete new row.
skill: LBNL Mech record review with the native MIM review-sssom-output contract
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: SUPPORTED for all 13 fields of the new proposal row bda9eea2e93d1fb35f7ee83500a79145a86883bdaa89c912c833837739cf56be.
  Confidence is unasserted. This supplies one primary scientific decision only; no
  release, enrollment or source-occurrence approval is added.
summary: The new row preserves the agreed 9H representation, exact scoped predicate,
  chemical comment, seven annotations, manual method, date and source provenance.
  Its only difference from the original full proposal is the empty optional confidence
  field. I support this successor without interpreting a method-category default as
  a numerical correctness assertion. My earlier qualified pass on the original native
  grade and the independent skeptical hold are retained with distinct hashes. This
  review neither rewrites those judgments nor changes the original December WITHHOLD
  disposition.
source:
  git_revision: cc0a69bad16396ed5ad57b0c5be3cf687e320237
  state: git_commit
  inputs:
  - path: reports/xanthine_unscored_1921/xanthine-no-confidence.json
    sha256: 8897c3d70eb7add134db6998e52ce6130c47ebf84a410afb7884081539f94ce5
    role: complete successor proposal
  - path: reports/xanthine_unscored_1921/xanthine-no-confidence.tsv
    sha256: 983a023edd0665440405ae4c7eccda712ac98f2341f06dc0987ee418223796ae
    role: physical complete successor row
  - path: reports/xanthine_unscored_1921/replay-receipt.json
    sha256: 7f4f929b210769d11954364e4ac81d8eb1861f0b3e00aa0c3a6de48ef97fe4d1
    role: physical preparation and persisted-output checks
  - path: data/ingredients/mapped/Xanthine.yaml
    sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
    role: unchanged maintained owner
  - path: reports/xanthine_primary_1903/inspection.json
    sha256: a4f8914d298559b328c93ad6359d8c6c8e43d4cac87e58c7beb09c24330a98d9
    role: authenticated archive and primary chemical evidence
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: mapping and annotation authority
  - path: docs/INGREDIENT_SCOPE_PROFILE.md
    sha256: 82729da420d79ceb2a1313580089866a6ed6ff06dd70f317ac61fce17433c642
    role: explicit ingredient representation scope
  - path: reviews/structured/20261209T191653Z-xanthine-full-row-primary/review.yaml
    sha256: 11d7a671c57b073c6619786d9fe9b7ea41b2289e844d5d10f8119d45282cc07b
    role: preserved original primary judgment
scope:
  description: Complete new 13-field Xanthine candidate and its unchanged maintained
    chemical owner
  selection: Exact proposed_row in reports/xanthine_unscored_1921/xanthine-no-confidence.json
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - xanthine-unscored-full-row
  exclusions:
  - target: Historical candidate and original reviewer dispositions
    reason: Preserved as history; this is a new assertion with a different complete-row
      digest.
  - target: Production release, enrollment, source binding, organism and recipe claims
    reason: The requested work is a distinct scientific proposal and primary review
      only.
targets:
- target_id: xanthine-unscored-full-row
  kind: snapshot_row
  path: reports/xanthine_unscored_1921/xanthine-no-confidence.json
  label: MIM:0002647 exact scoped 9H representation with confidence unasserted
  selector: proposed_row; MIM:0002647 skos:exactMatch CHEBI:17712; all 13 fields
  semantic_digest:
    algorithm: sha256
    sha256: bda9eea2e93d1fb35f7ee83500a79145a86883bdaa89c912c833837739cf56be
    description: Sorted-key compact UTF-8 JSON of all 13 fields with ensure_ascii=False
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Xanthine.yaml
    role: Maintained chemical identity, method, aliases and provenance
checks:
- check_id: real-physical-successor
  name: One real archived input through the existing proposal contract and physical
    row validation
  status: passed
  required: true
  target_ids:
  - xanthine-unscored-full-row
  command: PYTHONPATH=src python scripts/adhoc/prepare_xanthine_unscored_1921.py --generated
    ../claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated/candidate.sssom.tsv
    --archive ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz
    --skeptic-revision 3295f1939431f8642576dc046d8b9c769040e9b7 --skeptic-review reviews/structured/20261209T193007Z-skeptical-xanthine-full-row/review.yaml
    --output-dir reports/xanthine_unscored_1921
  exit_code: 0
  evidence_ids:
  - proposal
  - canary
  - contract
  - originals
  summary: The existing prepare routine reproduced the original JSON and TSV from
    the actual archived generation and release. Both original review bundles and their
    historical source inputs verified. The new physical TSV reopened as exactly one
    13-field row. Only confidence changed from the original proposal; comment and
    confidence are the explicit delta from the original generation. Output hashes
    and the unchanged original proposal were rechecked.
- check_id: native-input-inspection
  name: Native target and owner byte inspection
  status: passed
  required: true
  target_ids:
  - xanthine-unscored-full-row
  command: python scripts/record_review.py inspect --targets .temp/xanthine-primary-1903/unscored-targets.yaml
    with the source inputs above
  exit_code: 0
  evidence_ids:
  - proposal
  - owner
  summary: New target, physical TSV, receipt, unchanged owner and scientific context
    were hashed at the exact committed source.
- check_id: owner-schema
  name: Strict validation of the unchanged owner
  status: passed
  required: true
  target_ids:
  - xanthine-unscored-full-row
  command: python scripts/validate_strict.py data/ingredients/mapped/Xanthine.yaml
    --out .temp/xanthine-primary-1903/unscored-owner-strict.tsv
  exit_code: 0
  evidence_ids:
  - owner
  summary: One file scanned, zero errors.
- check_id: full-row-reading
  name: Read the physical successor, primary ontology evidence and confidence-slot
    definition
  status: passed
  required: true
  target_ids:
  - xanthine-unscored-full-row
  evidence_ids:
  - proposal
  - chebi-9h
  - chebi-7h
  - chebi-parent
  - semantics
  - confidence-slot
  - original-chemistry
  summary: Every row field is assessed below; the only newly removed assertion is
    the numeric score.
evidence:
- evidence_id: proposal
  kind: record_content
  reference: reports/xanthine_unscored_1921/xanthine-no-confidence.json
  snapshot_sha256: 8897c3d70eb7add134db6998e52ce6130c47ebf84a410afb7884081539f94ce5
  locator: proposed_row, previous_proposal and previous_full_row_reviews
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Complete new assertion with empty confidence; exact predecessor and both
    original judgments are preserved as separate references.
- evidence_id: canary
  kind: validation
  reference: reports/xanthine_unscored_1921/replay-receipt.json
  snapshot_sha256: 7f4f929b210769d11954364e4ac81d8eb1861f0b3e00aa0c3a6de48ef97fe4d1
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Authentic input and persisted output checks passed. No enrollment or release
    decisions were made; the two-review activation gate was not executed.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Xanthine.yaml
  snapshot_sha256: b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Same complete owner as the original reviews; explicit manual 9H representation,
    generic-name limits, chemistry and historical source credits remain unchanged.
- evidence_id: chebi-9h
  kind: database
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/17712/
  snapshot_sha256: 2aa1bf444738308831318e577ae7e6a0fed981702348d6ccc35ae3eb06f44e60
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Retained primary capture identifies neutral 9H-xanthine, its six row names,
    CAS annotation and generic parent.
- evidence_id: chebi-7h
  kind: database
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/48517/
  snapshot_sha256: b6c12c0f7b903706701f57b7291e6dd4fc3e7f886127d77ee8092729f45e0cc5
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: The distinct 7H tautomer shares CAS 69-89-6, the Xanthine name and Standard
    InChI; these are not unique supplied-tautomer evidence.
- evidence_id: chebi-parent
  kind: database
  reference: https://www.ebi.ac.uk/chebi/backend/api/public/compound/15318/
  snapshot_sha256: ebfd4d3083325632f86320f5e553629153c6a7214211f036981e897ebf6ec537
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Generic xanthine is the parent of both positional tautomers and has no
    default structure.
- evidence_id: original-chemistry
  kind: validation
  reference: reports/xanthine_primary_1903/inspection.json
  snapshot_sha256: a4f8914d298559b328c93ad6359d8c6c8e43d4cac87e58c7beb09c24330a98d9
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Source hashes, primary chemical comparisons, complete alias list, original
    archive and b02 KG package verification are unchanged and remain applicable to
    the 12 retained fields.
- evidence_id: semantics
  kind: authority
  reference: MAPPING_SEMANTICS.md and docs/INGREDIENT_SCOPE_PROFILE.md at cc0a69bad
  locator: Scoped exactMatch, own-identifier Rule D, upper-case CAS display annotation
    and Xanthine example
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Explicit MIM representation identity and shared display annotations are
    distinct from globally unique chemical or source-occurrence identity.
- evidence_id: confidence-slot
  kind: authority
  reference: https://mapping-commons.github.io/sssom/1.0/confidence/
  locator: Slot definition and LinkML source read directly in this review
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: The optional field denotes confidence or probability that a match is correct.
    It does not require empirical calibration. Leaving it empty makes no numerical
    correctness claim.
- evidence_id: originals
  kind: prior_review
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1921 and https://github.com/CultureBotAI/MediaIngredientMech/pull/1923
  locator: Original primary at 9af10f85b and original skeptic at 3295f193; exact paths
    and both bundle hashes embedded in the new proposal
  accessed_at: '2026-12-09T19:34:35Z'
  support: context_only
  summary: The original primary accepted 0.9 only as a native method-category grade.
    The independent skeptic withheld the same complete row because the exported slot
    lacked a defensible numerical correctness-confidence interpretation. Its issue
    1922 permits a distinct candidate with the optional field unasserted. Both reports
    are retained; neither is silently rewritten as agreement.
- evidence_id: contract
  kind: authority
  reference: https://github.com/CultureBotAI/MediaIngredientMech/blob/1d20fd4448fc61f10b62c106cd1b0337804605d2/src/mediaingredientmech/primary_mapping_methods.py
  snapshot_sha256: 03a0e7442af33dae37d627ff125b6b4fe6c45de112c4587cc4cc1124eeb00937
  locator: UNSCORED_COMMENT_SCOPE, prospective_edit_fields_from_generation and complete-row
    checks
  accessed_at: '2026-12-09T19:34:35Z'
  support: supports
  summary: Existing v3 scope names the comment addition and confidence removal. This
    proposal uses its exact scope and field list without changing an active index
    or invoking the two-review enrollment gate.
assessments:
- assessment_id: complete-chemical-identity
  area: identity
  topic: subject_id, subject_label, predicate_id, object_id, object_label and object_source
  outcome: supported
  target_ids:
  - xanthine-unscored-full-row
  evidence_ids:
  - proposal
  - owner
  - chebi-9h
  - chebi-7h
  - chebi-parent
  - semantics
  summary: MIM:0002647 and Xanthine identify the unchanged owner. CHEBI:17712 and
    9H-xanthine correctly name its intentionally retained neutral representation in
    ChEBI. The scoped own-identifier exactMatch is supported. It does not merge the
    7H tautomer or generic CHEBI:15318 parent, identify a salt or hydrate, or prove
    the physical form supplied by an unqualified source occurrence.
- assessment_id: chemical-comment-and-aliases
  area: representation
  topic: Complete comment and all seven other tokens
  outcome: supported
  target_ids:
  - xanthine-unscored-full-row
  evidence_ids:
  - proposal
  - owner
  - chebi-9h
  - chebi-7h
  - chebi-parent
  - original-chemistry
  - semantics
  summary: 'The unchanged comment accurately states the selected representation, shared
    CAS/name, generic parent and absence of supplied-tautomer proof. All six chemical
    names remain source-attested annotations: 2,6-dihydroxypurine; 2,6-dioxo-1,2,3,6-tetrahydropurine;
    3,9-dihydro-1H-purine-2,6-dione; 9H-purine-2,6-(1H,3H)-dione; Xan; purine-2(3H),6(1H)-dione.
    The IUPAC 3,9 name has historical exact-synonym support; related names are not
    upgraded to unique tautomer evidence. CAS:69-89-6 remains the documented shared
    display annotation. The active other channel retains these limited annotation
    meanings.'
- assessment_id: source-method-and-date
  area: provenance
  topic: All source tokens, mapping_justification, mapping_date and validation_method
  outcome: supported
  target_ids:
  - xanthine-unscored-full-row
  evidence_ids:
  - proposal
  - owner
  - original-chemistry
  - originals
  - canary
  summary: ManualMappingCuration truthfully describes the disclosed nonlexical agent
    scope judgment without claiming human approval. The four MIM source tokens retain
    PubChem acquisition history, the older chemical-scope report, issue 1258 and the
    stable_id_adoption actor. The two KG tokens retain the physically authenticated
    b02 package and native ChEBI enrichment. Those are dependent provenance, not six
    independent scientific witnesses. The 2026-11-10 date is administrative owner
    history. Empty validation_method carries no renewed stamp. Every field is unchanged
    from the inspected predecessor, while the complete new row and physical artifact
    have distinct verified hashes.
- assessment_id: unasserted-confidence
  area: evidence
  topic: Empty optional confidence and preserved disagreement
  outcome: supported
  target_ids:
  - xanthine-unscored-full-row
  evidence_ids:
  - proposal
  - confidence-slot
  - originals
  - contract
  - canary
  summary: I support leaving confidence unasserted. This is neither a zero score nor
    a replacement numerical estimate. The original deterministic grade explains how
    0.9 was emitted, but the new assertion needs no claim that this value quantifies
    correctness. Omitting it avoids the disputed interpretation while retaining the
    supported chemistry and evidence. I do not require empirical calibration of all
    future estimates or conclude that 0.9 was numerically false. The original primary
    and skeptical judgments remain explicit historical records.
findings: []
actions: []
limitations:
- Primary self-review of a separately prepared successor; an independent skeptical
  review of these exact new bytes is still required.
- The original proposal and issue 1922 remain historical records. This review does
  not close the issue, retire its original finding or change its target's WITHHOLD
  disposition.
- Shared CAS, conventional names and Standard InChI do not establish a unique physical
  tautomer or resolve source occurrences outside the explicit MIM scope.
- ChEBI evidence and original archive captures are reused with their exact verified
  hashes; no new claim of CAS registry uniqueness or newly acquired physical material
  evidence is made.
- The first preparation canary used a release-set reader on the header-plus-row proposal
  TSV and failed its expected metadata requirement. That attempt is retained privately.
  The corrected same-input canary uses the established proposal-row parsing contract
  and passed after reopening every output.
- This proposal names the existing v3 scope but does not install v3 code, modify active
  enrollment, execute a two-review activation gate, or change production release files.
related_reviews:
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T191653Z-xanthine-full-row-primary
  relationship: Original different-row primary judgment preserved without rewriting
    or retroactive agreement
- repository: CultureBotAI/MediaIngredientMech
  review_id: 20261209T193007Z-skeptical-xanthine-full-row
  relationship: Original different-row skeptical hold motivates the separate unscored
    candidate; its finding remains attached to its original target
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1922
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1916
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1921
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1923
tags:
- xanthine
- full-row
- primary-review
- unasserted-confidence
- historical-successor
```
