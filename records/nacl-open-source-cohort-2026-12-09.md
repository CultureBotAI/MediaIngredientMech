# NaCl open-coordinate proposal

Prepared a source-only successor candidate for MIM issue 1932 on top of the original NaCl review branch at `f706b257e96cec2b725f8007bbde58abf86fa6e0`. The candidate selects 1,582 coordinates: 1,581 proposed additions and one previously accepted control. Seventy-two positions remain open. All current vote references are null, and the original external exact assertion remains withheld.

The actual source audit and native targets are in `reports/nacl_open_source_cohort_20261209/`. The provenance helper is `scripts/adhoc/prepare_nacl_open_source_cohort.py`. The original physical source inputs were copied into this isolated M1 checkout after digest verification. No source record, previous review, current KG input version, full-target, or M5 job was changed.

Validation on 2026-12-09:

- The ordinary KG v5 canary accepted the previously admitted coordinate. The same helper refused the open canary with `canary is outside selected scope` and wrote no success receipt. Its source was KG commit `e5f114923620584f303e0a35e347ef0de7bcd1db`.
- A real native MIM one-coordinate inspection completed before the successor inspection. Both wrote and reread their request, target and complete accounting.
- The helper's separate `.temp/nacl-replay` run reproduced the canary and successor request, inspection and summary exactly. The canary target digest is `e5709cc1ccc146d618355eb116e826354a16dc398017fb76204cc13c1d9ef8d5`. The successor target digest is `12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9`.
- `ruff check` and `ruff format --check` passed for the helper.
- `pytest tests/test_source_coordinate_bindings.py -q -x` passed all three native contract tests in 180.38 seconds. Its first invocation had an absent temporary-directory parent and was interrupted after three setup errors. Creating that parent resolved the invocation error. The successful log is `.temp/nacl-coordinate-tests-retry.log`.

The next scientific action is fresh primary and independent skeptical review of the exact successor target. Existing one-coordinate decisions provide history, not votes for this target. A new KG enrollment and identity-focused build replay remain downstream of those decisions.
