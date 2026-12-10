# Historical review bases in fresh checkouts

The native structured-review gate reopens each review at its declared Git base.
The acquisition manifest pins twelve unchanged YAML/Markdown pairs across four
bases. Eight reviews cover the CultureMech intake. Four more cover the December
successor. [CultureMech intake](https://github.com/CultureBotAI/MediaIngredientMech/pull/1460) · [Successor integration](https://github.com/CultureBotAI/MediaIngredientMech/pull/1999)

| Git base | Archival tag | Declared reviews |
| --- | --- | --- |
| `fda3e6db69f4f379983d99d923192b171de1f390` | `review-source/20261117-fda3e6db` | First CultureMech source-bindings review |
| `557d2bd45347ccc87e1daf49119524f82c9743ed` | `review-source/20261117-557d2bd4` | Seven further CultureMech intake reviews |
| `d557de2d66fe8fed5b0a37bcca9d5cc9cb533958` | `review-source/20261114-d557de2d` | Primary, skeptical and technical reviews of twelve source corrections |
| `1aadd0e69040c2a331b8e1e6c009fcdd921b36c0` | `review-source/20261209-1aadd0e6` | Mapping review covering 217 changed owners |

The two November 17 tags are published. The November 14 and December 9 tags
are proposed lightweight refs requiring separate owner authorization and
publication at the exact commits shown. The integration commit and CI
acquisition do not publish remote refs. Both bases are present in the original
successor history at `13f0ce2b03a56a227da4f863a10abb56326c448d`. The
manifest gives each base its own public ref so acquisition can verify it
independently after a squash.

This follows the archival policy in [#862](https://github.com/CultureBotAI/MediaIngredientMech/issues/862)
and the original CultureMech acquisition in [#1549](https://github.com/CultureBotAI/MediaIngredientMech/issues/1549).

Fresh checkouts run:

```bash
uv run --frozen python scripts/fetch_review_history.py
just test-record-reviews
```

The helper accepts no repository URL or ref from a caller. It verifies each
declared tag against the fixed public CultureBotAI/MediaIngredientMech
repository, fetches its exact commit if needed, and retains only that local
archival ref. Missing public tags, wrong targets, conflicting local tags,
changed review bytes and failed or timed-out Git probes stop the command.
There is no fallback to a PR ref, topic branch, local source worktree, or
unverified current revision. Existing tags are never overwritten. Ordinary
CI checkout still uses full history for the trusted append-only comparison
base and other native prerequisites.

The existing `scripts/record_review.py` provenance checks run unchanged after
acquisition. Eleven reviews declare `working_tree`: the original Git base
can be verified, while their input hashes remain reviewer attestations.
The changed-owner review declares `git_commit`, so every declared historical
input must match its Git blob. Acquiring the history confers no additional
scientific or release approval. YAML and Markdown remain immutable.

Focused tests create a fresh shallow clone of a synthetic squash commit with
eight reviews and no historical topic branch. They demonstrate native refusal
before restoration, missing/wrong archive refusal, successful exact restoration
with all sixteen files unchanged, and rejection of false committed-byte claims.
The real four-base manifest is checked against all twelve native review pairs, their declared source states and the 24 committed YAML/Markdown files.
