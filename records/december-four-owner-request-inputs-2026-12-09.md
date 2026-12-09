# December correction check against the 9,980-owner registry

All four proposed record changes passed the native record, curation-history and permanent-ID checks against independent physical copies of the December registry on M1 and M5. Levorin (`MIM:0001521`) changes its primary identifier, retained identifiers, ontology mapping fields, notes and curation history. Its replacement identifier had no competing primary or legacy owner in either the original or projected registry. The three stock records (`MIM:0003275`, `MIM:0003279` and `MIM:0003288`) change their notes and curation history. All four keep their permanent MIM IDs.

Each host first evaluated Levorin against all 9,980 records, then evaluated the four proposals together against those same records. The canary receipts agreed byte for byte, as did the full receipts. The projected inventory is a check on a future native application. The checks wrote zero records and issued zero scientific assessments.

The initial projection used historical proposal-file hashes. Independent review identified a difference between that calculation and the native writer, which serializes each proposed record under the current schema. Both hosts repeated the canary and the complete run with the current writer. On these four records the projected inventory digest stayed the same. The receipts below include the actual serialized owner hashes. A regression with a differently formatted input confirms that the calculation uses the writer's output. All 34 focused tests passed. [Serializer review finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1943)

| Compared input or result | SHA-256 |
| --- | --- |
| Earlier four-owner request | `b77759b4186396de912305dac125341cdc7add6b454945f1061f7c7cdf40fcb6` |
| Physical December owner inventory | `ed8e04991f92a133f3008eca134918be44e6f40bb25fbb0809aa43740fc7c73b` |
| Projected inventory after Levorin alone | `fa25beabfa701d1e2f57a47325b0df4ab6593c3ce2ad8776b593f7c0ac9e175c` |
| Projected inventory after all four | `9b821d4413239f08fcf3b9a3f19c91875ec4a2939c585dad514c20dfa067e8ba` |
| Single-owner JSON result | `097cd132ba4c2d8326888e039f8c67186775fb0bfdb3040b5fa3c77346162699` |
| [Complete JSON result](december-four-owner-fit.json) | `2925507d4a0f42876740101fe0df159b40c8fa67f4c28ee9ee5790225f7ba239` |

Use the helper at commit `dfd6621f81356e3dfd087040ef24d6e527a411e9` with the native correction operator at `a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2`. The target contains the verified December registry and evidence from [the original input staging](four-owner-correction-input-staging-2026-12-09.md). The archive supplies the earlier four-owner request. Set `MIM_PYTHON` to the installed MIM Python and `OPERATOR`, `TARGET` and `HISTORICAL` to their absolute directories.

```sh
export PYTHONPATH="$OPERATOR/src"
"$MIM_PYTHON" scripts/adhoc/prepare_december_correction_request.py \
  --target "$TARGET" --archive "$HISTORICAL" check --canary
"$MIM_PYTHON" scripts/adhoc/prepare_december_correction_request.py \
  --target "$TARGET" --archive "$HISTORICAL" check
```

In a separate M5 control the earlier 9,980-owner intake digest produced zero request bytes while the four-owner qualification receipt was absent. Once that qualification has independent technical acceptance and a completed application, use its digest with `draft`. Pass the resulting unsigned request to the native correction inspector for fresh scientific review of its actual payloads. [Native qualification and correction procedure](../docs/EXPANDED_SOURCE_CORRECTION.md)
