# Checking CultureMech ingredient history before release

For [CultureMech #687](https://github.com/CultureBotAI/CultureMech/issues/687) and
[MIM #2178](https://github.com/CultureBotAI/MediaIngredientMech/issues/2178), use
[the comparison script](../scripts/adhoc/trace_culturemech_binding_history.py)
to answer two questions. Did the release candidate reproduce the ingredient
evidence seen by the earlier reviewers? Can a historical KG-Microbe recipe
position serve as a CultureMech composition index?

The 31 December 2026 rehearsal reproduced all seven producer files and both
MIM mention tables. The manifest itself changes with the build. A simple
position offset gave a different compound in 25 of 290 selected positions.
Keep graph assignments disabled. The rehearsal verifies historical evidence
only. A current owner, mapping, ingredient role and source link still need
their respective release reviews.

## Inputs and scope

Use a clean [CultureMech checkout at 94980c9b4](https://github.com/CultureBotAI/CultureMech/tree/94980c9b45eda804bf674e2e157735ee1b1ee592)
with its locked environment. Its normalized input tree is identical to that
at producer revision `6f1b1d18a5528532fa239400bd73c1a040fb78a0`. The
[earlier MIM review](../reports/culturemech_intake_1453/final-source-binding-review-v3-r2)
supplies the case decisions and evidence. The script pins those files, the
producer revision and label index, and the SHA-256 of each data product.
It also checks the entire source input ledger against an independent
digest for each scope. To reproduce that digest, pipe
`jq -cjS .inputs manifest.json` into `shasum -a 256`.
The two full MIM mention hashes come from the original intake.

The operator must also supply two retained private files. Set `QUEUE` to
`culturemech-review-queue-final.tsv` and `INVENTORY` to
`all-source-status-1aadd0e6-with-empirical/material-source-status.tsv`.
The optional `POSITIONS` is the exact `competing-owners.tsv` from #2178.
The script checks all three against fixed digests. Keep the input and output
files private. The synthetic tests run without them.

## Reproduction

Use Python 3.13. Set `CM` and `MIM` to the two checkouts and `WORK` to an
absolute, new private directory outside both. Use each checkout's own
environment. In Bash, start with the one-recipe pilot.

```bash
set -euo pipefail
umask 077
mkdir "$WORK"
mkdir -p "$WORK/one/bacterial"
cd "$CM"
cp data/normalized_yaml/bacterial/mediadive_3636_Main_sol_J15.yaml "$WORK/one/bacterial/"
BUNDLE="$WORK/pilot"
OUT="$WORK/first-check"
producer=.venv/bin/python
script=scripts/ingredient_release_bundle.py
"$producer" "$script" build --plan --input-dir "$WORK/one" --output-dir "$WORK/pilot"
"$producer" "$script" build --input-dir "$WORK/one" --output-dir "$WORK/pilot"
PIN=$(shasum -a 256 "$BUNDLE/manifest.json" | cut -d' ' -f1)
```

Record the manifest digest at build time. For a transferred bundle take it
from the trusted handoff. Never derive a trusted pin from a received copy.
Set `BUNDLE` to the selected bundle path, `PIN` to that digest and `OUT` to a
new path under `WORK`. Omit the last argument pair in both checks if the
position file is unavailable.

```bash
cd "$CM"
"$producer" "$script" verify --bundle-dir "$BUNDLE" --expected-manifest-sha256 "$PIN"
cd "$MIM"
PYTHONPATH="$MIM/src:$MIM" .venv/bin/python -B -P scripts/adhoc/trace_culturemech_binding_history.py \
  --bundle "$BUNDLE" --manifest-sha256 "$PIN" --queue "$QUEUE" \
  --inventory "$INVENTORY" --output "$OUT" --positions "$POSITIONS"
```

Confirm that `summary.json` covers five cases, all withheld, and
`history.tsv` accounts for the five components of CultureMech:012716.
The optional position report should retain the single endpoint-only case.
Only then generate the full bundle and repeat the check using its own pin.

```bash
cd "$CM"
"$producer" "$script" build --plan --output-dir "$WORK/current"
"$producer" "$script" build --output-dir "$WORK/current"
BUNDLE="$WORK/current"
OUT="$WORK/full-check"
PIN=$(shasum -a 256 "$BUNDLE/manifest.json" | cut -d' ' -f1)
"$producer" "$script" verify --bundle-dir "$BUNDLE" --expected-manifest-sha256 "$PIN"
cd "$MIM"
PYTHONPATH="$MIM/src:$MIM" .venv/bin/python -B -P scripts/adhoc/trace_culturemech_binding_history.py \
  --full --bundle "$BUNDLE" --manifest-sha256 "$PIN" --queue "$QUEUE" \
  --inventory "$INVENTORY" --output "$OUT" --positions "$POSITIONS"
```

The native verifier checks the manifest against the actual producer inputs.
The comparison runs the MIM readers on separate, hash-checked copies. It
requires identical full mention tables, case membership and per-case counts.
A changed generation requires its own review. Do not replace the historical
pins to make a comparison pass.

## Reading the results

The full candidate has 15,915 records. It contains 209,330 direct positive
occurrences and 454 additional positive variant occurrences. Context and
held mentions do not establish presence. The table describes historical
source decisions, separate from SSSOM assertion counts.

| Earlier source decision | Cases | Positive | Context only | Held mentions |
|---|---:|---:|---:|---:|
| Supported | 623 | 16,732 | 30 | 2 |
| Withheld by reviewers | 174 | 11,462 | 9 | 14 |
| Withheld by the canonical eligibility check | 4,210 | 181,590 | 124 | 122 |
| Total | 5,007 | 209,784 | 163 | 138 |

Of the 623 historically supported cases, 459 had a permanent ID recorded by
a later continuity review. Those cases refer to 326 distinct IDs. The
`earlier_*` columns describe the retained inventory snapshot. They do not
verify the current record bytes. Use `case_id` to join each history row to
its original mentions. Every row has `assignment_authorized=false`.

In `positions.tsv`, fields starting with `slot_` describe the component at
the tested index only. For recipe number n the test uses n minus one.
The diagnostic found 255 matching provider numbers, 25 other numbers, seven
missing components and three shared endpoints without a provider number.
The selected positions all have competing owner evidence. Do not extrapolate
these rates to other sources.

The separate provider columns retain all matching compound numbers within
the verified parent. For solution 6155 the historical tryptone coordinate
tests index 5, liver digest. The tryptone number occurs at index 4. In
solution 5017 the number occurs at both 7 and 14. Preserve qualifiers and
both positions even when the case ID repeats. Neither provider number nor
external endpoint authorizes a substitution.

The full rehearsal produced SHA-256
`4975d1cdbdb289653eb00a14c6c3482d9317283c03332ef29f18be55f49d4b09` for
`history.tsv` and `5c622e8df52aa990ced8c7399babfa19d647aea83fd468cc122b462eae9995ef`
for `positions.tsv`. No registry, source YAML, release pin or mapping changes.

## Which MIM record did the reviewer see?

The optional [migration check](../scripts/adhoc/check_culturemech_mint_history.py)
reconstructs each historical document from Git. It compares those bytes
with the source of the [permanent ID migration](../reports/stable_ids_1265_20261108/migration.json)
and checks the before and after hashes. It looks up the trial document by
permanent ID, including rejected records. A matching path alone cannot
establish document identity.

Run from a full MIM checkout containing the four commits in the script
and migration receipt. The script reads Git objects locally. It requires
the full case history above and the following retained private inputs.

* `CONTINUITY` is the December `culturemech-material-continuity.tsv`.
* `COMPARISON` is the 10,186-row `expanded-all.tsv` from
  [#2175](https://github.com/CultureBotAI/MediaIngredientMech/pull/2175).
* `TRIAL` is the alias rehearsal root containing the record files and ID
  ledgers under `data`, the unsigned SSSOM under `mappings`, and the
  `raw-kgx` manifest, nodes and exclusions.

```bash
cd "$MIM"
export PYTHONPATH="$MIM/src:$MIM"
check=(.venv/bin/python -B -P scripts/adhoc/check_culturemech_mint_history.py
  --history "$WORK/full-check/history.tsv" --continuity "$CONTINUITY"
  --comparison "$COMPARISON" --trial "$TRIAL")
"${check[@]}" --output "$WORK/mint-pilot"
```

Verify that the pilot traces the one FeSO4 x 7 H2O case to MIM:0001089
with no assignment authorized. Confirm the summary checks all 10,157
assertion payloads and positions and the absence of 29 withdrawn triples.
Then run `"${check[@]}" --full --output "$WORK/mint-check"`.

The full `references.tsv` has one row per case. Its `referenced_record_id`
identifies the document seen by a reviewer. Never load that column as a
source crosswalk. Of the 4,384 historical holds, 2,376 cite a record and
2,008 cite only the source manifest. The 774 records cited on held cases
include 42 also cited by supported cases. A shared record does not transfer
support between source keys. The December owner digest and change comparison
appear only on historically supported cases. They stay blank on every hold,
including holds that cite one of those 42 records.

All 623 originally supported cases trace to 367 permanent record IDs.
For the 164 cases without an earlier continuity ID, the migration receipt
identifies 41 historical records. Keep these two review queues separate.

| Earlier SSSOM decision on the original exact pair | Cases | Records | Positive occurrences |
|---|---:|---:|---:|
| Supported, pair unchanged in the trial | 103 | 30 | 5,984 |
| Withheld | 61 | 11 | 5,451 |

Review the 61 rows in `prior-exact-holds.tsv` first. They include 28
unchanged holds, 28 cases with a changed payload and five PIPES cases
sharing a single withdrawn exact pair. The PIPES trial contains another
target. It needs its own decision. A trial position does not confer
support. The `changed_after_mint` and `changed_since_december` fields
report differences in parsed top-level YAML fields. Inspect the record
bytes and supporting evidence before judging the significance of any
change.

The rehearsal SHA-256 digests are
`4b91d88ea16e508469599209bcf01d072c968d05e4d5cd289666d6522a283669`
for `references.tsv` and
`57adae6d3465c5c0aa036a54929a38edc26210ce61ff077ae65057cc2251a150`
for `prior-exact-holds.tsv`.
