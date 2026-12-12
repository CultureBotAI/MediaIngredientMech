# The 412 restored permanent MIM owners

The November 10 adoption added 412 active permanent accessions, MIM:0002957 through MIM:0003368. Each original owner has a recorded distinct-concept assignment that preserves its mapping and role holds. All 412 current owners have MAPPED record status and zero rows in the December canonical SSSOM. The assembled release tree and the December review candidate contain identical ingredient and canonical mapping trees. [Source adoption](https://github.com/CultureBotAI/MediaIngredientMech/commit/d557de2d66fe8fed5b0a37bcca9d5cc9cb533958) · [412-owner evidence](cohort.json)

| Original or current evidence | KG-Microbe local target | External target | Owners |
|---|---:|---:|---:|
| Original exact row supported for historical installation | 362 | 36 | 398 |
| Original exact row withheld at historical installation | 1 | 4 | 5 |
| Current owner bytes differ from the archived publication | 3 | 6 | 9 |
| **Total** | **366** | **46** | **412** |

The 366 KG-Microbe targets include 363 `kgmicrobe.ingredient` and three `kgmicrobe.compound` keys. When KG-Microbe can verify that a particular source material is the same complete material as one of these owners, its permanent MIM accession is available as the endpoint. Keep the original local key and source evidence. The 46 external targets still require a current, exact, material-scoped decision before supporting an external endpoint. Retain the five historical holds for review and assess the nine changed owners against their current records. [Original gap ledger](../primary-grounding-intake/owners.tsv) · [KG-Microbe endpoint policy](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)

All 412 owners belong to the wider 523-owner graph reconciliation. A current canonical generation must use the qualified Claw/MIM source, compare complete row payloads and retain existing holds. Scientific review of nonmapping graph assertions has a separate input. [Canonical generation](https://github.com/CultureBotAI/MediaIngredientMech/pull/1794) · [Owner reconciliation](https://github.com/CultureBotAI/MediaIngredientMech/issues/1724) · [Semantic assertion review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1728)

## Reproduction

The checker computes the registry set difference from the two original Git commits. It reads the original and current per-owner bytes, checks the original assignment on every owner, opens the complete current canonical table, and cross-checks each row against the frozen November publication evidence recovered in December. The JSON retains each primary target, both owner digests and the recovered historical row digest when available. These inputs and results are specific to the revisions named in the report. [Checker](../../../scripts/adhoc/report_restored_owner_cohort.py) · [Historical recovery](https://github.com/CultureBotAI/MediaIngredientMech/pull/1748)

With the commits named in the report available in the MIM Git object database, run the checker first on `MIM:0003029`. It has a `kgmicrobe.compound` target. The M5 and M1 canaries matched SHA-256 `69ed0fac4c49596b9c4bdbf48f3680fa55d4835404ad9f67630309985ed1797b`. On both machines the full 412-owner report matched `c9199e5ad727875b72f2f550154ec16b9c80ca70615de8f0856a9516cd9da5b0`. The checker accepts fresh output paths.

```sh
uv run --frozen python scripts/adhoc/report_restored_owner_cohort.py --only-owner MIM:0003029 --output canary.json
uv run --frozen python scripts/adhoc/report_restored_owner_cohort.py --output cohort.json
cmp cohort.json reports/successor_sssom_20261208/restored-owner-cohort/cohort.json
```
