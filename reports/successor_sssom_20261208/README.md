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

KG-Microbe's candidate registry has 9,980 permanent owners. The open KG-Microbe importer PR implements the paired-review recipe and registry package pin. Production adoption of that importer and verification of the final graph are pending. The full MIM canonical table retains 81 invariant findings, all in this candidate's withheld partition. [KG-Microbe importer](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/1980) · [MIM publication gates](https://github.com/CultureBotAI/MediaIngredientMech/issues/1431)

## Canonical corrections tested against the KG-Microbe build

The M5 validator read all 9,620 assertions with checksums for the six KG-Microbe node tables used by Rule B4. The selected ontology transform supplied ChEBI, ENVO, FOODON and UBERON. The separately finalized ontology-stub producer supplied the BTO and MICRO nodes referenced by the graph. In release mode the validator also checks that every applicable target has its canonical label. Its source TSV has no field for synonym scope. [Six input hashes](kg-microbe-ontology-nodes.sha256) · [Release validation](https://github.com/CultureBotAI/MediaIngredientMech/issues/1841)

| Input | Native findings | Affected rows | Reviewed release disposition |
|---|---:|---:|---|
| Current canonical SSSOM | 81 | 78 | All withheld |
| Proposed replacements for those 78 rows | 0 | 0 | Each replacement awaits review |

M1 and M5 produced byte-identical rejection TSVs for both inputs. The proposed table preserves all 8,312 supported rows and 1,230 other withheld rows byte for byte. Seventy-five changes remove rejected names. Three concern the polymer, hydrate and salt assertions at positions 2305, 1569 and 2394. The current canonical-file rejection test still fails on the rejected names. Native generation and a new decision on each changed assertion are required before installation. Review the three historical CAS display strings in context and carry the formal withdrawals forward. [Comparison of both physical diagnostics](pinned-canonical-comparison.json) · [Evidence for the trial and its three CAS strings](https://github.com/CultureBotAI/MediaIngredientMech/blob/3c5c70add14889a1f94fa78304066d9d1bf1b120/reports/successor_sssom_20261208/canonical-preflight/three-native-rows.md)

To reproduce, set `full` to the selected KG-Microbe `data/transformed/ontologies` directory and `stubs` to its selected `data/transformed/ontologies_stubs` directory. Set `trial` to the table reconstructed from the [archived correction patch and verified first-stage projection](https://github.com/CultureBotAI/MediaIngredientMech/pull/1743). Run from this candidate checkout using Bash. The first validation should exit 2 and the trial should exit 0. The comparator authenticates both physical diagnostics and verifies the original review against every source position.

```bash
out=.temp/pinned-ontology-review
mkdir -p "$out/nodes"
ln -s "$full"/{chebi,envo,foodon,uberon}_nodes.tsv "$stubs"/{bto,micro}_nodes.tsv "$out/nodes/"
report=reports/successor_sssom_20261208
source=mappings/ingredient_mappings.sssom.tsv
just qc-release-sssom "$out/nodes" "$report/kg-microbe-ontology-nodes.sha256" "$source" "$out/current.tsv" > "$out/current.log" 2>&1 || test "$?" -eq 2
just qc-release-sssom "$out/nodes" "$report/kg-microbe-ontology-nodes.sha256" "$trial" "$out/trial.tsv" > "$out/trial.log" 2>&1
uv run --frozen python scripts/adhoc/compare_pinned_successor_rejections.py "$source" "$trial" \
  "$report/mapping-review.json" "$out/current.tsv" "$out/trial.tsv" "$out/current.log" "$out/trial.log" > "$out/comparison.json"
cmp "$out/comparison.json" "$report/pinned-canonical-comparison.json"
```

M5 returned exit 2 on the current file and exit 0 on the trial. The candidate log SHA-256 is `bb905003b9ee767b6744c4123d6ec6779f47e511e6516f28448158da7fac7dd8`. The trial log SHA-256 is `6987ebb4c95e8111ceae79e2add51267cd3ac17e1c3dd863edb3a1c40c768f2b`. The comparator accepts `--recorded-m5` to authenticate those original transcripts. A new run checks the six-namespace verification line and outcome in each transcript.
