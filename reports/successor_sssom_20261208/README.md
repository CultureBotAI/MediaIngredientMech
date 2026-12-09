# December 8 MIM release candidate

The review supports 8,312 of 9,620 canonical mapping rows. The supported table covers 8,264 permanent MIM subjects. Another 953 subjects occur only in the withheld table. A subject with a withheld external mapping keeps its registered MIM identity.

The public ingredient lists and browser cover all 9,980 active registry IDs on this candidate. Their mapping status comes from each native ingredient record. Use the reviewed SSSOM partitions for decisions about a particular mapping. The full export preserves missing occurrence counts for 6,927 entries. On M5, the list and browser checks recovered all 15,459 curated labels and the site build verified all 9,980 ingredient pages. To repeat the checks, run `just qc-flat-coverage` and `uv run --frozen python scripts/build_pages_site.py --output <new-directory>`. [Export coverage issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1691)

| Source of decision | Supported | Withheld |
|---|---:|---:|
| December supported row with identical owner and assertion | 1,506 | 0 |
| December supported row with a changed owner | 200 | 17 |
| December withheld row | 0 | 1,291 |
| New assertions after correction of their mapping metadata | 6,606 | 0 |
| Total | 8,312 | 1,308 |

The 6,606 new assertions cover 6,532 Rhea material identities, 72 BacDive identities and one each from Madin and MediaDive. All resolve to their reviewed ChEBI identifiers and labels in the KG-Microbe transform. A MIM reaction-input category records the material in the registry. Rhea reactions retain their own IDs and the ChEBI identifiers for their participants. [New assertion review](new_rows.md)

The 217 changed-owner rows were assessed against their complete published payloads. Seventeen require correction to an asserted name, grounding, method or scope. The decision table and structured report identify each affected field. [Changed-owner decisions](changed_owners.tsv) · [Structured review](../../reviews/structured/20261209T010112Z-successor-changed-owners/review.md) · [Six rejected names](https://github.com/CultureBotAI/MediaIngredientMech/issues/1698) · [Eleven other assertions](https://github.com/CultureBotAI/MediaIngredientMech/issues/1701)

The paired companion separately accounts for 51 historical claims. It supports 18 of 20 mappings, 17 of 18 registry annotations, all three supplier claims and two of ten occurrences. Its 40 supported and 11 withheld claims are counted separately from the canonical SSSOM rows. [Companion evidence](companion-evidence.json)

The ordinary review binds the complete canonical source, native owners, policy and row evidence. The standalone release selection pins that review and its companion. The December withdrawal and ID migration proofs are replayed from the historical repository. The package contains both mapping tables, their position-by-position dispositions, checksums and the 2,956 historical ID migrations. [Release selection](release-selection.json) · [Export and replay commands](../../docs/CURRENT_REVIEWED_EXPORTS.md)

KG-Microbe's candidate registry has 9,980 permanent owners. Its current release importer needs a recipe for the successor's paired review and a new registry package pin. The ordinary KG-Microbe refresh and production graph build still require those changes. The full MIM canonical table also retains 81 invariant findings, all in this candidate's withheld partition. [KG-Microbe integration](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1979) · [MIM publication gates](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431)
