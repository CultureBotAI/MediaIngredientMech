# Ferrous sulfate heptahydrate in MediaDive

The ordinary MIM consumer verifies four source positions for permanent ingredient `MIM:0001089`. Candidate assertion 1,213 supports the exact external mapping to `CHEBI:75836`. The four source decisions cover the incoming weighed heptahydrate. The remaining 405 positions retain their open disposition. [Four native claims](native-claims.json) · [Reviewed request](reviewed-coordinate-request.json) · [ChEBI compound](https://www.ebi.ac.uk/chebi/CHEBI:75836)

The frozen provider catalogue independently gives ingredient 12 the heptahydrate label, CAS 7782-63-0, and formula FeH14O11S. Each selected position occurs in one full embedded solution identical to its standalone original. Across all 409 occurrences the graph retained the original source record, and all 1,058 embedded solution copies agreed with their standalone parent. Forty occurrences carry attributes, including concentrations and acidified solutions. The spelling twin `MIM:0001090` is marked rejected in its native record. [Material verification](material-verification.json) · [Independent scientific review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1833)

## Reproduction

Place the three original MediaDive JSON files, provider catalogue, ChEBI provider record, earlier KG source census and the ordinary graph edges in `.temp/ferrous-source/` using the filenames and checksums in the [material receipt](material-verification.json) and [source request](proposed-coordinate-request.json). The physical MediaDive graph and census are from KG-Microbe `9b630e88abdfeb6d722d38ef8905ec010a5957f8`. The MIM archive is the December candidate SHA-256 `1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`. The source input locations are part of the native review. [KG source build](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2011) · [Mapping release](https://github.com/CultureBotAI/MediaIngredientMech/pull/1815)

Run the commands from the repository root with its Python environment. Use a fresh output directory for each export.

```sh
R=reports/successor_sssom_20261208/mediadive-ferrous-sulfate
S=.temp/ferrous-source
export PYTHONPATH=src:.
jq '.selected_coordinates = [.selected_coordinates[0]]' "$R/proposed-coordinate-request.json" > "$S/canary-request.json"
python -m mediaingredientmech.export.source_bindings --root . --review "$S/canary-request.json" --inspect > "$S/canary-inspection.json"
python scripts/adhoc/verify_mediadive_ferrous_coordinates.py --inspection "$S/canary-inspection.json"
python -m mediaingredientmech.export.source_bindings --root . --review "$R/proposed-coordinate-request.json" --inspect > "$S/four-inspection.json"
python scripts/adhoc/verify_mediadive_ferrous_coordinates.py --inspection "$S/four-inspection.json" > "$S/material-replay.json"
cmp "$R/material-verification.json" "$S/material-replay.json"
python -m mediaingredientmech.export.source_bindings --root . --review "$R/reviewed-coordinate-request.json" --output "$S/replay"
python scripts/adhoc/verify_mediadive_ferrous_coordinates.py --inspection "$S/four-inspection.json" --review "$R/reviewed-coordinate-request.json" --candidate "$S/replay" > "$S/claims-replay.json"
cmp "$R/native-claims.json" "$S/claims-replay.json"
```

The one-position canary is `mediadive.solution:1351#recipe/9`. M1 and M5 independently reproduced its evidence receipt (`1d0dddb364c7b09c90346ee899b71a3ee85a5affa1d4bd0d5d8fe613fefc103b`) before validating the four-position evidence receipt (`2afd65ab3a5ab1497266f1f7e7cd550cdc65dcd0468a6dc7af0b81be54f770b3`). Each scientific assessment binds the exact four-position target. KG-Microbe must consume the reviewed source positions and external assertion and verify their occurrences in its own final archive. [KG-Microbe production requirement](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)

The coverage JSON and the four-claim readback are byte-identical on M1 and M5. The producer receipt also records the runtime and checkout location. On the reviewed run, its differing values were the checkout root, 17 module paths and Python runtime identification. Use the portable coverage digest for KG-Microbe and preserve each machine's original producer receipt.
