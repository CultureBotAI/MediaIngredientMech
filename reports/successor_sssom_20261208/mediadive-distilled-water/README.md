# MediaDive distilled-water source review

MediaDive ingredient 4 has 3,958 original solution positions. The catalogue and all position labels identify distilled water. Both finalized KG-Microbe transforms emit the provider ID at every position. The 6,779 repeated medium-detail entries reproduce the original ingredient rows and parent steps.

MIM:0000963 is the registered material for distilled water. The candidate withholds its exact mapping to CHEBI:15377 at position 1078. Its native record distinguishes water preparations. A decision to use the MIM ID in a recipe must account for the original ingredient and its context. [Original source question](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1988)

| First field containing additional context | Original positions | Repeated medium-detail entries |
|---|---:|---:|
| Ingredient attribute or condition | 9 | 13 |
| Parent solution steps or equipment | 2,895 | 4,196 |
| Medium description or another solution's steps or equipment | 936 | 2,450 |
| All of those fields empty | 118 | 120 |
| Total | 3,958 | 6,779 |

An independent reading of the 118 original solution titles and all 120 embedded copies across 116 media found that each water entry is a constituent of a multi-ingredient solution. All original and embedded solution titles agree. One enclosing medium explicitly describes artificial seawater. Several other enclosing titles describe marine media, sea salt, a concentrate or a solution. Those titles describe the enclosing formulation. The original rows continue to identify the constituent as distilled water.

The resulting proposal assigns `MIM:0000963` to the listed ingredient positions for source review. The other 3,840 positions retain their open status, and the external ChEBI assertion stays withheld. The current exporter requires an assessment covering every occurrence of the provider key. The scoped proposal needs support in the ordinary exporter and graph builder before these 118 can enter the production count. [Coordinate-scoped source export](https://github.com/CultureBotAI/MediaIngredientMech/issues/1798)

## Reproduction

Run `scripts/adhoc/review_distilled_water_source_contexts.py` under the MIM environment with `PYTHONPATH=src`. Supply the original provider files with `--compounds`, `--solutions` and `--detail`, and the two finalized MediaDive edge tables with `--edges` and `--selected-edges`. The input hashes and reviewed owner hash are in the [aggregate result](context-summary.json). The script verifies the complete row decisions against the pinned canonical table and obtains the owner from the reviewed Git snapshot.

`--coordinate` checks one original position. `--ledger` emits source-row digests and the pointers to each medium copy. Medium solution indexes are zero-based, and recipe positions in source coordinates are one-based. `--titles` emits the titles for the 118 positions in the last group. Read each position through its recorded pointer to inspect the full provider context.

The two machines reproduced the same full summary and title packet. The coordinate ledger has SHA-256 `28d193a5cccd0238fc98f72bf371a8c83737890f6ce048c1b733f4147dc9693e`. The title packet has SHA-256 `7f0cfe9f4db4683d534bb87612aad1b5669e907d9ce018f391d15caaeb40c548`.

Pass those two JSONL files and the original solutions to `scripts/adhoc/propose_distilled_water_coordinates.py` with `--ledger`, `--titles` and `--solutions`. It rechecks the reviewed MIM record, held assertion, complete original source row and presence of another identified constituent in each solution. It reproduced a single eligible position and refused an explicitly qualified one. The full 118-position proposal has SHA-256 `5a5528f04489deac6c446531f95ee5892e44ce5ee22031cca3b4288a0f8014bf`.
