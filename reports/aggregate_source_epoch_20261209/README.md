# Aggregate collection reproducibility

M1 and M5 each reproduced both complete collections twice. The four runs used the 9,980 per-record files from the four-correction round trip and started from separate copies of the reference collections at Git commit `f807ecdd97aa5528f2e61669f189ea12c495882c`. That revision's committer timestamp, `1796792789`, supplied the UTC generation date `2026-12-09T05:06:29+00:00`. The file digests include the complete generated headers. The counts describe the mapped and unmapped storage directories. [Full replay receipt](all-owners.json)

Each host first ran the normal aggregate command twice on one original owner. Both hosts reproduced the same physical output across UTC and Pacific/Auckland. A malformed epoch failed before changing the existing collections. The two hosts also produced identical input and output digests and byte-identical replay receipts. [Single-owner canary](one-owner.json)

The replay command takes the directory containing the verified `roundtrip.json` and `working/data/ingredients`. Each invocation writes to a fresh output directory.

```sh
python scripts/adhoc/verify_aggregate_source_epoch.py --roundtrip "$ROUNDTRIP" --canary --output .temp/epoch-canary
python scripts/adhoc/verify_aggregate_source_epoch.py --roundtrip "$ROUNDTRIP" --output .temp/epoch-full
cmp .temp/epoch-canary/result.json reports/aggregate_source_epoch_20261209/one-owner.json
cmp .temp/epoch-full/result.json reports/aggregate_source_epoch_20261209/all-owners.json
```
