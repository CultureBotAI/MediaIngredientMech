# MediaDive ingredient 1855

This source review concerns the whole preparation identified by MediaDive
ingredient 1855 in the frozen KG-Microbe input. In that input, each of its
11 occurrences comes from the JCM collection and points to medium 403.
The JCM 403 medium record identifies solution 4132 as its vitamin stock.
The thiamine and B12 stocks have distinct solution IDs. The proposed permanent
owner is `MIM:0002625`, whose preferred name is JCM 403 vitamin solution.
[MediaDive ingredient](https://mediadive.dsmz.de/ingredients/1855) ·
[JCM medium 403](https://www.jcm.riken.jp/cgi-bin/jcm/jcm_grmd?GRMD=403)

`source.tsv` and `occurrences.tsv` retain the literal provider label as
source provenance. Each occurrence has its original medium, solution and
one-based recipe position. Its digest covers the full literal row. The
replay compares all occurrences discovered independently in the complete
solution and medium files. `provider-evidence.json` pins all three bulk
inputs and the defining stock. The maintained owner retains the unqualified
pointer as a rejected label.

Run the following commands from this checkout, using the three frozen
MediaDive JSON files in `RAW` and a Python 3.13 environment with the
repository dependencies installed.

```sh
mkdir -p .temp/mediadive-1855
python -B scripts/adhoc/prepare_mediadive_1855_review.py "$RAW" .temp/mediadive-1855/inspection-request.json
PYTHONPATH=src python -B -m mediaingredientmech.export.source_bindings --root . --review .temp/mediadive-1855/inspection-request.json --inspect > .temp/mediadive-1855/inspection.json
```

The request uses the established source-binding prefix for KG-Microbe
compatibility. The linked provider page is its verified human-readable
URL. Original source decisions and the published MIM-to-KG assertion
have distinct scopes. The candidate mapping review withholds both
canonical rows for this MIM entry, including position 2936, whose
two label fields use a rejected title. Native inspection alone confers
no scientific admission or publication authority.
[Release issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1698)
