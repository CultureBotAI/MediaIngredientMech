# CAS transport in the December candidate

The three failing CAS tests in [release PR 1704](https://github.com/CultureBotAI/MediaIngredientMech/pull/1704) flag 27 distinct canonical assertions. The final release review supports one of those assertions and withholds the other 26. All 27 resolve to their permanent MIM owner through the selected review.

| Native test expectation | Supported | Withheld |
|---|---:|---:|
| A symmetric row's CAS is absent from both its synonyms and the eleven reviewed KG-Microbe node-xref routes | 1 | 9 |
| A symmetric row's subject label has no matching preferred term in the mapped aggregate | 0 | 16 |
| The row carries a CAS different from the owner's CAS | 0 | 3 |

Two withheld assertions fail both CAS token checks. The checks give identical results on the original canonical table and on both complete trial tables. The 16 withheld assertions with unmatched labels span 13 distinct labels and 13 permanent MIM owners. Fifteen assertions pass the underlying token and transport checks when read against their permanent owner. Position 2152 also lacks a verified transport route for its current owner. Two stale tokens, positions 953 and 2487, belong to the seven-row invalid-CAS diagnostic. The third, position 2786, is already explicitly withheld for the thiamine hydrate. The separate withdrawal of the asparagine CAS mapping at 1570 remains in force. [Row-by-row results](cas-currency-diagnostics.tsv) · [Final release decisions](mapping-review.json) · [Alias trial](https://github.com/CultureBotAI/MediaIngredientMech/pull/1729) · [Ontology trial](https://github.com/CultureBotAI/MediaIngredientMech/pull/1743) · [Generator diagnostic](https://github.com/CultureBotAI/MediaIngredientMech/pull/1763)

At supported position 3015, MIM:0003369 and the ChEBI transform both identify methylmalonic acid as CHEBI:30860. Both contain CAS 516-05-2. KG-Microbe's ordinary December mapping candidate resolves the permanent MIM ID and the chemical name to CHEBI:30860. Its runtime returns no target for the CAS query. The KGX enrichment API returns only MIM:0003369 for the target's xrefs. This concerns identifier lookup and enrichment. The supported assertion itself received an exact-form review. [MIM issue 1772](https://github.com/CultureBotAI/MediaIngredientMech/issues/1772)

Reproduce the release comparison from the checkout containing this report using the full trial tables from PRs 1729 and 1743. The diagnostic checks the input hashes, all 9,620 original row digests against their final decisions, and the flagged owners against the selected review's record digests. Position 953 exercises both token checks and an existing generator diagnostic.

```sh
python scripts/adhoc/audit_december_cas_currency.py "$ALIAS_TRIAL" "$ONTOLOGY_TRIAL" --position 953
python scripts/adhoc/audit_december_cas_currency.py "$ALIAS_TRIAL" "$ONTOLOGY_TRIAL" > audit.tsv
cmp audit.tsv reports/successor_sssom_20261208/cas-currency-diagnostics.tsv
```

M5 replayed the same full candidate with one additional entry in KG-Microbe's native `mappings/ingredient_name_scopes.tsv`. With that entry, lookup by CAS 516-05-2 returned CHEBI:30860 and its KGX enrichment xrefs contained both MIM:0003369 and cas:516-05-2. The Acriflavine CAS still resolved to NCIT:C76253, and the withdrawn asparagine registry mapping stayed out of exact runtime xrefs. Across the full candidate, MIM:0003369 was the sole MIM subject for CHEBI:30860. Both runs excluded the CAS from identity xrefs and used identical candidate archive and ontology input bytes. The scope entry exists in the local trial. Downstream adoption and final merged-graph readback remain open. [Selected runtime](methylmalonic-cas-runtime.json) · [Local policy trial](methylmalonic-cas-local-trial.json) · [Single policy entry](methylmalonic-scope-trial.tsv)

The runtime probe uses the full ordinary candidate archive, the real ChEBI node table, and the KG-Microbe Python environment. The original and trial commands below require an isolated clean checkout at `e31f5fadfa922a8eb7cbf729d4cea9c135e5eef3`. The probe validates the candidate and node-table digests and the exact policy bytes.

```sh
python scripts/adhoc/readback_methylmalonic_cas_transport.py "$KG_ROOT" "$CANDIDATE" "$CHEBI_NODES"
cat reports/successor_sssom_20261208/methylmalonic-scope-trial.tsv >> "$KG_ROOT/mappings/ingredient_name_scopes.tsv"
python scripts/adhoc/readback_methylmalonic_cas_transport.py "$KG_ROOT" "$CANDIDATE" "$CHEBI_NODES" --trial
```
