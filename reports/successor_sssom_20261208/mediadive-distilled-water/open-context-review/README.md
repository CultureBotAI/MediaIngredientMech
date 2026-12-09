# Five additional distilled-water ingredient proposals

Five of the 3,840 open MediaDive water positions have original source evidence for the incoming material recorded as `MIM:0000963` (Distilled water). Each direct ingredient identifies catalogue compound 4, and the enclosing medium contains a byte-equivalent JSON representation of its complete parent solution. Each parent's other constituents have distinct source identities. The five positions remain open pending primary and independent skeptical assessments of the new native target. [Original reviewed cohort](../coordinate-export.md) · [Source review issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1820)

| Original ingredient coordinate | Enclosing medium | Source interpretation |
|---|---|---|
| `mediadive.solution:2115#recipe/16` | 1047 | The enclosing description gives the medium's purpose. |
| `mediadive.solution:3427#recipe/10` | 1653 | Equipment belongs to stock 2243, which this parent lists as a separate constituent. |
| `mediadive.solution:3430#recipe/7` | 1653 | Equipment belongs to stock 2243 elsewhere in this medium. |
| `mediadive.solution:6325#recipe/5` | 1815 | The German description mentions water in subsequent processing of a separately listed constituent. The incoming water has an explicit catalogue identity and grade in both provider copies. The parent preparation context stays attached to this interpretation. |
| `mediadive.solution:6326#recipe/9` | 1816 | The enclosing description gives the medium's intended use. |

## Scope of the remaining work

Of the 3,840 open positions, nine carry a qualifier on the water row and 2,895 have steps or equipment attached to the water's parent. The other 936 comprise 920 with context confined to another solution, three with only a medium description, and 13 with both. Within the 920, two have equipment alone, 118 have steps alone and 800 have both. This request selects the two equipment-only positions and the three description-only positions after reading each original context. The other 3,835 retain their existing status.

The nine ingredient-row qualifiers cover purification grade (one), acidification (one), heat treatment (one), degassing (one), fresh distillation (one), liquid-medium use (two), solid-medium use (one) and a volume instruction (one). Their material identity requires separate assessment. The [evidence](open-context-evidence.json) preserves the input hashes and row-level context fingerprints for each of those nine and all five proposals.

## Native inspection

| Inspection | Selected | Open within this request | Scientific target SHA-256 |
|---|---:|---:|---|
| Single original position in medium 1047 | 1 | 3,957 | `5cae4b9d03fcf5fa24a258b1716fbe71bbde84d08ffad724809efa7994acfb60` |
| All five proposed positions | 5 | 3,953 | `ef19ebd8d16010ed291d9611e0277653469dde1a1ad1519650b543fd9df3e379` |

The exporter inspects the whole 3,958-position source for each independent request. The previous 118 approvals remain attached to their original target. Canonical row 1078 (`MIM:0000963 skos:exactMatch CHEBI:15377`) retains its `WITHHOLD` decision. The [native request](proposed-coordinate-request.json) contains empty primary and skeptical review references and grants zero ingredient bindings.

Place the original provider and release files at the paths enrolled in the request. Set `COVERAGE` to the native 118-position coverage and `LEDGER` to the original 3,958-position scoping ledger. Their SHA-256 digests are enrolled in the helper. Run the canary by adding `--only 'mediadive.solution:2115#recipe/16'` and using distinct output filenames.

```sh
PYTHONPATH=src:. python scripts/adhoc/review_open_distilled_water_contexts.py \
  --coverage "$COVERAGE" --ledger "$LEDGER" --originals .temp/coordinate-1798 \
  --output .temp/open-water-evidence.json --request .temp/open-water-request.json
PYTHONPATH=src python -m mediaingredientmech.export.source_bindings \
  --root . --review .temp/open-water-request.json --inspect > .temp/open-water-inspection.json
```
