# Aromatic compound in the December graph review

When the corrected source produces its graph inspection, send the complete payload for `MIM.hold:724-aromatic-trait-synonym` to the two release reviewers if the mapping is proposed for support. Match the full payload and owner bytes from that inspection. The native graph policy defaults to `WITHHOLD` without a pair. If the pair is missing or disagrees, the current ordinary mapping decision must also withhold the row for the graph review to validate. [Current graph procedure](https://github.com/CultureBotAI/MediaIngredientMech/blob/151e36949c2b0eb2acd2f1b77ed50faf83c5c4b9/docs/CURRENT_SEMANTIC_GRAPH.md)

| Evidence | Result |
|---|---|
| Historical graph | The original finding withheld the mapping because it included `degradation: aromatic compound` as a synonym. The resolution recorded `SOURCE_CORRECTED` after the phrase was removed from the mapping and preserved as a rejected source label. |
| November publication | The native installation decision was `INSTALL_SUPPORTED` for entry `row-000456`. Its complete row differed from the projected predecessor in `mapping_date`, `source` and `validation_method`. |
| Installed December candidate | The current ordinary review supports the entire `MIM:0000382 skos:exactMatch CHEBI:33655` assertion at position 436. Its evidence binds both the full row and its owner. The December row matches the projected predecessor in all fields. |
| KG-Microbe vocabulary | The pinned ChEBI node contains the label and both exported synonyms, `aromatic compounds` and `aromatic molecular entity`. The frozen source correction documents their synonym scope. |

The historical resolution, November input checksums and December decision evidence identify the original records. The readback preserves their fingerprints. The empty-pair result records a hypothetical policy input. The corrected December source and its scientific assessments are pending. [Historical resolution](https://github.com/CultureBotAI/MediaIngredientMech/blob/151e36949c2b0eb2acd2f1b77ed50faf83c5c4b9/reports/semantic_review_20260921/resolution/release-holds.json) · [November input checksums](https://github.com/CultureBotAI/MediaIngredientMech/blob/54cd9ca42e4d697dfdf97519f96b8b8b96eb6869/reports/successor_sssom_20261208/primary-grounding-intake/summary.json) · [December decision evidence](https://github.com/CultureBotAI/MediaIngredientMech/blob/151e36949c2b0eb2acd2f1b77ed50faf83c5c4b9/reports/successor_sssom_20261208/evidence/rows-004.json) · [One-owner readback](readback.json)

## Reproduce the readback

Use the integrated MIM checkout at `151e36949`, the disjoint historical checkout at `4f57a1f3a`, and the locked MIM Python environment. The publication directory contains the original November `application.json`, `publication.json` and `applied.sssom.tsv`. Supply the physical ChEBI table used in the KG-Microbe rehearsal and an existing writable scratch directory for the native historical graph replay.

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$MIM/src" "$MIM_PYTHON" -B \
  scripts/adhoc/read_aromatic_graph_hold.py \
  --mim "$MIM" --historical "$PROJECTION" --publication "$NOVEMBER_PUBLICATION" \
  --chebi "$CHEBI_NODES" --scratch "$SCRATCH" > "$SCRATCH/aromatic-graph-hold.json"
cmp "$SCRATCH/aromatic-graph-hold.json" reports/successor_sssom_20261208/aromatic-graph-hold/readback.json
```
