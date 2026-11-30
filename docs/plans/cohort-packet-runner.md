# Parameterized cohort packet runner: bounded implementation plan

Recorded before implementation, 2026-11-30. Parent issue:
https://github.com/CultureBotAI/MediaIngredientMech/issues/1431.
Base: public main `fa7e877c42b87a641990c304a2ead008fb93065e`, verified through
the GitHub API and the local checkout. Work is isolated on
`feat/parameterized-cohort-packets-20261130`; no active candidate, runtime,
record, cache, index or release input will be edited.

## Evidence and findings

- The owner-approved Neon research plan is dated evidence, SHA256
  `ae33326dcefe18eb70e3efb17259f51d4bd3159dc859be8eed60dcd3b3298b4a`.
  Its overhead estimates and larger-batch proposals are untested hypotheses.
- `CM3459-CONTEXT-METADATA-FINAL-OUTPUT-001`, preserved private finding
  `1e28ddf9a83fe28941034183489f79562d46c46be6329c808086acfa7a5035c2`,
  demonstrates that late mutation of new binding/command files escaped the
  obsolete preparer's final guard. That preparer remains unexecuted. The
  consolidated runner must check final output and command digests after all
  external calls, with a regression test of the actual failure pattern.
- Repeated per-cohort code substitutions and receipt adapters create avoidable
  review surfaces. Their completed evidence and genuine failures are retained;
  the after3459 authority-context preparation has not executed and is incomplete.

## Native interfaces audited

`ingredient_bundle_contract.canonical_json`, `content_sha256` and `read_json`
provide native canonical digests and strict JSON parsing. The CultureMech
intake module provides duplicate-key-safe YAML loading, complete case payload
hashes, exclusive writes, source-overlap checks and staging publication.
`review_claims.validate_review_decision` binds the entire payload and owner;
it does not turn a hash into scientific approval. `scripts/record_review.py`
provides native structured reviews and current-source checking.

The active candidate's `export.source_bindings` requires captured producers,
whole-source/occurrence/owner inputs and completed native scientific reports.
It is a downstream admission interface, not a preparatory packet publisher.
The runner will not invoke it, construct native after/entry hashes, or import
private active-candidate code into public main. Actual admission still requires
genuine verify, transition, local data commit, postcommit verify and qualified R.

## Implementation boundary

One maintained module accepts a hash-pinned, closed cohort manifest. Initial
support includes the already-audited CultureMech v3 selected-payload and KG
owner-payload v2 contracts in a shared engine, with
explicit rejection of unknown contracts. It consumes immutable selected cases,
all occurrence rows and raw recipes, before/current owner bytes, routes,
whole historical decisions and full 18-string CM historical binding rows. KG
retains every provider case, original decision/origin and conflicting owner
candidate; it does not acquire CM lane semantics or a fabricated native R. No
selector, source-table extraction, provider call, native producer or scientific
decision is hidden inside the runner.

The same module reconstructs complete contexts, selects explicitly configured
captured authority declarations and preserves complete evidence documents. It
publishes a content-addressed packet and exact input/command manifest. Fresh
Git, runtime and protected-input checks remain mandatory. Installed canonical
maps are pinned context only; a dirty tree is accepted only as the exact
reviewed manifest state, never through an override flag.

A separate subcommand in the same runner pairs two previously frozen decision
documents against the exact packet. It preserves both full originals and
requires distinct reviewer identities and explicit prior independence
attestations. Any hold or disagreement withholds the entire case. A supplied
attestation is recorded as an attestation, not inferred proof of cognition.
Pairing remains preparation only and cannot emit native approval.

## Acceptance and staged validation

1. Focused synthetic tests: strict types/keys, payload and raw-byte conservation,
   source positions, forms, full REMOVE/REPLACE payloads, old history prefix,
   historical 18-string domain, authority coverage, source/output overlap,
   missing/changed inputs, HEAD/index/status drift, runtime changes, timeout
   propagation and late output/command mutation after external calls.
2. Independent exact-code review before any real packet run. No duplicate
   old validators or full campaign suites.
3. One prospective real canary: the ten actual after3459 cases and audited
   179 occurrence rows (177 positive, two context-only), with existing exact
   extraction and full historical projection. The new context/authority read
   has not occurred. Root must approve the exact manifest and sole invocation.
4. Independent actual-packet conservation/readback before scientific review;
   independent primary and skeptic freezes before comparison. Larger cohorts
   require the first canary's evidence and separate authorization.

No public push, merge, tags, paid research or cleanup is in this task. Root owns
the unified gate ledger and archival tags. This plan does not close issue #1431.

## Independent review repair

The original implementation at `2e5b3893722aec6c03f504833b6d1758940a4989`
and private proposal remain preserved. Independent synthetic probes confirmed
late held-input/output changes and replacement of the output parent; these
were filed in [#1566](https://github.com/CultureBotAI/MediaIngredientMech/issues/1566)
before repair. Escaped KG surrogate preservation was added to existing
[#1334](https://github.com/CultureBotAI/MediaIngredientMech/issues/1334#issuecomment-7266372992).
The successor binds the existing parent before guards, uses the same reviewed
held-path APIs and a metadata-only final tail after all long reads. A named
private lossless JSON domain preserves every selected-payload code point;
native canonical source/case/binding hashing remains unchanged. Exact late
mutation, parent replacement and typed Unicode controls are required before
independent re-review. No real canary was authorized by the original review.

The next review of `ad2a8ca064155674cb69fb62e03d39e98362a0f2` confirmed
those counterexamples were repaired but found a remaining #1566 ordering
case: replacement of the new output child during parent fsync could precede
the child's initial identity capture. Preserve that proposal and bind/hold
the child immediately after mkdir, before fsync. Recheck that same held child
after fsync and before writing. Replacement, symlink and fsync-failure
controls must refuse without publishing any payload; original source and
digest-domain checks remain unchanged. Another independent review is required.

The first real canary of `8f587cd27757d0e75e5a631ec5229c4cbef2022d`
refused before creating a packet. The exact producer and historical projection
use null for unbound `current_owner_selected`, but the consumer and its fixture
incorrectly required false. [#1567](https://github.com/CultureBotAI/MediaIngredientMech/issues/1567)
was filed before repair. The narrow successor moves only this field to the
strict-null claim group, keeps approval flags strictly false, and corrects the
fixture. Both historical dispositions, all 18 string cells and native digests
must remain unchanged. Wrong non-null selections, missing fields, approval
promotions and bound native claims must refuse. Preserve the failed real
canary and require independent review before a fresh-root-authorized retry.
