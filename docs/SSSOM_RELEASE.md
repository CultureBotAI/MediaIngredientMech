# Reviewed MIM SSSOM

Stable-ID campaigns first use the [guarded stable publication workflow](STABLE_SSSOM_PUBLICATION.md)
after verified native adoption. It installs the complete canonical candidate and
its suppression/generation/provenance artifacts. Installation does not approve
all rows; the supported/withheld release review below remains mandatory.

The December four-ingredient correction uses a qualified source and publication
operator. For the intake-history replay, run the release checkout's reader with
`--root` set to the original prepared intake checkout, `--originals` set to
the private original receipts and `--consumer-root` set to the release checkout.
The one-pair canary checks one original operation. The full intake replay also
checks that the consumer descends from the intake source. After native
publication, capture its completed transition on the original acquisition.
Verify the captured transition against
the corrected release checkout and select its current graph review for the
supported graph. Keep the evidence directory private. [Qualified source evidence](QUALIFIED_SEMANTIC_RELEASE.md) · [Current graph review](CURRENT_SEMANTIC_GRAPH.md)

The standalone release assigns every current MIM mapping row a supported or
withheld disposition. Use the supported table for mapping. The withheld table
preserves complete source rows for further curation; it is not an approved
mapping set. Counts and source hashes change with reviewed curation batches.

```bash
just export-reviewed-sssom
just qc-reviewed-sssom
python -c 'import json; from pathlib import Path; m = json.loads(Path("output/mim-reviewed-sssom/manifest.json").read_text()); print(json.dumps({"source_sha256": m["source_sha256"], "counts": m["counts"]}, indent=2))'
```

The default output is `output/mim-reviewed-sssom/`:

| File | Purpose |
| --- | --- |
| `ingredient_mappings.sssom.tsv` | Supported mappings with SSSOM metadata |
| `withheld_mappings.sssom.tsv` | Separate, lossless mapping review backlog |
| `mapping-dispositions.tsv` | All source-row decisions, reasons, positions, owners and evidence references |
| `manifest.json` | Counts, distinct mapping-set identifiers and SHA-256 checksums |

These are MIM-only mappings. No KG-Microbe export or KGX installation is needed.
Skip the leading `#` metadata lines when using a generic TSV reader. Use a
SSSOM-aware reader to retain the prefix map and other metadata.

The [review evidence](../reports/sssom_completion_20260921/README.md) binds each
decision to the exact row, source YAML and archived scientific review. The
assembler checks the completed review against its frozen source boundary; it
does not assign scientific approval to new or changed records. The exporter
checks all evidence hashes and independently reproduces both partitions. CI
also runs SSSOM JSON Schema, prefix-map and CURIE validation.

The generated manifest reports content-bound counts for this checkout; a
published September release remains a separate historical snapshot. The scoped
#669/#1003 correction receipt preserves all rows
and withdraws the carnitine registry row's prior approval after its owner
changes. The corrected aliases remain withheld pending complete mapping review.
The approval supersession mechanism and subsequent melezitose and sodium
perchlorate form reviews are now part of the native review chain. Their current
dispositions are determined by the exact row and owner evidence in
`reports/sssom_completion_20260921/mapping_review/form_reviews/`, not by an older
approval transferred to changed bytes.

The review corrects 46 activity phrases that had been published as ingredient
synonyms, retaining them as rejected provenance. It separates mapping evidence
from unrelated role/component findings and withdraws earlier approvals that
overstated source scope. The supported selection includes reviewed `skos:exactMatch` and form-specific
`skos:broadMatch` rows. To find the asymmetric mappings in a release, filter
`ingredient_mappings.sssom.tsv` for `predicate_id = skos:broadMatch`. Preserve
the direction from the MIM subject to the broader external concept. Other relations remain
withheld unless their exact current rows have explicit review support. A withheld decision can reflect missing evidence rather
than a false assertion.

The #875 receipt replaces the Na2HPO4·7H2O parent mapping and local registry
identity with one exact NCIT:C61946 mapping. That row remains withheld pending
mapping-specific review; its unresolved chemistry and BUFFER claims remain open.

The #1004 receipt replaces five carnitine salt rows with one exact NCIT:C216679
row, preserves the duplicate as a rejected tombstone, and removes the wrong
free-carnitine CAS and aliases. The corrected salt mapping remains withheld.
Retargeting NLDM's component reference changes its owner bytes, so its mapping
and all 68 component/role approvals also withdraw. Its original validation stamp
remains historical provenance; it does not approve the changed owner.

