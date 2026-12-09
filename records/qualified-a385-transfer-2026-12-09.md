# Private M1 transfer canary for the qualified operator

The exact operator `a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2` is preserved in
a 67,685-byte Git bundle. Its sole prerequisite is the existing original
`e16099f31eeea8d902698e677a66a8ace5deb7ff` commit. The bundle SHA256 is
`c5df598af86afc01a52d087d692d96df94e8d704a8cbd8b53996385c3e711ff6`.
The selected operator tree remains
`f9f3b3d27a2603910319f48d608d72ff26d47283`.

This prepares issue 1914. It does not establish an M5 witness, add a scientific
review, enroll a program, bind a source endpoint or cast a release vote.
No M5 command was executed and no file was deleted. The existing source
operator checkout was used read-only. The bundle remains private under:

```text
XMechBay/.local/records/m5-kgm-all-source-vocabulary-20261207/qualified-a385-transfer/
  a385e9ed7-from-e16099f31.bundle
  canary-checkout/
  sparse-paths.txt
  receipts/source-publication-capture.json
  receipts/transfer-verification.json
```

One fresh M1 canary was run end to end. A shallow local fetch first populated
only the original baseline commit and trees, with unchanged blobs fetched as
needed for the sparse paths. The target commit was absent before bundle import
(`git --no-lazy-fetch cat-file` exited 128), and present afterward. The fresh
repository has its own object store and no object alternates. `git bundle verify`
passed in both the source MIM repository and the new baseline repository;
bundle import and Git connectivity validation also passed.

The existing native `check_qualified_successor_operator_1871.py inspect` ran
from the imported sparse checkout under M1 CPython 3.13.12, with lazy fetching
disabled. It captured all 50 source files and 53 publication files. Its entire
12,944-byte output is identical to the reviewed capture at `2d1b23fcd` from
PR 1917: SHA256
`a69e373af456355cbdff88c3023827b4ff857b9db962f03389142dd7913d2bc9`.
All 53 publication files were also compared with their physical and exact Git
bytes. The checkout remained clean. The compact engineering receipt is
[verification.json](../reports/qualified_a385_transfer_1914/verification.json),
SHA256 `aeb030a5dff5c1ff47d73667a9b3be0c075fd7e321916b65756dca7943af47b1`.

Immediately after capture, `du -sk` measured 9,428 KiB for the sparse checkout,
68 KiB allocated for the bundle, and 9,556 KiB for the private directory before
this README was added. Available filesystem space at receipt generation was
16,553,771,008 bytes; concurrent filesystem activity makes free-space changes
unsuitable for attributing space use to this task. The baseline repository is
partial and shallow, not a complete corpus mirror. The bundle itself is the
lossless Git delta for the selected commit against its stated prerequisite.

The first verification attempt ran from the enclosing XMechBay repository and
failed because that repository lacks the MIM prerequisite. It stopped before
creating a canary checkout. The unsuccessful diagnostic is retained as
`receipts/non-mim-context-verify.txt`; verification was then rerun in the correct
MIM context. No successful check is inferred from that failed attempt.

## Small reproduction sequence

Use a new private `DEST`, the original MIM repository as `BASE_REPO`, the clean
selected operator checkout as `OPERATOR`, and the MIM Python environment as
`PYTHON`. `EVIDENCE` is a checkout containing this helper; `REFERENCE` is the
reviewed capture at commit `2d1b23fcd`. The helper refuses to overwrite an
existing canary receipt. This sequence is for M1 preparation only.

```bash
mkdir -p "$DEST/receipts"
git -C "$OPERATOR" bundle create "$DEST/a385e9ed7-from-e16099f31.bundle" \
  HEAD ^e16099f31eeea8d902698e677a66a8ace5deb7ff
git -C "$OPERATOR" bundle verify "$DEST/a385e9ed7-from-e16099f31.bundle"
git init --initial-branch=canary/qualified-a385-transfer "$DEST/canary-checkout"
git -C "$DEST/canary-checkout" remote add baseline "file://$BASE_REPO"
git -C "$DEST/canary-checkout" config remote.baseline.uploadpack \
  'git -c uploadpack.allowFilter=true upload-pack'
git -C "$DEST/canary-checkout" -c protocol.file.allow=always fetch \
  --no-tags --depth=1 --filter=blob:none baseline \
  e16099f31eeea8d902698e677a66a8ace5deb7ff:refs/heads/baseline-e160
# Expected exit 128: preserve this absence check before importing the bundle.
git --no-lazy-fetch -C "$DEST/canary-checkout" cat-file -e \
  'a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2^{commit}' \
  > "$DEST/receipts/operator-before-import.txt" 2>&1
git -C "$DEST/canary-checkout" bundle verify "$DEST/a385e9ed7-from-e16099f31.bundle"
git -C "$DEST/canary-checkout" fetch --no-tags \
  "$DEST/a385e9ed7-from-e16099f31.bundle" HEAD:refs/heads/canary/qualified-a385
git -C "$DEST/canary-checkout" sparse-checkout init --no-cone
git -C "$DEST/canary-checkout" sparse-checkout set --no-cone --stdin \
  < "$EVIDENCE/reports/qualified_a385_transfer_1914/sparse-paths.txt"
git -C "$DEST/canary-checkout" checkout canary/qualified-a385
"$PYTHON" "$EVIDENCE/scripts/adhoc/verify_qualified_a385_transfer.py" \
  "$DEST" "$REFERENCE" --python "$PYTHON"
```

No batch followed the successful canary. These checks establish Git transfer
integrity and the complete native operator capture on M1. They do not exercise
M5 disk availability, its CPython 3.13.2 environment, its native witness or
production source qualification.

Engineering provenance was committed as
`534a8a9b1b4bd150acee8c0c1b3ecffcfc5c27d9` in
[draft PR 1929](https://github.com/CultureBotAI/MediaIngredientMech/pull/1929).
A separate read-only review of the four-file committed diff, published file
list and private receipt hashes found no further defect. The receipt copy is
byte-identical, `git diff --check` passed, and the native implementation, data,
mappings, schemas and scientific reviews are unchanged. After the private
README and PR body were added, the transfer directory occupied 9,564 KiB.
No merge occurred.
