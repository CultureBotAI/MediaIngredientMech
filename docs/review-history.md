# Historical review bases in fresh checkouts

`conf/review-history.json` records the exact public Git bases, archival tags and
unchanged YAML/Markdown hashes for the eight CultureMech intake reviews from
[PR #1460](https://github.com/CultureBotAI/MediaIngredientMech/pull/1460).
Their original `source.git_revision` values survive the squash merge:

| Base | Required public tag | Reviews |
| --- | --- | --- |
| `fda3e6db69f4f379983d99d923192b171de1f390` | `review-source/20261117-fda3e6db` | First source-bindings review |
| `557d2bd45347ccc87e1daf49119524f82c9743ed` | `review-source/20261117-557d2bd4` | Other seven reviews listed in the manifest |

These tags implement the archival policy from
[#862](https://github.com/CultureBotAI/MediaIngredientMech/issues/862) and the
specific follow-up [#1549](https://github.com/CultureBotAI/MediaIngredientMech/issues/1549).
Publishing them is a separate maintainer operation: adding this manifest or
running its acquisition helper does **not** publish a remote tag.

Before merging this CI change, maintainers must retain both exact bases under
the listed public tags. The already-public `refs/pull/1460/head` at
`53b7237e941534ce53493fce705ef954d143f90d` can supply the original history in an
isolated checkout. Verify that exact head and that both bases are ancestors
before creating the tags. Do not take a similarly named topic branch, another
source checkout, or a current review revision as a substitute. Tag publication
requires its own review and authorization; it is not performed by CI.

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
acquisition. All eight reports remain `working_tree` attestations; finding the
original base does not establish that their input bytes were committed or
grant scientific, source, or release approval. A `git_commit` claim must still
match the historical file bytes. YAML and Markdown remain immutable.

Focused tests create a fresh shallow clone of a synthetic squash commit with
eight reviews and no historical topic branch. They demonstrate native refusal
before restoration, missing/wrong archive refusal, successful exact restoration
with all sixteen files unchanged, and rejection of false committed-byte claims.
The real eight manifest pairs are also checked against their original HEAD bytes.
