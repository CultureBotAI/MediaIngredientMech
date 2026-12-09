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

Start the coordinate review with the 118 in the last group. All have the original material name, and the original solution titles match their titles in all 120 medium views. A title describes its enclosing solution or medium. Assess any preparation language against the ingredient row before selecting an owner. The current source exporter requires an assessment covering every occurrence of a provider key. The subgroup needs a coordinate-scoped decision before the ordinary build can use it on its own. [Source binding contract](https://github.com/CultureBotAI/MediaIngredientMech/blob/4fb2cb386e8797981e65e1a9b548a8e82b75d600/src/mediaingredientmech/export/source_bindings.py#L313-L317)

## Reproduction

Run `scripts/adhoc/review_distilled_water_source_contexts.py` under the MIM environment with `PYTHONPATH=src`. Supply the original provider files with `--compounds`, `--solutions` and `--detail`, and the two finalized MediaDive edge tables with `--edges` and `--selected-edges`. The input hashes and reviewed owner hash are in the [aggregate result](context-summary.json). The script verifies the complete row decisions against the pinned canonical table and obtains the owner from the reviewed Git snapshot.

`--coordinate` checks one original position. `--ledger` emits source-row digests and the pointers to each medium copy. Medium solution indexes are zero-based, and recipe positions in source coordinates are one-based. `--titles` emits the titles for the 118 positions in the last group. Read each position through its recorded pointer to inspect the full provider context.

The two machines reproduced the same full summary and title packet. The coordinate ledger has SHA-256 `28d193a5cccd0238fc98f72bf371a8c83737890f6ce048c1b733f4147dc9693e`. The title packet has SHA-256 `7f0cfe9f4db4683d534bb87612aad1b5669e907d9ce018f391d15caaeb40c548`.
