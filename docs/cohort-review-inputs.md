# Current source review inputs (#1431)

These opt-in contracts preserve changed and unresolved owners for independent
current review. They make no scientific decision, select no current owner and
do not automatically withdraw historical decisions when bytes change.

| Stage | CM | KG |
| --- | --- | --- |
| Acquire | `culturemech-v3-review-input-acquisition/v1` | `kg-source-review-input-acquisition/v1` |
| Prepare | `culturemech-v3-review-input/v1` | `kg-source-review-input/v1` |

Use the existing `cohort_packet acquire`, `prepare` and `pair` commands.
The original contracts and public adapters retain their restrictive eligibility
and owner-change behavior. Runtime, exact Git/installed-state checks, held input
descriptors, exclusive publication and final metadata/output checks are shared.

## Acquisition

The new acquisition object retains the original family's carriers, historical
documents, historical owners and archive/table keys. It adds the required
`family: cm` or `family: kg` and
`policy: explicit-whole-source-review-input/v1`. CM has `archive_prefix`
but no `lower_bound_exclusive`; KG has `occurrence_table`.

It also requires `owner_routes`: a list of objects with exactly
`historical_owner_path`, `historical_owner_sha256`, and `source`.
The source is the ordinary absolute `{path, sha256, bytes}` reference for
the complete retained historical YAML. Each selected original path/hash has
exactly one route; extra, missing, duplicate or differently pinned routes refuse.
A bound current path must agree with the source-root-relative comparison route
and original complete delta index. An unbound route records the comparison's
null result, not an exhaustive claim of ingredient absence.

Positions must be explicit, ordered, unique positive integers. Complete
readiness binds each family, position, source ID and historical case. Current
R/owner selection stay null and current scientific assessment stays false.
CM adds `review_coverage` to its thirteen original acquisition input roles;
KG keeps its eight roles. Coverage is the complete captured
`{"cases": [...]}` inventory. Every coverage family/position/source ID must
match readiness. Already assigned positions refuse, including prior WITHHOLD
or unfinished reservations; coverage is not scientific approval.

For new contracts, legacy reservations are direct `ROSTER.json` leaves under
the corresponding `current-cm-source-science*` or `current-kg*` directories.
This complete ignored-inclusive direct namespace is rechecked. Nested diagnostic
fixtures are outside that namespace. All parameterized acquisitions still use
the shared `current-cohort-acquisition*` namespace. New acquisitions publish
a separately named, private-domain `review_roster`; prior acquisition validation
recognizes its explicit encoding and refuses conflicting roster domains.
The legacy CM recursive policy remains unchanged.

CM validates the complete historical partition before selecting full 18-string
rows, native hashes and original ordinals. SUPPORTED and WITHHOLD stay literal.
Complete accepted cases, original decisions, native base/variant/context/held
rows, recipes, descriptor/change payloads, enclosing objects and original units
are conserved. Selected held rows require the separate held carrier. Context
and held lanes cannot become positive presence. KG retains complete source
nodes, original/combined occurrence joins, providers, decisions and
accepted/deferred origins without inventing CM lanes.

## Closed candidate union

Every `mim-review-owner-candidate/v1` object retains its ordered original
reference and zero-based index, and is exactly one of:

- `BOUND_CURRENT_OWNER`: complete historical/current raw UTF-8 YAML, exact
  content references, original complete pair metadata and a
  `mim-complete-typed-yaml-delta/v1` object containing both full typed values
  and changed top-level fields.
- `UNBOUND_CURRENT_ROUTE`: complete historical raw YAML/reference and the
  original qualified null comparison. Current raw bytes/reference, pair and
  typed delta are explicitly null.

Both include these strict fields:

```json
{
  "historical_disposition_preserved": true,
  "historical_approval_inherited": false,
  "current_verdict": null,
  "requires_current_review": true,
  "current_owner_selection": null
}
```

Zero candidates remain an empty array. Mixed, ambiguous and repeated candidate
links retain their order and complete byte versions. New KG records have no
singular owner projection. Typed deltas retain absent versus null, scalar
types, Boolean versus integer/float, YAML timestamps, Unicode code points,
list order and complete historical/current history. Changes confer no support
and trigger no automatic lifecycle operation.

Conservation counts distinct `historical_records`, `owner_candidate_links`,
`bound_owner_pairs`, `current_records`, `unbound_candidates` and
`zero_candidate_cases`. The existing `owner_pairs` count covers bound pairs.
Native case/row/descriptor/node/origin hashes remain unchanged. Complete private
payloads use the existing reversible Unicode JSON domain, explicitly named and
separate from native transition hashes.

## Preparation and pairing

The acquired `review_inputs` object is a closed
`mim-source-review-inputs/v1` envelope containing family, complete selected
data, counts and the five noninheritance fields above. It uses the private
Unicode domain. A preparation manifest has exactly three input roles:

- `review_inputs`: the actual content-addressed acquired object;
- `acquisition_manifest`: the actual acquisition packet manifest;
- `acquisition_source_manifest`: the acquired original manifest object.

Preparation verifies actual object coordinates/digests, original family and
selection, all inherited metadata states, exact original Git/runtime/writer,
current-owner set and nonempty independent actual-audit provenance. It rechecks
complete conservation and captures authority for every bound current candidate.
Unbound historical candidates do not acquire fabricated current authority
targets. Provenance is retained evidence, not native approval.

New reviews use `mim-source-review-decisions/v1`. They retain the independent
reviewer/role/freeze attestation and original per-case rationale, precise scope,
limits, evidence and disposition. Each case additionally binds `family`,
`candidate_sha256` and `candidate_digest_domain` from conservation. That
digest covers the complete ordered candidate union.

Pairing emits `mim-paired-source-review/v1` with both exact decisions.
Unresolved, zero, mixed or multiple distinct candidate pairs cannot become
LIMITED_PREPARATION. CM context-only or held assertions cannot become positive
preparation. Different dispositions or exact scope strings remain conservative
paired WITHHOLD. All native/source/scientific approval flags remain false and
native R/after/transition hashes remain null.

Independent exact code/manifest review and actual conservation audit precede
expansion. The proposed real canary covers CM positive/context/held and KG
changed/unbound routes in two family executions; synthetic tests also cover
ambiguous/mixed candidates. No synthetic test or packet success substitutes for
current scientific review or native release gates.
