# Sodium chloride at one MediaDive ingredient position

Two scientific reviews support the permanent single-ingredient owner `MIM:0001837` for `mediadive.solution:171#recipe/3`. The provider's original constituent row and embedded solution agree. The enclosing medium names NaCl among its constituents. The registry records the complete basal mineral NaCl medium separately as `MIM:0002722`. The independent review also checked sodium chlorate and artificial seawater. [Primary review](../../../reviews/structured/20261209T123945Z-nacl-171-3-primary/review.md) · [Independent review](../../../reviews/structured/20261209T124049Z-nacl-source-coordinate-skeptic/review.md)

The native MIM consumer returns one supported claim for MediaDive ingredient 43 and leaves its other 1,653 original positions open. The external exact assertion to `CHEBI:26710` remains withheld at position 2048 because its exported names include a concentration-specific preparation. The complete KG-Microbe source build at `6acdfe1a22ea50ce19bc370be0d53df63b399338` added the single `MIM.ingredient:0001837` node and changed exactly one endpoint among 114,163 edges. Its registry-backed census counts 166 of 35,133 verified MediaDive ingredient positions, comprising 162 permanent MIM and four exact external endpoints. Unverified positions total 34,967. All-producer coverage and the final archive remain open. [Reviewed request](reviewed-request.json) · [MIM consumer receipt](native-claims.json) · [KG-Microbe build and census](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2055)

M1 and M5 generated the package independently at `30fd342411cfa51c8de81404619b867cc5e4b6f5`. The compact source inspection was byte-identical on both hosts, SHA-256 `2548db4394dae13e30a7e914fd189a2cc3ebdf572557b166a731d63670b597a3`. The full coverage member was also identical, SHA-256 `16e93d0c27ca8e52ae13e44678153ee037351e8230861f22f8c6c5a4421c749d`. Both hosts independently wrote and reread the package. Their portable consumer receipt is `c33eb10f8bca898e30863c6094cf8dd8b7d338eeb53d488ef7faeb6271de614d`.

## Reproduction

For an exact replay of the historical package, use a clean worktree at `30fd342411cfa51c8de81404619b867cc5e4b6f5` and the repository’s Python 3.13 environment. Its native producer receipt is bound to that host and Git selection. Place the three original provider JSON files, the physical MIM release archive and `mediadive-catalog-download.json` at the paths in the [proposed request](proposed-request.json). The catalogue belongs in the same `.temp/mediadive-release-inputs/` directory. Fetch the [original graph intake](https://github.com/CultureBotAI/MediaIngredientMech/pull/1831) and the branch containing the committed portable receipt at `c9c9ff56e9efab90f6d1e64e50e99e07c059f9d4`. Use a fresh package output directory for each generation.

```sh
export PYTHONPATH=src:.
work=.temp/nacl-source-canary
review=reports/successor_sssom_20261208/mediadive-nacl-native
mkdir -p "$work"
git show b804807a5:reports/successor_sssom_20261208/mediadive-nacl-1829/canary.json > "$work/graph-intake.json"
python scripts/adhoc/inspect_mediadive_nacl_native_1829.py > "$work/compact.json"
python -m mediaingredientmech.export.source_bindings --review "$review/reviewed-request.json" --output "$work/package"
python scripts/adhoc/read_mediadive_coordinate_claims.py --review "$review/reviewed-request.json" --candidate "$work/package" > "$work/claims.json"
git show "c9c9ff56e9efab90f6d1e64e50e99e07c059f9d4:$review/native-claims.json" > "$work/expected-claims.json"
cmp "$work/claims.json" "$work/expected-claims.json"
```

To check the current PR revision, run those same commands in its clean worktree using a fresh output directory there. The native producer captures the current revision and the consumer validates that newly generated package. Compare the resulting portable receipt with the pinned expected bytes above. Reopening an older host-bound package requires its original producer context. [Historical package replay](https://github.com/CultureBotAI/MediaIngredientMech/issues/1855)
