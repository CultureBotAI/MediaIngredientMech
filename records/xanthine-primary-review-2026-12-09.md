# Xanthine full-row primary review

Reviewed the exact 13-field proposal at MIM #1903 / `8f5732360`, row SHA256
`167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991`, in a separate
M1 worktree on branch `review/xanthine-full-row-primary-20261209`.

The structured scientific decision is `pass_with_limitations`, supporting the
selected MIM 9H representation with its documented native grade and annotation
semantics. The six chemical names have direct ChEBI support. Historical ChEBI
related synonyms remain related evidence, and the shared CAS is a display
annotation. They do not uniquely establish a supplied tautomer. The generated
0.9 is the deterministic manual-curation grade, not a measured probability or
evidence of improvement over the historical 0.8.

The helper `scripts/adhoc/inspect_xanthine_primary_1903.py` authenticated the
candidate, immutable generated row, December archive and old KG manifest b02;
confirmed that only the comment changed; checked individual/aggregate owner
agreement; and reopened the persisted report. Its output is
`reports/xanthine_primary_1903/inspection.json`. The source inputs remain intact.

The public ChEBI 17712 retrieval was the canary: its persisted nonempty JSON
identified the expected 3-star record. The same retrieval command then obtained
48517 and 15318; the helper verified all three identities and relevant fields.
Raw captures remain in `.temp/xanthine-primary-1903/` and have hashes in the
report. No source artifacts were shared externally. The shared-literature
catalog and fetch route returned no verified selected object. CAS Common
Chemistry's public page was unavailable; no licensed CAS content was copied.

Validation: physical provenance inspection passed; the native strict owner
validator scanned one file with zero errors; structured review validation and
immutable save passed; Ruff and `git diff --check` passed. The pinned KG source
and focused test definitions were read without claiming an executed consumer
qualification. No production data, release dispositions or enrollment index
were changed.

Saved scientific review:
`reviews/structured/20261209T191653Z-xanthine-full-row-primary/review.yaml` and
its derived `review.md`. It contains no scientific findings requiring curation.

Draft PR: https://github.com/CultureBotAI/MediaIngredientMech/pull/1921, stacked
on the candidate branch for #1903. A separate read-only review of commit
`903d5770ce342371a8905aa4ed53aa35e18d9689` checked the full diff, source limits,
hash binding, preserved input files, output handling and rendered review. No
actionable findings were identified, so no new issue was filed.

A second execution of the final helper wrote a fresh private output and
reproduced the committed inspection report byte for byte (`cmp`, exit 0),
SHA256 `a4f8914d298559b328c93ad6359d8c6c8e43d4cac87e58c7beb09c24330a98d9`.
The complete candidate JSON and TSV hashes were rechecked after the review.
