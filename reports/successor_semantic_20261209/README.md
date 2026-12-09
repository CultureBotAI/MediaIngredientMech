# Successor semantic graph review intake

The full graph build on [candidate #1704](https://github.com/CultureBotAI/MediaIngredientMech/pull/1704) first stops at `MIM:0002957`. Its record declares `CHEBI:16469`. The source records the original permanent-ID assignment and explicitly retains the scientific mapping and role holds. The canonical SSSOM table has no row for this subject. [Hosted full-graph check](https://github.com/CultureBotAI/MediaIngredientMech/actions/runs/48205680338/job/147968872542)

## Current owner coverage

At candidate revision `783620bbf7b891aca8e849891b40f255c98f6e98`, the native record and collection loader reads 9,980 permanent owners. Of these, 9,691 have MAPPED status, 203 have UNMAPPED status, two are AMBIGUOUS and 84 are REJECTED. The canonical mapping review validates 9,620 rows for 9,217 distinct owners.

Of the mapped records, 9,168 pass the mapped-owner checks. The remaining 523 include 476 without a canonical row and 47 whose existing canonical rows are all withheld. Across these owners, 512 lack their required exact primary row, 512 lack their declared grounding and 487 lack a unique preferred-label binding to the owner. These categories overlap. Scientific approval for each newly proposed canonical row requires its own review. [Owner coverage issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1724)

## Current graph assertions awaiting review

The current sources contain 3,350 nonmapping assertion identities eligible for review intake. All 3,350 are pending. The intake preserves original source paths, file digests, assertion kinds, one-based positions and payload digests. The source inventory excludes rejected records. It adds zero scientific approvals.

| Source assertion kind | Current intake |
| --- | ---: |
| Component | 2,341 |
| Nutritional role | 721 |
| Physicochemical role | 259 |
| Environmental context | 13 |
| Cellular or metabolic role | 8 |
| CultureMech recipe reference | 8 |

The September supported KGX contained 2,112 edges, including 1,603 mappings and 509 reviewed nonmapping assertions. Its manifest distinguishes the supported-subset PASS from the full graph FAIL. On the successor source, replay of the workflow's historical identity-projection report stops because the ingredient inventory differs from its baseline. The December 5 release published SSSOM products. The current semantic validator keeps every nonmapping assertion OPEN and needs a current assertion-level scientific review contract before any of these 3,350 can qualify through that route. [September release](https://github.com/CultureBotAI/MediaIngredientMech/releases/tag/mim-supported-2026-09-21) · [December 5 release](https://github.com/CultureBotAI/MediaIngredientMech/releases/tag/mim-sssom-2026-12-05) · [Current semantic review contract](https://github.com/CultureBotAI/MediaIngredientMech/issues/1728)

## Reproduce

Use the locked MIM runtime on the candidate checkout with this diagnostic. Choose fresh output directories for each run.

```bash
PYTHONPATH=src python scripts/adhoc/check_successor_semantic_owner_coverage.py \
  --root . --owner MIM:0000252 --output .temp/semantic-canary
PYTHONPATH=src python scripts/adhoc/check_successor_semantic_owner_coverage.py \
  --root . --output .temp/semantic-inventory
```

The canary writes two original assertion positions with pending status. The full command writes a requirement ledger, an assertion intake ledger and a summary. Both runs check the native scientific mapping review and original source bytes. The supported SSSOM decisions, full graph, supported graph and graph publication require their existing native workflows. [Current semantic release workflow](../../docs/CURRENT_SEMANTIC_GRAPH.md)
