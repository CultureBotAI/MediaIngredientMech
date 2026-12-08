# Defined substrate intake

After registering MIM:0003370, the existing composite MIM:0000794 refers to CHEBI:16133 with the native `MIM_CATALOG` scope. The referenced chemical identifier and component relationship are preserved. The complete native component check covers 3,382 records and 2,341 components. [Issue #1649](https://github.com/CultureBotAI/MediaIngredientMech/issues/1649)

The dependent registry at `68bba8a68c79049e7602e4b10a12b1baf700d840` has 3,368 active owners. The December release at `865c13d8e6be03144d555babcc4e916ba98eef68` contains the same first 2,956 mint rows. This draft appends 14 native records to the longer ledger. Incorporating them into an official release requires reconciling that dependency with public main.

| MIM ID | Chemical material | ChEBI | Source |
|---|---|---|---|
| MIM:0003369 | methylmalonic acid | CHEBI:30860 | BacDive 268 |
| MIM:0003370 | cyclopentanol | CHEBI:16133 | Madin |
| MIM:0003371 | D-glyceraldehyde | CHEBI:17378 | BacDive 455 |
| MIM:0003372 | heptacosane | CHEBI:32941 | BacDive 315 |
| MIM:0003373 | hexacosane | CHEBI:32940 | BacDive 318 |
| MIM:0003374 | methyl beta-D-mannoside | CHEBI:37656 | BacDive 1110 |
| MIM:0003375 | methyl p-anisate | CHEBI:86903 | BacDive 634 |
| MIM:0003376 | N-acetyl-D-mannosamine | CHEBI:63153 | BacDive 499 |
| MIM:0003377 | octacosane | CHEBI:32943 | BacDive 326 |
| MIM:0003378 | pentacosane | CHEBI:32938 | BacDive 329 |
| MIM:0003379 | salicyl alcohol | CHEBI:16464 | BacDive 1130 |
| MIM:0003380 | sedoheptulosan | CHEBI:32488 | BacDive 497 |
| MIM:0003381 | tetracosane | CHEBI:32936 | BacDive 333 |
| MIM:0003382 | tricosane | CHEBI:32934 | BacDive 337 |

BacDive positions index the zero-based `metabolites` array in the KGM source file `data/raw/assay_kits_simple.json`, SHA-256 `bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205`. Each selected source names the material, supplies the chemical identifier and records a utilization test. The six straight-chain alkanes have a recorded degradation-test role. The records carry the chemical identity only. The source does not establish a positive test or a medium occurrence.

The Madin entry uses the native `METPO:2000006` predicate and `CHEBI:16133` endpoint with the matching node label. The source graph belongs to the KGM input at `f10fb3909ed32898a54176ca77e509a950d16b84`. Its edges and nodes have SHA-256 `cc4ecda514b5db7673d2e2904d62c6d73e8f24c36ab61df257ffadfc7012451d` and `658d35f2566e9503cb11c1d1383698cc572f1193e68815d5e5b49bc5e904d02d`. Line 11 of the five-column material projection identifies cyclopentanol. The projection has SHA-256 `38398c131d4b0918103a6c7e63e09ba740f6c1d140127a2a4695d3f169f6c784`.

The selected ChEBI snapshot has SHA-256 `081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7`. The checks compare each source label and identifier with the canonical name, charge, formula and InChIKey. They also check existing names, synonyms, secondary chemical identifiers and archived assertions. The pure cyclopentanol owner is distinct from the composite MIM:0000794, whose existing evidence identifies a component. The D-glyceraldehyde source specifies the D enantiomer. Its two CAS cross-references remain unassigned. The N-acetyl-D-mannosamine source specifies the parent concept with its anomer unspecified, consistent with [mapping semantics](../../MAPPING_SEMANTICS.md). MIM:0001747 continues to own the beta anomer.

The canary and follow-on receipts record the exact bytes prepared, then read back after the native lock-protected transaction. Their SHA-256 values are `6b324cb4b3ae52da40e1c38d8bef6a46d803ef7115473b7df823fc1884a95c23` and `69159b4e73a0bdf3334c70e8df71a940cc0c28c5b51c5d6aab256f5d9694f211`. The two dated helpers are under `scripts/adhoc`. Reproduction starts with a clean worktree at each helper's stated input commit and a copy of the helper. The first dry run gives the reviewed timestamp and file hashes for `--apply --accept-dry-run`. The follow-on writes only when it receives `--accept-dry-run`. Separate source binding, released SSSOM selection and downstream graph admission retain their own review requirements.

## Flat identifier tables

The 14 new owners appear in the mapped and combined CSV, JSON and Markdown files, the label index and the browser JSON. The projection preserves the earlier 2,956 browser rows and their order. It adds 14 unique labels. Unavailable occurrence counts are blank in the historical CSV and explicitly marked missing in JSON and Markdown. The December mapping release still requires its own admission.

Reproduce the eight files in a fresh directory with the native owner readback from this report.

```sh
python scripts/adhoc/export_selected_substrate_flat_rows.py \
  --base 68bba8a68c79049e7602e4b10a12b1baf700d840 \
  --revision 104eccc1518277a005736b16909e078937cb1872 \
  --flat-base 104eccc1518277a005736b16909e078937cb1872 \
  --native-readback reports/defined_substrate_intake_20261208/native-readback.json \
  --out flat-substrate-14
```

Add `--only MIM:0003369` with a separate output directory to reproduce the methylmalonic acid canary. Subsequent batches can use the preceding registry revision, the revision containing their own new mints, and a flat base that already contains all prior flat additions. The script reads the reviewed row serializers and their Python dependencies directly from the pinned MIM release-branch commit.

The ordinary label-coverage check now reports 793 uncovered labels in the combined CSV and label index, 843 in the mapped CSV and 13 in the unmapped CSV. These are the same deficits recorded before the 14 source records were added. The independent row check verified every pre-existing flat row and all eight data products.