The #1005 receipt preserves a distinct local identity for sn-glycerol 3-phosphate
lithium salt and its broad CHEBI:15978 parent mapping. It removes the free-acid
CAS exact identity and the generic glycerol-phosphate alias, while preserving
the original #390 explanation, validation stamps and source tokens. The
supplier's free-acid CAS remains procurement metadata and a local registry
display token; it does not establish salt stoichiometry or structure. Both
surviving mappings stay withheld, and the provisional CARBON_SOURCE claim and
historical mixed/role findings remain open.

Review is agent-assisted and includes adversarial review; structural validation
alone is not scientific approval. Source confidence and earlier validation
annotations are preserved, including the open confidence-provenance question
[#662](https://github.com/CultureBotAI/MediaIngredientMech/issues/662). They are
not newly calibrated probabilities. This release does not approve ingredient
roles, components or downstream media regeneration.

## Withdrawal-only release boundary (2026-12-03)

The default standalone commands first replay the unchanged frozen #1265 review
against an immutable capture of Git commit `f1040cf7ab66d14326e592a50596058fa6ec6f45`
(tree `00f23dc4a2139d80acf7c400d65bb01bf16d8674`), then apply
`conf/sssom-release-withdrawals.json` through
`mediaingredientmech.export.reviewed_sssom_release`. The layer binds exactly 16
source positions to complete row hashes, unchanged owner hashes, reasons and
committed negative evidence. It can only withdraw SUPPORTED rows. Promotions,
missing/extra/duplicate positions, stale historical rows, changed captured owners
and altered evidence are refused. The historical proof, canonical source and graph/companion decisions
are not edited. Read the generated manifest and package README for the actual
supported and withheld counts at the selected commit.
The five alias-only rows remain unchanged; see the
[release notes](sssom-release-20261203-notes.md).

The default exporter requires a fresh output directory so earlier attempts are
retained. Use a different `output` argument for subsequent builds. The separate
ordinary post-migration review command remains unchanged.

Current record edits do not invalidate that historical proof. Current approval
requires an identical complete row (including literal row bytes), unchanged
owner bytes, an unambiguous active permanent identity and unchanged prefix and
predicate context. New/changed rows and changed/missing owners are WITHHOLD;
removed source rows are explicitly retained as withdrawn historical payloads in
`manifest.json`, not reinserted into the current source. Added records without
rows are recorded as unreviewed inventory changes, never invented mappings.
No current edit promotes a row. All inputs and record membership are checked
again before and after output. Ordinary invalid-file/security/schema guards
remain in force. Changed bytes during an export are refused as a race, not
treated as a new curation decision.

CI replays the pinned historical mapping and companion reviews. It also checks the
current successor review, builds the candidate SSSOM package, and checks the
scoped ingredient cohort. Each artifact has its own review scope. KG-Microbe
integration requires a separate consumer check.

`just package-reviewed-sssom <new-directory>` builds a local candidate from a
clean producer commit: the four native products, old-to-new subject-ID table,
README, licence text, SHA256SUMS and a deterministic gzip/tar archive with a
separate archive checksum. The README names that exact commit. SHA256SUMS covers
the seven payload files and is itself included in the archive with fixed
timestamps, modes and owners; it does not hash itself or the archive.
This does not publish a release. Two clean builds must agree byte for byte, and
an eventual publication must be rebuilt from the approved merged main commit.

To reproduce the December successor, pass its mapping review explicitly to
both the build and validation commands. The one-argument recipe selects the
historical review. [Successor package commands](CURRENT_REVIEWED_EXPORTS.md#explicit-december-successor-selection)

### Land and verify the qualified December release

The four-ingredient publication needs the original intake and qualification
operator in the ancestry of the final release checkout. Check the merge method
on the active queue for `main` before enqueueing. Its December 11 configuration
uses `SQUASH`. When the required commits exist only on the incoming branch, a
squash leaves them outside the landed commit's ancestry even if the reviewed
and landed trees are identical. An owner-coordinated queue landing using
`MERGE` can retain the original parents and the required CI checks. Once those
commits are ancestors of `main`, later squashes preserve that ancestry.
[Queue rules](https://github.com/CultureBotAI/MediaIngredientMech/rules/22994916) · [Landing decision](https://github.com/CultureBotAI/MediaIngredientMech/issues/2059)

After owner approval and landing, use a clean, full-history checkout at the
release PR's actual merge commit. If an earlier acquisition left a checkout
shallow, retain its evidence and start from a fresh full-history checkout.
Set `APPROVED_MAIN` to its recorded full SHA. The first-parent check also
works if `main` has advanced.

```bash
set -euo pipefail
: "${APPROVED_MAIN:?Set the approved landed main commit}"
test "$(git rev-parse --is-shallow-repository)" = false
git fetch --no-tags origin refs/heads/main
test "$(git rev-parse --verify HEAD)" = "$APPROVED_MAIN"
git --no-replace-objects rev-list --first-parent FETCH_HEAD | grep -Fx "$APPROVED_MAIN" >/dev/null
git --no-replace-objects merge-base --is-ancestor 783620bbf7b891aca8e849891b40f255c98f6e98 HEAD
git --no-replace-objects merge-base --is-ancestor e16099f31eeea8d902698e677a66a8ace5deb7ff HEAD
```

Acquire the separately tagged historical inputs in the release checkout. The
first command authenticates the frozen December package proof. The next two
acquire the historical graph proof and the structured-review bases.

```bash
set -euo pipefail
uv run --frozen python scripts/fetch_native_proof_history.py --manifest conf/frozen-release-proof-history.json
uv run --frozen python scripts/fetch_native_proof_history.py
uv run --frozen python scripts/fetch_review_history.py
test "$(git rev-parse --is-shallow-repository)" = false
```

Then verify the qualified transition, current paired review and full graph on
that checkout. Use the pinned, disjoint historical checkout required by the
paired review, the private original transition evidence, and the authenticated
private Git object store available to the verifier. The post-push merge-integrity
checker skips multi-parent commits. Its exit status alone cannot establish these
results. [Historical checkout and paired review](CURRENT_REVIEWED_EXPORTS.md) ·
[Qualified transition](QUALIFIED_SEMANTIC_RELEASE.md) · [Private historical acquisition](https://github.com/CultureBotAI/MediaIngredientMech/issues/2054) · [Current graph](CURRENT_SEMANTIC_GRAPH.md)

For the two final builds, set `ARTIFACTS` to a durable absolute output directory
outside the checkout with fresh `first` and `second` destinations. Use the
successor review that was assessed against the corrected source. Validate both
packages and compare every file, including the archive, before publishing.

```bash
set -euo pipefail
: "${APPROVED_MAIN:?Set the approved landed main commit}"
: "${ARTIFACTS:?Set a durable release output directory}"
review=reports/successor_sssom_20261208/mapping-review.json
for build in first second; do
    test "$(git rev-parse --verify HEAD)" = "$APPROVED_MAIN"
    just package-reviewed-sssom "$ARTIFACTS/$build" "$review"
    uv run --frozen python -m mediaingredientmech.export.sssom_release_package \
        --output "$ARTIFACTS/$build" --review "$review" --validate-only \
        > "$ARTIFACTS/$build-validation.json"
done
test "$(git rev-parse --verify HEAD)" = "$APPROVED_MAIN"
diff -qr "$ARTIFACTS/first" "$ARTIFACTS/second"
cmp "$ARTIFACTS/first-validation.json" "$ARTIFACTS/second-validation.json"
```

Before attaching assets, compare the source and successor review digests with
the values recorded in the approval of the corrected selection. Both builds can
reproduce the same older selection. Use the digests from that approval.

```bash
set -euo pipefail
jq -e --arg source "${APPROVED_SOURCE_SHA256:?}" --arg review "${APPROVED_REVIEW_SHA256:?}" \
    '.source_sha256 == $source and .review_sha256 == $review
     and .successor_selection.mapping_review_sha256 == $review' \
    "$ARTIFACTS/first/manifest.json" >/dev/null
```

### Publish the versioned downloads

After publication approval, use the approved new `mim-sssom-YYYY-MM-DD` tag
at `APPROVED_MAIN` and the reviewed release notes. Create the release as a draft
against that tag and attach every file from the first validated build. The
package includes the supported and withheld tables, dispositions, ID migration,
manifest, licence, README, both checksum files and the archive.

```bash
set -euo pipefail
repo=CultureBotAI/MediaIngredientMech
: "${RELEASE_TAG:?Set the approved version tag}"
: "${RELEASE_NOTES:?Set the path to reviewed release notes}"
[[ "$RELEASE_TAG" =~ ^mim-sssom-[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]]
test -s "$RELEASE_NOTES"
receipt="$ARTIFACTS/first-validation.json"
verifier=scripts/adhoc/verify_versioned_sssom_download.py
python3 "$verifier" "$receipt" "$APPROVED_MAIN" local "$ARTIFACTS/first"

# Create this one approved tag if absent. A conflicting ref requires investigation.
remote="https://github.com/$repo.git"
ref="refs/tags/$RELEASE_TAG"
if git ls-remote --exit-code --refs "$remote" "$ref"; then
    echo "Checking existing version tag"
else
    status=$?
    test "$status" -eq 2
    git push --no-follow-tags "$remote" "$APPROVED_MAIN:$ref"
fi
test "$(gh api "repos/$repo/commits/refs%2Ftags%2F$RELEASE_TAG" --jq .sha)" = "$APPROVED_MAIN"
gh release create "$RELEASE_TAG" --repo "$repo" --verify-tag --draft \
    --target "$APPROVED_MAIN" --title "$RELEASE_TAG" --notes-file "$RELEASE_NOTES" \
    "$ARTIFACTS/first/"*
release_id=$(gh release view "$RELEASE_TAG" --repo "$repo" --json databaseId --jq .databaseId)
python3 "$verifier" "$receipt" "$APPROVED_MAIN" download "$RELEASE_TAG" "$release_id" \
    draft "$ARTIFACTS/draft-download"
gh api --method PATCH "repos/$repo/releases/$release_id" -F draft=false -f make_latest=true
python3 "$verifier" "$receipt" "$APPROVED_MAIN" download "$RELEASE_TAG" "$release_id" \
    public "$ARTIFACTS/public-download"
```

For an interrupted upload, inspect the existing draft and its attachments at
the approved tag. Upload any missing files individually from the validated
build. A conflicting file needs investigation before publication. Use a fresh
download directory for each retry and retain the earlier evidence. Record the
public release URL, landed commit and verified archive SHA-256 for KG-Microbe.
Coordinate a single publisher for the interval between draft verification and
publication. The API checks and publication are separate requests. The final
public download verifies what consumers can retrieve after the state change.

### Historical proof retention after squash

`conf/review-history.json` continues to bind the existing structured-review
archives. The native graph regression has an additional exact historical
consumer, declared in `conf/native-proof-history.json`. The published lightweight
archival tag `review-source/20261110-4f57a1f3` points at
`4f57a1f3a9ed6b20d2c103c4e7f46d14c6b571f5`.
`python scripts/fetch_native_proof_history.py` verifies the exact public
advertisement, refuses conflicting refs, and acquires only that tag without
force or changes to HEAD, the index or FETCH_HEAD. It verifies the historical
native files and the current test consumer against their declared hashes.
CI runs it before pytest so the graph-history test retains its exact source
even after a squash. A local-only branch is not sufficient for a fresh CI clone.

The immutable release capture additionally requires the published lightweight
tag `review-source/20261203-f1040cf7` at the full commit above, declared in
`conf/frozen-release-proof-history.json`. Acquisition
uses the same exact-ref checks without a shallow fetch, preserving ancestry.
Private negative observations in `withdrawal-evidence.json` explicitly identify their
unpublished source revision; embedded observations do not make it public.


### Frozen checker and current row context

The historical proof executes the saved `src/` at the pinned Git revision in
an isolated interpreter, including native child invocations. Current working
checker code cannot replace that proof. Captures include the pinned
`MAPPING_SEMANTICS.md`. They are built in a private sibling staging directory
and atomically renamed only after completion. An interrupted build remains as
`.building-*` evidence and a normal retry creates a new stage. If a completed
capture is damaged, preserve it by renaming that exact directory to a new
inspection name, then retry; never delete or silently repair its evidence.
The v2 capture layout leaves earlier captures untouched. First-time builders
share an exclusive capture lock and recheck the destination after taking it;
concurrent workers reuse the completed capture without creating duplicate stages.
Unexpected files or symlinks under the saved `src/` are refused, before and after
checker execution. Interrupted stages remain preserved as evidence.

Current approval compares each row's populated fields, literal original-column
cells, used prefix expansions and used extension definitions. Empty added
columns and unused prefixes/extension definitions carry no assertion and do not
withdraw unrelated support. Populating a new column requires new review.
The effective license, subject_source, subject_type, predicate_type and object_type defaults, predicate
semantics and complete mapping-semantics document are also bound. An unreadable
mint/lifecycle registry is an error, not an empty supported set; export, export
validation and packaging all refuse zero supported rows. Namespace or policy changes therefore cannot
silently produce a successful empty release.

The later import PR must bring a list of the exact reviewed versions of
`MAPPING_SEMANTICS.md`, with their hashes and review evidence, before changing
which policy bytes can inherit support. The present release accepts only the
frozen version. Editing that document withdraws inherited support and the
zero-supported guard refuses export; it never approves a new policy implicitly.

The required `pytest` job runs the entire suite with four pytest-xdist workers
and `--dist loadfile`, preserving module fixtures in one worker. Coverage is
combined across workers and the maintained-package floor stays at 35 percent.
No test selection or failure suppression is introduced. Local reproductions
must use the same pinned xdist 3.8.0 and retain failed temporary directories
(`tmp_path_retention_policy=failed`, `tmp_path_retention_count=1`).

Release-note counts and the comparison with `mim-sssom-2026-09-21` are generated
from the pinned prior source/review and actual current selection. The comparison
uses permanent subject, predicate and object after legacy-ID translation; it
does not claim byte-identical annotations. The replacement data licence is
CC BY 4.0, while the earlier CC0 artifacts retain their original licence.
