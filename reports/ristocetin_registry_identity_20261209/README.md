# Ristocetin B registry identity at withheld position 2466

KG-Microbe declared the material name “ristocetin B” and identifier `kgmicrobe.compound:ristocetin_b` on April 14. The April 25 MIM import explicitly records creation from that KG handle. The physical December owner retains the handle and has permanent ID `MIM:0002208`. These three records support proposing an exact cross-reference between the two registry records. [KG material declaration, line 72](https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/78a0234605a5315fb2926ec4fdc61b3cda0345e0/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L72) · [MIM import](https://github.com/CultureBotAI/MediaIngredientMech/blob/64765dc94ef1e18cbae8042ea9209c5678b2b1c4/data/ingredients/mapped/Ristocetin_B.yaml) · [December owner](https://github.com/CultureBotAI/MediaIngredientMech/blob/783620bbf7b891aca8e849891b40f255c98f6e98/data/ingredients/mapped/Ristocetin_B.yaml)

The proposed full row uses `semapv:MappingReview` for verification of the existing identifier pair. Its source field cites the KG declaration and MIM import. The confidence and alias fields are empty. The historical row cited evidence about another chemical, carried a numeric score, and referred to a separate parent assertion. Review of that broader chemical relationship and the earlier record-level issue remains separate. Independent review is required against this complete proposed row and frozen owner. A source-to-MIM binding for an actual ingredient occurrence would require its own evidence. [Review target](proposal.json) · [Candidate TSV](proposal.tsv) · [Evidence and original decision](provenance.json) · [Owner review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1188) · [Five withheld assertions](https://github.com/CultureBotAI/MediaIngredientMech/issues/1960) · [SSSOM mapping review](https://mapping-commons.github.io/sssom/1.0/mapping-justifications/#mapping-review)

The native November generation contains the same triple at position 2775. The December archive has it at ledger position 2466, with disposition WITHHOLD and full-row digest `45bf121ef3b2eed2ba0eb5fcb5c468aeae542cc7d91adab5a0d52da1d20157e4`. Both hosts independently reproduced the proposed 13-field row, SHA-256 `ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0`, and the same provenance JSON, SHA-256 `ca868f0e7a7791110d1d2629b03f86e4e2ba3b7e54da1fb10f9b1b44cae8bcb0`. This proposal changes zero release decisions.

## Reproduction

Use MIM and KG clones containing the cited historical commits, the corresponding physical December MIM owner root, the reviewed December release archive, and the original November generated SSSOM file. Both Git revisions and input digests are checked before the program writes the review packet. Add `--check` to compare every byte with an existing packet.

```sh
PYTHONPATH=.:src python scripts/adhoc/prepare_ristocetin_registry_row.py \
    "$mim" "$kg" "$owner_root" "$december_archive" "$november_generation" \
    reports/ristocetin_registry_identity_20261209 --check
```
