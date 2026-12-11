# Independent skeptical review of the exact putrescine dihydrochloride SSSOM proposal

- Review: 20261209T123320Z-putrescine-2394-independent-skeptic
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T12:24:00Z
- Finished UTC: 2026-12-09T12:33:20Z
- Reviewer: Codex independent reviewer, pytest_release task (independent)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The full structural key and both hydrochloride equivalents identify the salt. The two names describe that salt, and the uppercase registry token has documented lexical scope. The row correctly records composite evidence with an empty numerical confidence. This assessment covers one prospective assertion.

## Scope And Provenance

All 13 fields of the standalone salt assertion and the observed lexical meaning of its three aliases.

Selection: One complete proposed row at original December position 2394.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: working_tree at Git base 3c46c1e4c171c03928f1f7355e28f61935b629b7.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| putrescine-2394 | reports/successor_sssom_20261208/row-2394-proposal.json # proposed_row; source position 2394 in the 9620-row December trial | snapshot_row | Proposed MIM:0002144 exact CHEBI:201718 salt assertion with all 13 fields |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Compare salt and free-base authorities | passed | True | putrescine-2394 | I read both ChEBI graph nodes and checked their formulae and keys against the retained PubChem response and the maintained owner. |
| Inspect names, method, date and confidence | passed | True | putrescine-2394 | I examined all fields in the proposed row, including both names and the source metadata carried forward from the original mapping. |
| Verify lexical interpretation and formal disposition | passed | True | putrescine-2394 | I inspected the physical single-row consumer output and read the three disposition records in the current ledger. |

## Scientific And Domain Assessments

### Stoichiometry and the competing free base

identity: supported. Targets: putrescine-2394.

The same full InChIKey and equivalent formulae across independent chemical authorities identify the dihydrochloride. The exact predicate and both salt-specific names are supported.

### Evidence method and dates

provenance: supported. Targets: putrescine-2394.

CompositeMatching represents structural, cross-reference and name evidence. An empty confidence truthfully records the absence of a calibrated numerical score. The date and stable-ID adoption attribution preserve source history. The separate review timestamp records this judgment.

### Uppercase procurement token

representation: supported. Targets: putrescine-2394.

The documented lexical meaning is realized in the hypothetical emitter output. The scope permits the uppercase display token while preserving the independent decision on the separate registry assertion.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| chebi | https://www.ebi.ac.uk/chebi/CHEBI:201718; Original KG-Microbe chebi.json, nodes CHEBI_17148 and CHEBI_201718 | supports | The separate free base is C4H12N2, key KIDHWZJUCRJVML-UHFFFAOYSA-N. The salt is C4H12N2.2HCl, key XXWCODXIQWIHQN-UHFFFAOYSA-N. The systematic salt synonym has an exact-synonym annotation. |
| pubchem | https://pubchem.ncbi.nlm.nih.gov/compound/9532; Retained CID 9532 response, PropertyTable.Properties | supports | The molecular formula C4H14Cl2N2, the salt IUPAC name, the stoichiometry within the standard InChI, and the InChIKey agree with the selected ChEBI material. |
| owner | data/ingredients/mapped/Putrescine_Dihydrochloride.yaml; synonyms, chemical_properties and stable identifier history | supports | The owner explicitly preserves Putrescine 2 HCl and the systematic dihydrochloride synonym, rejects bare Putrescine as a resolving name, and records the original identifier adoption separately. |
| row | reports/successor_sssom_20261208/row-2394-proposal.json; proposed_row, position 2394 | supports | The row names the registered MIM and the ChEBI dihydrochloride. Its sources describe earlier identifier and curation steps. It declares CompositeMatching and leaves optional confidence empty. |
| policy | MAPPING_SEMANTICS.md; Procurement detail, uppercase CAS in other | supports | The uppercase procurement token in the other field is a searchable display string. |
| consumer | https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/8dc545d9260695e9270b419e98d13f53de3de597/docs/reviews/evidence/mim-2394/composite.tsv; Six physically emitted rows for the hypothetical revised canonical input | supports | The sole row whose printed subject label is CAS:333-93-7 is a close match from kgm.name:cas333-93-7. The one typed ingredient xref has MIM:0002144 as its subject. |
| ledger | reports/successor_sssom_20261208/mapping-review.json; Original positions 2394, 2395 and 2396 | supports | All three underlying source rows currently carry WITHHOLD and reference the same maintained owner. Their distinct row digests remain the scope of those decisions. |

