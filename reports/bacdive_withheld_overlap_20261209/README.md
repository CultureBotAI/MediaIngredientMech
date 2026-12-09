# BacDive proposals and the frozen withheld assertions

**None of the 130 candidate owners in the 131-key BacDive inventory has a row
among the 1,308 withheld assertions.** There are also **zero competing withheld
assertions for any selected same-owner/native-ChEBI pair**, considering every
predicate. All 131 source keys have a supported `skos:exactMatch` assertion to
their native ChEBI target in the paired package.

| Unit | Full selected scope | Overlap with any withheld assertion |
| --- | ---: | ---: |
| Original material keys | 131 | 0 |
| Candidate permanent MIM owners | 130 | 0 |
| Typed field occurrences counted in #1946 | 75,440 | 0 |
| Distinct withheld assertion rows | 1,308 | 0 |

The original per-key counts come from [#1946](https://github.com/CultureBotAI/MediaIngredientMech/pull/1946)
at `a17c9dda1b98fa6551035ce9d32743cc0ba42e10`. Keys have distinct literal labels;
two keys may name the same owner. Counts are joined once per key. Owners and
withheld assertion rows are deduplicated separately. These are material fields,
not organism counts or media occurrences.

## Exact inputs and checks

The helper reopens the original physical paired archives:

- SSSOM package:
  `1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`.
- Registered-owner package:
  `a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c`.
- Complete decision ledger:
  `0f6c2307610609902551d9c1982c8eae592819b44e50c5801728fc36b85a5b61`.
- Physical supported partition:
  `7700a8fca989c00997ee1de7923953a0ed6c795b2ac3e4dc13af29b89d0ff429`.
- Physical withheld partition:
  `7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e`.
- 131-key count ledger:
  `f0b867c70528c9d4c8fb65e0b5ca822e2046a4d20c7c8c2ce25fa5b20798b9f3`.

The companion's embedded SSSOM archive must be byte-identical to the selected
package. Every manifest member hash is checked. The native MIM SSSOM parser and
full-row hash routine reconcile all 9,620 ordered decisions against all 8,312
supported and 1,308 withheld physical rows, including every one of the 13 fields
and duplicate multiplicities. Every decision's permanent owner, record path and
owner hash must match the paired registry. Its per-owner supported/withheld
counts are independently reconciled for all 9,980 registry entries.

The original 131 material/count pairs are also checked against the complete M5
count receipt from #1946, not just its aggregate total. This check does not
reopen biological fields or reinterpret the original observations.

The one-key canary used the original `(-)-quinic acid` key, `MIM:0000002`,
`CHEBI:17521`, and its 96 typed fields. Its output was physically read back before
the complete cohort used the same helper, interpreter and output directory.

```sh
PYTHONPATH=src:. python scripts/adhoc/join_bacdive_withheld_assertions.py \
  --paired "$original_paired_directory" --mode canary
PYTHONPATH=src:. python scripts/adhoc/join_bacdive_withheld_assertions.py \
  --paired "$original_paired_directory" --mode cohort
```

The helper refuses different inputs or overwriting different output bytes. See
the [canary receipt](canary.json), [complete receipt](cohort.json), and
[per-key assertion locators](cohort-keys.tsv). Ruff lint and formatting checks
passed. No new broad test run was added for this deterministic evidence join.

## Consequence for prioritization

Resolving the frozen 1,308 withheld rows would not remove a mapping hold from
this particular 131-key BacDive cohort: there is no overlap to remove. This does
not make its candidate source bindings accepted. Original-source identity,
native writer behavior, namespace authority and the ordinary release admission
contract still require their own evidence and decisions. This audit adds
**zero source bindings and zero release decisions**, and retains every existing
hold unchanged.
