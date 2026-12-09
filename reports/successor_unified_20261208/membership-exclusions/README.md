# CultureMech membership exclusions in the December candidate

The ordinary membership product excluded 56 upstream IDs found in 777 ingredient occurrences across 734 distinct recipes. Twenty IDs have 22 withheld SSSOM assertions across 20 permanent MIM owners. The remaining evidence identifies one name-only owner candidate, 12 ingredients requiring further identification and 23 references to existing CultureMech recipes. No queried SSSOM object or alias occurs on a supported row. [Input product](https://github.com/CultureBotAI/MediaIngredientMech/pull/1784)

| Evidence | Upstream IDs | Occurrences | Distinct (source ID, recipe) pairs | Recommended disposition |
| --- | ---: | ---: | ---: | --- |
| Withheld mapping object or alias | 20 | 678 | 678 | Retain each hold. Review a link from the ingredient occurrence to its permanent MIM owner independently. |
| Literal preferred name only | 1 | 3 | 3 | Reconcile the source identifier and the existing `NaHSeO3` owner `MIM:0003442`. |
| No exact ID, alias or literal owner-name candidate in the checked fields | 12 | 41 | 40 | Research the identity and supplied form, then reconcile with existing owners before considering a new permanent ID. |
| Active CultureMech recipe catalog entry | 23 | 55 | 35 | Carry the original recipe ID into the CultureMech integration. These include media, stocks and solution recipes. |

Three source IDs have competing owner evidence. For `CHEBI:39033` (PIPES, 104 recipes), the two owners have different withheld predicates. The fish-sperm DNA source `CHEBI:16991` (four recipes) has two native owner-field matches and a withheld broad match. Peptone source `FOODON:03315306` (150 recipes) has a withheld exact assertion and source names that match two permanent owners. Distinguish the material described by each original source before accepting a link. Sodium tetraborate decahydrate `CHEBI:131366` affects 279 recipes and has a withheld exact row for `MIM:0001800`.

`cas:6363-53-7` illustrates why checking the full row matters. MIM:0000823 already records the CAS in its chemical properties and supplied form. The CAS occurs as an alias on withheld SSSOM row 907, whose exact-match object is `NCIT:C80300`. Twenty occurrences use names for maltose monohydrate. A scoped occurrence decision would preserve that separate mapping hold. The three `NaHSeO3` occurrences use `CHEBI:29924`, which the earlier inventory associated with a different name. [Source review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1797) · [Earlier 45-ID inventory](https://github.com/CultureBotAI/MediaIngredientMech/issues/880)

The row table includes every excluded ID, its exact source names and counts, recipe targets, candidate MIM IDs and SSSOM row positions. The detailed evidence adds the original MIM paths and hashes, record-field qualifiers, matched SSSOM surfaces, review evidence references and literal name candidates. The receipt pins the source tables, their readers, the 9,980-owner inventory, the CultureMech catalog and both outputs. [Per-ID table](exclusions.tsv) · [Detailed evidence](evidence.json) · [Input and output hashes](summary.json)

The comparison uses exact identifiers with namespace-prefix case folding and preserves local-part case. For labels it uses literal preferred terms and typed exact synonyms. Record fields include owner identifiers, former identifiers, primary and additional ontology mappings, substance CAS and supplied-form CAS. Four upstream identity fields were also checked for explicit permanent MIM IDs. The source evidence contains zero such IDs for these excluded occurrences. Each source-identity decision requires separate evidence for the material in that occurrence. All 56 entries remain excluded in the membership product.

To reproduce, use the MIM repository that contains commit `acdf08af9636b700d1d177fe8c191503621d2088` and a CultureMech repository that contains `13c710defa9eddf17dab531f40b915e449f68663`. Supply the original `ingredient_occurrences.tsv`, `culturemech_membership_unknown_ids.tsv` and `reviewed-actual.json` from the two-machine membership rehearsal. Run from the MIM root with its Python environment.

```sh
PYTHONPATH=src:. python scripts/adhoc/audit_culturemech_membership_exclusions.py --source-dir "$MEMBERSHIP_INPUTS" --culturemech "$CULTUREMECH" --output "$EVIDENCE_OUTPUT"
```

A one-ID run uses `--only cas:6363-53-7`. It must return 20 recipes and withheld row 907, with the CAS in `other`, before running the full selection.
