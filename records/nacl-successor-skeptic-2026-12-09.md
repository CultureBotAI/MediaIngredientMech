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
