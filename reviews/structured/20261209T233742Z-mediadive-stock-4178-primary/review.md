# Identity of the stock cited by MediaDive solution 4178

- Review: 20261209T233742Z-mediadive-stock-4178-primary
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T23:26:00Z
- Finished UTC: 2026-12-09T23:37:42Z
- Reviewer: Codex primary assessor, with a GPT-6 Rosalind xhigh advisory on M5 (self_review)
- Completion: completed
- Verdict: pass_with_limitations
- Scientific review: true

## Summary

The active MIM stock cites the exact provider record. Both original provider views and both KG position ledgers agree. Other source records with the same name require separate evidence.

## Scope And Provenance

Whole-stock identifier for the numeric MediaDive 4178 reference in the frozen KG source.

Selection: All 21 distinct source coordinates in 21 distinct parents.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 9fc69b60765625d756cf90be8e7c7f19b2fea9ff.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| stock-4178 | data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml # The registered complete stock and the explicit component_assertion.evidence citation to provider solution 4178. | maintained | MIM:0002523 |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Read the original citation and its registered owner | passed | True | stock-4178 | The September curation and frozen stock both cite the provider PDF under the complete structured material assertion. Exactly one active candidate owns this provider citation. |
| Reproduce one source position and then the full cohort | passed | True | stock-4178 | The original and embedded references match at 21 distinct coordinates. The original and v6 ledgers retain each numeric child and source-row hash. The complete receipt reproduced byte for byte. |
| Compare the other source IDs and the two mapping decisions | passed | True | stock-4178 | Four other definitions have the same name. The nearest alternate 595 differs on a recorded material attribute. The companion retains one local exact mapping and one withheld non-exact external assertion. |

## Scientific And Domain Assessments

### Source-qualified whole-stock identity at every verified numeric 4178 occurrence

identity: supported. Targets: stock-4178.

Use MIM:0002523 as the permanent stock for the enumerated MediaDive 4178 references when the build records each binding. Preserve the source identifier. No relationship to a homonym is established.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| original | https://mediadive.dsmz.de/download/solution/4178/pdf; Frozen provider solutions.json, numeric child ID and all typed references. Digest refers to the bulk export. | supports | The provider maintains distinct IDs for five records with the same name. All selected positions specify the numeric child 4178. |
| owner | data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml; Frozen owner at 783620bbf, mim_id, ingredient_type and component_assertion.evidence. | supports | The complete stock cites the exact 4178 provider URL as RECIPE_SOURCE. The September curation already contains the declaration. |
| paired | https://github.com/CultureBotAI/MediaIngredientMech/pull/1875; Paired owner archive. Registry row and embedded mapping-dispositions.tsv rows 2826 and 2827. | supports | MIM:0002523 is active and eligible. Row 2826 remains withheld for NCIT:C896. Row 2827 remains supported for the local KG stock. |
| inventory | reports/nested_provider_pdf_20261209/full/owner-candidates.tsv; Source 4178 in the complete 1,960-source inventory. | supports | All 9,980 owners were examined. The whole-stock citation selects a single active MIM owner. |
| v6 | https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2138; v6 mediadive_nested_solution_identity.tsv at the 21 original positions. | supports | Each audited position retains the native child and original source row. These 21 positions still await graph admission. |
| receipt | https://github.com/CultureBotAI/MediaIngredientMech/pull/1979; Original commit ec393267cef930967e707d81b0b9c9bf11498bd6, reports/stock_4178_source_identity/complete.json. | supports | The one-position canary and complete physical rerun agree with the saved receipts. The complete run binds all 21 distinct coordinates, and excludes 595. |
| answer | reports/stock_4178_primary_20261209/rosalind.md; Single M5 gpt-rosalind-astra xhigh run, identity-only evidence. | supports | Rosalind supports 4178 alone, preserves both existing SSSOM decisions and finds no new build admission in this evidence. |

## Limits And Additional Notes

