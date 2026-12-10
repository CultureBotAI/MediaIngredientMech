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

## Which historical reviews apply to the 476 owners without a candidate row?

All 476 permanent IDs and owner digests in the no-row portion of the intake match the candidate at `b477a726ad5a190290484da543be465c08a75387`. The [owner-by-owner comparison](b477-rowless-owner-targets.tsv) gives both identifiers from each original YAML and the historical installation decision for its primary identifier. A blank decision identifies a changed owner for which this intake did not carry forward the historical assertion. [Source reconciliation issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/2006)

| Primary identifier compared with the ontology target | Supported for historical installation | Held at historical installation | Changed owner | Owners |
| --- | ---: | ---: | ---: | ---: |
| Same identifier | 415 | 6 | 9 | 430 |
| Different identifiers | 46 | 0 | 0 | 46 |
| Total | 461 | 6 | 9 | 476 |

For the 46 with different identifiers, the historical exact review applies to a KG-Microbe-local primary identifier in 27 cases and a CAS identifier in 19. All 46 owner records describe the separate ontology target with `mapping_quality: NARROW_MATCH`. Review the complete assertion for each target with its original direction. For the nine changed owners, the subsequent review locates six reaction-input records and three preparation records and gives their original evidence. All 476 retain their permanent MIM IDs. A verified recipe occurrence still requires a source-to-owner binding. [Changed-owner review](https://github.com/CultureBotAI/MediaIngredientMech/blob/3e09e1529f1f1d87a09093e1152a0ed36506ff06/reports/successor_sssom_20261208/primary-grounding-intake/ten-changed.md)

Run from the project checkout with both Git commits available. The first command checks the cerium(III) nitrate hexahydrate record, whose primary identifier is CAS 10294-41-4 and whose separate ontology target is MeSH M0319657.

```sh
python scripts/adhoc/compare_rowless_owner_targets.py --owner MIM:0002742
python scripts/adhoc/compare_rowless_owner_targets.py | diff reports/successor_sssom_20261208/primary-grounding-intake/b477-rowless-owner-targets.tsv -
```

The [separate ontology-assertion readback](b477-rowless-historical-ontology.json) recovers one assessed `skos:broadMatch` for each of the 46 owners, covering 37 external targets. All 13 installed fields matched the corresponding reviewed proposal. Four proposals differed from their generated input rows. The historical installation supported 45 broader assertions and withheld one. For `MIM:0002967`, the original decision supported the exact primary CAS identifier and withheld the broader assertion to `CHEBI:47704` because its aliases included a malformed formula. Use the complete installed row and its own decision when reviewing these assertions for the successor. The 476 owners still have zero rows in the candidate.

For this readback, run the helper from the revision containing the audit. It uses the historical verification code from `1be78cb4b17194ba5c298697fda14286af79270a`. Supply the original November publication evidence directory or its checksum-identical mirror with `--evidence-dir`. The canary checks the historical hold.

```sh
PYTHONPATH=src python scripts/adhoc/audit_rowless_historical_ontology.py \
  --evidence-dir "$ARCHIVE" --owner MIM:0002967
PYTHONPATH=src python scripts/adhoc/audit_rowless_historical_ontology.py \
  --evidence-dir "$ARCHIVE" | diff reports/successor_sssom_20261208/primary-grounding-intake/b477-rowless-historical-ontology.json -
```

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
```
