# December successor canonical preflight

At candidate `783620bbf7b891aca8e849891b40f255c98f6e98`, native Rule E found 75 withheld rows exporting synonyms that their own MIM records explicitly reject. The trial removes 209 occurrences of those synonyms from the `other` field across 74 records. All 8,312 supported rows and the other 1,233 withheld rows are byte-identical to the candidate. The [correction ledger](proposed-corrections.tsv) identifies the exact strings and before/after row hashes. Each edited assertion remains proposed for withholding pending review of the entire regenerated row.

M5 and a second checkout reproduced the one-row lipoic acid canary, then the complete trial. The 75 Rule E findings and three overlapping Rule K findings cleared. The strict native invariant command returned status 2 on three remaining findings at positions 1569, 2305 and 2394. The latter concern two salts' predicates and a polymer owner. M5 supplied native KG-Microbe ontology label tables for ChEBI, ENVO, FOODON and UBERON. The validator skipped BTO and MICRO because their expected ontology tables were absent. SSSOM JSON Schema validation returned status 0 and warned about nonstandard metadata and extension columns. [Residual findings](https://github.com/CultureBotAI/MediaIngredientMech/issues/1727)

| Product | SHA-256 |
|---|---|
| Source canonical table | `915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e` |
| One-row trial | `7413d89adfe785a06852feb8f299a9cb850d595c8751b9c8dffddda962a73b6f` |
| Complete trial | `00420542391df9048107ccc61598ba366896502b80a8be388f9f6a12cbeeff7b` |
| Correction ledger | `030fae5093cb935dd9f46657da7e13c915866eca77e6d4987899215cedea3061` |
| Seven-row CAS comparison | `2044dee058221764589047f01683da69d32f30ba9f919d831443431800612a3b` |

## Ordinary regeneration

The unassisted stable Claw generator at `5669421db46a6e6142479caecd761dc57928ac78` stopped on `MIM:0000862`, historical invalid CAS `138-86-7`, before writing the full canonical table. The [CAS comparison](cas-diagnostics.tsv) checked the complete December table against the seven November diagnostic decisions. Every affected full row, original position, owner file and invalid token matched. Each assertion is withheld. The historical evidence calls for two retirements and five whole-row holds. Its review applies to the November revision. Native regeneration requires current reviews and the selected source-correction endpoint for the retirements. [CAS rebind](https://github.com/CultureBotAI/MediaIngredientMech/issues/1726) · [Native publication rules](../../../docs/REVIEWED_INVALID_CAS_DIAGNOSTICS.md)

## Reproduction

Run the following from the checkout root with the project's Python environment. The first two commands require fresh output directories. The CAS comparison also requires the original archived claims file and Claw's source at the revision above.

```sh
PYTHONPATH=src python scripts/adhoc/project_successor_rejected_aliases.py --only-position 1082 --output .temp/alias-canary
PYTHONPATH=src python scripts/adhoc/project_successor_rejected_aliases.py --output .temp/alias-full
cmp .temp/alias-full/proposed-corrections.tsv reports/successor_sssom_20261208/canonical-preflight/proposed-corrections.tsv
PYTHONPATH=src python scripts/validate_sssom_invariants.py .temp/alias-full/trial.sssom.tsv --reject-tsv .temp/alias-full/native-rejects.tsv
sssom validate -V JsonSchema .temp/alias-full/trial.sssom.tsv
PYTHONPATH=src:"$CLAW_SRC" python scripts/adhoc/compare_successor_cas_diagnostics.py "$ARCHIVED_CLAIMS" > .temp/cas-diagnostics.tsv
cmp .temp/cas-diagnostics.tsv reports/successor_sssom_20261208/canonical-preflight/cas-diagnostics.tsv
```
