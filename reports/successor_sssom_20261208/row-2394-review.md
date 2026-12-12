# Putrescine dihydrochloride at December position 2394

The proposed exact mapping from MIM:0002144 to CHEBI:201718 is chemically supported. The ChEBI build and PubChem CID 9532 have identical salt InChI strings and keys. The ChEBI entry explicitly includes both hydrochlorides and the systematic name as an exact synonym. Bare putrescine has its own ChEBI record, CHEBI:17148. The supplier identifies CAS 333-93-7 with the dihydrochloride. [ChEBI](https://www.ebi.ac.uk/chebi/CHEBI:201718) · [PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/9532) · [Sigma product sheet, page 1](https://www.sigmaaldrich.com/deepweb/assets/sigmaaldrich/product/documents/240/110/p7505pis.pdf)

| Row | Outcome |
|---|---|
| Current canonical row | Its broad relation to the exact salt remains withheld. |
| Earlier proposed row from #1743 | The scientific review found that the source generator assigned its manual method and 0.99 confidence from the quality grade. |
| Revised proposed row | The revised row records composite matching and leaves confidence empty. Its 11 other fields reproduce the historical proposal exactly. The primary review supports these proposed bytes for standalone SSSOM. Native generation and release selection are pending. |

The uppercase CAS token is a searchable procurement name. On the revised row, KG-Microbe writes a lexical close match from `kgm.name:cas333-93-7` to the salt. The conditional emitter produced zero typed CAS cross-references. The original decisions for the separate CAS and KG-local assertions at positions 2395 and 2396 remain withheld. [Physical consumer output](https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/8dc545d9260695e9270b419e98d13f53de3de597/docs/reviews/evidence/mim-2394/composite.tsv) · [Primary review](../../reviews/structured/20261209T122656Z-putrescine-2394-composite-primary/review.md)

## Reproduce the assertion

Use the complete superseded trial from #1743, the selected KG-Microbe raw ChEBI JSON and the PubChem property response. The [evidence report](row-2394-proposal.json) pins each input and reports the proposed complete row SHA-256. The script writes into a fresh directory. The ordinary validator in #1815 can then check the entire 9,620-row table using its six pinned node files. The observed validation exited zero and produced a header-only rejection file. The SSSOM JSON Schema check also exited zero with the existing warnings for project-specific fields. [Historical trial reconstruction](https://github.com/CultureBotAI/MediaIngredientMech/pull/1743) · [Pinned validation recipe](README.md#canonical-corrections-tested-against-the-kg-microbe-build) · [PubChem property response](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/9532/property/MolecularFormula,InChI,InChIKey,IUPACName/JSON)

```sh
uv run --frozen python scripts/adhoc/review_putrescine_sssom_1849.py \
  "$prior_trial" "$chebi_json" "$pubchem_json" .temp/putrescine-2394-review
cmp .temp/putrescine-2394-review/review-input.json reports/successor_sssom_20261208/row-2394-proposal.json
just qc-release-sssom "$selected_nodes" reports/successor_sssom_20261208/kg-microbe-ontology-nodes.sha256 \
  .temp/putrescine-2394-review/trial.sssom.tsv .temp/putrescine-2394-review/rejects.tsv
```
