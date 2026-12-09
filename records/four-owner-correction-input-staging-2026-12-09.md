# December four-owner correction inputs

The M1 correction target at `a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2` contains the same 9,980 owner files as the completed M5 intake. Its complete path-and-content digest is `ed8e04991f92a133f3008eca134918be44e6f40bb25fbb0809aa43740fc7c73b`. The native correction and publication programs selected 50 and 53 files respectively. Both matched the target checkout. [Completed intake](https://github.com/CultureBotAI/MediaIngredientMech/blob/ad08d69ef4090d625433c47d57c7be87da5677f4/reports/native_expanded_intake_20261209/application.json)

A one-owner run staged and read back 25 original inputs for MIM:0001521. A separate checkout staged the union of 44 files for MIM:0001521, MIM:0003275, MIM:0003279 and MIM:0003288. The union contains the operating policy, original source context, four proposals and supporting evidence. Its path-to-SHA-256 map has digest `230b5e9f3ed42f4b5bf8af019f0a35bf745ceb1572c54cb48eabb646ea5bd48c` using the native inventory encoding. Each original file also matched its individual SHA-256. The source tables, stable-ID ledgers, marker, two prior publication tables and two required absences agreed with the M5 preparation. The original source proof preserves the four sets of residual holds and the withheld canonical assertion at position 1704. [Original source proof](https://github.com/CultureBotAI/MediaIngredientMech/blob/a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2/reports/successor_sssom_20261208/primary-grounding-intake/source-predecessor-state.json) · [Evidence transport](https://github.com/CultureBotAI/MediaIngredientMech/pull/1928)

M5 subsequently ran the same canary and full staging command against the physical historical request and its original evidence. Both receipt comparisons agreed on every field except the absolute target path. This includes the target Git index, program sizes, every maintained source digest, the inventory digest and the evidence digest. The full M5 target is available for native inspection after source qualification.

| Physical target | One-owner receipt SHA-256 | Complete receipt SHA-256 |
| --- | --- | --- |
| M1 | `ed3a9b330a857d4e27467c27203a3d2902f97e693579d023bca52a4aaba76ed2` | `d94398e88db29f3d4b45323ec19915b0be65e668a4f948afbd11caa67a36a570` |
| M5 | `5585b2213b0c1386667e8537b5ff31275bad81e97e3619533ef359ee1eb99ae3` | `a386da41fa1f45608a6b69c2dd50b6ad1dc0158d8e97c254ac6f6f6eddfc3502` |

Independent review identified a possible change to an installed file during the final owner checks. The verifier now retains every installed file and rechecks its bytes, physical identity and the directory's complete membership immediately before returning the receipt. All 29 focused tests passed, including a late file change and an unexpected addition. [Review finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1931)

## Reproduction

Select a clean operator checkout and two separate target checkouts at the operator commit above, each with the canonical MIM origin. Full checkouts suffice. A space-limited canary can select the one owner named above along with both programs' recorded input files, the two aggregates, both ID tables, the marker, prior publication tables, mapping review, source proof and guarded preparation. Use the original four-owner request under its recorded relative path in `ARCHIVE`, and the verified relative evidence paths in `MIRROR`. The local Git object store of each target must also contain the linked intake commit.

Run the engineering helper with the pinned operator's `src` directory on the Python path, using the MIM Python environment. Pass absolute physical paths. Save its JSON output outside the checkouts.

```sh
export PYTHONPATH="$OPERATOR/src"
"$MIM_PYTHON" "$ENGINEERING/scripts/adhoc/stage_december_correction_inputs.py" \
    --target "$CANARY" --archive "$ARCHIVE" --mirror "$MIRROR" --canary
"$MIM_PYTHON" "$ENGINEERING/scripts/adhoc/stage_december_correction_inputs.py" \
    --target "$TARGET" --archive "$ARCHIVE" --mirror "$MIRROR"
```

The resulting targets provide verified starting records and evidence. The native correction also needs the original M5 source qualification, current scientific assessments of the resulting four payloads and technical acceptance of the prepared correction. Those steps determine which record changes can enter ordinary generation. [Native correction procedure](https://github.com/CultureBotAI/MediaIngredientMech/blob/a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2/docs/EXPANDED_SOURCE_CORRECTION.md)
