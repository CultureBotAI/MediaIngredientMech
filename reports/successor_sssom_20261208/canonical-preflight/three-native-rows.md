# Three held ontology assertions in the December canonical trial

The December MIM records for these materials have the same bytes as their owners in a completed November native SSSOM publication. For each ontology assertion, the Claw-generated row, the two-review selection's proposed row and the installed row agree in every column. The [audit](three-native-rows.json) identifies the old and proposed assertions, owner SHA-256, source positions, row SHA-256 values and historical decision. [December issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1727)

| December row | Permanent material | Proposed ontology assertion | Historical canonical installation | December release |
|---:|---|---|---|---|
| 1569 | MIM:0001410, L-asparagine monohydrate | Exact NCIT:C87433, which includes L-asparagine monohydrate as a synonym | Supported | Withheld |
| 2305 | MIM:0002076, poly[(R)-3-hydroxybutyrate] | Exact CHEBI:131525 for the polymer. CHEBI:20067 denotes the monomer. | Held | Withheld |
| 2394 | MIM:0002144, putrescine dihydrochloride | Exact CHEBI:201718 for the salt with two hydrochlorides | Held | Withheld |

All six adjacent registry and KG-local assertions retain their original bytes and release holds. In particular, the December review explicitly withdrew the L-asparagine monohydrate CAS mapping at position 1570. Historical registry comments still describe superseded parents or local primary handles. Those rows need separate decisions on the entire assertion. The combined trial retains every supported row, the original review ledger and every original owner. Its 78 edits are confined to previously withheld rows. The trial has no new release decisions.

Each historical ontology row also adds an uppercase CAS string to its `other` field. These are `CAS:5794-13-8` at 1569, `CAS:29435-48-1` at 2305 and `CAS:333-93-7` at 2394. They reproduce procurement display text from the historical generator. KG-Microbe must keep these strings in evidence. Before releasing any of the three rows, review its generated aliases and every external identifier against the current owner, together with the separate registry-row holds and the explicit withdrawal at 1570. [Independent review finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1744)

The M5 polymer canary cleared the polymer finding and reproduced the two other findings. The full 9,620-row trial produced zero native invariant rejections, with a header-only reject file. Rule B4 lacked BTO and MICRO ontology tables on M5. SSSOM JSON Schema validation exited successfully and reported warnings for the nonstandard mapping-set field and the two extension columns. The November historical installation predates the current 9,980-owner source. Production still needs current native generation and review.

## Reproduce the trial from this checkout

The [compressed patch](three-native-rows.patch.gz) preserves the terminal TSV tabs for empty validation fields. Its input is the existing 75-row rejected-name trial. These commands use fresh paths and leave the canonical SSSOM in place.

```sh
PYTHONPATH=src python scripts/adhoc/project_successor_rejected_aliases.py --output .temp/held-aliases
gzip -dc reports/successor_sssom_20261208/canonical-preflight/three-native-rows.patch.gz | patch -F 0 -o .temp/three-ontology-trial.sssom.tsv .temp/held-aliases/trial.sssom.tsv
shasum -a 256 .temp/three-ontology-trial.sssom.tsv
PYTHONPATH=src python scripts/validate_sssom_invariants.py .temp/three-ontology-trial.sssom.tsv --reject-tsv .temp/three-ontology-rejects.tsv
sssom validate -V JsonSchema .temp/three-ontology-trial.sssom.tsv
```

The complete trial SHA-256 is `956121229645554215975ddd24956fe1401982fde42520017bfcf643335668e1`. To verify historical provenance, point `ARCHIVE` at the archived November integration checkout's original `.temp` directory. The same reader also accepts a directory of digest-checked copies with the names in `ARCHIVED_PATHS`. It checks the completed application and its prepared manifest, acceptance, scientific selection, owner files, generator output and applied rows.

```sh
PYTHONPATH=src python scripts/adhoc/project_three_native_ontology_rows.py --evidence-dir "$ARCHIVE" --only-position 2305 --output .temp/historical-polymer
PYTHONPATH=src python scripts/adhoc/project_three_native_ontology_rows.py --evidence-dir "$ARCHIVE" --output .temp/historical-three
cmp .temp/historical-three/audit.json reports/successor_sssom_20261208/canonical-preflight/three-native-rows.json
cmp .temp/historical-three/trial.sssom.tsv .temp/three-ontology-trial.sssom.tsv
```
