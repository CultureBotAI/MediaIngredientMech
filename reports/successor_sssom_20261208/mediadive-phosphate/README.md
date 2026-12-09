# Potassium dihydrogen phosphate in the successor source review

The December provider archive supported MediaDive ingredient 11 as MIM:0001400. The successor owner retains the preferred term KH2PO4 and the grounding CHEBI:63036. Its updated synonym curation excludes generic phosphate wording, dibasic phosphate and two concentration-bearing labels. The successor's ordinary MediaDive graph still uses the provider ID for all 1,311 occurrences. [Existing source decision and owner changes](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1987)

All 1,311 original solution positions named KH2PO4. The audit verified their complete source rows against the finalized KG-Microbe graph and against 1,422 appearances in the provider's medium-detail export. Of the 1,311 positions, 1,267 have no attribute, four specify anhydrous material, 22 specify a concentration alone, 16 explicitly mention a stock or solution, and two carry other nonempty wording. These are literal source categories. The scientific question for the qualified occurrences is whether the original assertion identifies the salt or a separately prepared material. [Aggregate readback](source-scope.json)

Review the 44 qualified occurrences against the current owner's material scope before admitting one binding for every use of the provider key. Preserve the original qualification on each graph assertion. If review establishes distinct preparations, bind the applicable occurrences to their own whole-material records. The source-level decision remains open in the successor. The phosphate's historical mapping, current external assertion and source-to-MIM decision retain their separate reviews.

The one-position canary and complete M5 run used the same frozen inputs and code. A second checkout reproduced the full JSON with SHA-256 `9149afe7c918b1c84a55ce2de006e477ce5f65e5bed5b3f9ce59098d85aad2ef`. From the candidate checkout with its Python environment, run:

```sh
python scripts/adhoc/review_successor_mediadive_phosphate.py "$MEDIADIVE_RAW" "$ORDINARY_EDGES" "$DECEMBER_PROVIDER_ZIP" --one
python scripts/adhoc/review_successor_mediadive_phosphate.py "$MEDIADIVE_RAW" "$ORDINARY_EDGES" "$DECEMBER_PROVIDER_ZIP" | diff reports/successor_sssom_20261208/mediadive-phosphate/source-scope.json -
```
