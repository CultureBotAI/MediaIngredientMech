# Native NaCl successor binding

This branch retains the real review pair and a failed ordinary-export canary for [issue 1938](https://github.com/CultureBotAI/MediaIngredientMech/issues/1938). The source target remains `12c3bd33f0c688c83acc52eb901a51279622ce35f9c31441b591130df9e9e4a9`, with 1,582 selected coordinates and 72 open entries. It does not select a new KG input version.

The original primary bundle is pinned to `14b7edf0c1935f482b97e57140e5c1e8aa25f339`, and the original skeptical bundle to `23a5179450124e770f012ba39463ea3573631010`. The acquisition helper verifies both YAML/Markdown pairs against their actual Git blobs and every declared source input against its digest. A single catalogue file was copied and reread first; the full acquisition then verified 41 distinct files. Private original source files remain outside Git. The skeptical helper scripts and durable receipts are retained exactly from their commit, with the four private receipt paths restored for native consumption.

The [diagnostic request](diagnostic-incompatible-request.json) preserves each original report's actual assessment ID. The ordinary coordinate exporter exited 1 with `Source identity candidate: wrong coordinate vote` and created no candidate directory. Its wrapper requires `disposition`, while the first skeptical report uses `source-identity`. The [native failure log](native-wrapper-rejection.log) preserves that observation. This does not reverse either scientific judgment; it prevents treating a narrower internal verification as a completed ordinary export.

```sh
export PYTHONPATH=src:.
python scripts/adhoc/prepare_nacl_successor_export_1933.py plan --primary-root PRIMARY_ROOT --skeptic-root SKEPTIC_ROOT
python scripts/adhoc/prepare_nacl_successor_export_1933.py canary --primary-root PRIMARY_ROOT --skeptic-root SKEPTIC_ROOT
python scripts/adhoc/prepare_nacl_successor_export_1933.py all --primary-root PRIMARY_ROOT --skeptic-root SKEPTIC_ROOT
python scripts/adhoc/prepare_nacl_successor_export_1933.py diagnostic
python -m mediaingredientmech.export.source_bindings --root . --review reports/nacl_successor_binding_1933/diagnostic-incompatible-request.json --output .temp/nacl-pair-acquisition/rejected-native-package
```

The reviewer subsequently appended a compatible bundle at `80f4c243a0a59bda358b60115b965962e3fce07f`. Its immutable YAML has SHA-256 `cf968289674b43511eea4cde9d5b5c59a50814e068f9c07cbabcec5c859bbe5e`. The corrected acquisition verified 45 distinct files and preserved the original diagnostic artifacts. [Reviewed request](reviewed-request.json) selects the primary and corrected skeptical bundles against the same target.

Use a fresh checkout for reproduction; existing outputs are refused. Run the acquisition helper's `plan`, `canary`, `all` and `bind` modes with `--pair corrected` to select the appended report. A separate KG source canary is required before wider replay. The original external exact row remains withheld.

The positive native export, separate validation and all-coordinate consumer readback passed at producer commit `3d2e0eee270ba88173f015fc0e619e44ee460c97`. The [consumer receipt](consumer-readback.json) verifies 1,582 supported coordinates, 72 open entries and the unchanged external hold. The [native validation receipt](native-validation.json) records `production_authorized: false`. Reproduction must retain that producer commit and the original relative evidence paths.

```sh
python -m mediaingredientmech.export.source_bindings --root . --review reports/nacl_successor_binding_1933/reviewed-request.json --output .temp/nacl-corrected-pair-acquisition/native-package
python -m mediaingredientmech.export.source_bindings --root . --review reports/nacl_successor_binding_1933/reviewed-request.json --output .temp/nacl-corrected-pair-acquisition/native-package --validate-only
python scripts/adhoc/read_mediadive_coordinate_claims.py --review reports/nacl_successor_binding_1933/reviewed-request.json --candidate .temp/nacl-corrected-pair-acquisition/native-package
```
