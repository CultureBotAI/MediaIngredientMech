# Correction to the menadione primary review's generator citation and mapping date

- Review: 20261209T173734Z-menadione-primary-provenance
- Repository: CultureBotAI/MediaIngredientMech
- Started UTC: 2026-12-09T17:30:00Z
- Finished UTC: 2026-12-09T17:37:34Z
- Reviewer: Codex MIM release curator (self_review)
- Completion: completed
- Verdict: pass
- Scientific review: false

## Summary

The original M5 manifest identifies Claw's historical November generator. The November 10 mapping date records the permanent-ID adoption on the menadione owner.

## Scope And Provenance

Producer and mapping_date on the historical menadione projection.

Selection: Two provenance statements identified in issue 1893.
Coverage: full; 1 reviewed / 1 in the declared population.
Source: git_commit at Git base 7c1c9c29ed370cb7e263792b085873072094d4bb.
Working-tree hashes do not imply those bytes were committed.

| Target | Path / selector | Kind | Label |
| --- | --- | --- | --- |
| primary-method-and-date | reviews/structured/20261209T172534Z-menadione-1822-primary/review.yaml # evidence[method] and assessments[generated-neutral] | maintained | Method and date statements in the primary review |

## Validation

| Check | Status | Required | Targets | Result |
| --- | --- | --- | --- | --- |
| Read the original M5 generation manifest and the owner's dated history | passed | True | primary-method-and-date | The original manifest commits the producer revision and its exact script. The owner records stable-ID adoption at 07:11:48 UTC on November 10. |

## Scientific And Domain Assessments

### Interpret the archived row using its original producer

provenance: supported. Targets: primary-method-and-date.

Replace the December method citation with the pinned November producer. The date field describes the owner's stable-ID adoption. Execution time and scientific validation require their own evidence. The generated row has five source tokens and an empty validation_method. This correction adds zero source or release decisions.

## Findings

No findings recorded within this review's declared scope.

## Recommended Actions And Acceptance Checks

## Category Boundaries


## Evidence

| Evidence | Reference / locator | Support | Observation |
| --- | --- | --- | --- |
| archive | M5 original current-stable-sssom-generated-7bcc5a5b-20261127-v1/generation.json | supports | source_revisions.claw is 7070392fcb5e31282499a599f7147b56b96e5aca. The M1 mirror reproduces the original manifest digest. |
| producer | https://github.com/CultureBotAI/culturebotai-claw/blob/7070392fcb5e31282499a599f7147b56b96e5aca/scripts/build_mim_ingredient_sssom.py | supports | The archived producer selects the latest valid owner-history date and projects EXACT_MATCH as LexicalMatching at 0.99. |
| owner | data/ingredients/mapped/Menadione.yaml | supports | stable_id_adoption retained MIM:0001622 on 2026-11-10T07:11:48.281331+00:00. |

## Limits And Additional Notes

- This addendum corrects provenance on the historical primary review. Production selection requires the current full release candidate and its own dispositions.

## Complete Structured Record

The sibling review.yaml is authoritative.

```yaml
schema_version: 1.0.0
review_id: 20261209T173734Z-menadione-primary-provenance
kind: record
repository: CultureBotAI/MediaIngredientMech
title: Correction to the menadione primary review's generator citation and mapping
  date
started_at: '2026-12-09T17:30:00Z'
finished_at: '2026-12-09T17:37:34Z'
reviewer:
  identity: Codex MIM release curator
  kind: agent
  independence: self_review
  independence_basis: I am correcting my primary review after an independent reviewer
    identified the original producer on M5.
skill: review-sssom-output
completion: completed
verdict: pass
scientific_review: false
summary: The original M5 manifest identifies Claw's historical November generator.
  The November 10 mapping date records the permanent-ID adoption on the menadione
  owner.
source:
  git_revision: 7c1c9c29ed370cb7e263792b085873072094d4bb
  state: git_commit
  inputs:
  - path: reviews/structured/20261209T172534Z-menadione-1822-primary/review.yaml
    sha256: ee5a1f248abaa6e1f35099dcee96a875a288e5407200baf29c2a8ef07026fc9c
    role: target
  - path: data/ingredients/mapped/Menadione.yaml
    sha256: 7dd7735dfad88a5ab2487064979aac55340ed438e6655c60867a63765488f6b8
    role: context
targets:
- target_id: primary-method-and-date
  kind: maintained
  owner_paths:
  - repository: CultureBotAI/MediaIngredientMech
    path: data/ingredients/mapped/Menadione.yaml
    role: Permanent owner of the reviewed historical assertion
  path: reviews/structured/20261209T172534Z-menadione-1822-primary/review.yaml
  selector: evidence[method] and assessments[generated-neutral]
  label: Method and date statements in the primary review
scope:
  description: Producer and mapping_date on the historical menadione projection.
  selection: Two provenance statements identified in issue 1893.
  coverage: full
  population_size: 1
  reviewed_target_ids:
  - primary-method-and-date
checks:
- check_id: manifest-and-record
  name: Read the original M5 generation manifest and the owner's dated history
  summary: The original manifest commits the producer revision and its exact script.
    The owner records stable-ID adoption at 07:11:48 UTC on November 10.
  target_ids:
  - primary-method-and-date
  required: true
  status: passed
  evidence_ids:
  - archive
  - producer
  - owner
evidence:
- evidence_id: archive
  kind: validation
  reference: M5 original current-stable-sssom-generated-7bcc5a5b-20261127-v1/generation.json
  snapshot_sha256: 98039a72d330009ce2de60b2562720d0f4d70b06c28dcf99426e15f4c5f05963
  accessed_at: '2026-12-09T17:37:34Z'
  support: supports
  summary: source_revisions.claw is 7070392fcb5e31282499a599f7147b56b96e5aca. The
    M1 mirror reproduces the original manifest digest.
- evidence_id: producer
  kind: record_content
  reference: https://github.com/CultureBotAI/culturebotai-claw/blob/7070392fcb5e31282499a599f7147b56b96e5aca/scripts/build_mim_ingredient_sssom.py
  snapshot_sha256: e80cc0911eb17ff21577bc133f0ccaebb928b6b32de133ed5473458f44bdd2ea
  accessed_at: '2026-12-09T17:37:34Z'
  support: supports
  summary: The archived producer selects the latest valid owner-history date and projects
    EXACT_MATCH as LexicalMatching at 0.99.
- evidence_id: owner
  kind: record_content
  reference: data/ingredients/mapped/Menadione.yaml
  snapshot_sha256: 7dd7735dfad88a5ab2487064979aac55340ed438e6655c60867a63765488f6b8
  accessed_at: '2026-12-09T17:37:34Z'
  support: supports
  summary: stable_id_adoption retained MIM:0001622 on 2026-11-10T07:11:48.281331+00:00.
assessments:
- assessment_id: primary-correction
  area: provenance
  topic: Interpret the archived row using its original producer
  outcome: supported
  summary: Replace the December method citation with the pinned November producer.
    The date field describes the owner's stable-ID adoption. Execution time and scientific
    validation require their own evidence. The generated row has five source tokens
    and an empty validation_method. This correction adds zero source or release decisions.
  target_ids:
  - primary-method-and-date
  evidence_ids:
  - archive
  - producer
  - owner
limitations:
- This addendum corrects provenance on the historical primary review. Production selection
  requires the current full release candidate and its own dispositions.
findings: []
actions: []
links:
- https://github.com/CultureBotAI/MediaIngredientMech/issues/1893
- https://github.com/CultureBotAI/MediaIngredientMech/pull/1890
```
