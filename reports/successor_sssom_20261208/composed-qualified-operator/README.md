# Prospective December source and publication operator

Select commit `a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2` for the prospective operator. Its tree `f9f3b3d27a2603910319f48d608d72ff26d47283` is the exact clean Git composition of the final two reviewed heads. All 53 captured program members match the earlier measured intersection tree `effe8e2d2918c22f7af7223ada98b14af3b40b8c`. The evidence commit containing this README has its own Git identity. Use the explicit operator SHA for reproduction. [Publication choices](https://github.com/CultureBotAI/MediaIngredientMech/pull/1905) · [Historical qualification reader](https://github.com/CultureBotAI/MediaIngredientMech/pull/1906) · [Complete member and history comparison](verification.json)

The first M1 canary opened the original `e16099f31` checkout and regenerated the same 6,090-byte native reference at its recorded local path. SHA-256 was `96173d89eaa6f9963f1c2ea3029f9902fa2820a80d5fdca4ddf37d59a7b66180`. The combined operator authenticated the original 46-file publisher, reopened all 50 historical compiler members through the portable reader and checked 47 members for the same-program control. The strict historical reader refused substitution of the prospective publisher. M1 ran CPython 3.13.12. [Original canary](native-original-canary.json) · [Original compiler readback](original-replay.json)

The prospective acquisition selected 50 source files and 53 publication files at the same Git revision. On the original 3,543 generated rows and December’s 9,620 canonical decisions, the one-case trial compared three native entries for Ardacin B. The complete replay compared 26 entries and reproduced the three independently reviewed historical comment choices at positions 429, 1570 and 1571. All three original assertions retain their WITHHOLD dispositions. The physical results agree with #1905 in every field except the explicitly selected operator revision. [Native program inventory](source-publication-capture.json) · [One-case replay](ardacin.json) · [Full comment replay](all-comments.json)

## Reproduce on M1

Use the MIM Python environment and a checkout of the original operator at the path in its reference. Set `EVIDENCE` to a checkout of this evidence commit, `OPERATOR` to a detached checkout of the exact commit above, and `ORIGINAL` to the checkout at `e16099f31eeea8d902698e677a66a8ace5deb7ff`. `RECEIPTS` names an empty private directory. `PRODUCTS` contains the authentic original 3,543-row generation and M1 replay manifest `86754be99…`. `ARCHIVE` is the physical reviewed SSSOM archive `1e535716…`. The original operator's native reference binds its physical path and index. A reference generated at a different path has a different physical SHA.

```sh
revision=a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2
(cd "$ORIGINAL" && PYTHONPATH="$ORIGINAL/src" "$PYTHON" \
  "$OPERATOR/scripts/adhoc/check_original_qualification_operator.py" \
  --write-native-reference "$RECEIPTS/original-reference.json") > "$RECEIPTS/native-original-canary.json"
cd "$OPERATOR"
export PYTHONPATH="$OPERATOR/src"
"$PYTHON" scripts/adhoc/check_original_qualification_operator.py \
  --reopen "$RECEIPTS/original-reference.json" > "$RECEIPTS/original-replay.json"
"$PYTHON" scripts/adhoc/check_qualified_successor_operator_1871.py inspect \
  > "$RECEIPTS/source-publication-capture.json"
"$PYTHON" scripts/adhoc/diagnose_newly_held_publication_selection.py \
  "$PRODUCTS" "$ARCHIVE" "$RECEIPTS/ardacin.json" --only-position 429 --comment-operator "$revision"
"$PYTHON" scripts/adhoc/diagnose_newly_held_publication_selection.py \
  "$PRODUCTS" "$ARCHIVE" "$RECEIPTS/all-comments.json" --comment-operator "$revision"
"$PYTHON" "$EVIDENCE/scripts/adhoc/check_composed_qualified_operator.py" "$RECEIPTS"
```

The comparison also reads the reviewed source revisions for #1880, #1905 and #1906. A fresh clone needs those Git commits available. It checks all program content against immutable Git objects, all complete case payloads and both original seven-case histories. It can also read the five retained receipt files alongside this README.

The M1 run passed the twelve original-qualification and selection tests, followed by four publication and relocation tests. The publication fixtures used their documented `CLAW_SRC` setting to locate the local Claw source. Both runs emitted the existing LinkML/Pydantic deprecation warnings.

## M5 selection

An M1 negative control ran the original #1880 position-1841 preflight under CPython 3.13.2 with the repaired M5 witness, original December acquisition, original Claw row verifier and the November claims. Against the combined checkout, it exited 1 at the first changed file, `docs/EXPANDED_SOURCE_CORRECTION.md`, producing zero bytes of diagnostic output. The original program's refusal demonstrates why the new M5 witness has to be selected explicitly.

The existing seven-CAS verifier accepts two historical M5 program witnesses. The newer witness used CPython 3.13.2. Four files in its 53-member publication roster have changed in the combined operator. The complete comparison lists both digests for each. The original five diagnostic holds and two diagnostic retirements still match between the historical witnesses. A new M5 native capture must be enrolled and checked on the one case and all seven before binding claims against a genuine corrected source endpoint. That step and its independent scientific reviews remain open. These M1 controls exercised program and publication history with zero release votes or source bindings. [M5 witness follow-up](https://github.com/CultureBotAI/MediaIngredientMech/issues/1914) · [Original seven-case verifier](https://github.com/CultureBotAI/MediaIngredientMech/pull/1880)
