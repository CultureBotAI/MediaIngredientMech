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

## Paired native candidate

At commit `90472886f48880fb75662c1ceb9d2081612ea2cc`, the native exporter
on M5 produced one supported source identity across all eleven occurrences. A
fresh validate-only run reconstructed the persisted package. The supported
external table, withheld external table and row dispositions each matched
the successor release byte for byte. Both external assertions for this
owner are withheld. Run the following historical commands in a checkout of
that commit. [M5 readback](m5-readback.json)

```sh
REVIEW=reports/mediadive_1855_source_identity_20261208/source-review.json
CASE=.temp/mediadive-1855
PYTHONPATH=src python -B -m mediaingredientmech.export.source_bindings --root . --review "$REVIEW" --output "$CASE/paired-candidate" > "$CASE/paired-export-readback.json"
PYTHONPATH=src python -B -m mediaingredientmech.export.source_bindings --root . --review "$REVIEW" --output "$CASE/paired-candidate" --validate-only > "$CASE/paired-validation.json"
python -B scripts/adhoc/check_mediadive_1855_candidate.py "$CASE/paired-candidate" "$CASE/paired-export-readback.json" "$CASE/paired-validation.json" "$SUCCESSOR_RELEASE"
```

The first command needs a new output directory and the two-receipt
comparison uses the same checkout. The historical source row presents the
provider's pointer in its subject-label field. Its use as a global name is
held pending a consumer check. Source admission to KG-Microbe and production
publication remain open. [Source-label issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1716) ·
[Provider URL issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1712)

## Source labels in the version 2 candidate

The v2 selector uses the same original source, owner and two independent
assessment records. The reviewed provider key is `mediadive.ingredient:1855`.
The optional source label is empty in the SSSOM table. The native consumer
returns `MIM.ingredient:0002625` and the qualified name “JCM 403 vitamin
solution”. The literal provider pointer and original coordinates remain in
the scientific evidence. [M5 consumer readback](m5-v2-readback.json)

Run this comparison in the producer revision recorded in the v2 readback.
Set `V1_PACKAGE` to the historical package produced above. Use a fresh
output directory for the v2 package.

```sh
REVIEW=reports/mediadive_1855_source_identity_20261208/source-review.json
V2_PACKAGE=.temp/mediadive-1855-label-policy/package
PYTHONPATH=src python -B -m mediaingredientmech.export.source_bindings --root . --review "$REVIEW" --output "$V2_PACKAGE"
PYTHONPATH=src python -B scripts/adhoc/verify_mediadive_1855_source_labels.py . "$REVIEW" "$V1_PACKAGE" "$V2_PACKAGE"
```

KG-Microbe tracks admission of this source binding and the final graph
readback separately. The version 2 candidate retains both existing
withheld external mappings for this owner.
[KG-Microbe source-binding admission](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1986) ·
[KG-Microbe external release refresh](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/1979)
