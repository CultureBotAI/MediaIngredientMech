# Native publication selection for 17 newly withheld rows

The existing December candidate withholds all 17 original assertions. MIM’s publication selector combined their historical source text and comments with a reproducible November generation. All 17 proposed payloads differ from their generated rows. Four would carry forward claims that the December review explicitly questioned. Their original decisions and the decisions of their siblings still apply. [Selector integrity issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1883)

| December row | What the actual proposal carries forward | Next decision |
| ---: | --- | --- |
| 429, Ardacin B | The comment presents both NCIT:C169786 and CHEBI:24396 as parents. | Reconcile the obsolete parent text with the paired removal and new ChEBI broad match. |
| 1571, L-asparagine monohydrate | The comment calls NCIT:C87433 a broad parent and the local handle primary. | Review the old broad match, proposed exact match and retained local row together. |
| 2459, Rifamycin | The retained comment includes source-observation claims outside the chemical-family assessment. | Review those claims separately before publishing them as part of this assertion. |
| 2961, Xanthine | The selected row says manual curation while its retained comment describes CAS grounding. | Reconcile the method statement with the reviewed chemical scope. |

Sulfur was the first native run. Canonical row 2719 and generated row 3056 selected a 13-field proposal with `semapv:ManualMappingCuration`, dated 2026-11-10. Its original correction comment and source history are retained. The sulfur postimage has SHA-256 `14897fd32c1554e22fa2477be33eb3c60b58b89ade4d526b61cce4b6f7fe46fe` in both the single-owner and complete-cohort outputs. The complete JSON records each of the other positions, its held reason, every field difference, the generated row, the native proposed row and its digest. [Native selection JSON](selection.json)

## Siblings and suppression

The 17 subjects required one additional owner to preserve a historical EDTA token suppression. The selector retained that suppression on the salt owner MIM:0000997, with MIM:0001002 as the token’s owner. Across those 18 subjects there are 24 canonical rows, all withheld in the input release. Twenty-two have a same-triple proposal, two have removal entries, and two additional generated rows have no prior same-triple assertion. The changes are the Ardacin B parent and the predicate on the NCIt hydrate mapping. The JSON preserves all 26 entries. Scientific approval is still needed for every change to a disposition.

The selector copied prior source tokens into all 17 case proposals. In seven cases (429, 1082, 1122, 1571, 2459, 2719 and 2961) it also restored a nonempty earlier comment absent from the generation. The other ten proposals retain the generator’s comment. Narrowing the name or label fields still needs review of the resulting full payload, including remaining names and the subject’s other mappings.

## Reproduction

The diagnostic reads the committed native selector and verifies its complete source closure against `cd567a48e`. It authenticates all 9,620 canonical rows against the physical release ledger, all 3,543 generated rows against the November SSSOM checksum, both full sidecars and all 3,368 generation-owner files against the reproduced native manifest. The mapped directory supplied 3,155 owner files and the unmapped directory supplied 213. The native stable-ID index resolves both directions of all 34 historical and 21 generated suppressions before selecting subject histories. The cohort is disjoint from the generation’s seven separate CAS dispositions.

Use the relocated native generator’s product directory (manifest `86754be9…`) with its original physically readable owner files and the December reviewed SSSOM tarball (`1e535716…`). The output argument must be a fresh file.

```bash
python scripts/adhoc/diagnose_newly_held_publication_selection.py "$PRODUCTS" "$REVIEWED_SSSOM_ARCHIVE" sulfur.json --only-position 2719
python scripts/adhoc/diagnose_newly_held_publication_selection.py "$PRODUCTS" "$REVIEWED_SSSOM_ARCHIVE" all17.json
```

The full diagnostic SHA-256 is `4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d`. The report concerns the earlier generator, selected current owner bytes, and the publication selector’s row proposals. A qualified publication from the complete 9,980-owner corpus still needs its own source, generation, review, and application evidence.
