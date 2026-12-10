# December ingredient downloads and mapping release replay

The December membership input and the flat exports came from different revisions. Regenerating the lists and browser from the combined source at `fe14f9b8453a9b5818b6bc260146f03eb63b56fa` changed statistics for 46 permanent records. Forty-three records have a changed occurrence total, 43 have a changed recipe count and four have a changed source for the counts. Those sets overlap. All other record fields, the complete ordered inventories and the label index matched. [Download refresh](https://github.com/CultureBotAI/MediaIngredientMech/issues/1817)

| Browser occurrence count source | Previous | Regenerated |
|---|---:|---:|
| Recipe membership | 954 | 952 |
| Recorded on the ingredient | 2,099 | 2,101 |
| Missing | 6,927 | 6,927 |
| Unknown | 0 | 0 |

The complete CSV, JSON and browser comparisons on M1 and M5 produced the same JSON report, SHA-256 `00bb97f6f2de01f1ce40088931c7af5256463406f50f8134b87084d2b93e1870`. To reproduce it, run `python scripts/adhoc/compare_flat_occurrence_refresh.py <previous-download-directory> <regenerated-directory>`. Both directories must contain the six flat CSV/JSON lists and the browser catalog. The mapped and complete Markdown lists also needed new occurrence totals. The repaired list coverage check recovered 15,459 curated labels and all 9,980 permanent IDs. The site build verified 9,980 ingredient pages and 9,980 permanent-ID resolver pages.

M5 rebuilt the reviewed SSSOM from the same combined source. Its supported, withheld, disposition and migration tables, license and manifest match the frozen release candidate byte for byte. Native schema validation read all 8,312 supported and 1,308 withheld mapping rows. The archive identifies its producer in the README, so the new archive digest is `6fe2efef63748128d25528196dab3ceca8a60e77d5d83adfe492c275fc5501c8`. Existing downstream selections bound to the earlier archive continue to use its original digest. [Frozen release candidate](https://github.com/CultureBotAI/MediaIngredientMech/pull/1704)

At producer `143f9de272463c7bddd85c94a2121d0c8ec94a37`, independent builds in Los Angeles and Tokyo time zones produced eleven byte-identical files. Both used the combined input revision's Unix commit time. Run these commands from the repository root with a fresh `out` directory. [Freshness regression](https://github.com/CultureBotAI/MediaIngredientMech/issues/1818)

```sh
export SOURCE_DATE_EPOCH=1796806186
uv run --frozen python scripts/export_lists.py --output-dir out --format all
uv run --frozen python scripts/browser_export.py --output out/ingredients.json
(cd out && shasum -a 256 -c ../reports/successor_sssom_20261208/flat-downloads.sha256)
```

The full canonical source validator reproduced 81 findings on 78 distinct rows. M5 checked the six applicable namespace inputs using the finalized ChEBI, ENVO, FOODON and UBERON tables and the original BTO and MICRO stubs selected for the ordinary graph. Its complete rejection table matched the frozen receipt, SHA-256 `00ace5792b276786a124d376460336a671f1dc53e510089c7690c73b297b85d5`. Every affected row is withheld. The separate current KGX exporter stops at MIM:0002957, a registered owner without a canonical SSSOM row. Both results remain tracked for production. [Repository release gates](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431)

At assembly revision `20f81431b15cf2671c1e1092b572900bcb6c4920`, both published ingredient visualizations still carried older occurrence data. On M1 the ordinary metadata refresher updated the same 42 of 8,798 nodes in each file. Forty nodes changed their recipe counts, 40 their occurrence totals and three their count source. These groups overlap. A one-file canary and the subsequent two-file run produced identical UMAP bytes. Regenerating both published files at their ordinary paths reproduced both checked outputs. Every other node field, layout coordinate and position matched the original Git blobs. The strict visualization check found zero remaining mismatches. [Metadata finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1996)

From a checkout containing the baseline Git commit, verify the published JSON with `python scripts/adhoc/check_successor_visualization_refresh.py docs/data` and `python scripts/check_visualization_currency.py --strict`. The release branch also passed Ruff, Black and mypy across all 104 maintained Python files, and 142 occurrence, visualization and export regression tests passed on M1. [Static check finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1995)
