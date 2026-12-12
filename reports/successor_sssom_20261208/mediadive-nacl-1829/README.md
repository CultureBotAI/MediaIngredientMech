# MediaDive sodium chloride source canary

One of the 1,654 original MediaDive sodium chloride positions is ready for a source-to-MIM decision. The standalone and embedded source records agree at `mediadive.solution:171#recipe/3`. Both the provider catalogue and the ordinary KG-Microbe graph identify CHEBI:26710. The current reviewed release withholds that external assertion at position 2,048 because its exported synonyms include a concentration-specific preparation. The supported partition contains zero rows for this pair. The proposed permanent owner is MIM:0001837. [Review issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1829)

The native owner file and active mint entry agree. The original ingredient carries no attribute or condition, and the matched parent has no steps, additional solutions or medium description. There is one embedded copy. The M5 and local runs produced identical evidence (SHA-256 `8425993681249ff9b3a51b8e72cb63b610eebbd56dce5defbf2f91699b912c91`). The [receipt](canary.json) includes the literal source and parent digests, the inherited external hold and the current graph census. It adds zero accepted source bindings. Review each of the remaining original positions against its own context. [KG-Microbe acceptance gate](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)

To reproduce the canary, use the December release checkout, the original MediaDive JSON files, the retained provider catalogue, the reviewed MIM archive, and the ordinary edge table and census at KG-Microbe `4a632db9ca812303a6d30cb0442d3405603092ba`. The checker validates every input against the frozen digest before reading the material.

```sh
PYTHONPATH=src python scripts/adhoc/review_mediadive_nacl_coordinate_1829.py \
  --originals "$MEDIADIVE_RAW" --catalogue "$CATALOGUE" --release "$MIM_ARCHIVE" \
  --edges "$MEDIADIVE_EDGES" --census "$INGREDIENT_CENSUS" --mim-root . > "$NEW_RECEIPT"
cmp "$NEW_RECEIPT" reports/successor_sssom_20261208/mediadive-nacl-1829/canary.json
```
