# 17β-estradiol and its primary ChEBI assertion

The source ingredient in NBRC record 1181 and the released ChEBI term both specify 17β-estradiol. Carry the exact mapping from MIM:0002957 to CHEBI:16469 forward for successor intake. Its 13 decoded fields match the original installed November row, including its empty display-alias and validation fields. The full-payload digest is `a3ec71b30c9c4db66534b3111f2e836727a68ac35b556ddc2e226757552a1b05`. [NBRC record 1181](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1181) · [ChEBI 16469](https://www.ebi.ac.uk/chebi/CHEBI:16469) · [Structured assessment](../../../reviews/structured/20261209T093516Z-estradiol-primary-1724/review.md)

The complete registry check found one primary owner for CHEBI:16469 across 9,980 active records. The maintained aggregate and individual record agree. The KG-Microbe name row for 17beta-estradiol is an exact match. The other KG-Microbe spellings, including unqualified ESTRADIOL, occur only on approximate name rows and supply no synonyms to this assertion. ChEBI separately identifies the broader estradiol class as CHEBI:23965. [Full readback](readback.json) · [Historical input row](historical-row.tsv)

The inherited December canonical table has zero rows for this subject or target, so this case lies outside its 1,308 withheld assertions. The release assembly still requires the complete stable generation, registered compatibility checks and review of the resulting whole candidate. KG-Microbe also needs a reviewed link from each source occurrence before reusing the material. [Primary grounding issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1724) · [Original assertion recovery](https://github.com/CultureBotAI/MediaIngredientMech/pull/1748)

## Reproduction

The M5 rerun used its original release checkout and KG-Microbe build artifacts. Its complete readback matched the committed JSON byte for byte (SHA-256 `5dca6af21956b501bda14ba68f429007198e9ba8f6becfe02a29b72d5f4b4f2a`). The comparison captures the bytes used by each parser. Altering the provider HTML by one byte caused the checker to refuse the input before writing a readback. Use `--mim-root` to select the release checkout when the review helper lives elsewhere. [Reproduction finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1826)

Check out MIM candidate `3d44f8229e58e9d35783473b71ba2435095e088a` plus this review and Claw `5669421db46a6e6142479caecd761dc57928ac78`. Use the original unified KG-Microbe SSSOM from the M5 successor run at `5d731c0c55fb0061a9a3c3fe7d4a0648f2e15c66` and the M5 UPA/GO/ChEBI scoped ontology archive. Their compressed byte digests are fixed in the comparison script. Read the original public ChEBI JSON and NBRC HTML at the content digests recorded in the readback. The local evidence catalog identifiers are `source:chebi:16469-json` and `source:nbrc:medium-1181-html`. [KG-Microbe successor integration](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1979) · [Native ChEBI API record](https://www.ebi.ac.uk/chebi/backend/api/public/compound/16469/)

```sh
PYTHONPATH=src python scripts/adhoc/review_estradiol_primary_1724.py \
  --claw "$CLAW" --kgm "$KGM_UNIFIED" --ontology-archive "$SCOPED_ONTOLOGIES" \
  --chebi-json "$CHEBI_RECORD" --nbrc-html "$NBRC_RECORD" --output "$NEW_READBACK"
cmp "$NEW_READBACK" reports/successor_sssom_20261208/estradiol-primary/readback.json
python scripts/record_review.py validate reviews/structured/20261209T093516Z-estradiol-primary-1724/review.yaml
```