## Limits And Additional Notes

- The current original position 2394 remains withheld until a native release procedure admits a specific revised assertion. Both adjacent row holds stand.
- The conditional KG-Microbe canary tests lookup behavior for the single salt row. This review makes no decision about a complete graph or any provider ingredient occurrence.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T123320Z-putrescine-2394-independent-skeptic
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Independent skeptical review of the exact putrescine dihydrochloride SSSOM
  proposal
started_at: '2026-12-09T12:24:00Z'
finished_at: '2026-12-09T12:33:20Z'
reviewer:
  identity: Codex independent reviewer, pytest_release task
  kind: agent
  independence: independent
  independence_basis: I did not construct the salt proposal, its reconstruction, the
    primary review or the KG-Microbe alias canary. I reviewed the immutable proposed
    row, the maintained owner, the original authority files and the conditional downstream
    output.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: I support the complete proposed position 2394 row with SHA-256 196848688d7a16bcf53dbfccbf45d39e55769891639f1628a2908096ad136a84
  for the standalone SSSOM assessment. Its original disposition remains WITHHOLD.
summary: The full structural key and both hydrochloride equivalents identify the salt.
  The two names describe that salt, and the uppercase registry token has documented
  lexical scope. The row correctly records composite evidence with an empty numerical
  confidence. This assessment covers one prospective assertion.
source:
  git_revision: 3c46c1e4c171c03928f1f7355e28f61935b629b7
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
scope:
  description: All 13 fields of the standalone salt assertion and the observed lexical
    meaning of its three aliases.
  selection: One complete proposed row at original December position 2394.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - putrescine-2394
  exclusions:
  - target: Original positions 2395 and 2396
    reason: The separately held registry and KG-local assertions have different row
      hashes.
  - target: Provider ingredient and release admission
    reason: A canonical mapping assessment does not identify any particular source
      occurrence or select a production release.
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
- check_id: distinct-structures
  name: Compare salt and free-base authorities
  status: passed
  required: true
  target_ids:
  - putrescine-2394
  summary: I read both ChEBI graph nodes and checked their formulae and keys against
    the retained PubChem response and the maintained owner.
  evidence_ids:
  - chebi
  - pubchem
  - owner
- check_id: whole-assertion
  name: Inspect names, method, date and confidence
  status: passed
  required: true
  target_ids:
  - putrescine-2394
  summary: I examined all fields in the proposed row, including both names and the
    source metadata carried forward from the original mapping.
  evidence_ids:
  - owner
  - row
  - policy
- check_id: downstream-and-holds
  name: Verify lexical interpretation and formal disposition
  status: passed
  required: true
  target_ids:
  - putrescine-2394
  summary: I inspected the physical single-row consumer output and read the three
    disposition records in the current ledger.
  evidence_ids:
  - consumer
  - policy
  - ledger
evidence:
- evidence_id: chebi
  kind: authority
  reference: https://www.ebi.ac.uk/chebi/CHEBI:201718
  locator: Original KG-Microbe chebi.json, nodes CHEBI_17148 and CHEBI_201718
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: The separate free base is C4H12N2, key KIDHWZJUCRJVML-UHFFFAOYSA-N. The
    salt is C4H12N2.2HCl, key XXWCODXIQWIHQN-UHFFFAOYSA-N. The systematic salt synonym
    has an exact-synonym annotation.
  snapshot_sha256: 31bf2d3483a4a497cc8addadb0881af6cdd24fcfd46365accf75096178286a71
