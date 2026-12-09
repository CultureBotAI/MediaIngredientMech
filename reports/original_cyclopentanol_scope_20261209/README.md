# Original observation of the MIM:0000794 component scope

The original predecessor publication records the physical owner checksum before the change. Two retained ordinary round-trip exports contain the entire owner in its respective pre-change and post-change state. The later 8,818-owner M5 catalog independently records the physical post-change checksum for this same permanent ID. The sole changed field was the reference scope of the cyclopentanol component, whose identifier remained `CHEBI:16133`. [Original change](https://github.com/CultureBotAI/MediaIngredientMech/commit/104eccc1518277a005736b16909e078937cb1872)

The standalone component owner is `MIM:0003370`. The composite owner is `MIM:0000794`. In the subsequent reviewed SSSOM release input, source position 868 withheld the composite-to-KGM assertion because the record's notes contain stale statements about the original label. The component correction supplies no authority to publish that mapping. The hashes of the original exports, catalog and reviewed mapping disposition are in the [machine-readable observation](observation.json).

## What was reviewed in December

Issue 1649 specified the field correction and the required technical checks. Original PR 1648 had no submitted reviews or discussion comments when checked. Before the correction, the hosted component validation reported the one stale scope. Afterward it checked 3,382 records including 413 decompositions and 2,341 components with zero violations. The round-trip step reported zero data differences. A later visualization step in that workflow failed. [Issue 1649](https://github.com/CultureBotAI/MediaIngredientMech/issues/1649) · [PR 1648](https://github.com/CultureBotAI/MediaIngredientMech/pull/1648) · [Original failure](https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/47993988607/job/147232744119) · [Corrected component check](https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/47994632152/job/147234908960) · [Round-trip job](https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/47994632808/job/147234911277)

The four retained Actions artifacts attached to the original commit contained five QC tables. Those covered duplicate identifiers, records needing review, label drift, instance failures and audited writer paths. An inspection of the decompressed contents found no owner receipt. The retained campaign searches included ignored application, review, registry and aggregate artifacts. They recovered the observations above. A selected historical edit application carrying assessed before/after owner operations and independent review roles remains unverified. The ordinary corrective source API at the reviewed revision rejects a no-op and excludes `components` from its editable fields. A prospective adoption would need its own native contract and current source reviews. [Corrective contract](https://github.com/CultureBotAI/MediaIngredientMech/blob/1295f56e41defc6c9c552d67028cd59f9bef0d79/src/mediaingredientmech/curate/curation_successor.py#L64) · [Current review boundary](https://github.com/CultureBotAI/MediaIngredientMech/blob/1295f56e41defc6c9c552d67028cd59f9bef0d79/src/mediaingredientmech/validation/intake_source_transition.py#L82)

## Reproduce with retained inputs

Use the MIM Git object store, the original M1 `mim-defined-chemical-canary-20261207/.temp/defined-substrate-intake` directory, and the archived December evidence package. On M5 the catalog is under the ingredient/substrate coverage campaign at `rhea-reaction-only/registered-materials-2d52e033`. The verifier reads the historical files and writes its result to standard output.

```sh
python scripts/adhoc/verify_original_cyclopentanol_scope.py \
  --repo . \
  --publication "$EVIDENCE/native-three-original/publication.json" \
  --roundtrips "$ORIGINAL_ROUNDTRIPS" \
  --catalog "$EVIDENCE/rhea-reaction-only/registered-materials-2d52e033" \
  --dispositions "$EVIDENCE/mim-reviewed-successor-783620bbf/mapping-dispositions.tsv" \
  > observation.replay.json
cmp reports/original_cyclopentanol_scope_20261209/observation.json observation.replay.json
```
