# Rhea chemical input inventory

The [typed material table](../../docs/data/material_inventory_categories.tsv) records all 5,529 reviewed biochemical inputs with their permanent owner ID, original chemical ID and role, and the source and identity-review digests. This lets users select the category independently of any medium-use evidence. The [flat readback](flat-readback.json) checks every included owner and recorded status.

The general flat files gained 5,375 owners. The other 154 materials already had permanent IDs. Of those, 149 already appear in the historical flat files and five are available through the typed table and native registry. All earlier rows retain their payloads. The combined flat tables contain 8,406 of the 8,818 native owners. Each new flat row records unavailable occurrence counts as missing.

The ordinary label check resolved 13,504 of 14,297 curated labels. The 793 outstanding labels are the same total recorded before this intake. The mapped-only and unmapped-only checks also retained their earlier 843 and 13 missing labels.

Use fresh paths to reproduce the flat files and their independent checks.

```sh
python scripts/adhoc/export_reviewed_reaction_flat_rows.py --out flat-rhea
python scripts/adhoc/verify_reviewed_reaction_flat_rows.py --repo . --tables flat-rhea --output flat-rhea-readback.json
```

Both commands accept `--only MIM:0003444` for the original new-owner canary or `--only MIM:0001502` for the original category-only update.

This dependent draft records chemicals that Rhea identifies as biochemical reaction inputs. The native category is `BIOCHEMICAL_REACTION_SUBSTRATE`. A curation event ties the original chemical identifier to two digests, one for its source record and one for the chemical identity review. Culture-medium use requires separate evidence.

The reviewed inventory contains 15,555 unique source-material keys. The review found 5,375 chemically distinct new materials and 154 existing owners eligible for the category. It retained 7,779 holds and 2,247 unresolved source keys. The original inventory SHA-256 is `30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e`. The reviewed manifest SHA-256 is `5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be`.

The one-record canary uses benzyl acetate (CHEBI:52051). Its source and chemical identity pins appear in its native curation event. The allocator starts from the 3,443-owner dependent registry in [the DSMZ owner draft](https://github.com/CultureBotAI/MediaIngredientMech/pull/1659). The category field and typed evidence validator are tracked in [the schema draft](https://github.com/CultureBotAI/MediaIngredientMech/pull/1660) and [the validation draft](https://github.com/CultureBotAI/MediaIngredientMech/pull/1663).

The M5 KGM reader recovered the new owner's category, its typed evidence, and all 3,444 registry rows. The M5 readback receipt SHA-256 is `f1a62d62abbccaa9b7519a20403b2e6911bdba307fe53228d606c06f5fadb7f7`.

A second single-record run added the same category to the existing lactulose owner, MIM:0001502 (CHEBI:6359). Its native record and corresponding aggregate entry gained one review event. The registry and canonical chemical mappings remained byte-identical. Both steps precede the remaining cohort.

The same M5 consumer recovered both categorized owners and their previous chemical identities among 3,444 registered records. Its independent receipt SHA-256 is `267a594fb31b7ea3fa70fbfb943c99c2f24f05ab6ad701be73c2990be6c8bc22`.

The [material review](reviewed-materials.tsv) records the decision for every original material key. The [review summary](review-summary.json) provides the original source and ontology digests, predecessor revisions and held-case counts. A [second verification](review-check.json) checked every affirmative decision and every previously registered owner selected for the category.

Across the two canaries and the final write, MIM registered 5,375 new owners (MIM:0003444–MIM:0008818) and added the category to 154 existing records. The native draft now contains 8,818 active owners, of which 5,529 carry this category. Source identity decisions were outside this intake. The [final native receipt](bulk-applied.json) lists the 5,374 new owners and 153 existing owners in the last transaction. The [cumulative readback](native-readback.json) includes both canaries and gives the final path, SHA-256, stable ID and category for every selected record.

`scripts/adhoc/register_reviewed_reaction_substrates.py` checks the original scalar source, reviewed manifest, frozen ChEBI snapshot and authentic native allocator, acquires the native write lease, and requires an exact dry-run receipt before applying. `scripts/adhoc/verify_reviewed_reaction_inventory.py` checks the persisted register, individual records and aggregate records, and compares every selected term with the KGM ChEBI transform. Each new owner adds one canonical mapping on this draft. Existing owners retain their identifiers and previous chemical assertions. The reviewed external release and KGM source-binding decisions follow their own admission processes.
