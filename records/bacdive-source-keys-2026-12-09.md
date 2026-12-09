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

A permanent URI base still requires a project authority. The key audit issued zero new ingredient bindings. A source admission for a given material must also reconcile the original fields with the native writer and final graph. [KG-Microbe source requirements](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002)
