# Independent skeptical Xanthine review, 2026-12-09

WITHHOLD applies to the complete historical row
`167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991`
at MIM `8f57323607c98b8b5dc6b2e16cf5657e93489d80`. The reviewed proposal is
`reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json`,
and the actual owner is `data/ingredients/mapped/Xanthine.yaml`, SHA256
`b69f45727c5b23b93828370a437fca038a3e1c7a356172e247ef5d3357a70291`.

The native pair is
`reviews/structured/20261209T193007Z-skeptical-xanthine-full-row/`.
Its target names the exact proposal JSON, canonical row digest algorithm
`sha256`, and maintained owner. Physical TSV equality was verified across
all 13 fields. This is a new independent Rosalind scientific observation.
No full-row Xanthine primary review was read or its outcome requested.
Source issue 1258 was opened only to verify its literal provenance credit;
its summary of an older review did not supply this review's decision.

One major finding is filed as
[MIM #1922](https://github.com/CultureBotAI/MediaIngredientMech/issues/1922).
The retained `0.9` comes from a method-category default. Its provenance is
reproducible, but the inspected packet does not support that numerical value
as confidence in correctness. This is not an empirical-calibration mandate or
a prohibition of deterministic confidence estimators. The older `0.8` is not
endorsed as a substitute. A changed candidate needs its own complete-row review.

The bounded 9H representation, chemical comment, provenance and aliases were
assessed separately and supported within their stated limits. CAS and standard
InChI are shared across the 9H/7H terms, and do not identify supplied tautomer.
Pinned KG code `5adb47dc8cd1f711c1c25d43c77affe19e4fe024` and its policy tables
preserve the generic Xanthine route to CHEBI:15318, alongside explicit 9H and
reviewed CAS representation routes. No new alias defect was inferred from the
mere presence of ontology-attested alternative names.

Reproduce the retained evidence trace:

```bash
PY=/Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.venv/bin/python
XB=/Users/marcin/Documents/VIMSS/ontology/Mechs/XMechBay
KG=/Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/kg-microbe
mkdir -p .temp/xanthine-skeptic
"$PY" scripts/adhoc/trace_xanthine_skeptical_row.py \
  --generation "$XB/.local/worktrees/claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-generated" \
  --historical-mim "$XB/.local/worktrees/claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-mim" \
  --historical-package "$XB/.local/worktrees/mim-reviewed-comment-confidence-1910/.temp/confidence-review/original-kg-41900248437" \
  --producer "$XB/.local/worktrees/claw-mim-input-staging-20261209/scripts/build_mim_ingredient_sssom.py" \
  --kg "$XB/.local/worktrees/claw-reviewed-primary-methods-2144/.temp/primary-methods/historical-kg" \
  --archive "$XB/.local/worktrees/mim-paired-package-1872/.temp/paired-trial/complete/mim-reviewed-sssom.tar.gz" \
  --nodes "$KG/data/transformed/ontologies/chebi_nodes.tsv" \
  --edges "$KG/data/transformed/ontologies/chebi_edges.tsv" \
  --sssom-schema /Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.venv/lib/python3.13/site-packages/sssom_schema/schema/sssom_schema.yaml \
  > .temp/xanthine-skeptic/reproduced-trace.json
cmp reports/xanthine_skeptic_20261209/trace.json .temp/xanthine-skeptic/reproduced-trace.json
```

The trace verifies original producer and source hashes, both physical archives,
the original SSSOM, all six credits, the three ontology concepts, seven alias
annotations, and exact consumer code/policy hashes. The raw ChEBI graph is
independent corroboration, not represented as a captured generator input.

The native inspection JSON is committed beside the trace and contains targets
and all source input hashes. The assembly helper produces staged YAML only.
Native `validate` and `save` passed, including exact historical Git input checks.
The strict validator scanned one owner with zero ERROR rows. The whole retained
review append-only check passed against source commit 8f5732360: 1,022 valid
retained reviews, declared scopes only. No scientific corpus, mapping,
original review, source-binding or release state was edited.

The original observation was committed as `3295f1939431f8642576dc046d8b9c769040e9b7`
in [draft PR 1923](https://github.com/CultureBotAI/MediaIngredientMech/pull/1923).
A separate read-only review of that committed diff and native target found no
additional defects. It confirmed that all seven added files are review,
provenance or reproduction artifacts and that data, mappings, schema and native
source code are unchanged. `git diff --check` passed. The PR remains unmerged.
