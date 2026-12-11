# Prospective correction and publication operator for #2055

Commit `ba205d064fb1a41ec1c7b3fb484628797ddf993c` is the M1 candidate. Its parent `a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2` is the registered M5 correction and publication program. The standard native inspector on the original M1 checkout reproduced the complete M5 witness byte for byte, SHA-256 `f9b400e184773bb51430670df45a08e7279ccbf6849d0fd14c49acd44012a577`. [Original M5 witness](https://github.com/CultureBotAI/MediaIngredientMech/blob/913a570204fb24fc2cd9f8bd39e1a1b9ce6f371d/reports/successor_sssom_20261208/qualified-seven-cas-1879/m5-composed-operator.json)

Both programs capture 50 correction files and 53 publication files. Three files changed in both inventories. CPython 3.13.2 and all seven recorded package versions match. The native candidate capture has SHA-256 `d609edd69de4748e7319509535a9965cbe6fef93da60653f950ed1432a483dec`. [Native candidate capture](native-capture.json)

| Captured file under `src/mediaingredientmech/` | Registered SHA-256 | Prospective SHA-256 |
| --- | --- | --- |
| `curate/prospective_component_scope.py` | `075d7486f6324d930bba10442340ccda2de2c0871b8f0ed69e91ef6395c81ca5` | `8ba93483e3826c195003c12c0a56f1ec147125404bace715bda89ae08359c896` |
| `curate/intake_generation_endpoint.py` | `b7a44aa592eebce30d4b28f5408b5614b007d0b91a3a9661a1d6d30f29ca0413` | `2b5119854d86f2fa15a3440ae9265e645f9fef7a9f178f7a469c7e4175f9e08c` |
| `validation/intake_source_transition.py` | `9d80a6087143c5584fa81986f20d0969a452404abafd5dca3b27b88b5bd715f6` | `50fdd14f9e736ee7e112f73a911af357c200b6d1ba021c68b4328af8d4ede6bc` |

The formatter changes parentheses around two conditional expressions. The endpoint checks the current predecessor before calling its verification or closure method. The YAML reader still selects the C implementation when available and the Python safe loader otherwise. Both routes retain duplicate-key rejection. All 97 tests across the six scoped intake, qualification and publication modules passed.

The actual `e16099f31eeea8d902698e677a66a8ace5deb7ff` checkout produced the original qualification compiler reference. From the prospective checkout, the native historical reader verified the 50-member portable acquisition and the 47-member same-program control. Direct reconstruction rejected the substituted program, and the receipt records the limits of this code-only check. Its SHA-256 is `4553c67eda7c34cea3c16f8e3c0830e5666489798045ef2f87c512293b3cd9df`. [Historical readback](e160-reopen.json)

The original branch has other whole-package quality findings outside the two operator inventories. Ruff still flags import order in `occurrence_coverage.py`. Black flags that file, `utils/export_time.py`, `utils/culturemech_occurrences.py` and `validation/semantic_transition.py`. Mypy still reports the existing untyped YAML dependency in `primary_mapping_methods.py`. The three captured files pass the scoped formatter and linter, and all four typing findings in those files cleared. The release stack has its own quality checks. [Release finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/2055)

## Reproduce the evidence

Use the exact original, prospective and historical Git commits above, a fresh receipt directory and a frozen environment matching the recorded runtime. The commit of the prospective program is embedded in its capture. `PYTHON` designates that environment's interpreter.

```sh
(cd "$REGISTERED" && PYTHONPATH="$REGISTERED/src" "$PYTHON" \
  scripts/adhoc/check_qualified_successor_operator_1871.py inspect) > "$RECEIPTS/registered.json"
(cd "$PROSPECTIVE" && PYTHONPATH="$PROSPECTIVE/src" "$PYTHON" \
  scripts/adhoc/check_qualified_successor_operator_1871.py inspect) > "$RECEIPTS/prospective.json"
diff -u "$RECEIPTS/registered.json" "$RECEIPTS/prospective.json"
(cd "$HISTORICAL" && PYTHONPATH="$HISTORICAL/src" "$PYTHON" \
  "$PROSPECTIVE/scripts/adhoc/check_original_qualification_operator.py" \
  --write-native-reference "$RECEIPTS/original-reference.json") > "$RECEIPTS/original.json"
(cd "$PROSPECTIVE" && PYTHONPATH="$PROSPECTIVE/src" "$PYTHON" \
  scripts/adhoc/check_original_qualification_operator.py \
  --reopen "$RECEIPTS/original-reference.json") > "$RECEIPTS/reopen.json"
```

Existing M5 receipts select the registered program. A future selection of the prospective program requires an independent M5 capture, verification of the original and proposed source and publication file maps, and explicit admission for the operations that will consume it. Scientific and technical assessments bind the actual source operations and prepared manifest. [Registered operator handoff](https://github.com/CultureBotAI/MediaIngredientMech/pull/1917)
