# Marine Broth 2216: original row 1805

The primary review retains **WITHHOLD** on the unchanged row. Its local whole-product identity and catalogue 279110 alias are supported by the original MIM mint, frozen owner and manufacturer entry. Its `ManualMappingCuration` field does not have demonstrated human-performance provenance. Finding [#1964](https://github.com/CultureBotAI/MediaIngredientMech/issues/1964) records that gap; [#1960](https://github.com/CultureBotAI/MediaIngredientMech/issues/1960) is the parent tracker.

The complete original row SHA256 is `73e176187d416f9bb0655587e0d96ec43152439cd4d4b097cef4f8310f1f9709`, at frozen MIM `783620bbf7b891aca8e849891b40f255c98f6e98`. The maintained owner SHA256 is `3cd52c7a08ad6e8d1584aec281c5d1b6138bee02e3954bb86d40733449d542a4`. Both are explicit native review inputs. All original December archive member hashes passed; the archive and historical decision were not changed.

- [Native YAML](../../reviews/structured/20261209T230600Z-marine2216-registry-primary/review.yaml)
- [Derived Markdown](../../reviews/structured/20261209T230600Z-marine2216-registry-primary/review.md)
- [Original row capture](historical-row.json)
- [Physical material inspection](material-inspection.json)
- [Product and method source receipt](source-receipt.json)

The later KG table at `808da4aa2e70413bfafb1bbf1ba2e0e88e35d7ec` explicitly imports MIM. It is not independent evidence of a prior KG declaration. The independent original KG material tables use `ingredient:difco_marine_broth_2216`, which is preserved as a different identifier. No substitution, source binding, graph claim or enrollment is made. The inherited numeric confidence is retained without calibration or approval. Formulation issue #1208 remains separate.

The manufacturer capture was reacquired anonymously and matched the original recorded SHA256 `de2504598b1133074ba2239c045958e9a6564dc1b2a2d8f13ab4bac99233199f`. Only page 2's product Availability entry informed this review. Private full source captures remain in `.temp/marine2216-identity/`; this PR contains the selected material/provenance projections and hashes.

Reproduce the physical evidence with the retained original inputs:

```bash
python scripts/adhoc/inspect_marine2216_registry_identity.py \
  --archive ../mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz \
  --kg ../kgm-nacl-open-coverage-20261209 \
  --raw ../../records/m5-kgm-all-source-vocabulary-20261207/common-producer-m1-2009/data/raw
python scripts/adhoc/capture_marine2216_identity_sources.py \
  --authority-root ../mim-ardacin-mapping-primary-1954/.temp/ardacin-mapping-primary \
  --kg ../kgm-nacl-open-coverage-20261209
```

The helpers refuse changed retained inputs. Native inspection, schema validation and save passed, as did lint on all three helpers. The repository-wide append-only check against `783620bbf` passed with 1,020 valid bundles and `declared_scopes_only` coverage. The retained [check log](all-review-check.log) has SHA256 `aff6b50c67c43859891de206d6ef687f2ebe9d4c5c0669450f7dd9fcde0de963`.

A separate read-only review of the draft PR checked the exact source projections, immutable row and review pair, source hashes, helper side effects and scope. It found no additional issue beyond the documented method-attribution finding #1964. No source or review bytes were changed during that pass.
