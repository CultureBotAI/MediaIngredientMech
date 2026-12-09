# Review priorities for the 1,308 withheld mappings

The [complete queue](withheld-priorities.tsv) contains one row per withheld candidate assertion. Its 1,025 permanent MIM subjects include 953 whose assertions are all withheld and 72 with a separate supported assertion. An additional 763 registered materials have no canonical assertion in this release candidate. These numbers describe MIM-to-target claims. KG-Microbe also needs evidence connecting the original source material to a permanent MIM record.

## Start with the 17 newly withheld assertions

1. Correct the five rows with explicit rejected synonyms, then review every field in each regenerated row. The affected materials are lipoic acid, EDTA, ferric ammonium citrate, menadione and nicotinic acid. For the sixth material in the same issue, JCM 403 vitamin solution, the provider wording occurs in both label columns. Its reviewed MediaDive source binding and the name of its KG-Microbe target require separate decisions. [Rejected-name issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1698) · [Mixture source review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1711)
2. Review the eleven other changed-owner assertions. Five have superseded grounding, labels or matching methods. Five require evidence for the preparation, molecular form or synonym scope. One contains a source observation whose evidentiary basis differs from the chemical identity. The issue identifies the original source position and related broader claims. [Eleven-assertion review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1701)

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

The candidate has 1,065 withheld exact, 187 withheld broad and 56 withheld close assertions. The two supported broader mappings elsewhere in the candidate also remain broader relationships. Neither group grants ingredient substitution by itself. [Release selection](release-selection.json)

## Reproduction

From the candidate checkout, run the commands below against the archive produced by [the reviewed release candidate](https://github.com/CultureBotAI/MediaIngredientMech/pull/1704). The first command selects the lipoic acid assertion. The second indexes every withheld row and compares it with the committed TSV. The M5 and local outputs both have SHA-256 `2182bd8d890864686b255e2fa169f513f45e31b6f2587f246070b7987c6dc7e2`.

```sh
python scripts/adhoc/successor_withheld_priorities.py /path/to/mim-reviewed-sssom.tar.gz --only-position 1082
python scripts/adhoc/successor_withheld_priorities.py /path/to/mim-reviewed-sssom.tar.gz | diff reports/successor_sssom_20261208/withheld-priorities.tsv -
```

For production coverage, count original ingredient IDs and recipe occurrences with a verified external endpoint or a reviewed source-to-MIM fallback. The native registry counts and the SSSOM decision counts answer different questions. [KG-Microbe endpoint requirement](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1985)
