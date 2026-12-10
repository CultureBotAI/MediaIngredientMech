# Review priorities for the 1,308 withheld mappings

The [complete queue](withheld-priorities.tsv) contains one row per withheld candidate assertion. Its 1,025 permanent MIM subjects include 953 whose assertions are all withheld and 72 with a separate supported assertion. An additional 763 registered materials have no canonical assertion in this release candidate. These numbers describe MIM-to-target claims. KG-Microbe also needs evidence connecting the original source material to a permanent MIM record.

## First source binding for the KG-Microbe build

Start with MediaDive 4, distilled water. Across 3,958 original recipe occurrences, the successor currently emits the provider identifier. Permanent MIM:0000963 exists for distilled water. Nine original rows have an explicit attribute, including preparation-specific qualifiers. Check the original occurrence and its recipe context before selecting the material for that occurrence. Keep assertion 1078 to ChEBI water withheld. This single source accounts for 42% of the successor's source-only MediaDive occurrences. [Distilled water source review](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1988)

The December and successor resolver pairs were exercised on the same 35,133 recipe occurrences from 1,214 MediaDive source IDs. The successor pair produced 749 external, 41 KG-local and 424 provider-only IDs (9,329 provider-only occurrences). December produced 755, 42 and 417 respectively. Seven December source-to-MIM fallbacks cover 1,331 occurrences in the successor's provider-only group. Six referenced MIM records have changed since that review. If all seven are approved against the successor, 417 provider-only IDs would remain across 7,998 occurrences. Those are projected counts. [Seven source bindings and candidate evidence](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1987)

## Start with the 17 newly withheld assertions

1. Correct the five rows with explicit rejected synonyms, then review every field in each regenerated row. The affected materials are lipoic acid, EDTA, ferric ammonium citrate, menadione and nicotinic acid. For the sixth material in the same issue, JCM 403 vitamin solution, the provider wording occurs in both label columns. Its reviewed MediaDive source binding and the name of its KG-Microbe target require separate decisions. [Rejected-name issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1698) · [Mixture source review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1711)
2. Review the eleven other changed-owner assertions. Five have superseded grounding, labels or matching methods. Five require evidence for the preparation, molecular form or synonym scope. One contains a source observation whose evidentiary basis differs from the chemical identity. The issue identifies the original source position and related broader claims. [Eleven-assertion review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1701)

M1 and M5 independently compared the December decisions with the historical native producer output. All 17 newly held assertions have an identical owner record across those inputs and exactly one generated row with the same subject, predicate and target. The complete payload changes in every case. Positions 429, 1571 and 2936 also have additional generated rows for the same subject. No selected row retains a literal alias marked rejected on its current owner. Check the ordinary publication selector’s output as well, since it combines existing and generated provenance and comments. The 17 decisions remain withheld. [Full row comparisons, including sibling assertions](newly-held-native-comparison.json)

