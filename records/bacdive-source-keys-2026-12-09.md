# BacDive inventory source keys

The MIM inventory collector mints a key from the literal spelling of a material in the KG-Microbe input. It encodes UTF-8 bytes with `quote(label, safe="")` and prepends `bacdive.material-label:`. This is a provenance key for the spelling. A material can have several spellings and several recorded roles. [Original collector](https://github.com/CultureBotAI/MediaIngredientMech/blob/63bd073fb61f94cf78946bb35d68f7d4749b355d/scripts/adhoc/collect_bacdive_material_vocabulary.py)

The frozen material inventory contains 4,698 rows and 1,118 distinct keys. Every key decodes to the exact inventory spelling and re-encodes byte for byte. Of the 1,118 keys, 393 require percent encoding and two correspond to non-ASCII spellings. Case folding would collapse 180 distinct spellings into 90 groups. NFC normalization produced no collisions in this edition. Preserve case and the existing encoding when expanding these keys into IRIs.

All 131 selected keys appear in the original inventory with the spelling in their typed-field ledger. They span 75,440 typed field occurrences and point to 130 candidate MIM owners and 130 ChEBI identifiers. The canary started with the single quinic-acid key and reproduced its 96 source fields. M1 and M5 independently reopened the frozen inventory and obtained identical SHA-256 digests for the single-key receipt (`c689b4f8ae43bf80932738971f68efc57b94dec1c00d76baf2d773f6d3a86323`) and complete receipt (`fca59f3b4f48a7520a76d444204358f5bdf347cd5ffb0b751b658bfef85831b7`). [Typed field inventory](https://github.com/CultureBotAI/MediaIngredientMech/pull/1946)

Run the helper against the original material-only `source-inputs/bacdive.tsv` from the December 7 inventory and the retained 131-key ledger.

```sh
python scripts/adhoc/audit_bacdive_source_key_roundtrip.py "$INVENTORY" \
  reports/bacdive_typed_inventory_131/material-counts.tsv \
  --source-key 'bacdive.material-label:%28-%29-quinic%20acid'
python scripts/adhoc/audit_bacdive_source_key_roundtrip.py "$INVENTORY" \
  reports/bacdive_typed_inventory_131/material-counts.tsv
```

KG-Microbe owns the provenance URLs because its build imports the BacDive records. The selected base is `https://kghub.org/kg-microbe/index.html#bacdive.material-label:`. Append the inventory's existing encoded suffix verbatim. For example, the fragment for the original spelling `(-)-quinic acid` is `#bacdive.material-label:%28-%29-quinic%20acid`. The source URL identifies the spelling. The proposed MIM owner is `MIM:0000002`, and the graph's chemical endpoint is `CHEBI:17521`. BacDive strain accessions continue to identify provider records. A source admission also requires reconciliation of the original fields with the native writer and final graph. [KG-Microbe source requirements](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002)

The first MIM request consumes the declaration in KG commit `a91475679b95cfaf73927b28279b761a078320b8`. Native inspection accepted one review target covering all 96 selected source coordinates, including two for which the scoped writer emitted no predicate. It verified the 9,980-record MIM inventory and both operator ledgers. The full native target digest is `9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7`. The request has empty primary and skeptical review slots. It adds zero accepted source bindings. The selected code also builds the label display on KG-Microbe's existing documentation site. Deployment follows the KG documentation release workflow. [KG namespace implementation](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/2156)

From this MIM checkout with its normal environment, reproduce the request and inspect it using the original inventory and any KG clone containing the pinned commit.

```sh
PYTHONPATH=src python scripts/adhoc/prepare_bacdive_quinic_source_review.py \
  "$INVENTORY" "$KG_CHECKOUT" a91475679b95cfaf73927b28279b761a078320b8
PYTHONPATH=src python -m mediaingredientmech.export.source_bindings --root . \
  --review reports/bacdive_quinic_source_review_20261209/source-review.json --inspect
```

The M1 checkout regenerated the external mapping products from the successor review at SHA-256 `6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2`. The supported SSSOM table (8,312 rows), withheld SSSOM table (1,308 rows) and dispositions table (9,620 rows) each matched the corresponding file saved from the M5 release candidate byte for byte. These counts describe external mappings. BacDive spelling-to-MIM decisions have their own source-binding tables.

| Regenerated product | SHA-256 |
| --- | --- |
| `ingredient_mappings.sssom.tsv` | `7700a8fca989c00997ee1de7923953a0ed6c795b2ac3e4dc13af29b89d0ff429` |
| `withheld_mappings.sssom.tsv` | `7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e` |
| `mapping-dispositions.tsv` | `0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61` |

The [primary assessment](../reviews/structured/20261210T005911Z-bacdive-quinic-primary/review.md) and [independent assessment](../reviews/structured/20261210T010241Z-bacdive-quinic-skeptic/review.md) both support the proposed identity. Each reopened all 96 original fields across 95 source records and compared the stereochemical structure to the current owner. The reviewed request has SHA-256 `cb2dcc6ee0cc1cff8bb1b25cee5fc9998d27c8de9345fab43bc38cc9e41beb7e`. The historical v1 exporter assigns human manual curation to every source binding. That attribution has no human judgment behind it in this case. Hold this row from release and KG adoption until its mapping method is represented accurately. [Source-binding publisher finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1990)

To regenerate the reviewed request from the saved assessments and exercise the historical candidate export, run the following commands from the MIM checkout. Use a fresh output directory.

```sh
PYTHONPATH=src python scripts/adhoc/bind_bacdive_quinic_reviews.py \
  --primary reviews/structured/20261210T005911Z-bacdive-quinic-primary/review.yaml source-1 identity-1 \
  --skeptic reviews/structured/20261210T010241Z-bacdive-quinic-skeptic/review.yaml source-1 disposition
PYTHONPATH=src python -m mediaingredientmech.export.source_bindings --root . \
  --review reports/bacdive_quinic_source_review_20261209/reviewed-source-review.json \
  --output "$CANDIDATE_OUTPUT"
```

The ordinary v1 export at `b7c1e4e95c1570542409df5b2c2b8780c26182a0` completed both staging and final-directory validation on M1. The saved manifest matched the terminal result. Its SHA-256 is `8e6c1dfb316c4144b46e2942c61e95979bdd2e715f566e6b7ef82a79c4156665`. All 10,131 selected inputs matched that Git commit. The source decision records one supported identity across 96 occurrences. The source-binding table has SHA-256 `f9d6f9bd767c4bc2768199ea419c1b972854a3c91e06abb455afd404830ae551` and its serialized row says `semapv:ManualMappingCuration`. The manifest records `production_authorized: false`. Retain this generation for reproducibility and keep the row on publication hold. [Publisher finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1990)

The portable primary replay now checks the exact input bytes used for parsing, including the frozen primary review, its twelve selected files and the full original source file. A one-field run was verified before the full 96-field replay. Both runs preserved the material decision. A changed original file and optimized Python each stopped before creating an acceptance receipt. [Canary receipt](../reports/bacdive_quinic_source_review_20261209/primary-captured-canary.json) · [Full replay receipt](../reports/bacdive_quinic_source_review_20261209/primary-captured-replay.json)

KG-Microbe's registered-owner candidate reader at `a91475679b95cfaf73927b28279b761a078320b8` reopened the saved MIM package and its 96 original coordinates. It resolved the spelling to the graph-form candidate `MIM.ingredient:0000002`, recovered its supported exact external mapping to `CHEBI:17521`, and retained the unsupported human-method attribution in the complete source row. Production authorization was false. This check added zero KG occurrences. [Physical consumer receipt](../reports/bacdive_quinic_source_review_20261209/kg-candidate-readback.json) · [KG candidate reader](https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/a91475679b95cfaf73927b28279b761a078320b8/kg_microbe/utils/stable_source_candidate.py)
