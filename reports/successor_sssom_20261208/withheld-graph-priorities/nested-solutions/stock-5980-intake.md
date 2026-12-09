# MediaDive stock 5980 and permanent MIM:0002997

The two native MIM reviews support the identity of one supplier-defined whole stock. The frozen KG source records 308 original references to that stock among 4,821 nested positions. All 308 retain the provider's recipe-reference identity in the measured graph. The proposed additional role at these positions is an ingredient identified by MIM:0002997. The paired MIM register already contains this active stock, with zero supported or withheld external mapping assertions. [Native scientific reviews](https://github.com/CultureBotAI/MediaIngredientMech/pull/1832) · [KG admission issue](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2074)

The [intake packet](stock-5980-intake.json) records the preserved source-definition digest, both review bundles, both Git source revisions, both release assets, and the identifier and source digests for every original position. The 308 positions agree across the standalone and embedded provider views and the native KG audit. The helper also checked the 308 embedded copies of the child definition against the standalone definition. The complete coordinate-set SHA-256 is `638c62588ac5de5f895b6cbeb7ea736fa6a2cff5a34e632e24ef6e8614342f1e`. Each coordinate digest covers the native UTF-8 assertion ID. The other two digests cover the complete original JSON row and the complete native audit row, using sorted, compact UTF-8 JSON. The packet contains no source row text.

Both scientific assessments selected the owner at MIM revision `783620bbf`. The companion was built from `3d44f8229`. The frozen owner and the two original ID ledgers are byte-identical at those commits. The helper reopens each scientific YAML/Markdown pair with the maintained MIM reader and checks its Git source, required checks, evidence digests, assessment and independence. The primary and independent skeptical assessment both cover the source-defined material. Their recorded scope preserves all separate graph and release decisions.

The [ordinary coordinate exporter](https://github.com/CultureBotAI/MediaIngredientMech/blob/98f9a47f0d3fadf8ab4caf6e49d24c4a03980aef/src/mediaingredientmech/export/source_coordinates.py#L257) currently accepts `mediadive.ingredient` and reads `compound_id`. These 308 positions carry `solution_id` and a null `compound_id`. KG admission requires a nested-source selection that checks this typed reference and coordinate set, preserves the existing recipe role, and verifies the ingredient endpoint in the written graph and archive. The recorded graph count for this intake is **zero admitted**.

## Replay

Run from this branch with the native MIM environment and the original frozen input files. The repository's Git object store must contain the owner and review revisions listed in the packet. The command creates a new output file. Use `--canary` first with a different output name to verify one actual native position.

```sh
PYTHONPATH=src python scripts/adhoc/prepare_nested_stock_intake_2074.py \
  --raw "$MEDIADIVE_GENERATION" \
  --ledger "$NESTED_IDENTITY_TSV" \
  --census "$INGREDIENT_CENSUS_JSON" \
  --companion "$MIM_REGISTERED_OWNER_TAR" \
  --sssom "$MIM_REVIEWED_SSSOM_TAR" \
  --out stock-5980-replay.json
cmp stock-5980-replay.json reports/successor_sssom_20261208/withheld-graph-priorities/nested-solutions/stock-5980-intake.json
```

The M1 canary SHA-256 is `c328af4772e5fae5382b0f0f0b2ea9dbd01911bf9958f1728ae8f6b17c375001`. Two complete M1 runs produced packet SHA-256 `4defd66ae7c1441c1d6b22c6c385c202f3e3b87bcd167af889fec4706f7acf97`.