For elemental sulfur, the independent scientific review supports the material identity and manual curation method. Several of the 16 alternate names can also retrieve the sulfur atom or polysulfur from ChEBI. Preserve the context of those names on the ingredient record and restrict their use in general lookup before publishing the complete row. KG-Microbe still has 123 open occurrences for MediaDive compound 80. Each needs source evidence for the ingredient endpoint. [Sulfur review](../../reviews/structured/20261209T154952Z-elemental-sulfur-complete-row/review.yaml) · [MIM alias decision](https://github.com/CultureBotAI/MediaIngredientMech/issues/1881) · [KG-Microbe source issue](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1991)

## Carry the 16 formal withdrawals forward

An exact identity that was formally withdrawn needs new, independently reviewed evidence. Keep the withdrawal visible to graph consumers. A source may still link to the material's permanent MIM ID if its whole-material identity is established. [Withdrawn rows and reasons](https://github.com/CultureBotAI/MediaIngredientMech/blob/865c13d8e6be03144d555babcc4e916ba98eef68/reports/sssom_release_20261203/withdrawal-evidence.json)

## Work the 1,275 longstanding holds by their recorded reason

Each assertion occurs once in this table. Grouping follows the leading reason in its historical review. Other scientific questions can apply to the same row. Within each group, prioritize materials that still lack an eligible endpoint in an emitted KG-Microbe recipe.

| Recorded reason | Assertions | Next review |
|---|---:|---|
| Record-specific identity, aliases or evidence | 539 | Read the named owner and the full individual decision. Check material form and the original source in context. |
| Nonexact relation with unresolved alias scope | 200 | Check relation direction and coverage. A valid broader or close mapping still needs a separate decision before any use as identity. |
| Missing evidence for individual synonyms | 196 | Verify each exported token, remove unsupported names, and review the resulting assertion. |
| Name or chemical-form conflict across records | 94 | Compare competing permanent owners and the actual provider material. |
| Earlier mapping changed or added by a curation receipt | 59 | Replay the original recorded change against the current owner and row. |
| Preparation, concentration or instruction used as a name | 49 | Retain source qualifiers in evidence and identify the whole material separately. |
| Evidence for an exact match rests on lexical or close matching | 34 | Seek identity evidence or an appropriately scoped predicate. |
| Other individually recorded reasons | 104 | Start from the row's evidence pointer and apply its specific requirement. |

The candidate has 1,065 withheld exact, 187 withheld broad and 56 withheld close assertions. Its two supported broader mappings describe relationships and carry no ingredient-substitution authority. [Release selection](release-selection.json)

## Which source bindings lead to these owners

In the frozen KG-Microbe source inventory, three of seven admitted MediaDive source bindings and one of two admitted CultureMech references name an owner with a withheld assertion. Those four source-to-owner decisions and the withheld assertions answer different identity questions. Fifteen of the 459 historically continuous CultureMech references lead to 14 such owners. These historical cases still require current build selection.

Among 131 proposed BacDive source bindings, 19 proposed MediaDive bindings and 6,698 registered Rhea material correspondences, none names an owner with a withheld row in this candidate. The BacDive and MediaDive proposals still require source-level admission. Rhea retains its reviewed material crosswalk and native participant identifiers. Each row in the [overlap table](withheld-source-overlap.tsv) applies to one producer and one type of evidence, and different evidence types may overlap. [Frozen source inventory](https://github.com/CultureBotAI/MediaIngredientMech/pull/1696)

## Reproduction

From the candidate checkout, run the commands below against the archive produced by [the reviewed release candidate](https://github.com/CultureBotAI/MediaIngredientMech/pull/1704). The first command selects the lipoic acid assertion. The second indexes every withheld row and compares it with the committed TSV. The M5 and local outputs both have SHA-256 `2182bd8d890864686b255e2fa169f513f45e31b6f2587f246070b7987c6dc7e2`.

```sh
python scripts/adhoc/successor_withheld_priorities.py /path/to/mim-reviewed-sssom.tar.gz --only-position 1082
python scripts/adhoc/successor_withheld_priorities.py /path/to/mim-reviewed-sssom.tar.gz | diff reports/successor_sssom_20261208/withheld-priorities.tsv -
```

To reproduce the native comparison, pass the December candidate archive and the historical native generation’s TSV and manifest. Run the single sulfur position first, then repeat for all 17. The original M5 manifest and the relocated M1 manifest have different recorded paths. The normalized row array has SHA-256 `4c5c40f7146fe989882cc21f333a3fb5392e856993f885e374e587fa8b3897a8` on both hosts.

```sh
python scripts/adhoc/compare_new_holds_to_native_generation.py "$release" "$generated" "$manifest" --only-position 2719
python scripts/adhoc/compare_new_holds_to_native_generation.py "$release" "$generated" "$manifest" | jq -Sc '.rows' | shasum -a 256
```

The source-overlap check uses the `material-source-status.tsv` from `all-source-status-1aadd0e6-with-empirical` on M5. The producer/key field identifies the original source. Only named owner columns for the listed evidence types enter the comparison. MediaDive 1977 reproduced as an admitted binding with a withheld owner assertion before the full run. The M5 and local aggregate outputs have SHA-256 `88d5fece336a7dff5c29f20b7d1b2f388d071ac7c077a9471b57d4f6b3b91530`.

```sh
python scripts/adhoc/summarize_withheld_source_overlap.py /path/to/material-source-status.tsv --only-source MediaDive mediadive.ingredient:1977
python scripts/adhoc/summarize_withheld_source_overlap.py /path/to/material-source-status.tsv | diff reports/successor_sssom_20261208/withheld-source-overlap.tsv -
```

For production coverage, count original ingredient IDs and recipe occurrences with a verified external endpoint or a reviewed source-to-MIM fallback. The native registry counts and the SSSOM decision counts answer different questions. [KG-Microbe endpoint requirement](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)

## Check the KG-Microbe mapping products for withheld pairs

The successor at `b477a726ad5a190290484da543be465c08a75387` has 1,308 withheld assertions spanning 1,025 permanent MIM IDs. Each assertion has a distinct owner–target pair. The KG-Microbe import produced a candidate with 591,599 rows and a historical quarantine with 48,487 rows. Comparing both directions under every predicate found zero withheld pairs in the candidate. The quarantine retained 32 direct pairs across 31 owners, all under their original exact-match predicate. The old subject spelling conceals each of the 32 in a literal-string comparison. [Aggregate results](kgm-withheld-direct-pairs.json) · [MIM release candidate](https://github.com/CultureBotAI/MediaIngredientMech/pull/1999) · [KG-Microbe importer at the tested revision](https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/a91475679b95cfaf73927b28279b761a078320b8/scripts/mim_conservative_refresh.py)

The comparison resolves legacy CURIEs through the 2,956-row migration table and permanent CURIEs or project IRIs through the registered numeric prefix. The quarantine retains its historical filename namespace. The legacy crosswalk supplies the comparison with current MIM IDs. External identifiers retain their original spelling. The result covers direct pairs in those two mapping products. Transitive relationships, alias usage and the final graph require separate checks.

Run the comparison against the unpacked MIM package and the two compressed outputs of the KG-Microbe refresh. For each input the checker captures its bytes once, verifies their size and SHA-256 and reads the rows from that capture. The JSON records both source revisions and the four input digests. The `observed_script_file_sha256` field identifies the script file present when the report was written. The canary selects the owner of MediaDive ingredient 1855. Its two withheld pairs have zero matches in the candidate and one historical match in quarantine. Those two input directories must be supplied separately.

```sh
python scripts/adhoc/audit_kgm_withheld_direct_pairs.py \
  --package "$mim_package" --products "$kgm_output" --owner MIM:0002625
python scripts/adhoc/audit_kgm_withheld_direct_pairs.py \
  --package "$mim_package" --products "$kgm_output" \
  | diff reports/successor_sssom_20261208/kgm-withheld-direct-pairs.json -
```
