# Correction-source program with the registered-owner validator

Commit `18177bf08a69784be9f5f575c5c91da8c5968d8b` applies the three reviewed validator changes from #2072 to the correction source in #2056. Its ancestry includes the original qualification commit `e16099f31eeea8d902698e677a66a8ace5deb7ff`. The validator and the three affected test modules match the reviewed #2072 commit byte for byte. [Source changes](https://github.com/CultureBotAI/MediaIngredientMech/pull/2056) · [Validator changes](https://github.com/CultureBotAI/MediaIngredientMech/pull/2072)

| M1 check at the program commit | Verified result | Receipt |
| --- | --- | --- |
| Native operator inspector | All 50 correction files, all 53 publication files and the CPython 3.13.2 package versions match release-side commit `fe41c659ac20fd795f2592c753d5a545f02888c4`. The two commits name different histories. | [Capture](native-capture.json) |
| Original qualification program | The retained original `e160` reference reopened 50 historical files with map SHA-256 `424fbc1889c244743d9e8acd63cb525bb66ada33ec2fa4010f019d0134b7a2ba`. Strict verification rejected substitution of the new program. The separate 47-file current-program control has SHA-256 `c44b1b818ed2e4ee66336e6842501d74cbe7606317648e7d4857cb5bd8015434`. | [Historical readback](e160-reopen.json) |
| Historical generation | The native checker reproduced the original SSSOM, suppression table and manifest for 2,300 rows and 2,144 owners using their recorded MIM, Claw and KG-Microbe sources. | [Generation receipt](historical-generation.json) |

The held-owner canary resolved `MIM:0000347` to its original ambiguous Angustmycin record and read back its identifier and rejected label. Across the three affected validator test modules, 95 tests passed and two reproduced known failures on the checked-in canonical source. The canonical checks report two non-exact predicates against their owners' identifiers and 75 rows carrying rejected labels. These rows have reviewed WITHHOLD decisions. [Canonical findings](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431) · [Predicate findings](https://github.com/CultureBotAI/MediaIngredientMech/issues/1727)

The receipts above cover code identity and historical replay. The original `e160` source qualification still requires completion and its own technical acceptance on the real M5 inputs. The prospective correction program can then reopen that original qualification. The complete-history correction registration and inspector currently require the `a385e9ed7` operator at HEAD. The seven-CAS publication selector also requires a physical M5 witness. Choosing this alternative requires an independently captured M5 witness for this program, explicit admission for each relevant operation and the shared qualification writer lock. Each proposed correction requires its primary and independent scientific assessments, followed by independent technical acceptance of the prepared set before application. The registered `a385e9ed7` route remains available. [Original qualification handoff](../../../docs/EXPANDED_SOURCE_CORRECTION.md) · [Seven-CAS operator selection](https://github.com/CultureBotAI/MediaIngredientMech/pull/1934)

## Reproduce on M1

Use a clean checkout at the program commit above and the CPython environment recorded in the capture. The existing #2056 instructions describe how to produce the original reference at `e160`. The reference used here has SHA-256 `50ad8fed37bc29044bea28ae35c812436a4454f8634c0550fc5fdda612484280`. The original generation manifest records physical paths and input digests. Supply the three corresponding retained checkouts and the original manifest file. [Original reference procedure](../prospective-operator-quality-2055/README.md)

```sh
export PYTHONPATH="$PWD/src"
"$PYTHON" -B scripts/adhoc/check_qualified_successor_operator_1871.py inspect
"$PYTHON" -B scripts/adhoc/check_original_qualification_operator.py --reopen "$ORIGINAL_REFERENCE"
"$PYTHON" -B scripts/adhoc/check_qualified_successor_operator_1871.py replay \
  "$GENERATION_MIM" "$GENERATION_CLAW" "$GENERATION_KGM" "$GENERATION_MANIFEST" \
  --manifest-sha256 a48fffcc1e71d02ecafd3a29112ee45cb6643fc467837f50161ff1b0e0e72dc1
"$PYTHON" -B -m pytest -q --no-cov -o addopts='' \
  tests/test_sssom_identity_row_predicate.py::test_held_angustmycin_subject_resolves_for_predicate_and_label_checks
```
