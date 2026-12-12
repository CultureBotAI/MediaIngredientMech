# What the ingredient card shows

The ingredient browser and the static record index show the same three documentation fields. Each dropdown offers recorded and missing states. The citation filter also offers an inapplicable state for ingredients without an ontology mapping. Selections apply across the complete catalogue and combine with search, sort and the existing filters. The static directory links to the browser with the selected content filters.

| Cell | What qualifies | Recorded | Not recorded | Inapplicable |
|---|---|---:|---:|---:|
| Alias | A synonym accepted by the catalogue's existing name-resolution rules | 1,902 | 1,054 | 0 |
| Rej | A former label listed in the detail page's rejected-label provenance section | 201 | 2,755 | 0 |
| Cite | A PMID or DOI link in the record's mapping-evidence section | 31 | 2,658 | 267 |

The counts describe all 2,956 source records in tree `17eac22a4a30a0d0ed1f8d0c4e6a654ad6985ef2`. The citation cell is inapplicable when the record contains no ontology mapping. A mapping with no publication link has a checked negative. All applicable fields were assessed for this release. The source and the rendered record distinguish labels retained for provenance from aliases that readers can search.

`src/mediaingredientmech/content_profile.py` declares the profile and classifies each source record. `scripts/browser_export.py` writes its compact vector, and the Pages build verifies the shared component and its published files. Run `scripts/adhoc/check_record_content.py --pages <published-directory>` in the repository environment to compare the record details and both indexes with the source YAML. The optional `--site` argument checks the served browser at desktop and mobile widths with Chrome and Playwright.

The wheel includes the pinned helper and its resources in `mediaingredientmech_claw_facets`. From a checkout, verify the local copy with `python src/mediaingredientmech_claw_facets/facets.py verify --dest src/mediaingredientmech_claw_facets`. To adopt a reviewed CLAW revision, use the refresh command below and copy the two verified browser files into `docs/`. The Pages build checks those published copies against the release.

```sh
python src/mediaingredientmech_claw_facets/facets.py refresh \
  --claw "$CLAW_CHECKOUT" --revision "$REVIEWED_CLAW_COMMIT" --dest src/mediaingredientmech_claw_facets
cp src/mediaingredientmech_claw_facets/record-facets.js src/mediaingredientmech_claw_facets/record-facets.css docs/
```

After installing the built wheel in a clean environment, run its interpreter against the checker. Supply the independently reviewed revision used for the refresh.

```sh
python -I "$SOURCE_CHECKOUT/scripts/adhoc/check_installed_record_content.py" \
  --expected-revision "$REVIEWED_CLAW_COMMIT"
```