- The local exact mapping at position 2827 does not independently establish a MediaDive occurrence. The NCIT close match at position 2826 stays withheld.
- No new identifiers, SSSOM dispositions, graph edges, or release approvals are issued by this assessment.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T233742Z-mediadive-stock-4178-primary
repository: CultureBotAI/MediaIngredientMech
kind: record
title: Identity of the stock cited by MediaDive solution 4178
started_at: '2026-12-09T23:26:00Z'
finished_at: '2026-12-09T23:37:42Z'
reviewer:
  identity: Codex primary assessor, with a GPT-6 Rosalind xhigh advisory on M5
  kind: agent
  independence: self_review
  independence_basis: I corrected the inventory source reader and reviewed the original
    record, release partitions and audit evidence. A separate M5 Rosalind run assessed
    the typed identifiers from the supplied hash-verified receipt and inventory. The
    numerical receipt is shared evidence with the independent reviewer.
skill: lbnl-mech-record-review
completion: completed
verdict: pass_with_limitations
scientific_review: true
native_verdict: The complete stock described by numeric MediaDive solution 4178 has
  the permanent identifier MIM:0002523 at all 21 verified nested references.
summary: The active MIM stock cites the exact provider record. Both original provider
  views and both KG position ledgers agree. Other source records with the same name
  require separate evidence.
source:
  state: git_commit
  git_revision: 9fc69b60765625d756cf90be8e7c7f19b2fea9ff
  inputs:
  - path: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
    sha256: f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62
    role: target
  - path: reports/nested_provider_pdf_20261209/full/owner-candidates.tsv
    sha256: 347b03eddd486c3fa35f3ea5163cad03336f2f528b113f10908c10aeca80e573
    role: context
  - path: reports/stock_4178_primary_20261209/rosalind.md
    sha256: 7ff39e9aa85e22458aa064cf247d12fc214877cf42530e0fa2cc79bc366584bf
    role: context
  - path: reports/stock_4178_primary_20261209/run.json
    sha256: 0a038ddb2c39ca97e552f8b9faa79330268499c4dfef1307348b037c76af57ca
    role: context
scope:
  description: Whole-stock identifier for the numeric MediaDive 4178 reference in
    the frozen KG source.
  selection: All 21 distinct source coordinates in 21 distinct parents.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - stock-4178
  exclusions:
  - target: MediaDive 595, 2243, 2996 and 3527
    reason: Their source identifiers differ and the MIM declaration selects 4178.
  - target: External chemistry, component identity and graph admission
    reason: These have separate scopes and evidence requirements.
targets:
- target_id: stock-4178
  kind: maintained
  path: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
  label: MIM:0002523
  selector: The registered complete stock and the explicit component_assertion.evidence
    citation to provider solution 4178.
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
    role: Permanent stock record
checks:
- check_id: source
  name: Read the original citation and its registered owner
  required: true
  status: passed
  target_ids:
  - stock-4178
  evidence_ids:
  - original
  - owner
  - paired
  - inventory
  summary: The September curation and frozen stock both cite the provider PDF under
    the complete structured material assertion. Exactly one active candidate owns
    this provider citation.
- check_id: cohort
  name: Reproduce one source position and then the full cohort
  required: true
  status: passed
  target_ids:
  - stock-4178
  evidence_ids:
  - original
  - v6
  - receipt
  summary: The original and embedded references match at 21 distinct coordinates.
    The original and v6 ledgers retain each numeric child and source-row hash. The
    complete receipt reproduced byte for byte.
- check_id: scope
  name: Compare the other source IDs and the two mapping decisions
  required: true
  status: passed
  target_ids:
  - stock-4178
  evidence_ids:
  - original
  - paired
  - answer
  summary: Four other definitions have the same name. The nearest alternate 595 differs
    on a recorded material attribute. The companion retains one local exact mapping
    and one withheld non-exact external assertion.
