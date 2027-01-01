# Public paths in the December review files

The public copies use repository names as logical roots. Read a path such as
`CultureMech/data/...` from the named repository. The `MediaIngredientMech/.temp`
and `review-scratch` locations describe the historical run. They do not imply
that its working files ship with a checkout. Links within the workflow reports
are relative to their containing files.

Each receipt in `reports/public_paths_2217/` records the original revision,
the SHA-256 of each input, and the SHA-256 of its public copy. Select the receipt
matching the PR. The stacked gates branch carries the parent receipt as history
and has its own unified mapping provenance. The original files were retained
separately. Original assessments and historical receipts refer to their original
bytes. The public copies do not confer a new scientific review or authorization.

To reproduce the check in a repository retaining the original commit and the
comparison revision, run `python -m scripts.adhoc.public_evidence_2217 1999`
from the root, substituting the appropriate PR number. Default mode checks
the files without writing. Run this check at the corresponding cleanup commit.
The one-record canary uses `--one` and reads only the pinned ingredient.
Writing is restricted to the original Git head. Before a full successor write,
stage the reviewed occurrence verifier from the cleanup commit. The script
requires its exact checksum. Always use a separate clean worktree for replay.

The #1999 receipt describes the comparison at `d3a186923`. The later
integration with main adds content profiles to the browser index. It also
checks the archived path type in the retained companion verifier (#2231).
The companion review now pins the revised verifier and the release selector
pins that review. These two checksum updates leave the claim and decision
data unchanged. Use the historical comparison commit to reproduce the
original path projection and the current selector to test the release.

For the successor, the active review pins cover the public source locator,
its catalogue entry, the two structured review pairs, and the companion inputs.
Only seven withheld recipe occurrences have different locators. The retained
companion verifier checks both complete claim hashes and the exact relative
locator. The historical claim bytes remain necessary for private replay.

For the source-conservation branch, eight archived inputs duplicate sources
already present under their original names. The historical test checks the
two sets of hashes independently. The public copies alone cannot replay the
original review. If a local duplicate changes, the fixture reads the original
from the published historical tree at `865c13d8e` and verifies the review hash.
Before promoting the branch, verify the full historical export with the
frozen mint inventory as tracked in #2221. Never substitute the live inventory.

CI validates the companion bundles before checking their unpacked files for
workstation paths. A match or symlink withholds that artifact from upload. This restriction
also applies to original claims embedded in historical evidence. The standalone
SSSOM package has a separate validation and publication process.
