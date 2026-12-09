# Priorities from the actual MediaDive graph

Of the 25,712 MediaDive ingredient occurrences emitted with external identifiers, **22,860 point to targets that occur exclusively in the withheld MIM table**. These are 421 provider IDs and 321 target IDs. The source census for this rehearsal credits zero verified external occurrences. This [ranked table](endpoints.tsv) joins the emitted target to both MIM release partitions. A positive join identifies owner candidates for a separate source decision. [Ordinary KG-Microbe graph](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2011) · [MIM successor release](https://github.com/CultureBotAI/MediaIngredientMech/pull/1815)

| Emitted external target in the MIM release | MediaDive IDs | Ingredient occurrences |
|---|---:|---:|
| Only withheld assertions | 421 | 22,860 |
| At least one eligible exact owner | 274 | 2,143 |
| Supported rows but no eligible exact owner | 1 | 2 |
| Target absent from both partitions | 53 | 707 |
| Total | 749 | 25,712 |

For an eligible owner, the owner-target pair must have a supported exact assertion and be free of withheld or nonexact assertions for that pair. Other owners of the target can have their own holds. The complete ordinary census covered 35,133 original occurrences. These four groups cover only occurrences with emitted external endpoints. [Machine-readable totals](summary.json)

## First source decisions

| Original ingredient | MediaDive ID | Original occurrences | MIM owner for review | Held release position |
|---|---:|---:|---|---:|
| Yeast extract | 16 | 1,876 | MIM:0002661 | 2,976 |
| NaCl | 43 | 1,654 | MIM:0001837 | 2,048 |
| Calcium chloride dihydrate | 7 | 1,443 | MIM:0000551 | 608 |
| Magnesium sulfate heptahydrate | 8 | 1,252 | MIM:0001681 | 1,888 |
| Ammonium chloride | 42 | 1,128 | MIM:0001877 | 2,091 |

Together these five account for 7,353 original positions. Review the actual source material, preparation and hydration before selecting the permanent MIM fallback. Yeast extract needs a decision about the whole material. For NaCl an independently reproduced single-coordinate canary checks the source, owner and retained external hold. [NaCl canary](https://github.com/CultureBotAI/MediaIngredientMech/pull/1831)

For a positive external-ID trial, prioritize source 12, iron(II) sulfate heptahydrate. Its emitted CHEBI:75836 has eligible owner MIM:0001089 and occurs 409 times. Check the provider's exact material and coordinate context, the reviewed mapping and the archived endpoint. Keep source identity evidence with each accepted occurrence. [Production endpoint rule](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)

## Reproduce

The script requires the December 8 release, the original MediaDive solutions and the composed water source census at `9b630e88abdfeb6d722d38ef8905ec010a5957f8`. It verifies all three file digests and reconciles the original per-source counts before classifying the emitted targets. The M5 and local one-source checks matched on source 43. The complete tables also matched (SHA-256 `fae147c6b7df4475107fd6ad63c9e4cf0bd578acb2be098a3b76c294b9d13025`). All 749 external source rows also match the preceding 129-reviewed-occurrence build. The new ordinary census accepts 134 permanent-MIM positions and leaves 34,999 without current source identity evidence.

```sh
python scripts/adhoc/prioritize_withheld_mediadive_endpoints.py --release "$MIM_ARCHIVE" --census "$KG_CENSUS" --solutions "$ORIGINAL_SOLUTIONS" --source-id mediadive.ingredient:43
python scripts/adhoc/prioritize_withheld_mediadive_endpoints.py --release "$MIM_ARCHIVE" --census "$KG_CENSUS" --solutions "$ORIGINAL_SOLUTIONS" > "$NEW_TSV"
cmp "$NEW_TSV" reports/successor_sssom_20261208/withheld-graph-priorities/endpoints.tsv
```
