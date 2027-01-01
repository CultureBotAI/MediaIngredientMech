# Check the v7 evidence before historical redirect inspection

This read-only check serves [issue 2171](https://github.com/CultureBotAI/MediaIngredientMech/issues/2171)
and the two proposed historical name routes in [issue 1587](https://github.com/CultureBotAI/MediaIngredientMech/issues/1587).
It works on copies of the original evidence while the four-record application is pending.
It cannot certify that the application ran, restore a representative, change a lookup or approve a release.

## Inputs

Use physical directories from the same preparation. Do not substitute the current source tree for the prepared inventory.

| Argument | Expected contents |
|---|---|
| `--prepared` | Original `manifest.json` and a `candidate/` directory containing the seven declared outputs |
| `--request` | The original request JSON file identified by the manifest |
| `--registered` | Root containing the registered inspection under `.temp/rowless-four-v7/` |
| `--reviews` | Original `linked-reviews.json` and the ten referenced YAML and Markdown pairs |
| `--owners` | Root containing the four original source and target YAML files under `data/ingredients/mapped/` |

From an environment with this checkout on the Python path, run

```bash
python -B -m mediaingredientmech.curate.rowless_redirect_checks \
  --prepared "$PREPARED" --request "$REQUEST" --registered "$REGISTERED" \
  --reviews "$REVIEWS" --owners "$OWNERS"
```

The program checks the exact prepared manifest, inspection and review index. It links the
intermediate Levorin classification to the final unmapped record and checks the policy for all
five review targets against four proposed records. Both Candicidin mappings stay withheld.
The three stock labels remain raw source text and their fallback assertions remain withheld.

The rejected records for sodium dithionite and nickel sulfate hexahydrate and the two proposed
targets must have identical input and output hashes. A route check covers the historical record
pair only. It grants no permission to merge identities, transfer chemical properties, assign a
source occurrence or relax a rejection.

The JSON summary reports digests, seven candidate outputs, ten reports and two checked pairs.
The application, authorization and scientific approval flags remain false. The full inspection
still requires a completed native endpoint, the original source and restoration operators, and
new review of the two exact proposals. Never use this summary as an endpoint reference.

For the two local evidence tests set `MIM_1587_V7_MANIFEST` to the manifest file and
`MIM_1587_V7_REQUEST`, `MIM_ROWLESS_COPY`, `MIM_V7_REVIEWS`, and `MIM_1587_V7_OWNERS`
to the other four arguments respectively. Run `pytest -q -rs tests/test_rowless_redirect_checks.py`.
Without the retained artifacts the corresponding tests skip.
