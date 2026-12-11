# BacDive media-use coverage proposal

The proposal at `mappings/occurrence_coverage.proposed-bacdive-2066.yaml` assigns UNKNOWN media usage to 72 current MIM materials. Their original BacDive entries identify each material. The retained CultureMech membership table has 201,486 rows and contains neither current material key for any of the 72. These sources do not establish complete media-use counts. Selecting the proposal in the native reader returns null for both counts and leaves numerical observations empty. The release's ordinary coverage selection remains independent. [Occurrence coverage contract](../../docs/OCCURRENCE_COVERAGE.md) · [Release audit](https://github.com/CultureBotAI/MediaIngredientMech/issues/2066)

The first intake supplies 13 BacDive catalog positions. The second supplies 57 catalog positions and two original BacDive material-field lines. The helper checks each source locator, exact source label and ChEBI ID, the reviewed SSSOM ledger, its individual MIM owner bytes, and the authenticated aggregate. The two material-field entries also bind their original physical line hashes. A source conflict, stored occurrence statistics, or either matching membership key holds the case for review. For this revision, all 72 qualified for the proposal. [First intake](../defined_substrate_intake_20261208/README.md) · [Second intake](../reviewed_substrate_intake_20261208/README.md) · [Material identity projection](../../mappings/occurrence-evidence/december-2066/bacdive-material-identities.json)

The declared source-scan snapshot began at 15:53:28 UTC on December 11, 2026. The initial canary used the original material-field line 3941 for `MIM:0003395`, `CHEBI:74168`. Independent source readback confirmed the original field bytes, current owner and absence of its two membership keys. The native auditor changed one missing address from 6,921 to 6,920. The full run changed the same 72 individually bound addresses from 6,921 to 6,849, with the other findings unchanged across all 9,761 mapped-collection records. The prior proposal for methylmalonic acid (`MIM:0003369`) is included verbatim and counted once. [Canary receipt](canary.json) · [Full receipt](full.json) · [Prior proposal](https://github.com/CultureBotAI/MediaIngredientMech/pull/2067)

## Reproduce

Use the original `assay_kits_simple.json` (SHA-256 `bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205`) and `source-inputs/bacdive.tsv` (`4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969`) from the reviewed intake. Set `CATALOG`, `SCALARS` and `SCRATCH` to their local paths and a scratch parent. Run in the proposal checkout with its native MIM dependencies. Each destination must be new.

```sh
python -I -B scripts/adhoc/prepare_bacdive_occurrence_2066.py \
  --catalog "$CATALOG" --scalar "$SCALARS" --scanned-at 2026-12-11T15:53:28Z \
  --canary --output "$SCRATCH/canary" > "$SCRATCH/canary.json"
cmp "$SCRATCH/canary.json" reports/bacdive_occurrence_2066/canary.json

python -I -B scripts/adhoc/prepare_bacdive_occurrence_2066.py \
  --catalog "$CATALOG" --scalar "$SCALARS" --scanned-at 2026-12-11T15:53:28Z \
  --output "$SCRATCH/full" > "$SCRATCH/full.json"
cmp "$SCRATCH/full.json" reports/bacdive_occurrence_2066/full.json
cmp "$SCRATCH/full/occurrence_coverage.proposed-bacdive-2066.yaml" \
  mappings/occurrence_coverage.proposed-bacdive-2066.yaml
cmp "$SCRATCH/full/occurrence-evidence/december-2066/bacdive-material-identities.json" \
  mappings/occurrence-evidence/december-2066/bacdive-material-identities.json
```
