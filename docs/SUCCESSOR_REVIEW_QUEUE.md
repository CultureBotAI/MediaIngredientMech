# Recheck the December trial against two mapping histories

This offline diagnostic answers one question for [#1999](https://github.com/CultureBotAI/MediaIngredientMech/pull/1999). Which candidate mappings need another look when their text, their owner records, or both have changed? The input is the unsigned four-correction trial with a separate rehearsal of 31 alias additions. Approval of the aliases and the corrected release remains pending.

The [program](../scripts/adhoc/trace_successor_review_queue.py) accepts only the recorded snapshots. It verifies seven file digests before parsing and two graph members through their pinned manifest. The original trial and the alias rehearsal used the same SSSOM bytes. The alias rehearsal changes owner records. An actual regeneration may produce different rows.

## Reproduce the comparison

Use the MIM Python 3.13 environment. Obtain the following retained inputs through the project evidence workflow. The original review inputs and diagnostic graph contain private working material. Keep them and the output outside tracked paths.

| Argument | Evidence file |
|---|---|
| `--assessed` | Native historical `assessed-selection.json` |
| `--applied` | Corresponding installed `applied.sssom.tsv` |
| `--previous` | `mappings/ingredient_mappings.sssom.tsv` at 55f29309edbf171d7c8c47bb3bb63c5689473a36 |
| `--review` | `reports/successor_sssom_20261208/mapping-review.json` at the same commit |
| `--trial` | Original unsigned 10,157-row SSSOM |
| `--scope` | The 27 December `scope-all.tsv` with recorded restrictions and modeled row hashes |
| `--manifest` | Raw graph `manifest.json` after the alias rehearsal, alongside `mim_nodes.tsv` and `excluded_records.tsv` |

Set `HISTORY`, `PRIOR`, `TRIAL`, `SCOPE` and `GRAPH` to the containing directories. Set `OUT` to a new private output directory. In Bash, run the 17β-estradiol pilot first.

```bash
set -euo pipefail
set -C
umask 077
export PYTHONPATH=src
compare=(python -B scripts/adhoc/trace_successor_review_queue.py
  --assessed "$HISTORY/assessed-selection.json" --applied "$HISTORY/applied.sssom.tsv"
  --previous "$PRIOR/mappings/ingredient_mappings.sssom.tsv"
  --review "$PRIOR/reports/successor_sssom_20261208/mapping-review.json"
  --trial "$TRIAL/mappings/ingredient_mappings.sssom.tsv"
  --scope "$SCOPE/scope-all.tsv" --manifest "$GRAPH/manifest.json")
"${compare[@]}" > "$OUT/pilot.tsv"
test "$(wc -l < "$OUT/pilot.tsv")" -eq 2
grep '^MIM:0002957' "$OUT/pilot.tsv"
```

Verify target CHEBI:16469, position 9702, historical entry row-000043, matching historical owner and payload, and status UNDECIDED. Then run the complete comparison in the same shell.

```bash
"${compare[@]}" --all > "$OUT/queue.tsv"
test "$(wc -l < "$OUT/queue.tsv")" -eq 10187
grep '^MIM:0002957' "$OUT/queue.tsv" | cmp - <(tail -n +2 "$OUT/pilot.tsv")
```

## Read the results

Each assertion key consists of permanent subject, predicate and object. A predicate change produces a withdrawal and an addition. Positions are one-based within their own sources. `reason` compares the modeled proposal and staged owner with the December draft. The model preserves source tokens and comments under the default retention rule. It cannot establish the actual selected row or transfer a validation stamp.

* The trial has 566 additions, 85 changed payloads and 93 more assertions whose owner alone changed. All 29 withdrawals were withheld in the December draft. Separate their verification from the 744 candidate rechecks.
* Of the 566 additions, 535 reproduce rows and owners with an earlier INSTALL_SUPPORTED decision, 21 reproduce earlier INSTALL_WITHHOLD cases and 10 differ in payload or owner. The three stock holds remain mandatory.
* `historical_scope` records the older decision's restriction to canonical installation. This includes removals. Neither ordinary release nor source identity was approved by that selection. `prior_scope` identifies the separate December release draft. An empty scope means there was no corresponding entry in that ledger. Neither column establishes a decision for this trial.
* A historical removal is recorded separately from applied decisions. The two other-subject columns flag new and retained subjects claiming the same predicate and target. A shared broad target can be legitimate. It does not establish common identity.
* For a KG-Microbe exact target, `legacy_lookup` checks literal keys across live and rejected records. Even a unique owner needs appropriate source evidence. Keep broad relations distinct from identity, and interpret exact companion positions only within the trial.

All rows remain UNDECIDED. This table supplies review locations and comparisons only. The tool never installs records, assigns aliases, selects a production mapping, signs a review or updates a release. Regenerate the review inputs and verify all dispositions on the actual integrated source before publication.

## Compare the queue with direct MediaDive recipe observations

The optional `scripts/adhoc/trace_held_recipe_positions.py` compares the December
WITHHOLD rows with the earlier KG-Microbe source inventory and a specific
MediaDive v7 replay. It covers direct compound positions only. Its report
separates earlier source decisions, candidate records, review of each position,
the observed endpoint, and direct parent references in CultureMech.

Use the full private `queue.tsv` above. Set `COVERAGE` to the retained
`material-coverage.tsv` and `RUN` to the source follow-up folder. Use the v7
MediaDive `edges.tsv` as `EDGES`, the folder with the five coordinate JSON files
as `LEDGERS`, and the KG-Microbe checkout's
`docs/reviews/mediadive-1855-source-v2/source-ledger.tsv` as `JCM`.
Keep the same Python environment, shell options and private output directory.
The six primary inputs have fixed digests. The pinned census authenticates
the five additional coverage files and JCM ledger.

```bash
trace=(python -B scripts/adhoc/trace_held_recipe_positions.py
  --queue "$OUT/queue.tsv" --coverage "$COVERAGE" --edges "$EDGES"
  --cases "$RUN/case-all/direct.jsonl" --census "$RUN/source-audit4.json"
  --parents "$RUN/cm-all/sources.jsonl" --ledgers "$LEDGERS" --jcm "$JCM")
"${trace[@]}" > "$OUT/water.json"
jq -e '.counts.all.positions == 3958 and .counts.open.positions == 3835 and
       .counts.reviewed_permanent_mim.positions == 123 and
       .groups[0].scope == "owner_only"' "$OUT/water.json"
```

Verify that the two water reviews account for 118 and five positions,
respectively. Confirm that the 3,835 remaining positions retain the source ID
and that the ChEBI assertion remains withheld in the prior ledger. Then run
`"${trace[@]}" --all > "$OUT/direct.json"` and compare both water groups.

Each open group has a single overlap category, evaluated in order. An
earlier exact assertion for an owner lead and the emitted target takes
priority, followed by a nonexact assertion for that pair, the target alone,
the owner alone, and no earlier hold. Multiple owners never multiply the
position count. Check all lists when inspecting a group. The candidate set
includes earlier source proposals, withheld source leads and verified source
links. See the separate fields for each. The earlier target itself may have
generated an owner lead. A match cannot establish use of a withheld mapping.
A missing overlap cannot establish safety.

The six retained ledgers must account for every previously reviewed position
by coordinate, provider ID, endpoint and original row hash. Parent references
identify the enclosing solution only. Comparison-only references grant no
parent credit. The helper issues no scientific decision and no graph assignment.
Use the actual released registry and production source manifests for build acceptance.

For each open group, compare `same_pair`, `other_targets` and `other_owners`
with `draft_supported_exact`. This last field preserves every earlier supported
exact claim on the emitted target. Several records can compete for that target.
For example, the draft withheld two owners for MICRO:0000182 and supported
a third. Keep the source position open until its identity has been reviewed.
