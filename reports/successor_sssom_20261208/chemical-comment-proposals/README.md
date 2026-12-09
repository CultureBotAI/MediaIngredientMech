# Proposed chemical qualifications for two held primary rows

The Xanthine row records MIM's chosen 9H-xanthine representation. Its new comment explains why the generic name and the shared CAS number do not distinguish the tautomer supplied. The Rifamycin comment identifies the unspecified family and distinguishes Rifamycin SV. Both use the wording of the existing independent science assessment. [Chemical assessment](https://github.com/CultureBotAI/MediaIngredientMech/blob/ea11dc681a9f88d49495c5855929c542a77e51b1/reviews/structured/20261209T165043Z-rifamycin-xanthine-comment-scope/review.yaml)

| Ingredient | Held canonical position | Original generated position | Complete candidate SHA-256 |
| --- | ---: | ---: | --- |
| Xanthine, MIM:0002647 → CHEBI:17712 | 2961 | 3334 | `167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991` |
| Rifamycin, MIM:0002202 → CHEBI:26580 | 2459 | 2769 | `1c2f542ffdc69711a5adb8c2894334ab8233f750a1b312f02d72485a8d5da9ef` |

The two TSVs contain the complete candidate rows. The JSON files record their original generated rows, held canonical row digests, native owners, and hash-verified chemical assessment. The physical November generation contributed 3,543 rows, and the December canonical source contained 9,620. Both original dispositions are WITHHOLD. The candidate comments alter just one of 13 fields. [Xanthine comparison](xanthine.json) · [Rifamycin comparison](rifamycin.json)

Both candidates still need two fresh reviews of the complete row before enrollment. Those reviews must cover the `ManualMappingCuration` method, inherited `0.9` confidence, and any searchable aliases. The Xanthine row retains `CAS:69-89-6` under `other`; that shared token cannot establish which tautomer was supplied. The Rifamycin owner's history describes the confidence as a deterministic grade. KG-Microbe source observations and individual members of the family fall outside the chemical decision. [Xanthine method history](https://github.com/CultureBotAI/MediaIngredientMech/issues/1258) · [Rifamycin method history](https://github.com/CultureBotAI/MediaIngredientMech/issues/1263)

## Replay

Use a checkout containing the original MIM Git objects referenced by #1887. Supply the native generator TSV whose SHA-256 starts with `a8928a88` and the December reviewed SSSOM archive whose SHA-256 starts with `1e535716`. The command verifies the complete file digests, reviewed evidence and original rows. Give it a new output path ending in `.json` for the proposal or `.tsv` for the complete row.

```sh
PYTHONPATH=src python scripts/adhoc/prepare_chemical_comment_proposal.py xanthine "$GENERATED_TSV" "$REVIEWED_ARCHIVE" xanthine.tsv
PYTHONPATH=src python scripts/adhoc/prepare_chemical_comment_proposal.py rifamycin "$GENERATED_TSV" "$REVIEWED_ARCHIVE" rifamycin.tsv
```

The maintained source index still selects only its previously reviewed method correction. A future index can explicitly choose `chemical_scope_comment` for an empty original comment. That requires a hash of the original generated row, a matching owner, a complete proposal and two distinct complete-row science reviews. The separate publication procedure then checks the full generation and its installation reviewers. [Claw generator support](https://github.com/CultureBotAI/culturebotai-claw/pull/1395) · [Publication comment selector](https://github.com/CultureBotAI/MediaIngredientMech/pull/1887)

## Rifamycin family row with empty confidence

The primary and independent scientific reviewers support a revised historical row with the family qualification and an empty optional confidence field. Its full-row SHA-256 is `cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb`. The two reviews authenticate the same proposal, maintained owner and complete row. The original archived decision at position 2459 is WITHHOLD. [Primary review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1913) · [Independent review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1919)

The [historical v3 index](reviewed-historical-index-v3.json) combines this row with the previously reviewed putrescine dihydrochloride row. The [replay receipt](rifamycin-two-review-receipt.json) verifies the original release archive, all thirteen resulting fields and the complete physical one-row TSV. The next production generation requires its own review.

```sh
PYTHONPATH=src:. python scripts/adhoc/check_rifamycin_scoped_replay.py \
  "$GENERATED_TSV" "$REVIEWED_ARCHIVE" "$NEW_RECEIPT" \
  --index reports/successor_sssom_20261208/chemical-comment-proposals/reviewed-historical-index-v3.json
```
