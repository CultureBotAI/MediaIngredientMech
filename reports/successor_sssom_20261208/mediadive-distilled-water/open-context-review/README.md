# Five additional distilled-water ingredient proposals

The native MIM candidate now supplies `MIM:0000963` (Distilled water) at five of the 3,840 positions left open in the preceding MediaDive assessment. Each direct ingredient identifies catalogue compound 4. The enclosing medium contains the complete parent solution with identical field values. Each parent contains at least one other constituent. [Source intake](https://github.com/CultureBotAI/MediaIngredientMech/pull/1823) · [Primary review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1827) · [Independent skeptical review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1828)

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

The exporter inspects the whole 3,958-position source for each independent request. The previous 118 approvals remain attached to their original target. Canonical row 1078 (`MIM:0000963 skos:exactMatch CHEBI:15377`) retains its `WITHHOLD` decision. The [original inspection request](proposed-coordinate-request.json) preserves the unvoted intake. The [reviewed request](reviewed-coordinate-request.json) selects the two native scientific decisions for the five positions.

At assembly `e53520d1bb2ab44d2c750414c6f0ed760a982e1c`, the M1 and M5 consumers independently returned five source-position claims for `MIM.ingredient:0000963`. Checking all 3,958 original row and context fingerprints against the previous 118-position native package yielded 3,835 positions outside the two supported sets. The KG-Microbe profile in PR 2003 still uses the previous 118-position selection. The new MIM candidate declares `production_authorized: false`. [Candidate and receipts](https://github.com/CultureBotAI/MediaIngredientMech/pull/1830) · [KG-Microbe profile](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2003)

| Two-machine MIM readback | SHA-256 |
|---|---|
| Source-coordinate coverage | `c15ac0bf55948cf3d0fab8ccbfbc0668aec7516fc111624039ad7426de85355c` |
| Five ordinary consumer claims | `e6ac2e0f135994c7d908dc1d72f6912bef8ae5d9b3e3f8929b74600021c436a6` |

Place the original provider and release files at the paths enrolled in the request. Set `COVERAGE` to the native 118-position coverage and `LEDGER` to the original 3,958-position scoping ledger. Their SHA-256 digests are enrolled in the helper. Run the canary by adding `--only 'mediadive.solution:2115#recipe/16'` and using distinct output filenames.

```sh
PYTHONPATH=src:. python scripts/adhoc/review_open_distilled_water_contexts.py \
  --coverage "$COVERAGE" --ledger "$LEDGER" --originals .temp/coordinate-1798 \
  --output .temp/open-water-evidence.json --request .temp/open-water-request.json
PYTHONPATH=src python -m mediaingredientmech.export.source_bindings \
  --root . --review .temp/open-water-request.json --inspect > .temp/open-water-inspection.json
```

For the two-review candidate, set `HERE=reports/successor_sssom_20261208/mediadive-distilled-water/open-context-review` and `OUT` to a fresh output directory. `COVERAGE` is the original 118-position native coverage used above.

```sh
PYTHONPATH=src python -m mediaingredientmech.export.source_bindings \
  --root . --review "$HERE/reviewed-coordinate-request.json" --output "$OUT"
PYTHONPATH=src:. python scripts/adhoc/check_five_water_coordinate_claims.py \
  --root . --review "$HERE/reviewed-coordinate-request.json" --output "$OUT" \
  --evidence "$HERE/open-context-evidence.json" --prior-coverage "$COVERAGE"
```
