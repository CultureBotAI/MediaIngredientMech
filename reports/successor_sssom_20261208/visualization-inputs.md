# December successor index and visualization inputs

The nine curated indexes come from `just export-indexes`. M5 generated the coordinates for both layouts using the June 26, 2026 KG-Microbe DeepWalk embedding. The input filename is `DeepWalkSkipGramEnsmallen_degreenorm_embedding_512_v3_2026-06-26_12_55_27.tsv.gz` and its SHA-256 is `b178b977ccfe00192e7a18fc1708dae19fbbd62e4efecb3539570c6f7a553457`.

Both layouts include 8,798 distinct permanent MIM records. The generator found embedding vectors for 8,665 and used its synthetic placement for 133. All 9,980 records appear in the general ingredient index, including those without a projected position. The mapped and unmapped curated indexes follow their respective native collections. Each index row has a separate mapping-status field.

Run the commands from the candidate checkout with the original compressed embeddings at `KGM_EMBEDDINGS` and an empty cache directory. The committed layout hashes identify this particular run. Coordinates can vary with the numerical runtime.

```sh
just export-indexes
python scripts/generate_ingredient_umap.py --ingredients-dir data/ingredients --embeddings-path "$KGM_EMBEDDINGS" --cache-dir .temp/embeddings-successor --method pacmap --output docs/data/ingredient_umap.json
python scripts/generate_ingredient_umap.py --ingredients-dir data/ingredients --embeddings-path "$KGM_EMBEDDINGS" --cache-dir .temp/embeddings-successor --method sfdp --output docs/data/ingredient_graph.json
just qc-roundtrip
```

The occurrence metadata uses the same CultureMech recipe membership table as the general ingredient index and browser. Its SHA-256 is `8838d60903553f2b8dc2dba33d83f9f1c65f333f68f037130d80abf592db15b8`. The metadata refresh updated the count source for 801 records in each layout. For 427 of them it also changed the counts. The two layouts each have 6,525 records with missing counts and 1,408 with measured zeros. [Occurrence correction](https://github.com/CultureBotAI/MediaIngredientMech/issues/1721)

| Layout | Original M5 artifact at `3dc30501a` | Current artifact SHA-256 |
|---|---|---|
| PaCMAP | `de390bb92b5371087d23c546a03d52be07fff45f8c2cb2dc49359870ad5ffa52` | `411135b401f05dee28633ae4220f2b762eaadf389ebe99973181f97db2fb5fdc` |
| SFDP | `bf73783921ef2a2be07ffad9886da3201d0ef915c0cf0992ab3b848da3c9534c` | `6fb02f9bb1130ba4be62e5909df52225af89332ff6cecc9c530eac33b2a05965` |

Replay the native metadata producer on the saved M5 coordinates and compare every projected owner's counts with both public indexes.

```sh
python scripts/adhoc/verify_successor_layout_occurrences.py docs/data/ingredient_umap.json
python scripts/adhoc/verify_successor_layout_occurrences.py docs/data/ingredient_graph.json
```

The pages currently infer synthetic placement from mapping status. This labels 71 unmapped records with matched vectors as synthetic and misses the synthetic placement of one ambiguous record. [Vector provenance](https://github.com/CultureBotAI/MediaIngredientMech/issues/678) · [Tooltip and interpretation text](https://github.com/CultureBotAI/MediaIngredientMech/issues/681)

[Candidate publication gates](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431)
