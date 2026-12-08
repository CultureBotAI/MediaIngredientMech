# Source-supported chemical identities

The native registry now contains 3,441 owners. The [84-case result](dispositions.tsv) gives each actual allocation or reason for remaining unregistered. The [native readback](native-readback.json) verifies all 59 new files and their ChEBI terms against the ordinary KGM ontology input. It preserves the 3,028 earlier canonical mapping rows and 3,169 earlier mapped collection members. The 23 holds and two exclusions have empty permanent-ID fields in the result. Its SHA-256 is `ea8057c2e977484e443bdb01c2ce2f593b029c7f3826ec0383e39ece54ac3b6c`. The independent native readback is `752a8eaff34e974ee5201e4d59b93363b202b9bed157400d9bcf08f8c4a43180`.

The roster contains 84 candidate materials from the KGM source inventory. Two independent review passes followed the original numeric ChEBI order. They accepted 59 chemically defined materials, held 23 for additional evidence, and excluded two indexed radicals. The 59 accepted materials have an original BacDive ingredient name, chemical identifier and controlled role as a tested material. Fifty-seven include the exact identifier in the assay catalogue; two use verified rows from the original provider material field. A test category establishes the vocabulary entry. It does not establish an experimental outcome.

The first 14 registered materials are in [PR #1648](https://github.com/CultureBotAI/MediaIngredientMech/pull/1648). This follow-on uses its 3,382-owner branch, the December registry with 2,956 owners, and both families of prior archived identifiers. The public inventory and source review are separate from curation of native owners. The prior mapping release and source-binding files retain their original decisions.

The numbered [roster](roster.tsv) and the independent [first](first-42.json) and [second](last-42.json) decision files include the source locators and reasons. The chemistry checks compare the supplied label and primary ID to the frozen ChEBI structure key, molecular formula and charge. Competing forms, historical identifiers, registered aliases, previously withheld external assertions, and alternatives sharing a structure were checked before allocation. The review held source labels that do not resolve a stereoisomer and source endpoints that lack an independent original identification.

The native writer registers the first accepted case alone, then reopens its actual mint record before staging the remaining 58. The ordinary record exporter and the KGM ChEBI lookup separately verify the resulting files. `scripts/adhoc/intake_second_reviewed_cohort.py` applies the closed roster; `scripts/adhoc/verify_reviewed_substrate_additions.py` independently checks the complete output. The archived external assertion review, source registry and KGM build each have their own admission requirements.

The scoped inventory comes from [PR #1646](https://github.com/CultureBotAI/MediaIngredientMech/pull/1646). The source chemistry and canonical MIM data use SHA-256. The original 84-row roster is `e9c9dc1933c9981c4e4810b9a3298715044aec686f697ddaf6c05b83ac163e76`. The two reviewed decision files are `1e4616d94924d0a77df53c4f5c7a5b23118f2a4321269959078c2acc22c96e99` and `3a2ba806cdf5bd51d44430ffd64eef35f84541598a1686eeceb2e183f0a76283`. The ChEBI snapshot is `081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7`. The BacDive catalogue is `bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205` and its independent ingredient-level table is `4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969`.

## Flat identifier tables

The 59 reviewed owners extend the historical browser and combined flat lists from 2,970 to 3,029 rows. This includes the 14 earlier flat additions. Each selected owner has its own stable ID, ChEBI concept, resolvable label and unavailable occurrence counts. The independent readback found all 59 in the eight selected products and reproduced every earlier row and resolution. The complete native registry and the historical flat lists have different coverage.

```sh
python scripts/adhoc/export_selected_substrate_flat_rows.py \
  --base 104eccc1518277a005736b16909e078937cb1872 \
  --revision bd66e14e3b78a24bac7cf30344f1671c68cb626c \
  --flat-base b577370703e5ba8c7cd9bf456513160c3e9ba171 \
  --native-readback reports/reviewed_substrate_intake_20261208/native-readback.json \
  --out flat-substrate-59
```

The single-owner canary used `--only MIM:0003383` and a separate output directory. The native readback and the flat readback accompanying this report record exactly which inputs and product bytes were checked.
