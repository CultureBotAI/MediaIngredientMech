# Independent NaCl successor review

The independent skeptical review supports the exact material-identity target in
PR 1933 at `e242e99cbb4697285269e4960db30cc2224527ef`. Its native digest is
`12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9`.
The decision covers 1,582 selected original coordinates and 2,096 embedded copies.
The 72 unselected coordinates remain OPEN. The existing exact external assertion
at canonical position 2048 remains WITHHOLD.

The [native YAML](../reviews/structured/20261209T203542Z-nacl-successor-skeptic/review.yaml)
and [rendered review](../reviews/structured/20261209T203542Z-nacl-successor-skeptic/review.md)
record the scientific assessment, scope and limitations. No primary reviewer
judgment informed this assessment. No corpus, external assertion, KG manifest,
or production output was changed.

The same audit helper first completed the single-coordinate canary, wrote its
native inspection and audit receipt, and verified their readback. Only then did
it run the cohort. Independent enumeration reconstructed every source row and
context hash. A separate literal readback confirmed that the one selected row
with an explicit qualifier field contains an empty value, and checked the permanent
owner's identity-bearing fields. The owner strict validator scanned one file
with zero errors. Both helper scripts passed `ruff check`.

The native source-binding `_assessment` reader verified the review's exact target,
input closure, positive identity assessment and preserved holds. It returned
`supported: true` after checking 37 inputs. It reports `working_tree_attestation`:
the source commit exists and reviewed physical bytes are pinned, including private
originals and local audit receipts. This is not a claim that every input was
tracked in the source commit.

Verified review hashes:

- YAML: `24681b48e09aa09cf61ed11ffd47a4a188d40d2fde90585f5bfd33b2fec1ecc0`
- Markdown: `03b0bcba05814d79092ff4209a9a2be2a8c1fbac69145f923b454ac190853d2b`

The native reference is the YAML path above, target `coordinate-cohort`, assessment
`source-identity`. The [verification receipt](../reports/nacl_successor_skeptic_1933/native-verification.json)
retains the result and timestamp.

The provenance helpers are
`scripts/adhoc/review_nacl_successor_skeptic_1933.py` and
`scripts/adhoc/save_nacl_successor_skeptic_1933.py`. They use the retained Python
3.13 interpreter and `PYTHONPATH=src:.`. Canary/cohort runs begin at the exact
proposal commit with the same helper bytes and the original pinned files staged
by `prepare_nacl_open_source_cohort.py stage`. Each output path must be fresh.
No remote service was called for chemical evidence.

For downstream native verification, preserve the original `.temp` source paths.
The four review-pinned audit inputs are `canary-audit.json`, `cohort-audit.json`,
`material-readback.json`, and `owner-strict.tsv` under
`.temp/nacl-successor-skeptic/`. Byte-identical durable copies, plus `saved.json`
and the verification receipt, are committed in
`reports/nacl_successor_skeptic_1933/`. For a fresh verification, restore only
the four audit inputs and `saved.json` to `.temp/nacl-successor-skeptic/`.
Leave the historical `native-verification.json` in `reports/`; the save helper's
`verify` mode creates a new receipt and requires that output path to be absent.
Keep an existing private verification receipt and use the native reader directly
for subsequent read-only verification.

The separate read-only review of draft PR 1936 found one minor restoration-doc
ambiguity, recorded as [issue 1937](https://github.com/CultureBotAI/MediaIngredientMech/issues/1937).
The clarified input/output distinction above addresses it. No scientific finding
was identified, and neither native review file was edited during the follow-up.

## Ordinary exporter correction and verification

The first bundle's `source-identity` assessment passed the lower-level native
reader but was not accepted by the ordinary coordinate wrapper, which requires
`disposition`. [Issue 1938](https://github.com/CultureBotAI/MediaIngredientMech/issues/1938)
records the genuine exporter refusal. The first pair remains unchanged.

The independently authored [successor YAML](../reviews/structured/20261209T205214Z-nacl-skeptic-native-vote/review.yaml)
and [successor Markdown](../reviews/structured/20261209T205214Z-nacl-skeptic-native-vote/review.md)
use assessment `disposition`. Fresh original-field readback and native target
reconstruction confirmed all prior physical inputs and the same scientific
conclusion. The original proposal commit remains `e242e99cbb4697285269e4960db30cc2224527ef`.
The successor was inspected in review workspace commit
`a3be5b0a58355c8f2bbc5dd36d0532ecf71746d4`, with the unchanged original source
explicitly identified in its snapshot metadata.

Successor hashes:

- YAML: `cf968289674b43511eea4cde9d5b5c59a50814e068f9c07cbabcec5c859bbe5e`
- Markdown: `9f97eaaa178e2e80ec87ddf0a9ce55b4fd4538884346fe63b9e038775113c8d6`

The actual ordinary CLI export and a separate `--validate-only` invocation both
exited 0 using the genuine primary pair from commit
`14b7edf0c1935f482b97e57140e5c1e8aa25f339` and the successor skeptical vote.
The package reports 1,582 supported coordinates, 72 open coordinates and zero
withheld selected coordinates. Its external assertion remains WITHHOLD and
`production_authorized` is false. No KG input was enrolled.

The [paired request](../reports/nacl_successor_skeptic_1933/wrapper-paired-request.json)
and [ordinary validation output](../reports/nacl_successor_skeptic_1933/wrapper-ordinary-validation.json)
preserve the exact refs and checks. The latter has SHA-256
`f092cc80549d0ee9e2e3c3afea08bf30b68a5ed99ed1d53d1f29ae692645e88d`.
The local package manifest hash is
`df614379bf49db775923817aad8d33fcaf3878b85824ea1dc76166bd5806eaee`;
the coverage member hash is
`9df22d14eb4730095ebaeb6c3d54b85244872bb534a50d74cd3ddcad7db58d1e`.

The helper `scripts/adhoc/correct_nacl_skeptic_coordinate_vote_1933.py` retains
the new readback, authoring and request assembly. Its `wrapper-input-recheck.json`
receipt is stored in `reports/nacl_successor_skeptic_1933/` and must be restored
to `.temp/nacl-successor-skeptic-wrapper-check/input-recheck.json` for native
review verification. The prior review pair and its inputs remain required.
The primary pair and helper were acquired as local verification inputs only;
they remain owned by PR 1935 rather than being added to this skeptical PR.

## Historical check terminal result

The already-running `scripts/record_review.py check --base
e242e99cbb4697285269e4960db30cc2224527ef` completed with exit 0 and
`valid_reviews: 1030`, `coverage: declared_scopes_only`. Its process began
before the compatibility successor was appended. That count describes the
check's selected bundle list; it is not represented as a separate full-history
check of the later pair. The later pair has its own native validation, save,
and actual ordinary paired export/readback evidence above. No historical
check was restarted.
