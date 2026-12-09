# Separate Xanthine candidate with confidence unasserted

The original primary judgment (#1921, `9af10f85b`) and independent skeptical
hold (#1923, `3295f1939`, finding #1922) remain unchanged. Their disagreement
concerns the numerical meaning of inherited confidence 0.9. This successor
leaves that optional field empty while preserving the other twelve fields,
including the complete 9H scope comment and all seven annotations.

Proposal: `reports/xanthine_unscored_1921/xanthine-no-confidence.json`.
Full-row SHA256: `bda9eea2e93d1fb35f7ee83500a79145a86883bdaa89c912c833837739cf56be`.
Physical TSV SHA256: `983a023edd0665440405ae4c7eccda712ac98f2341f06dc0987ee418223796ae`.
The proposal embeds the exact original candidate and both review references,
with the actual unchanged historical generation and archive hashes.

`scripts/adhoc/prepare_xanthine_unscored_1921.py` reuses the original pinned
preparation routine and the existing v3 contract at `1d20fd4448`, using scope
`chemical_scope_comment_without_confidence` and edit fields `comment, confidence`
relative to the authentic generation. It writes a new exclusive JSON, complete
row TSV and replay receipt, then reopens and verifies them.

One real canary ran end to end on the archived generation and release. Its
first attempt correctly failed because a release-set reader requires metadata
absent from an ordinary proposal row. The failed attempt was retained under
`.temp/xanthine-primary-1903/failed-unscored-canary/`. The corrected same-input,
same-command-path canary used the established proposal-row parser and passed.
There was no batch fan-out.

The fresh full-row primary review is
`reviews/structured/20261209T193435Z-xanthine-unscored-full-row-primary/review.yaml`
with derived Markdown beside it. It passes with stated chemical-scope limits
and honestly identifies the reviewer as the successor preparer (`self_review`).
The SSSOM confidence definition was read directly: omitting the optional score
makes no numerical correctness claim and does not assert zero confidence.

Validation passed: real-input canary and physical readback; native target and
owner inspection; one owner strict-validated with zero errors; new structured
review validation and immutable save; Ruff. The prior branch's
full native immutable-review check passed for 1,022 retained bundles.

No existing candidate, original review, owner, archive, active enrollment or
production mapping was changed. This does not close issue #1922 or transfer a
release approval. The new row still needs a separate skeptical assessment and
any later installation/release decisions.

## Separate read-only PR audit

Reviewed draft #1924 against its original-primary base `9af10f85b` without
editing or pushing during the audit. The diff contains only the new proposal,
preparation helper, primary review bundle and this record. The original
proposal and primary review, maintained owner, active enrollment and release
files have no differences from that base. Recomputed proposal and native
review hashes match the declared values.

The audit found one reporting ambiguity, recorded as issue #1925: the earlier
validation paragraph did not distinguish default whitespace checking from
physical TSV validation. Default `git diff --check` flags the final tab in
the TSV row. That tab is required to preserve the empty thirteenth field,
`validation_method`; the real-input canary parsed and compared all thirteen
fields. `git -c core.whitespace=-blank-at-eol diff 9af10f85b..HEAD --check`
passes. This clarification addresses #1925 without modifying the physical
candidate or immutable scientific review. The audit found no additional
actionable defect.

The full native append-only check subsequently completed with exit code 0:
`scripts/record_review.py check --base 9af10f85b677281d507dbb8e4f580016dd800be3`
validated 1,023 retained bundles. Its persisted JSON result is
`.temp/xanthine-primary-1903/unscored-review-check.json`; coverage remains
`declared_scopes_only`, with no release decision implied.
