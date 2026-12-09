# Read-only implementation review of draft #1977

Reviewed commit: `58e8c53d793e6f8d07da4ec2d05d5dedee9f33c1`, relative to frozen
#1969 `077c592b76e9466ecacbb7c73d390f1da0d4179f`. This was a separate read-only
technical self-review after the PR opened. It is not an independent scientific
assessment, and it does not reuse or change the genuine primary/skeptic votes.
No edits, pushes or output rewrites occurred during the review pass.

The pass inspected the complete native role adapter and producer composition,
the unchanged publisher's final selection comparison and output renderer,
real-input acquisition and canary receipt checks, refusal tests, and all changed
paths. All changes relative to #1969 were additions. The old primary reader,
sibling adapter, historical operator and qualified source/publisher files stayed
byte-identical. The preserved native `_outputs` comparison recomputes the new
captured selection before rendering; it rejects arbitrary row edits and enforces
mandatory holds before the complete publication reviews.

One finding was filed as [#1978](https://github.com/CultureBotAI/MediaIngredientMech/issues/1978).
The immutable phase verifier used `relative_to` on a relative CLI output path
after completing the underlying checks. The failed run is retained in
`immutable-phase-verification.log` (SHA256
`40be6ee5d2b5d58f8f0742a43bd58dc3d04eb8b76a03896aabe0c8a371c170b0`). Its
ordinary native CLI refusal log remains unchanged too. No success receipt was
written by that run.

The fix normalizes and bounds the output path before verification. Its three
regressions cover equivalent relative/absolute paths, an outside destination,
and symlink escape. The rerun uses a separate successor filename, preserving
the original failed evidence. Native producer bytes and both original material
canaries remain unchanged.

No other implementation finding was identified in this pass. Successful full
qualified-source publication remains explicitly untested because the actual
completed full source is not available here; the normal entry point refuses
that absence. This known phase boundary is retained in #1972 and every receipt.
