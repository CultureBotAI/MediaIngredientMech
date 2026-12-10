# Five duplicate-identifier groups in the December successor

All 13 original records still have the same permanent MIM accession and preferred name. Six acquired a different native identifier. For each of those six, the former identifier is present in the native legacy list, the accession adoption is recorded in its curation history, and the exact assertion about the old target is withheld. The successor contains no exact assertion for any of their six replacement identifiers. Both decision columns in [the owner inventory](owners.tsv) come from the successor review. The first looks up the previous target and the second looks up the current target.

| Previous identifier | Previous records | Current records with that identifier |
|---|---:|---:|
| CHEBI:86477 | 2 | 1 |
| FOODON:03315719 | 2 | 1 |
| FOODON:03315720 | 4 | 2 |
| MICRO:0000178 | 2 | 1 |
| MICRO:0001363 | 3 | 2 |

The native duplicate audit compares identifiers within the curated collection. It retains the two remaining pairs for further review. The released assertion and its predicate govern downstream use of a target. Of these 13 owners, only the liver extract record, MIM:0001537, has a supported exact assertion to its current identifier in this candidate.

The trace compares native records before accession adoption (`91b7384e136e146350426b96648a3eb1e06cb899`) with the complete candidate (`fc845f3d7e3de7ca2b6bfbea70b8dfbff7e2feba`). Extract `mapping-dispositions.tsv` from the reviewed successor package and run the trace from this checkout.

```sh
python scripts/adhoc/trace_successor_duplicate_families.py /path/to/mapping-dispositions.tsv | diff reports/successor_sssom_20261208/duplicate_families/owners.tsv -
python scripts/audit_duplicate_identifiers.py --check
```

[Publication gate](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431) · [Candidate mapping release](https://github.com/CultureBotAI/MediaIngredientMech/pull/1704)
