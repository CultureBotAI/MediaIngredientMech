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

For the successor, the active review pins cover the public source locator,
its catalogue entry, the two structured review pairs, and the companion inputs.
Only seven withheld recipe occurrences have different locators. The retained
companion verifier checks both complete claim hashes and the exact relative
locator. The historical claim bytes remain necessary for private replay.

For the source-conservation branch, eight archived inputs duplicate sources
already present under their original names. The historical test checks the
public projection against those originals and verifies the originals against
the pinned review before replay.

CI validates the companion bundles before checking their unpacked files for
workstation paths. A match withholds that artifact from upload. This restriction
also applies to original claims embedded in historical evidence. The standalone
SSSOM package has a separate validation and publication process.
