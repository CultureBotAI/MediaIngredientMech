# Combined December source rehearsal

The ordinary unified build and membership writer reproduced all three M5 tables byte for byte on M1. The comparison checked every column of every data row in order, each header, and the SHA-256 of the complete file. [Product checksums](combined-source-products.json)

| Product | Rows | Meaning |
| --- | ---: | --- |
| Unified ingredient mapping | 4,170 | Ingredient spellings across 15,915 CultureMech records |
| Recipe membership | 201,486 | Ingredient–recipe pairs covering 948 identifiers and 15,520 recipes |
| Unknown membership identifiers | 56 | Excluded identifiers covering 756 distinct identifier–recipe pairs |

Across the five reviewed groups, 36 source occurrences use the permanent magnesium owner and 42 abstain. The six related external SSSOM assertions retain their December holds. Across all spellings the resolver reports 2,918 `MAPPED`, 1,128 `UNMAPPED`, 99 `TERM_ID_NO_MIM`, 12 `CHEBI_NO_MIM`, 8 `REJECTED`, 3 `MIM_OWNER_ONLY` and 2 `SOURCE_ABSTAIN`. The original source-level and membership receipts both reproduced in full. Final KG-Microbe archive admission and its graph readback remain outstanding. [Source decisions](reviewed-unified-source-owners.json) · [Membership readback](reviewed-recipe-membership.json)

The integration tree `f3792ad268147c147b386e6d5caa4609a938802e` combines the aggregate timestamp and occurrence-reader changes. Commit `acdf08af9636b700d1d177fe8c191503621d2088` installed the five reviewed source decisions. Claw was `8c0f77a6080e652df0e1e794f4617936af1a55bf`. CultureMech was `13c710defa9eddf17dab531f40b915e449f68663`, with normalized recipe tree `51a8acb97ff9b29f1615e49895c29cd453b63a9f`. M1 used the original M5 occurrence file at SHA-256 `e04bc9c22ee753e8456cd6aa7a972b7e6d3c2f114427c87aad44c09e38be236a`. The first run exercised all five decisions through the ordinary command on 78 original records selected from that file. It produced 162 spellings and passed the source rejection gate. The full run counted 201,119 root occurrences and 8,211 inline-stock occurrences.

The historical M5 stamp and the initial M1 stamp differed only in `stamped_at`. For the reproducible run, the ordinary stamp used the committer timestamp of the source-selection commit, `1796801932`. UTC and Pacific/Auckland both produced sidecar SHA-256 `66fbed1e180a52d899b9d7745ab31eba8b5b3d01f0df2370c1e94232acda41b8`. A malformed epoch was refused before the existing sidecar changed. [Timestamp finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1792)

## Reproduction

Use an isolated copy of the candidate and the pinned Claw and CultureMech checkouts. The Claw environment must be available under its `.venv`. Put the original M5 `ingredient_occurrences.tsv` and three comparison tables in `INPUTS`. For membership, put a copy of that same occurrence file at `OCCURRENCES` inside a checkout of the recorded CultureMech commit so the writer records the correct source revision. The canary directory must be new. Run these commands in the candidate root.

```sh
python scripts/adhoc/rehearse_combined_source_products.py --mim . --inputs "$INPUTS" --culturemech "$CULTUREMECH" --canary "$CANARY"
just rebuild-unified "$CLAW" "$CANARY"
SOURCE_DATE_EPOCH=1796801932 just rebuild-unified "$CLAW" "$CULTUREMECH"
just check-unified-freshness
just check-unified-rejections
just build-membership "$OCCURRENCES"
python scripts/adhoc/rehearse_combined_source_products.py --mim . --inputs "$INPUTS" --culturemech "$CULTUREMECH"
python scripts/adhoc/readback_unified_source_owners.py . "$CLAW" "$CULTUREMECH" "$OCCURRENCES"
python scripts/adhoc/readback_reviewed_hydrate_membership.py "$OCCURRENCES" "$CULTUREMECH"
```
