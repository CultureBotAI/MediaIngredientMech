# Triage of 452 source-typed material identifiers

This reproducible review covers the 452 non-Rhea original producer/source keys assigned to the possible-new-owner queue in #1646. There are 309 BacDive, 62 MetaTraits, 54 MetaTraits GTDB, 15 Madin and 12 MicrobeDecoder keys. These figures count distinct source keys within this intake queue. They do not measure the number of native substances or establish source-to-owner identity.

| Review outcome on the original 9,437-owner MIM donor | Source keys |
| --- | ---: |
| Supplied target occurs on a native owner and needs its source checked | 105 |
| Other supplied target requires material review | 216 |
| Earlier hold or review retained | 46 |
| Source name, alias or lexical target yields an owner lead | 46 |
| Source identity requires further review | 39 |
| **Total** | **452** |

All 87 source keys without a supplied target were BacDive material names, each tied to one original catalogue item and independently observed in the material-role vocabulary. Of these, 47 have a whole native preferred-name or alias match, and 10 have a whole ChEBI preferred-name or exact-synonym match. These two groups can overlap. Historical raw-text aliases can be ambiguous.

Six cases received a separate identity review against the 9,976-owner donor. Four original material names have evidence for proposed links to existing MIM owners. One polymer has a differently formatted existing owner and was held. The other polymer went to an independent native writer as an externally unmapped whole-material case. The six-case report itself admits zero source edges.

The preparatory scripts write private, per-case JSON. Only aggregate findings and source hashes are published here. The input table, original catalogue, ChEBI authority, official registry decision archive, native Git revisions and six-case selection each have a required content hash or Git revision. The original outputs can be reconstructed with Python 3.11 or later, PyYAML with LibYAML and copies of those inputs.

Each invocation uses approximately 4 GiB of temporary disk for a private, SHA-256-verified copy of the pinned ChEBI database. All SQLite queries use that copy. The smaller inputs are verified and parsed from the same captured bytes.

```bash
python scripts/adhoc/triage_substrate_owners.py \
  --run "$COVERAGE_DIRECTORY" --repo "$MIM_REPOSITORY" \
  --catalog "$BACDIVE_MATERIAL_CATALOGUE" --chebi "$CHEBI_DATABASE" \
  --registry-zip "$DECEMBER_REGISTRY_ZIP" --out "$PRIVATE_DIRECTORY/all-452.json"
python scripts/adhoc/review_selected_materials.py \
  --cases "$PRIVATE_DIRECTORY/all-452.json" --selection "$SIX_CASE_SELECTION" \
  --repo "$MIM_REPOSITORY" --chebi "$CHEBI_DATABASE" \
  --registry-zip "$DECEMBER_REGISTRY_ZIP" --out "$PRIVATE_DIRECTORY/six-name-dossiers.json"
```

Use `--only SOURCE_KEY` for a single first-stage case or `--only SOURCE_LABEL` for a single second-stage case. The single-case report can be compared to the same item in the complete report. The complete first-stage JSON has SHA-256 `736e6707873d5de9bb6f7572572b260b8c3a373c5d28cf9d5d7ae41c59e58197`. The complete six-case JSON has SHA-256 `6edd8c5f43b2c36ced82870fce0796b6e544b310ae8f787335fd335a16ffed11`. The private selector has SHA-256 `57dde9d6a7527f6561b957eacd7464bf9ca22f46d030b1230b673b1ea4ad08fe`.
