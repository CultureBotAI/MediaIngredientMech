# Yeast extract in MediaDive

The primary and independent reviews identify **27 original ingredient occurrences** as plain yeast extract, permanent `MIM:0002661`. Every selected row specifies a positive mass in grams, with one matching copy of the complete parent and a distinct ingredient position. Of the 1,876 source occurrences, **1,849 remain open**. [Reviewed request](reviewed-coordinate-request.json) · [Consumer readback](native-claims.json)

FoodOn assertion 2976 remains withheld. The native owner is an undefined mixture, and its exported aliases include concentration-bearing source text. The current source graph emits `FOODON:03315426` at every occurrence of this provider ID. The reviewed positions qualify for the permanent MIM graph identifier. The source row that actually identifies dry baker's yeast and the other excluded positions retain their previous status. [Issue 1837](https://github.com/CultureBotAI/MediaIngredientMech/issues/1837) · [KG-Microbe production requirement](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)

Both original views account for 1,876 ingredient occurrences in 1,874 solutions and 1,922 embedded copies. The initial cohort uses unqualified ingredients in simple contexts. Seven additional plain entries with titles that explicitly name an extract or an alternative were deferred for separate review. These restrictions document how the first cohort was selected. [Complete screening counts](proposal-evidence.json)

## Reproduce the review

Use the repository Python environment and run from its root. Stage the private original files at the relative paths and checksums in the [unsigned request](proposed-coordinate-request.json) and [source evidence](proposal-evidence.json). The KG census and source graph come from `ff04e84f8aa5abf4bd91dbb9d12303784235b281`. The MIM SSSOM release candidate archive has SHA-256 `1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`. [KG source build](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2022) · [MIM release candidate](https://github.com/CultureBotAI/MediaIngredientMech/pull/1815)

```sh
export PYTHONPATH=src:.
R=reports/successor_sssom_20261208/mediadive-yeast-extract
S=.temp/mediadive-yeast-extract
python scripts/adhoc/propose_mediadive_yeast_extract_coordinates.py canary
python scripts/adhoc/propose_mediadive_yeast_extract_coordinates.py full
python -m mediaingredientmech.export.source_bindings --review "$R/reviewed-coordinate-request.json" --output "$S/replay"
python scripts/adhoc/read_mediadive_coordinate_claims.py --review "$R/reviewed-coordinate-request.json" --candidate "$S/replay" > "$S/claims-replay.json"
cmp "$R/native-claims.json" "$S/claims-replay.json"
```

The one-position inspection reproduced on M1 and M5 at `4ade7acb7ec18c50fb56639761d0b441e877a78406c1e784e8b2e3d184dfcb6c`, followed by the full 27-position inspection at `fb096918d6d37ce8ee34d0bd8d7ad85fb91634129031fc1e628d6592dd50b656`. Both hosts then independently generated the signed package at `98f9a47f0` and compared their native consumer readbacks with the committed receipt. The portable coverage SHA-256 is `05b327d2106fffc6548dd2ad8d7a93a13a45373e46a4f9ce2027606151a7b359`. Each host retains its own producer receipt.
