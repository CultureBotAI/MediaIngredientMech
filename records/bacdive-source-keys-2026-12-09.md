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