evidence:
- evidence_id: original
  kind: primary_source
  reference: https://mediadive.dsmz.de/download/solution/4178/pdf
  locator: Frozen provider solutions.json, numeric child ID and all typed references.
    Digest refers to the bulk export.
  snapshot_sha256: 5b136571fa52fb2a698069d6ce7117717bb6eb4c572fa3b9a6af167e7d054e63
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: The provider maintains distinct IDs for five records with the same name.
    All selected positions specify the numeric child 4178.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml
  locator: Frozen owner at 783620bbf, mim_id, ingredient_type and component_assertion.evidence.
  snapshot_sha256: f027dd33ff5f061453b3bd0557d456a32a239eb11c23aba4732c66684e8ccc62
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: The complete stock cites the exact 4178 provider URL as RECIPE_SOURCE.
    The September curation already contains the declaration.
- evidence_id: paired
  kind: database
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1875
  locator: Paired owner archive. Registry row and embedded mapping-dispositions.tsv
    rows 2826 and 2827.
  snapshot_sha256: a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: MIM:0002523 is active and eligible. Row 2826 remains withheld for NCIT:C896.
    Row 2827 remains supported for the local KG stock.
- evidence_id: inventory
  kind: validation
  reference: reports/nested_provider_pdf_20261209/full/owner-candidates.tsv
  locator: Source 4178 in the complete 1,960-source inventory.
  snapshot_sha256: 347b03eddd486c3fa35f3ea5163cad03336f2f528b113f10908c10aeca80e573
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: All 9,980 owners were examined. The whole-stock citation selects a single
    active MIM owner.
- evidence_id: v6
  kind: validation
  reference: https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2138
  locator: v6 mediadive_nested_solution_identity.tsv at the 21 original positions.
  snapshot_sha256: 1d876a4398c531a08a0bcc28422c13efbcf8096cd787da4dcb7ae417da71ed5b
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: Each audited position retains the native child and original source row.
    These 21 positions still await graph admission.
- evidence_id: receipt
  kind: validation
  reference: https://github.com/CultureBotAI/MediaIngredientMech/pull/1979
  locator: Original commit ec393267cef930967e707d81b0b9c9bf11498bd6, reports/stock_4178_source_identity/complete.json.
  snapshot_sha256: 1855a99c00bbc394510617943bb6ad8e8633f356b9e838c58a20cbd322cd233b
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: The one-position canary and complete physical rerun agree with the saved
    receipts. The complete run binds all 21 distinct coordinates, and excludes 595.
- evidence_id: answer
  kind: prior_review
  reference: reports/stock_4178_primary_20261209/rosalind.md
  locator: Single M5 gpt-rosalind-astra xhigh run, identity-only evidence.
  snapshot_sha256: 7ff39e9aa85e22458aa064cf247d12fc214877cf42530e0fa2cc79bc366584bf
  accessed_at: '2026-12-09T23:37:42Z'
  support: supports
  summary: Rosalind supports 4178 alone, preserves both existing SSSOM decisions and
    finds no new build admission in this evidence.
assessments:
- assessment_id: source-material
  area: identity
  topic: Source-qualified whole-stock identity at every verified numeric 4178 occurrence
  outcome: supported
  target_ids:
  - stock-4178
  evidence_ids:
  - original
  - owner
  - paired
  - inventory
  - v6
  - receipt
  - answer
  summary: Use MIM:0002523 as the permanent stock for the enumerated MediaDive 4178
    references when the build records each binding. Preserve the source identifier.
    No relationship to a homonym is established.
findings: []
actions: []
limitations:
- The local exact mapping at position 2827 does not independently establish a MediaDive
  occurrence. The NCIT close match at position 2826 stays withheld.
- No new identifiers, SSSOM dispositions, graph edges, or release approvals are issued
  by this assessment.
links:
- https://github.com/CultureBotAI/MediaIngredientMech/pull/532
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1976
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1979
```
