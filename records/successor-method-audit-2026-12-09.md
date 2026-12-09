# Mapping-method provenance in the December MIM successor

The two release tables account for all 9,620 original ledger decisions. Of the 1,450 assertions labelled `semapv:ManualMappingCuration`, 668 are supported and 782 are withheld. They refer to 1,050 distinct MIM owners. An assertion is one SSSOM row. A single ingredient can own several assertions.

| SSSOM mapping justification | Supported | Withheld |
| --- | ---: | ---: |
| CompositeMatching | 6,606 | 0 |
| LexicalMatching | 1,038 | 526 |
| ManualMappingCuration | 668 | 782 |
| **Total** | **8,312** | **1,308** |

## Five held rows to check first

Five manual-labelled assertions target their owner's primary mapping and list only `LLM_SUGGESTION` as the primary evidence type. All five have stable MIM IDs and appear in the withheld download. Zero supported manual-labelled assertions met this screen. The screen checks two explicit markers, an `LLM_ASSISTED` primary mapping grade or a sole `LLM_SUGGESTION` evidence type. Evidence on a different target of the same owner does not enter this count.

| Position | Permanent ID | Material |
| ---: | --- | --- |
| 1780 | MIM:0001585 | Malt Extract Agar (Oxoid) |
| 1782 | MIM:0001586 | Malt Extract Broth |
| 1805 | MIM:0001605 | Marine Broth 2216 |
| 1902 | MIM:0001693 | Mineral Solution, source-specific reference |
| 2466 | MIM:0002208 | Ristocetin B |

Review the source identifier and whole material named by each assertion before proposing a replacement. Start with position 1805, whose original decision explicitly requests independent review of the local registry mapping. The record-level composition question has its own issue. [Five-row review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1960) · [Position 1805 record issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1208)

## What record credits establish

Among manual-labelled assertions, 52 supported and 231 withheld rows have a direct `MIM:curator=` source token naming a known agent. The count recognizes the literal names `claude`, `codex`, `agy`, and `gpt`, including variants beginning with the name and an underscore. Counts by individual credit can overlap. Other spellings, copied KG metadata and uncredited work fall outside this screen.

Three supported assertions carry the credit `claude_culturemech_residual_grounding`, at positions 665, 2197 and 2204. In all three historical files the asserted object ID already existed before the credited commit. The commit changed only the top-level `components` and `curation_history` fields and recorded the action `UPDATED_COMPONENT_SCOPE`. Establishing who originally mapped any of these rows requires earlier evidence. Use original mapping activity or a row-specific review to assess method labels across the 52 supported rows. Leave existing decisions in force pending that evidence. [Credited historical change](https://github.com/CultureBotAI/MediaIngredientMech/commit/92aa3850a3f790b621a7dd6909f67b66907d4500) · [Ardacin B method review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1954)

## Reproduction

The historical reader disables local Git replacement objects when opening the two pinned revisions. A regression overlays a different blob at the credited revision and verifies that the audit still reads the original. The independent reviewer reproduced the complete counts. Both hosts repeated the historical canary and full census after this correction and obtained the same bytes. [Historical reader finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1962)

Use the reviewed successor release archive, its frozen MIM owner root, and a MIM Git clone containing the credited commit and its parent. The audit checks the exact archive, equality of the table and ledger row counts for each disposition and semantic row hash, original source positions, mapping triples, and the physical bytes and permanent ID of every manual-labelled owner it reads. It compares both historical Git blobs for each of the three traced credits.

```sh
PYTHONPATH=src python scripts/adhoc/audit_successor_mapping_methods.py "$archive" "$owner_root" "$mim_clone" --position 665
PYTHONPATH=src python scripts/adhoc/audit_successor_mapping_methods.py "$archive" "$owner_root" "$mim_clone" --position 429
PYTHONPATH=src python scripts/adhoc/audit_successor_mapping_methods.py "$archive" "$owner_root" "$mim_clone"
```

M1 and M5 produced byte-identical JSON on both canaries and the full census. The position-665 canary checked the actual credited historical change. Position 429 checked that a local registry identifier can be distinct from the same owner's primary ontology target. The full report's SHA-256 is `d3ef3dd303f0b1ee830dd89e4a210ba9e09a48ba439122eda4b32ac6e629ecfb`. It records five review candidates and changes zero release decisions. [Full census](../reports/successor_method_audit_20261209/census.json) · [Historical change canary](../reports/successor_method_audit_20261209/credit-canary.json) · [Registry sibling canary](../reports/successor_method_audit_20261209/canary.json)