- evidence_id: pubchem
  kind: database
  reference: https://pubchem.ncbi.nlm.nih.gov/compound/9532
  locator: Retained CID 9532 response, PropertyTable.Properties
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: The molecular formula C4H14Cl2N2, the salt IUPAC name, the stoichiometry
    within the standard InChI, and the InChIKey agree with the selected ChEBI material.
  snapshot_sha256: a21742254276f4754f19c05097dc5f42412d43666e7f8fb9681383e79b668cff
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Putrescine_Dihydrochloride.yaml
  locator: synonyms, chemical_properties and stable identifier history
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: The owner explicitly preserves Putrescine 2 HCl and the systematic dihydrochloride
    synonym, rejects bare Putrescine as a resolving name, and records the original
    identifier adoption separately.
  snapshot_sha256: 698efcb6ac9b0acab8390394b09a5f7d668ef85f575356561d104270a038c5b4
- evidence_id: row
  kind: record_content
  reference: reports/successor_sssom_20261208/row-2394-proposal.json
  locator: proposed_row, position 2394
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: The row names the registered MIM and the ChEBI dihydrochloride. Its sources
    describe earlier identifier and curation steps. It declares CompositeMatching
    and leaves optional confidence empty.
  snapshot_sha256: 500b8916080eb4d9fd1390d3fa4eb67102f12f4eb035e76e32cf13911ec01c27
- evidence_id: policy
  kind: record_content
  reference: MAPPING_SEMANTICS.md
  locator: Procurement detail, uppercase CAS in other
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: The uppercase procurement token in the other field is a searchable display
    string.
  snapshot_sha256: a65b37f42339e0469aa4f3b6e088a12d08aa30de573babff8f373ea4d5d16c58
- evidence_id: consumer
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/8dc545d9260695e9270b419e98d13f53de3de597/docs/reviews/evidence/mim-2394/composite.tsv
  locator: Six physically emitted rows for the hypothetical revised canonical input
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: The sole row whose printed subject label is CAS:333-93-7 is a close match
    from kgm.name:cas333-93-7. The one typed ingredient xref has MIM:0002144 as its
    subject.
  snapshot_sha256: 6c7551d91c94b106803315742b5c12dae5ad4e248757292a0dfd0a33382685ed
- evidence_id: ledger
  kind: prior_review
  reference: reports/successor_sssom_20261208/mapping-review.json
  locator: Original positions 2394, 2395 and 2396
  accessed_at: '2026-12-09T12:33:20Z'
  support: supports
  summary: All three underlying source rows currently carry WITHHOLD and reference
    the same maintained owner. Their distinct row digests remain the scope of those
    decisions.
  snapshot_sha256: 6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2
assessments:
- assessment_id: same-salt
  area: identity
  topic: Stoichiometry and the competing free base
  outcome: supported
  target_ids:
  - putrescine-2394
  summary: The same full InChIKey and equivalent formulae across independent chemical
    authorities identify the dihydrochloride. The exact predicate and both salt-specific
    names are supported.
  evidence_ids:
  - chebi
  - pubchem
  - owner
- assessment_id: historical-metadata
  area: provenance
  topic: Evidence method and dates
  outcome: supported
  target_ids:
  - putrescine-2394
  summary: CompositeMatching represents structural, cross-reference and name evidence.
    An empty confidence truthfully records the absence of a calibrated numerical score.
    The date and stable-ID adoption attribution preserve source history. The separate
    review timestamp records this judgment.
  evidence_ids:
  - row
  - owner
  - pubchem
  - chebi
- assessment_id: display
  area: representation
  topic: Uppercase procurement token
  outcome: supported
  target_ids:
  - putrescine-2394
  summary: The documented lexical meaning is realized in the hypothetical emitter
    output. The scope permits the uppercase display token while preserving the independent
    decision on the separate registry assertion.
  evidence_ids:
  - policy
  - consumer
  - ledger
findings: []
actions: []
limitations:
- The current original position 2394 remains withheld until a native release procedure
  admits a specific revised assertion. Both adjacent row holds stand.
- The conditional KG-Microbe canary tests lookup behavior for the single salt row.
  This review makes no decision about a complete graph or any provider ingredient
  occurrence.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1849
- https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2050
```
