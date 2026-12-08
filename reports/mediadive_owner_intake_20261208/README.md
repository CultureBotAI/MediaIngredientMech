# Two MediaDive ingredient records

| Original source | Recorded name | Stable MIM ID | Record status | External mapping |
|---|---|---|---|---|
| mediadive.ingredient:1035 | NaHSeO3 | MIM:0003442 | UNMAPPED | |
| mediadive.ingredient:2437 | Kinetin | MIM:0003443 | MAPPED | CHEBI:27407 |

The earlier catalogue and original ingredient records agree on each material ID and literal name. Each has an ingredient role in the frozen source inventory. The sodium salt keeps its native unmapped placeholder. The earlier hydrogenselenite term describes an anion without sodium. The previously registered disodium salts are distinct. The public source reports a CAS accession for this material. Its presence is recorded in the evidence and creates no external mapping row.

For kinetin the DSMZ catalogue supplies PubChem CID 3830, CAS 525-79-1 and the formula C10H9N5O. Its ChEBI field is empty. The frozen CHEBI:27407 and official PubChem CID 3830 give the same complete Standard InChI, neutral charge, molecular formula and InChIKey. The chemical identity readback independently reconstructed the structure key from the Standard InChI. The frozen ChEBI SMILES failed to parse, so it supplies no evidence for this mapping.

The original 32-case assessment had two new-owner proposals, 16 existing-owner leads and 14 holds. The parent registry is the 3,441-owner draft in [#1656](https://github.com/CultureBotAI/MediaIngredientMech/pull/1656). The reviewed evidence closed the two native material records. Source bindings require independent full-position review. The ordinary graph and external release retain their separate admission gates.

The two scoped helpers under `scripts/adhoc` stage and read back both stable IDs and native status fields. The original input and source review digests are recorded in the implementation and [native readback](native-readback.json). The independent CAS/structure review has SHA-256 `9dfff8deed5ddfaaad168c6dda4d49981b6a423334991cc0e7144525fa5c76c0`. The original 32-case review is `e6c21bee56e6fc221db776d073f8fc08b09afa85f7978c243f32ecfb0ff35369`. Both native source links remain unasserted.

## Flat files for the two permanent owners

The flat exports now contain 3,031 of the draft registry’s 3,443 owners. Kinetin is present in the mapped tables with `CHEBI:27407`. The sodium salt is present in the unmapped tables with permanent ID `MIM:0003442`, its original placeholder `UNMAPPED_0853` and an empty external target. The browser and label index expose both owners. The [eleven-file readback](flat-readback.json) verifies the two identities, previous records and row order, and the missing occurrence counts. The earlier 14- and 59-owner exports reproduce byte-for-byte.

Run the following commands from the repository root. Add `--only MIM:0003442` to both commands and use separate output paths to repeat the one-record canary.

```sh
python scripts/adhoc/export_selected_substrate_flat_rows.py \
  --base bd66e14e3b78a24bac7cf30344f1671c68cb626c \
  --revision 2d542a71e0fd34309c1345ac48e134a20f0b177e \
  --flat-base 22b145ab707da5f65241a448759a2b9f80961f63 \
  --native-readback reports/mediadive_owner_intake_20261208/native-readback.json \
  --out flat-dsmz-two
python scripts/adhoc/verify_dsmz_owner_flat_rows.py --repo . \
  --revision 2d542a71e0fd34309c1345ac48e134a20f0b177e \
  --flat-base 22b145ab707da5f65241a448759a2b9f80961f63 \
  --readback reports/mediadive_owner_intake_20261208/native-readback.json \
  --tables flat-dsmz-two --output dsmz-flat-readback.json
```
