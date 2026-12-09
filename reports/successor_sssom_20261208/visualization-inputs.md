# December successor index and visualization inputs

The nine curated indexes come from `just export-indexes`. The two layouts come from the native generator on M5 using the June 26, 2026 KG-Microbe DeepWalk embedding. The input filename is `DeepWalkSkipGramEnsmallen_degreenorm_embedding_512_v3_2026-06-26_12_55_27.tsv.gz` and its SHA-256 is `b178b977ccfe00192e7a18fc1708dae19fbbd62e4efecb3539570c6f7a553457`.

Both layouts include 8,798 distinct permanent MIM records. The generator found embedding vectors for 8,665 and used its synthetic placement for 133. All 9,980 records appear in the general ingredient index, including those without a projected position. The mapped and unmapped curated indexes follow their respective native collections. Each index row has a separate mapping-status field.

Run the commands from the candidate checkout with the original compressed embeddings at `KGM_EMBEDDINGS` and an empty cache directory. The committed layout hashes identify this particular run. Coordinates can vary with the numerical runtime.

```sh
just export-indexes
python scripts/generate_ingredient_umap.py --ingredients-dir data/ingredients --embeddings-path "$KGM_EMBEDDINGS" --cache-dir .temp/embeddings-successor --method pacmap --output docs/data/ingredient_umap.json
python scripts/generate_ingredient_umap.py --ingredients-dir data/ingredients --embeddings-path "$KGM_EMBEDDINGS" --cache-dir .temp/embeddings-successor --method sfdp --output docs/data/ingredient_graph.json
just qc-roundtrip
```

| Layout | SHA-256 |
|---|---|
| PaCMAP | `de390bb92b5371087d23c546a03d52be07fff45f8c2cb2dc49359870ad5ffa52` |
| SFDP | `bf73783921ef2a2be07ffad9886da3201d0ef915c0cf0992ab3b848da3c9534c` |

[Candidate publication gates](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431)
