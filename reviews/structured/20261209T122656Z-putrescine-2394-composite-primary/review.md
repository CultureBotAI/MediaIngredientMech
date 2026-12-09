# Primary review of the proposed putrescine dihydrochloride assertion at position 2394

- Review: 20261209T122656Z-putrescine-2394-composite-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T12:18:00Z
- Finished UTC: 2026-12-09T12:26:56Z
- Reviewer: Codex, primary reviewer of the putrescine composite replacement (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The two hydrochloride equivalents, full structure identifiers and source labels support the exact ChEBI salt. Composite matching describes the cross-reference and chemical-structure evidence. The revised row omits the unmeasured confidence. The uppercase CAS token is supported as a searchable procurement name for this salt. The adjacent standalone CAS assertion, local mapping and any graph admission require separate decisions.

## Scope And Provenance

All 13 fields of the one proposed standalone ontology assertion, including the effect of indexing its three other tokens.

Selection: Exact December source position 2394, active owner MIM:0002144 and the full replacement row digest in the target.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base e1df92da679d668a9b8ba43bc3bc170cfeaa191f.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| putrescine-2394 | reports/successor_sssom_20261208/row-2394-proposal.json # proposed_row; source position 2394 in the 9620-row December trial | snapshot_row | Proposed MIM:0002144 exact CHEBI:201718 salt assertion with all 13 fields |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare salt and free-base structures | passed | True | putrescine-2394 | The native record, selected ChEBI salt and PubChem CID agree on the disconnected salt structure. The free base has a different InChIKey. |
| Review all fields and both adjacent holds | passed | True | putrescine-2394 | The proposal reproduces the native subject and target labels, exact predicate, source lineage, original mapping date and all three other tokens. Only the historical method and confidence change. The current original decision ledger still withholds 2394, 2395 and 2396. |
| Validate the complete 9,620-row trial and inspect the conditional consumer | passed | True | putrescine-2394 | The strict native validator checked all six selected namespaces and returned zero rejections. SSSOM JsonSchema validation exited zero with the repository’s extension warnings. The KG-Microbe emitter physically wrote six lookup rows. |

## Scientific And Domain Assessments

### Exact salt and scoped ingredient labels

identity: supported. Targets: putrescine-2394.

Both hydrochlorides are present in ChEBI and PubChem. The native alias Putrescine 2 HCl identifies the salt. The systematic alias has an exact ChEBI synonym and matches PubChem. Bare putrescine belongs to the free base and is excluded.

### Method, date, confidence and source attribution

provenance: supported. Targets: putrescine-2394.

The historical sources describe how the owner was grounded, including a PubChem cross-reference and an automated proposal. The original date is retained as the mapping date. The structured review has its own date. CompositeMatching and the empty optional confidence avoid attributing a manual-only method or a calibrated probability.

### Procurement name and KG-Microbe interpretation

representation: supported. Targets: putrescine-2394.

CAS:333-93-7 is supported as a lexical search term on the salt. Its conditional KGM output uses a kgm.name subject and a close-match predicate. Neither the standalone cas:333-93-7 row nor a new KG source-to-owner link follows from this assessment.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| owner | data/ingredients/mapped/Putrescine_Dihydrochloride.yaml; identifier, synonyms, chemical_properties and curation_history | supports | The record names two hydrochlorides, stores CID 9532 and the salt InChI, retains the local two-HCl name, and rejects bare putrescine as a resolving label. |
| chebi | https://www.ebi.ac.uk/chebi/CHEBI:201718; Original KG-Microbe chebi.json nodes CHEBI_201718 and CHEBI_17148 | supports | The salt node is two-star. Its formula is C4H12N2.2HCl and its InChIKey is XXWCODXIQWIHQN-UHFFFAOYSA-N. The systematic name appears explicitly as an exact synonym. The separate free-base node has another InChIKey. |
| pubchem | https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/9532/property/MolecularFormula,InChI,InChIKey,IUPACName/JSON; PropertyTable.Properties[0], CID 9532 | supports | The PubChem entry provides the same full InChI and key, summed formula C4H14Cl2N2 and the systematic name butane-1,4-diamine;dihydrochloride. |
| supplier | https://www.sigmaaldrich.com/deepweb/assets/sigmaaldrich/product/documents/240/110/p7505pis.pdf; P7505 Product Description, page 1 | supports | The product sheet identifies putrescine dihydrochloride by CAS 333-93-7 and the diamine with two HCl equivalents. The sheet was read online. |
| payload | reports/successor_sssom_20261208/row-2394-proposal.json; proposed_row and source digests | supports | The reproducible proposal contains every field of the replacement, the complete trial hash, the prior generated-row hash and the two adjacent withheld positions. |
| generation | tests/fixtures/claw_stable_sssom/files/scripts/build_mim_ingredient_sssom.py.txt; _row_from_yaml, quality-based method and confidence assignments | supports | For a SYNONYM_MATCH owner this generator assigns manual curation and 0.99 by grade. The owner records a database cross-reference and structural review, with no independent row-specific numerical confidence. |
| selection | reports/successor_sssom_20261208/mapping-review.json; decisions at source positions 2394 through 2396 | supports | The current decisions apply to the original separately hashed assertions. The historical salt ontology projection did not acquire approval by being generated. |
| policy | MAPPING_SEMANTICS.md; Procurement detail and uppercase CAS in other | supports | The specification permits the registry number as a searchable procurement label. A typed CAS mapping requires its own assertion and evidence. |
| native-check | .temp/putrescine-replacement/rejects.tsv; qc-release-sssom with the six selected KG-Microbe node tables; SHA-256 of the resulting header-only rejection TSV | supports | The complete revised trial passed the pinned validator; release-list decisions were preserved. |
| kgm | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/8dc545d9260695e9270b419e98d13f53de3de597/docs/reviews/evidence/mim-2394/composite.tsv; Native KGM accumulator and row-emitter output for the exact revised payload in isolation | supports | The CAS text yields kgm.name:cas333-93-7 with skos:closeMatch to CHEBI:201718. Five lexical rows and one MIM xref were emitted, with zero typed CAS xrefs. |

## Limits And Additional Notes

- Scientific support is scoped to this single proposed row. The revised bytes are awaiting native generation and a current release decision.
- The supplier sheet was read through its public web viewer. The PubChem API response is retained locally. The ChEBI term is two-star.
- The KG-Microbe canary exercised name and xref emission in isolation. It did not run a complete production refresh or establish a source occurrence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T122656Z-putrescine-2394-composite-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Primary review of the proposed putrescine dihydrochloride assertion at position
  2394
started_at: '2026-12-09T12:18:00Z'
finished_at: '2026-12-09T12:26:56Z'
reviewer:
  identity: Codex, primary reviewer of the putrescine composite replacement
  kind: agent
  independence: self_review
  independence_basis: I constructed the revised assertion and examined the original
    owner, ontology, PubChem response, supplier sheet, source dispositions and consumer
    output.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: Support the standalone SSSOM content of proposed row 196848688d7a16bcf53dbfccbf45d39e55769891639f1628a2908096ad136a84.
  The existing release decision remains WITHHOLD on its original payload.
summary: The two hydrochloride equivalents, full structure identifiers and source
  labels support the exact ChEBI salt. Composite matching describes the cross-reference
  and chemical-structure evidence. The revised row omits the unmeasured confidence.
  The uppercase CAS token is supported as a searchable procurement name for this salt.
  The adjacent standalone CAS assertion, local mapping and any graph admission require
  separate decisions.
source:
  git_revision: e1df92da679d668a9b8ba43bc3bc170cfeaa191f
  state: working_tree
  inputs:
  - path: MAPPING_SEMANTICS.md
    sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
    role: context
  - path: data/ingredients/mapped/Putrescine_Dihydrochloride.yaml
    sha256: 698efcb6ac9b0acab8390394b09a5f7d668ef85f575356561d104270a038c5b4
    role: context
  - path: mappings/ingredient_mappings.sssom.tsv
    sha256: 915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e
    role: context
  - path: reports/successor_sssom_20261208/mapping-review.json
    sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
    role: context
  - path: reports/successor_sssom_20261208/row-2394-proposal.json
    sha256: 500b8916080eb4d9fd1390d3fa4eb67102f12f4eb035e76e32cf13911ec01c27
    role: target
  - path: scripts/adhoc/review_putrescine_sssom_1849.py
    sha256: 0c4f4b048b9d34f416b119048e6ab6143df45c990670cc16d1208a71ab1ada76
    role: context
  - path: tests/fixtures/claw_stable_sssom/files/scripts/build_mim_ingredient_sssom.py.txt
    sha256: 3bebf57b89592c4266b2fa6f8a8b558168d8534eafe8d3aedede130927607998
    role: context
scope:
  description: All 13 fields of the one proposed standalone ontology assertion, including
    the effect of indexing its three other tokens.
  selection: Exact December source position 2394, active owner MIM:0002144 and the
    full replacement row digest in the target.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - putrescine-2394
  exclusions:
  - target: Registry and KG-local rows 2395 and 2396
    reason: Current whole-row decisions are withheld. Neither adjacent payload is
      part of this proposal.
  - target: KG-Microbe production graph and original provider occurrences
    reason: The conditional consumer readback demonstrates output semantics. It grants
      no source-ingredient binding or production graph approval.
targets:
- target_id: putrescine-2394
  kind: snapshot_row
  path: reports/successor_sssom_20261208/row-2394-proposal.json
  selector: proposed_row; source position 2394 in the 9620-row December trial
  label: Proposed MIM:0002144 exact CHEBI:201718 salt assertion with all 13 fields
  semantic_digest:
    algorithm: sha256
    description: Compact UTF-8 JSON with sorted keys and no ASCII escaping over the
      complete proposed_row object
    sha256: 196848688d7a16bcf53dbfccbf45d39e55769891639f1628a2908096ad136a84
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Putrescine_Dihydrochloride.yaml
    role: Maintained registered ingredient owner and source evidence
checks:
- check_id: material
  name: Compare salt and free-base structures
  status: passed
  required: true
  target_ids:
  - putrescine-2394
  summary: The native record, selected ChEBI salt and PubChem CID agree on the disconnected
    salt structure. The free base has a different InChIKey.
  evidence_ids:
  - owner
  - chebi
  - pubchem
  - supplier
- check_id: whole-row
  name: Review all fields and both adjacent holds
  status: passed
  required: true
  target_ids:
  - putrescine-2394
  summary: The proposal reproduces the native subject and target labels, exact predicate,
    source lineage, original mapping date and all three other tokens. Only the historical
    method and confidence change. The current original decision ledger still withholds
    2394, 2395 and 2396.
  evidence_ids:
  - payload
  - generation
  - selection
  - policy
- check_id: replay
  name: Validate the complete 9,620-row trial and inspect the conditional consumer
  status: passed
  required: true
  target_ids:
  - putrescine-2394
  summary: The strict native validator checked all six selected namespaces and returned
    zero rejections. SSSOM JsonSchema validation exited zero with the repository’s
    extension warnings. The KG-Microbe emitter physically wrote six lookup rows.
  evidence_ids:
  - payload
  - native-check
  - kgm
evidence:
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Putrescine_Dihydrochloride.yaml
  locator: identifier, synonyms, chemical_properties and curation_history
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The record names two hydrochlorides, stores CID 9532 and the salt InChI,
    retains the local two-HCl name, and rejects bare putrescine as a resolving label.
  snapshot_sha256: 698efcb6ac9b0acab8390394b09a5f7d668ef85f575356561d104270a038c5b4
- evidence_id: chebi
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:201718
  locator: Original KG-Microbe chebi.json nodes CHEBI_201718 and CHEBI_17148
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The salt node is two-star. Its formula is C4H12N2.2HCl and its InChIKey
    is XXWCODXIQWIHQN-UHFFFAOYSA-N. The systematic name appears explicitly as an exact
    synonym. The separate free-base node has another InChIKey.
  snapshot_sha256: 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71
- evidence_id: pubchem
  kind: database
  reference: https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/9532/property/MolecularFormula,InChI,InChIKey,IUPACName/JSON
  locator: PropertyTable.Properties[0], CID 9532
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The PubChem entry provides the same full InChI and key, summed formula
    C4H14Cl2N2 and the systematic name butane-1,4-diamine;dihydrochloride.
  snapshot_sha256: a21742254276f4754f19c05097dc5f42412d43666e7f8fb9681383e79b668cff
- evidence_id: supplier
  kind: primary_source
  reference: https://www.sigmaaldrich.com/deepweb/assets/sigmaaldrich/product/documents/240/110/p7505pis.pdf
  locator: P7505 Product Description, page 1
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The product sheet identifies putrescine dihydrochloride by CAS 333-93-7
    and the diamine with two HCl equivalents. The sheet was read online.
- evidence_id: payload
  kind: record_content
  reference: reports/successor_sssom_20261208/row-2394-proposal.json
  locator: proposed_row and source digests
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The reproducible proposal contains every field of the replacement, the
    complete trial hash, the prior generated-row hash and the two adjacent withheld
    positions.
  snapshot_sha256: 500b8916080eb4d9fd1390d3fa4eb67102f12f4eb035e76e32cf13911ec01c27
- evidence_id: generation
  kind: record_content
  reference: tests/fixtures/claw_stable_sssom/files/scripts/build_mim_ingredient_sssom.py.txt
  locator: _row_from_yaml, quality-based method and confidence assignments
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: For a SYNONYM_MATCH owner this generator assigns manual curation and 0.99
    by grade. The owner records a database cross-reference and structural review,
    with no independent row-specific numerical confidence.
- evidence_id: selection
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: decisions at source positions 2394 through 2396
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The current decisions apply to the original separately hashed assertions.
    The historical salt ontology projection did not acquire approval by being generated.
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
- evidence_id: policy
  kind: record_content
  reference: MAPPING_SEMANTICS.md
  locator: Procurement detail and uppercase CAS in other
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The specification permits the registry number as a searchable procurement
    label. A typed CAS mapping requires its own assertion and evidence.
- evidence_id: native-check
  kind: validation
  reference: .temp/putrescine-replacement/rejects.tsv
  locator: qc-release-sssom with the six selected KG-Microbe node tables; SHA-256
    of the resulting header-only rejection TSV
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The complete revised trial passed the pinned validator; release-list decisions
    were preserved.
  snapshot_sha256: 9c90bc88155037b4188652195884425690a7252dc3878cab56d482e594ec25c3
- evidence_id: kgm
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/8dc545d9260695e9270b419e98d13f53de3de597/docs/reviews/evidence/mim-2394/composite.tsv
  locator: Native KGM accumulator and row-emitter output for the exact revised payload
    in isolation
  accessed_at: '2026-12-09T12:26:56Z'
  support: supports
  summary: The CAS text yields kgm.name:cas333-93-7 with skos:closeMatch to CHEBI:201718.
    Five lexical rows and one MIM xref were emitted, with zero typed CAS xrefs.
  snapshot_sha256: 6c7551d91c94b106803315742b5c12dae5ad4e248757292a0dfd0a33382685ed
assessments:
- assessment_id: structure
  area: identity
  topic: Exact salt and scoped ingredient labels
  outcome: supported
  target_ids:
  - putrescine-2394
  evidence_ids:
  - owner
  - chebi
  - pubchem
  - supplier
  summary: Both hydrochlorides are present in ChEBI and PubChem. The native alias
    Putrescine 2 HCl identifies the salt. The systematic alias has an exact ChEBI
    synonym and matches PubChem. Bare putrescine belongs to the free base and is excluded.
- assessment_id: metadata
  area: provenance
  topic: Method, date, confidence and source attribution
  outcome: supported
  target_ids:
  - putrescine-2394
  evidence_ids:
  - payload
  - generation
  - owner
  - selection
  summary: The historical sources describe how the owner was grounded, including a
    PubChem cross-reference and an automated proposal. The original date is retained
    as the mapping date. The structured review has its own date. CompositeMatching
    and the empty optional confidence avoid attributing a manual-only method or a
    calibrated probability.
- assessment_id: lexical
  area: representation
  topic: Procurement name and KG-Microbe interpretation
  outcome: supported
  target_ids:
  - putrescine-2394
  evidence_ids:
  - supplier
  - kgm
  - policy
  - selection
  summary: CAS:333-93-7 is supported as a lexical search term on the salt. Its conditional
    KGM output uses a kgm.name subject and a close-match predicate. Neither the standalone
    cas:333-93-7 row nor a new KG source-to-owner link follows from this assessment.
findings: []
actions: []
limitations:
- Scientific support is scoped to this single proposed row. The revised bytes are
  awaiting native generation and a current release decision.
- The supplier sheet was read through its public web viewer. The PubChem API response
  is retained locally. The ChEBI term is two-star.
- The KG-Microbe canary exercised name and xref emission in isolation. It did not
  run a complete production refresh or establish a source occurrence.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1849
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1744
- https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2050
```
