# MediaDive PDF evidence for nested preparations

The frozen MIM owner `MIM:0002523` cites the provider's PDF for **MediaDive solution 4178** as the source of its whole-stock assertion. The original MIM curation identifies that same record. The earlier inventory recognized the download path only when it ended with the numeric ID, so it treated these 21 positions as an exact-name lead. The corrected reader recognizes the PDF route only for solution downloads on the MediaDive host. [Frozen owner](https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/data/ingredients/mapped/Trace_Element_Solution_SL-10.yaml#L129) · [Original stock curation](https://github.com/CultureBotAI/MediaIngredientMech/pull/532) · [Inventory finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1975)

| Structured provider evidence | Previous inventory | Corrected inventory |
| --- | ---: | ---: |
| Distinct child solution IDs | 8 | 9 |
| Original nested positions | 681 | 702 |

Only the evidence field for stock 4178 changed in the candidate table. It still names the same permanent MIM owner. The scan considered all 1,960 child IDs, 4,821 original positions and 9,980 registry entries. It found the same 255 candidate pairs, and the same 1,705 child IDs (3,096 positions) without a candidate under the defined checks. The 267 uses of stock 595 share a label with 4178 and require separate evidence. A source citation qualifies a candidate for scientific review. The live v6 archive still counts 656 accepted nested positions. [Previous inventory](https://github.com/CultureBotAI/MediaIngredientMech/blob/6bbd0b69f515e9311600a5b84fd198cac40cd9a8/reports/successor_sssom_20261208/withheld-graph-priorities/nested-solutions/summary.json) · [Current graph coverage](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2140)

## Reproduction

Use the exact census, original audit TSV, provider generation, and paired MIM download named by the SHA-256 values in the summary. The native inventory checks all input digests, reconciles original coordinates and reads the pinned owners from Git. Run the stock canary before the full corpus, using fresh output directories. On M5 the run used the physical M5 MIM companion and Git history. The three provider input files, audit and census were staged from the frozen M1 set. Both hosts produced identical bytes for each of the three output files in each run. The full summary SHA-256 is `21c2c31ee2d9ac83d77d64274f884c3d491f8bdff94df0ce15be1c6cf888aaea`. [Canary](canary/owner-candidates.tsv) · [All child IDs](full/child-ids.tsv) · [All owner candidates](full/owner-candidates.tsv) · [Counts and hashes](full/summary.json)

```sh
PYTHONPATH=src python scripts/adhoc/rank_nested_mediadive_materials.py \
  --census "$census" --audit "$audit" --raw "$raw" --companion "$companion" \
  --source-id mediadive.solution:4178 --output "$fresh_canary"
PYTHONPATH=src python scripts/adhoc/rank_nested_mediadive_materials.py \
  --census "$census" --audit "$audit" --raw "$raw" --companion "$companion" \
  --output "$fresh_full"
```
