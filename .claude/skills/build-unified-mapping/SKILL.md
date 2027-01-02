---
name: build-unified-mapping
description: Rebuild the unified CultureMech ingredient table and select supported MediaIngredientMech matches
category: integration
requires_database: false
requires_internet: false
version: 1.0.0
tags: [unified-mapping, cross-repo, integration, tsv, ingredients, chebi, cas-rn, kg-microbe]
---

# Build the unified ingredient mapping

The table has one row per ingredient name in CultureMech recipes. It includes
unresolved names so readers can count occurrences without assuming a match.

## Rebuild and check the table

Run these commands from MediaIngredientMech with the Claw and CultureMech
checkouts available and Claw's virtual environment installed.

```bash
just rebuild-unified
just check-unified-rejections
just check-unified-freshness
```

If your checkouts are elsewhere, pass the two paths in order, for example
`just rebuild-unified ../culturebotai-claw ../CultureMech`.

The recipe builds a temporary TSV with Claw, applies the
[release withdrawals](../../../conf/sssom-release-withdrawals.json), checks
[identity rejections](../../../docs/UNIFIED_MAPPING_REJECTIONS.md), then
replaces the table and writes its receipt. **Rebuild whenever the withdrawal
list changes, including when a withdrawal is removed.** The checks alone
cannot restore fields cleared by an earlier withdrawal. Copying raw Claw
output skips the withdrawal filter.

Review and commit both files together.

```bash
git diff -- UNIFIED_INGREDIENT_MAPPING.tsv UNIFIED_INGREDIENT_MAPPING.provenance.json
git add -- UNIFIED_INGREDIENT_MAPPING.tsv UNIFIED_INGREDIENT_MAPPING.provenance.json
```

## Select supported matches

Select only rows where `mapping_status` equals `MAPPED`. A populated identifier
alone does not establish a supported match. These five statuses appear in the
published table.

| Status | Meaning |
|---|---|
| `MAPPED` | The recipe name resolves to a mapped MediaIngredientMech record. |
| `UNMAPPED` | There is no supported mapping for this name. An unmapped record may still exist. |
| `CHEBI_NO_MIM` | CultureMech supplies a ChEBI ID without a matching MediaIngredientMech record. |
| `TERM_ID_NO_MIM` | CultureMech supplies another term ID without a matching MediaIngredientMech record. |
| `WITHDRAWN` | The release withdrew the mapping for this record and target. Keep the recipe counts and examples, and exclude the row from matches. |

Count supported rows by column name in either table layout.

```bash
python3 - <<'PY'
import csv

with open("UNIFIED_INGREDIENT_MAPPING.tsv", encoding="utf-8", newline="") as stream:
    rows = csv.DictReader(stream, delimiter="\t")
    print(sum(row["mapping_status"] == "MAPPED" for row in rows))
PY
```

## Read the other columns

- `ingredient_name`, `occurrence_count` and `example_media` describe source usage.
- `mim_id` is the legacy lookup key. It can look like a withdrawn external
  identifier. New rebuilds append the permanent `mim_record_id` column.
- `chebi_id`, `cas_rn`, `kg_microbe_node_id` and `culturemech_term_id` carry
  available external identifiers. `synonyms` lists alternative names.

## Increasing Coverage

1. **Add CHEBI IDs to CultureMech media** → `just feba-enrich-ontology` in culturebotai-claw
2. **Add unmapped ingredients to MIM** → `just feba-create-mim-ingredients` in culturebotai-claw
3. **Add CAS-RNs to MIM** → use
   `../culturebotai-claw/scripts/enrich_mim_cas_rn.py` from this checkout
4. Run `just rebuild-unified` again and check the table and receipt
