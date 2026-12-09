# Technical review of the ordinary 4178 intake

Initial reviewed head: `c67661c1c86db062e8fdd3587bfba6a1946f671c`, draft #1984,
base `d68027a7ed551c1a5a7731e536f6f5ff31429977`.

The implementation author performed a separate read-only adversarial pass after
the PR opened. Codex `pytest_release` independently reviewed the same immutable
diff without authoring the intake implementation. That reviewer authored the
original skeptical scientific input; this technical review does not constitute
a new scientific vote. Both passes left code and artifacts unchanged while
reviewing.

The independent pass confirmed that the main intake reopens the frozen owner,
both physical SSSOM rows and the two designated native scientific reviews. The
author pass also checked exact row/hash and ledger agreement, source-specific
COMPLETE PDF evidence, homonym exclusion, canary persistence, copied original
review bytes and unchanged old packet behavior.

Two concrete diagnostic findings were recorded:

- [#1986](https://github.com/CultureBotAI/MediaIngredientMech/issues/1986), identified
  independently: the baseline probe hashed a late reread of the companion path.
  The fix captures and verifies its bytes before the baseline, refuses a changed
  path after the baseline, and records the captured digest.
- [#1987](https://github.com/CultureBotAI/MediaIngredientMech/issues/1987), identified
  by the author pass: the regression receipt first hashed the producer after all
  child runs. The fix captures its bytes before replay and checks equality at
  both boundaries of every native child invocation and before the final receipt.

Four focused regressions passed, including companion replacement and producer
mutation before/during the child call. The real baseline and all original-stock
native replays were then rerun with those guards. Both successor receipt files
match the original recorded bytes exactly, and the native 4178 packet remains
`c296287fd98694ff2c1b63ee36ef71e98791d4e58b6be057084c69d33c4bb1ec`.
The original receipts are retained; the corrective executions have separate
successor files and logs. The main intake producer and native review inputs did
not change during these diagnostic fixes.
