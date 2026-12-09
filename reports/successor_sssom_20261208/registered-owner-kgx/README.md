# Registered ingredient declarations for the December mapping candidate

The December package can supply **9,896 native ingredient nodes**, including 1,632 with no supported SSSOM row. Each node carries its permanent MIM ID, native preferred label and source-record path with the conservative category `biolink:NamedThing`. The registry table accounts for all 9,980 IDs, their resolver URIs, lifecycle state, native mapping status, record digest and mapping counts. The 84 registered records marked `REJECTED` retain their IDs and have no active ingredient node. [Native registry](https://github.com/CultureBotAI/MediaIngredientMech/tree/3d44f8229e58e9d35783473b71ba2435095e088a/data/ids)

| Standalone SSSOM coverage | Registered owners |
|---|---:|
| Supported rows only | 8,192 |
| Both supported and withheld rows | 72 |
| Withheld rows only | 953 |
| No canonical row | 763 |

### Stocks and undefined mixtures

All 683 active stock-solution and undefined-mixture owners have a permanent MIM ID. Of those, 41 have a supported exact assertion to an external ontology. Of the 642 without one, 127 have a supported mapping only to a KG-Microbe-local target. A further 92 have only withheld assertions and 423 have no canonical mapping row. Each count refers to distinct owners. A build still needs source-specific evidence to use an owner or an ontology target at an ingredient position. [Owner and predicate counts](mixture-target-coverage.json)

| Registered owner type | Supported external ontology | Supported KG-local only | No supported row | Total |
|---|---:|---:|---:|---:|
| Stock solution | 2 | 84 | 293 | 379 |
| Undefined mixture | 39 | 43 | 222 | 304 |

To reproduce these counts, run `python scripts/adhoc/count_registered_mixture_targets_1845.py "$OUTPUT/mim-registered-owner-kgx.tar.gz"`. The command checks the registry and both reviewed SSSOM partitions inside the original archive. Add `--owner MIM:0000492` for the one-owner check. [Reproducer](../../../scripts/adhoc/count_registered_mixture_targets_1845.py)

The native Rhea inventory identifies 6,698 owners as `BIOCHEMICAL_REACTION_SUBSTRATE`. The companion validates the supporting source event and carries its category in `ingredient_inventory_categories` in both the node and registry tables. An empty field indicates the native record has no inventory category. The separate `ingredient_type` column carries the original material classification where present. These fields describe the registered material and its recorded role. They add no medium-membership or reaction edges. The unmapped chemical class dermatan (`MIM:0009979`) was verified as a separate one-owner canary. [Reaction-input canary](reaction-canary-manifest.json)

The companion carries the original reviewed SSSOM archive as a byte-identical member. Its 8,312 supported rows and 1,308 withheld rows each resolve to their original canonical position and owner. The KGX edge table contains a header and zero edges. Approval to publish semantic graph relationships requires the current graph review, including the existing graph-specific withdrawals. [Full readback](full-manifest.json) · [Graph review gate](https://github.com/CultureBotAI/MediaIngredientMech/issues/1724)

The canary was `MIM:0002957`, whose native record identifies 17β-Estradiol. It produced a stable ingredient node, a registered resolver URI and zero SSSOM rows. The complete run read the source revision recorded by the reviewed package. For owners absent from that package's mapping decisions, the verifier also checks the original blob against its pinned public Git tree. The standalone package and the two ledger objects have separate pins. [Canary readback](canary-manifest.json) · [Candidate release](https://github.com/CultureBotAI/MediaIngredientMech/pull/1815)

## Reproduce the candidate

Use the original `mim-reviewed-sssom.tar.gz` from producer `3d44f8229e58e9d35783473b71ba2435095e088a` with SHA-256 `1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`. From a checkout with that Git object available, run the following in a new output directory.

```sh
just export-registered-owner-kgx "$SSSOM_PACKAGE" "$OUTPUT"
just qc-registered-owner-kgx "$SSSOM_PACKAGE" "$OUTPUT"
cmp "$OUTPUT/manifest.json" reports/successor_sssom_20261208/registered-owner-kgx/full-manifest.json
cmp "$OUTPUT/mim-registered-owner-kgx.tar.gz.sha256" reports/successor_sssom_20261208/registered-owner-kgx/mim-registered-owner-kgx.tar.gz.sha256
```

The locally generated candidate archive contains the native nodes, empty edge table, complete registry, manifest and original standalone SSSOM archive. Validation regenerates every member from its frozen inputs and compares the complete physical archive. The source-node canary uses the same command-line module with `--owner MIM:0002957`. [Candidate archive checksum](mim-registered-owner-kgx.tar.gz.sha256)
