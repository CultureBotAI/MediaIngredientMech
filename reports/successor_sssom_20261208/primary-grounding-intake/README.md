# Recovering prior primary assertions for the December owner gaps

The December full-graph preflight identifies 523 MIM records with incomplete canonical grounding. A completed native November publication supplies exact primary assertions for 513 of those materials. Each of these 513 historical owner files still matches its December owner byte for byte. The 10 remaining owners have changed. Restore source evidence for review before generating the current canonical SSSOM. [Original gap inventory](https://github.com/CultureBotAI/MediaIngredientMech/pull/1730) · [Native publication replay](https://github.com/CultureBotAI/MediaIngredientMech/pull/1743)

| December canonical coverage | Historical installation supported | Historical installation held | Changed owner | Total |
|---|---:|---:|---:|---:|
| No canonical row | 461 | 6 | 9 | 476 |
| Existing assertions all withheld | 30 | 16 | 1 | 47 |
| Total | 491 | 22 | 10 | 523 |

The [owner ledger](owners.tsv) records each current target, owner digest, original requirements, historical decision and generated and applied row digests. The [summary](summary.json) records the input and output digests. Historical installation support applies to that publication. December review and recipe-source acceptance are separate decisions.

## Review priorities

1. Review the 57 historically supported rows with external targets against the current complete material, scientific evidence, identifiers and aliases. Check the 19 historically held external rows against their scientific objections. The recovered external targets include 26 ChEBI, 26 CAS and 24 other ontology or vocabulary targets.
2. For 437 rows with KG-local targets, seek a reviewed provider-to-permanent-MIM link for use in KG-Microbe. The historical local correspondence can inform the review. Of these rows, 434 were supported for the old canonical installation and three were held. A local stock or mixture name on its own does not identify a source preparation.
3. Review all ten changed owners against the current native record and original source. For the 47 owners with existing held rows, inspect the reason for each December hold before considering any replacement.
4. Inspect both the generated and installed columns for the 24 recovered rows whose field values differ between those stages. The table retains both digests. Current curation must address any retained comments, source tokens and display aliases.

The [external-target check](external-target-checks.json) found an exact preferred-label match in the frozen KG-Microbe inputs for 31 of the 50 ontology assertions. Nineteen distinct terms fall outside the selected subset tables, including six MICRO, two NCIt and eleven MeSH terms. Verify these terms in their original vocabularies and check the node in the staged graph before using it as an endpoint. All 26 CAS numbers pass their check digit. Twenty-five also appear in the current owner's dedicated CAS property. The selenium dioxide record names CAS 7446-08-4 as its identifier and cites source evidence, with no separate chemical-property confirmation. The ledger preserves each historical hold for current scientific review. [External-target follow-up](https://github.com/CultureBotAI/MediaIngredientMech/issues/1751)

All 76 individual outcomes also reproduced against [the separately finalized M5 ontology inputs](m5-finalized-target-checks.json). Their five table digests differ from those in the earlier release-term audit. The second check reads each node-table digest from its source finalization receipt. Eleven recovered assertions share their subject, predicate and object with an existing held December row, while all eleven differ in at least one other field. Retain the existing whole-row decisions when assessing those replacements.

The 17β-estradiol canary (MIM:0002957) recovered the historical ChEBI:16469 exact row from original candidate and applied position 43. M5 and the second checkout produced byte-identical 523-owner ledgers, summaries and complete 513-row review inputs. The extraction adds zero current release approvals or recipe bindings.

## Raw ontology records

The M5 raw-authority check recovered the proposed object label for all 19 targets outside both KG-Microbe subsets. Seventeen resolve directly in the frozen upstream data. MeSH 2026 declares nine concepts, the topical descriptor for Peptones and a chemical supplementary concept record for cinerubine A. The other six direct targets are four MicrO classes and two NCIt classes. Each MeSH concept's lexical term has a separate UI. The report retains the exact RDF class and the linked identifiers. [Raw authority observations](m5-raw-ontology-targets.json)

For Oxoid Blood Agar Base No. 2 and water-lysed sheep blood, MicrO declares classes under `http://purl.obolibrary.org/obo/MicrO.owl/MICRO_0002390` and `http://purl.obolibrary.org/obo/MicrO.owl/MICRO_0002399`. The ordinary OBO expansions of the proposed CURIEs have zero RDF subject or object mentions in this snapshot. The alternative-ID check found no class declaring either CURIE. These two endpoints need explicit identifier reconciliation. Use of any of the 19 in KG-Microbe still requires a reviewed material binding and verification of the emitted endpoint in the staged graph. The historical holds for soy peptone and apple pectin carry forward. [Per-owner results](m5-raw-ontology-targets.json)

Material scope needs separate review even when an authority label matches. MIM:0002830 names lanthanum(III) nitrate hexahydrate. Its proposed MeSH concept M0313204 names lanthanide nitrate hexahydrate and belongs to the chemical supplementary record C016534 for lanthanide nitrate. The upstream identifier and labels alone cannot settle this exact mapping. The report records the status predicates present in each frozen resource. An empty status object means the queried status predicates had no values in that record. [Raw authority observations](m5-raw-ontology-targets.json)

## Reproduce on the frozen sources

Use the `owner-requirements.tsv` emitted by the [December owner preflight](https://github.com/CultureBotAI/MediaIngredientMech/pull/1730) and the original November integration checkout's `.temp` directory. The commands check the completed application, generated and installed rows, December source and decisions, and each selected physical owner. The output directory must be new.

```sh
PYTHONPATH=src python scripts/adhoc/recover_successor_primary_grounding_rows.py --evidence-dir "$ARCHIVE" --requirements "$REQUIREMENTS" --only-owner MIM:0002957 --output .temp/grounding-canary
PYTHONPATH=src python scripts/adhoc/recover_successor_primary_grounding_rows.py --evidence-dir "$ARCHIVE" --requirements "$REQUIREMENTS" --output .temp/grounding-all
cmp .temp/grounding-all/owners.tsv reports/successor_sssom_20261208/primary-grounding-intake/owners.tsv
cmp .temp/grounding-all/summary.json reports/successor_sssom_20261208/primary-grounding-intake/summary.json
PYTHONPATH=src python scripts/adhoc/check_recovered_external_targets.py --intake .temp/grounding-all/historical-intake.tsv --requirements "$REQUIREMENTS" --transforms "$KGM_TRANSFORMED" --output .temp/grounding-all/external-target-checks.json
cmp .temp/grounding-all/external-target-checks.json reports/successor_sssom_20261208/primary-grounding-intake/external-target-checks.json
PYTHONPATH=src python scripts/adhoc/check_recovered_external_targets.py --intake .temp/grounding-all/historical-intake.tsv --requirements "$REQUIREMENTS" --transforms "$M5_KGM_TRANSFORMED" --m5-finalized --output .temp/grounding-all/m5-finalized.json
cmp .temp/grounding-all/m5-finalized.json reports/successor_sssom_20261208/primary-grounding-intake/m5-finalized-target-checks.json
python scripts/adhoc/check_omitted_ontology_targets.py --intake .temp/grounding-all/historical-intake.tsv --kg-root "$M5_KGM_ROOT" --only-owner MIM:0000359 --output .temp/grounding-all/apidaecin-authority.json
python scripts/adhoc/check_omitted_ontology_targets.py --intake .temp/grounding-all/historical-intake.tsv --kg-root "$M5_KGM_ROOT" --output .temp/grounding-all/raw-ontology-targets.json
cmp .temp/grounding-all/raw-ontology-targets.json reports/successor_sssom_20261208/primary-grounding-intake/m5-raw-ontology-targets.json
```
