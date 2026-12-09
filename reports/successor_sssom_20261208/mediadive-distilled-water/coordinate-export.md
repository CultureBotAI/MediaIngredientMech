# Coordinate-level source review in the ordinary MIM exporter

The native exporter inspected the 118 reviewed MediaDive proposals associated with MIM:0000963 and retained all 3,840 other distilled-water positions as open. This is an inspection of a proposed ingredient identity. Authorizing its use at those coordinates requires primary and independent skeptical scientific assessments. The December candidate's exact assertion to CHEBI:15377 remains withheld at canonical row 1078. [MediaDive proposal](README.md) · [Producer issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1798)

| Inspection | Original positions | Selected | Open | Native target SHA-256 |
|---|---:|---:|---:|---|
| Single original coordinate | 3,958 | 1 | 3,957 | `44c270871192fe9734dda0c12824895562c7a4670c942e82ac53b096f3ef17af` |
| Complete proposal | 3,958 | 118 | 3,840 | `fc4ef961ee31fc88114296b8bbd1069c2b366d846317cf5018792f954e874739` |

The canary used `mediadive.solution:1176#recipe/8`. The complete population has 6,779 embedded medium-detail copies. The 118 selected positions have 120 copies. Each coverage item retains its original recipe coordinate, ingredient-row digest, context digest and copy count. The context digest covers its complete parent solution and the complete original medium at every recorded copy. The request pins the original ingredient catalogue, solutions and medium details alongside the current MIM owner, registry and lifecycle.

The native acquisition checks the archived manifest, checksum list, all 9,620 source row dispositions and both complete canonical partitions against the current review and source table. The selected archive SHA-256 is `4094cbd487e9bf4eb286430e9524063e5b26eddafd45aedf632a9b49d823bb1d`. Its internal manifest SHA-256 is `9948440dff7f71e883689d5521186b0cf021de36b53755fff745effbeb00c86a`. A changed archive, original input, owner or coordinate selection changes the native review target.

## Reproduce the inspection

Use a MIM checkout containing the data from commit `783620bbf7b891aca8e849891b40f255c98f6e98` and this exporter. Place the three original provider JSON files and the mapping archive in `.temp/coordinate-1798`. Keep the verified #1800 proposal at the path passed to `--proposal`. The relative source paths are part of the inspection target.

```sh
PYTHONPATH=src python scripts/adhoc/prepare_distilled_water_coordinate_request.py \
  --originals .temp/coordinate-1798 \
  --archive .temp/coordinate-1798/mim-reviewed-sssom.tar.gz \
  --proposal "$PROPOSAL" --coordinate 'mediadive.solution:1176#recipe/8' \
  > .temp/coordinate-1798/canary-request.json
just inspect-source-bindings .temp/coordinate-1798/canary-request.json
```

Omit `--coordinate` for the full 118-position inspection. Both requests have empty review references. An ordinary export requires two native YAML/Markdown pairs with the complete coordinate target. Their `disposition` assessments must specify `source_identity_scope=listed_source_coordinates`, `source_remainder=OPEN` and `external_mapping_effect=preserve_selected_archive`. Approval requires supported original provider evidence, passed required checks and `source_identity_disposition=same_material` from both reviewers. Each reference includes `path`, `sha256`, `markdown_sha256`, `target_id` and `assessment_id`.

For a reviewed request, `just export-source-bindings REVIEW OUTPUT` creates the manifest, producer receipt and `source-coordinate-coverage.json`. The ordinary `just qc-source-bindings REVIEW OUTPUT` reconstructs each byte. Consumers must advertise `reviewed-source-coordinate-bindings-v1` and match the original source coordinate and row. A coordinate decision supplies a permanent owner only for supported positions. It creates no whole-ingredient SSSOM assertion.
