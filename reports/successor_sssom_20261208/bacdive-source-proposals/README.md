# BacDive tested substrates in the December MIM candidate

All 131 previously proposed BacDive source links have an existing permanent MIM owner on the December candidate. For each source, its original catalogue row, native tested-substrate spelling and native ChEBI identifier agree with the proposed owner. That owner still uses the ChEBI identifier as primary and holds the sole supported exact MIM assertion to that target in this candidate. The full BacDive material inventory contains 1,118 keys. These 131 source links still require selection in ordinary KG-Microbe construction. [Source inventory](https://github.com/CultureBotAI/MediaIngredientMech/pull/1696) · [Build integration](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002)

The 131 source keys identify 130 distinct MIM owners and 130 ChEBI targets. Two original catalogue spellings, `Salicin` and `salicin`, have separate source keys and both point to MIM:0002232 and CHEBI:17814. Preserve both original source records. [Independent count review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1758)

| Owner comparison with the earlier release | Source keys | Distinct MIM owners | Next action |
|---|---:|---:|---|
| Identical owner bytes | 71 | 71 | Enroll the original provider-to-MIM claim after source-level review. |
| Changed owner bytes | 60 | 59 | Verify the inventory category and curation-history delta before enrollment. All other top-level fields agree. |

For the source canary, the original catalogue and native tested-substrate spelling both identify (-)-quinic acid. The candidate contains permanent MIM:0000002 and supported exact assertion 2 to CHEBI:17521. Existing resolved ChEBI endpoints can retain their native identity. Use a MIM endpoint for a source material when its specific identity is reviewed and mapped external identifiers would lose its material scope. Preserve each original provider key and tested-substrate role in the build evidence.

The [row ledger](proposals.tsv) includes a hash of the exact source key, the original proposal evidence digest, both owner digests and the December SSSOM position. Source-level acceptance and graph occurrence coverage have yet to be measured by the ordinary BacDive producer. A tested substrate record by itself gives no recipe membership for an unmatched BacDive medium.

## Reproduction

Use the frozen source inventory, the original BacDive `assay_kits_simple.json` material catalogue, and a MIM clone containing revisions `865c13d8e6be03144d555babcc4e916ba98eef68` and `783620bbf7b891aca8e849891b40f255c98f6e98`. The M5 review checkout imported the earlier release's content-addressed ingredient Git subtree (`17eac22a4a30a0d0ed1f8d0c4e6a654ad6985ef2`). The original provider catalogue and substrate vocabulary were read on M5. The one-source canary and the full two-machine comparison produced identical ledgers.

```sh
PYTHONPATH=src python scripts/adhoc/check_successor_bacdive_source_proposals.py --inventory "$INVENTORY" --catalogue "$CATALOGUE" --only-source 'bacdive.material-label:%28-%29-quinic%20acid' --output .temp/bacdive-canary
PYTHONPATH=src python scripts/adhoc/check_successor_bacdive_source_proposals.py --inventory "$INVENTORY" --catalogue "$CATALOGUE" --output .temp/bacdive-all
cmp .temp/bacdive-all/proposals.tsv reports/successor_sssom_20261208/bacdive-source-proposals/proposals.tsv
cmp .temp/bacdive-all/summary.json reports/successor_sssom_20261208/bacdive-source-proposals/summary.json
```
