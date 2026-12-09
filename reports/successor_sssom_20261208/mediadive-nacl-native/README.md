# Sodium chloride at one MediaDive ingredient position

Two scientific reviews support the permanent single-ingredient owner `MIM:0001837` for `mediadive.solution:171#recipe/3`. The provider's original constituent row and embedded solution agree. The enclosing medium names NaCl among its constituents. The registry records the complete basal mineral NaCl medium separately as `MIM:0002722`. The independent review also checked sodium chlorate and artificial seawater. [Primary review](../../../reviews/structured/20261209T123945Z-nacl-171-3-primary/review.md) · [Independent review](../../../reviews/structured/20261209T124049Z-nacl-source-coordinate-skeptic/review.md)

The native producer accepts one of 1,654 positions for MediaDive ingredient 43 and leaves 1,653 open. The external exact assertion to `CHEBI:26710` remains withheld at position 2048. Its exported names include a concentration-specific preparation. The ordinary MIM consumer returned one identity claim; KG-Microbe enrolls it separately through its versioned input manifest and counts it upon graph readback. [Reviewed request](reviewed-request.json) · [Consumer receipt](native-claims.json) · [KG-Microbe build](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2051)

M1 and M5 generated the package independently at `30fd342411cfa51c8de81404619b867cc5e4b6f5`. The compact source inspection was byte-identical on both hosts, SHA-256 `2548db4394dae13e30a7e914fd189a2cc3ebdf572557b166a731d63670b597a3`. The full coverage member was also identical, SHA-256 `16e93d0c27ca8e52ae13e44678153ee037351e8230861f22f8c6c5a4421c749d`. Both hosts independently wrote and reread the package. Their portable consumer receipt is `c33eb10f8bca898e30863c6094cf8dd8b7d338eeb53d488ef7faeb6271de614d`.

## Reproduction

Use the repository's Python 3.13 environment and the exact files pinned by the [proposed request](proposed-request.json). Place the three original provider JSON files, the physical MIM release archive and `mediadive-catalog-download.json` in `.temp/mediadive-release-inputs/`. Obtain the original graph intake from [the M1 and M5 graph check](https://github.com/CultureBotAI/MediaIngredientMech/pull/1831). The native exporter requires a fresh output directory for each generation.

```sh
export PYTHONPATH=src:.
work=.temp/nacl-source-canary
review=reports/successor_sssom_20261208/mediadive-nacl-native
mkdir -p "$work"
git show b804807a5:reports/successor_sssom_20261208/mediadive-nacl-1829/canary.json > "$work/graph-intake.json"
python scripts/adhoc/inspect_mediadive_nacl_native_1829.py > "$work/compact.json"
python -m mediaingredientmech.export.source_bindings --review "$review/reviewed-request.json" --output "$work/package"
python scripts/adhoc/read_mediadive_coordinate_claims.py --review "$review/reviewed-request.json" --candidate "$work/package" > "$work/claims.json"
cmp "$work/claims.json" "$review/native-claims.json"
```
