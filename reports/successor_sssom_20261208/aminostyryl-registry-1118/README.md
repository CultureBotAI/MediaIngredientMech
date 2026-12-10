# Registry review candidate for position 1118

**Keep the published row withheld.** Both label fields in the earlier proposed replacement have the corrected E-isomer spelling, but that row also labels the work as manual curation and gives it confidence 0.9. The original KG declaration establishes the local handle and the names declared for it. The MIM import and subsequent spelling correction preserve that same handle. These sources support review of the registry cross-reference. They do not document the asserted manual mapping procedure or a numerical score.

| Surface | Complete row SHA-256 | Result |
|---|---|---|
| December release, position 1118 | `7e814d28e81a33f6a89e897487c503c1fbd45e7ea04a24ae7a15c9d6d09c6ab1` | WITHHOLD |
| Earlier native selection, from November position 1215 | `5f255310dd83ef004951f1ef5b43772675f6d5c5fed9ca817b82a7b910d9f83e` | Retain hold on this replacement |
| New registry-only review proposal | `72dfa77490deeea3cb4f42f66f488d19c28805eccd00c151c9a03e93afb51149` | Proposed for two independent full-row assessments |

The candidate retains the eight identity and ancillary fields of the selected row. It changes the justification, confidence, source citations, mapping date and comment. The two immutable links within the proposal identify the original KG declaration and the MIM import. Position 1118 is the sole row belonging to this owner in the frozen December release. All 1,308 historical holds remain in force.

The original authority function in MIM #1972 reads both sources. After accepting the typed KG declaration, it rejects the historical MIM label. Its complete, unchanged diagnostic appears in `provenance.json`. The current native publisher therefore still requires a narrowly reviewed spelling-correction path; eventual release also requires the separate publication and disposition steps. [Authority issue #1989](https://github.com/CultureBotAI/MediaIngredientMech/issues/1989)

To reproduce, use a MIM checkout with the Git histories from #1884 and #1972 available, the original KG Git repository, the November 3,543-row native TSV, and the frozen December successor archive. The command checks all existing outputs byte for byte. Omitting `--check` requires a new output directory.

```sh
PYTHONPATH=src:. python -m scripts.adhoc.prepare_aminostyryl_registry_1118 \
  /path/to/kg-microbe /path/to/november/candidate.sssom.tsv \
  /path/to/december/mim-reviewed-sssom.tar.gz \
  reports/successor_sssom_20261208/aminostyryl-registry-1118 --check
```
