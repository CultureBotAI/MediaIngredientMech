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

The independent recheck at `b345ed6ccf7383434c5e359a4e9fd7bd3c4cbb56`
accepted #1986 but correctly kept #1987 open: boundary checks prove before/after
consistency, not the exact bytes executed between them. The final correction
passes the captured native producer bytes through stdin to a recorded bootstrap.
The child verifies their SHA256 before compile/exec and retains the original
helper file location, import path and CLI arguments. It does not execute the
mutable helper pathname. A real subprocess test transiently replaces that path
and proves the original captured body executes; all five freshness tests pass.

The same 5980 canary followed by the three complete original stock replays passed
under captured-byte execution. Final diagnostic receipt:
`native-regressions-captured.json`, SHA256
`597c0d34a0d76c0164297f981258c43bd4147e88e5e067e2b19cc2541d729518`.
It records both the native producer digest and the captured bootstrap digest.
The earlier boundary-only receipts remain as historical evidence.

Final independent read-only recheck: `pytest_release` accepted the correction at
`3e3e05da800117aa72e068c986242c40a8fd0404`. The reviewer confirmed that the
subprocess compares the recorded digest to the exact stdin buffer it compiles,
preserves the original filename and CLI arguments, and records the bootstrap
digest. The prior 4178 packet and scientific records remain unchanged. No
remaining technical finding was identified on the corrected diff.
