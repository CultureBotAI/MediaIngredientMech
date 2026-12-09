# Registered ingredient declarations for the December mapping candidate

The December package can supply **9,896 native ingredient nodes**, including 1,632 with no supported external mapping. Each node carries its permanent MIM ID, native preferred label and source-record path with the conservative category `biolink:NamedThing`. The registry table accounts for all 9,980 IDs, their resolver URIs, lifecycle state, native mapping status, record digest and mapping counts. The 84 registered records marked `REJECTED` retain their IDs and have no active ingredient node. [Native registry](https://github.com/CultureBotAI/MediaIngredientMech/tree/3d44f8229e58e9d35783473b71ba2435095e088a/data/ids)

| Standalone SSSOM coverage | Registered owners |
|---|---:|
| Supported rows only | 8,192 |
| Both supported and withheld rows | 72 |
| Withheld rows only | 953 |
| No canonical row | 763 |

The native Rhea inventory identifies 6,698 owners as `BIOCHEMICAL_REACTION_SUBSTRATE`. The companion validates the supporting source event and carries its category in `ingredient_inventory_categories` in both the node and registry tables. An empty field indicates the native record has no inventory category. The separate `ingredient_type` column carries the original material classification where present. These fields describe the registered material and its recorded role. They add no medium-membership or reaction edges. The unmapped chemical class dermatan (`MIM:0009979`) was verified as a separate one-owner canary. [Reaction-input canary](reaction-canary-manifest.json)

The companion carries the original reviewed SSSOM archive as a byte-identical member. Its 8,312 supported rows and 1,308 withheld rows each resolve to their original canonical position and owner. The KGX edge table contains a header and zero edges. Approval to publish semantic graph relationships requires the current graph review, including the existing graph-specific withdrawals. [Full readback](full-manifest.json) · [Graph review gate](https://github.com/CultureBotAI/MediaIngredientMech/issues/1724)

The canary was `MIM:0002957`, whose native record identifies 17β-Estradiol. It produced a stable ingredient node, a registered resolver URI and zero SSSOM rows. The complete run read the source revision recorded by the reviewed package. For owners absent from that package's mapping decisions, the verifier also checks the original blob against its pinned public Git tree. The standalone package and the two ledger objects have separate pins. [Canary readback](canary-manifest.json) · [Candidate release](https://github.com/CultureBotAI/MediaIngredientMech/pull/1815)

## Reproduce the candidate

From a checkout containing this registry companion and its original Git history, the following builds both archives in a new directory.

```sh
just package-reviewed-candidate output/mim-reviewed-candidate-pair
```

The command checks out the exact SSSOM producer in private temporary storage, selects the December 8 review explicitly and runs its native build and validation. It then rebuilds the registry companion, verifies its complete manifest and compares both physical archives with the original edition's SHA-256 checksums. The output contains both archives and their checksum files. Candidate CI retains these four files as an Actions artifact. A one-owner run uses the same command with a new output path and a final `canary` argument. That run checks the complete mapping release and returns the previously verified `MIM:0002957` registry declaration.

The fixed SSSOM producer and its historical proof must be available in the local Git object database. Candidate CI acquires the required proof from the retained public tag via the existing `scripts/fetch_native_proof_history.py --manifest conf/frozen-release-proof-history.json` step. An installation with an incomplete history can run this same acquisition after fetching the candidate's Git history.

Use the original `mim-reviewed-sssom.tar.gz` from producer `3d44f8229e58e9d35783473b71ba2435095e088a` with SHA-256 `1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`. From a checkout with that Git object available, run the following in a new output directory.

```sh
just export-registered-owner-kgx "$SSSOM_PACKAGE" "$OUTPUT"
just qc-registered-owner-kgx "$SSSOM_PACKAGE" "$OUTPUT"
cmp "$OUTPUT/manifest.json" reports/successor_sssom_20261208/registered-owner-kgx/full-manifest.json
cmp "$OUTPUT/mim-registered-owner-kgx.tar.gz.sha256" reports/successor_sssom_20261208/registered-owner-kgx/mim-registered-owner-kgx.tar.gz.sha256
```

The locally generated candidate archive contains the native nodes, empty edge table, complete registry, manifest and original standalone SSSOM archive. Validation regenerates every member from its frozen inputs and compares the complete physical archive. The source-node canary uses the same command-line module with `--owner MIM:0002957`. [Candidate archive checksum](mim-registered-owner-kgx.tar.gz.sha256)
