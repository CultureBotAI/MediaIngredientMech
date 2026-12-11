# Four-owner input rehearsal with the prospective validator

The input staging command and the native `check` command accept `--prospective-validator` for exact commit `18177bf08a69784be9f5f575c5c91da8c5968d8b`. The two commands check the complete Git history in the target and execution checkouts, all 50 correction files, all 53 publication files and the runtime from the reviewed #2081 capture. The source application, original request, permanent-ID registry, owner checks and evidence are the same inputs as the a385 correction procedure. [Program capture](https://github.com/CultureBotAI/MediaIngredientMech/pull/2081) · [Original four-owner procedure](https://github.com/CultureBotAI/MediaIngredientMech/pull/1940)

## Verified M1 results

The Levorin canary staged 25 original evidence files and checked its predicted owner against all 9,980 records. The subsequent full run staged 44 original files for Levorin and the three stock preparations. All four predicted serialized owner hashes matched the a385 run. The predicted inventory SHA-256 is `9b821d4413239f08fcf3b9a3f19c91875ec4a2939c585dad514c20dfa067e8ba`. The M1 runs created zero scientific assessments and wrote zero owner records. [Native full fit](prospective-validator-full-fit-2026-12-11.json)

| Native receipt | M1 SHA-256 |
|---|---|
| One-owner staging | `e0bbe4a69f378ba01c2e99309de78d5a0eb3a9504f37758ae65dc9476facf039` |
| One-owner fit | `ed67f0b2e699888ae33b5594f6bdd14d3121637e7c460943c6797246c430dae7` |
| Four-owner staging | `b2de4b79e1f89f4ab24d671c466eb3ae0714e05845fd953d763c8c3c916a4ed5` |
| Four-owner fit | `9dfdb42d561d412be753dd576f8632c0febcf928964672b6179ec57af80d2bbb` |

Each staging receipt contains its physical target path. With the new path, head and index accounted for, both prospective staging receipts matched the corresponding original M5 inputs field for field. Both fit receipts matched their original M5 counterparts with only the selected revision changed. The ordinary a385 canary staging and fit commands also reproduced their previously retained M1 receipts byte for byte.

The 39 focused tests passed. In a real preliminary run, CPython 3.13.12 failed the witness check before the evidence directory was created. CPython 3.13.2 with the seven pinned packages reproduced the public program capture. [Reviewed runtime and program inputs](https://github.com/CultureBotAI/MediaIngredientMech/blob/eb1570bd80139b3902b453c34dfddc2683bded50/reports/successor_sssom_20261208/prospective-correction-validator-2072/native-capture.json)

## Reproduce on an independent target

Use separate execution and target checkouts at the exact revision above. The M1 run used the complete a385 and ad08 two-tip Git bundle followed by the five-commit prospective bundle. The target needs the ad08 intake application. Its SHA-256 is `8b7dcbfc989614fba8193dfe583325f343bee16fd0e24a2de5327096e62a9435`. Both checkouts had 981 reachable commits, with SHA-256 `8393b4a9d0de448f2e2a6160910322efce83e7645c70b3a428f1b863b778d3d2` for the complete `git rev-list HEAD` output. The target index digest from `git ls-files --stage -z` was `6f1e945ee5deb3a8fd1d583a563c93410d917cfadc3e7717274f2521a2700e18`.

Set `HELPERS` to the absolute path of this change's `scripts/adhoc` directory. Set `OPERATOR` to the separate execution checkout, `ARCHIVE` to the original assessed request root and `MIRROR` to the previously verified 44-file evidence mirror. Use the locked CPython 3.13.2 interpreter and an empty result directory. Execute the following from the operator checkout.

```bash
set -euC
export PYTHONPATH="$OPERATOR/src" PYTHONDONTWRITEBYTECODE=1
export GIT_NO_REPLACE_OBJECTS=1 GIT_NO_LAZY_FETCH=1 GIT_OPTIONAL_LOCKS=0 GIT_ALLOW_PROTOCOL=
run_fit() {
  local phase=$1 target=$2
  shift 2
  "$MIM_PYTHON" -B "$HELPERS/stage_december_correction_inputs.py" \
    --target "$target" --archive "$ARCHIVE" --mirror "$MIRROR" \
    --prospective-validator "$@" > "$RESULTS/$phase-staging.json"
  "$MIM_PYTHON" -B "$HELPERS/prepare_december_correction_request.py" \
    --target "$target" --archive "$ARCHIVE" check \
    --prospective-validator "$@" > "$RESULTS/$phase-fit.json"
}
run_fit canary "$CANARY_TARGET" --canary
```

Read back the 25 physical evidence files in the target's `.temp/four-owner-successor-inputs-9b437dd0-v2` directory and compare the two results with the original canary. Run `run_fit full "$FULL_TARGET"` in the same shell on a separate complete target after the canary passes. The full target must contain the 44 original evidence files. Each staging receipt includes the digest of the selected evidence and the two ledgers.

To compare results with the original M5 receipts, set `TARGET` to the selected target's absolute path. Use the corresponding stage and fit files for each phase. Only three target identity fields in staging and the operator revision in the fit are expected to differ.

```bash
jq -e --arg target "$TARGET" --slurpfile old "$ORIGINAL_STAGE" '
  ($old[0] | .target.root = $target
    | .target.head = "18177bf08a69784be9f5f575c5c91da8c5968d8b"
    | .target.index_sha256 = "6f1e945ee5deb3a8fd1d583a563c93410d917cfadc3e7717274f2521a2700e18") == .
' "$STAGE"
jq -e --slurpfile old "$ORIGINAL_FIT" '
  ($old[0] | .operator_revision = "18177bf08a69784be9f5f575c5c91da8c5968d8b") == .
' "$FIT"
```

## Operational handoff

Staging writes copies of historical evidence to the selected target. Fit computes the native serialized owner hashes in memory. Using this program for the correction transaction still requires the selected M5 writer's physical capture and a registration that binds its actual execution and target checkouts. The verified original source qualification then feeds native inspection, four pairs of scientific assessments and independent technical acceptance. [Qualified correction and release path](https://github.com/CultureBotAI/MediaIngredientMech/pull/2083)
