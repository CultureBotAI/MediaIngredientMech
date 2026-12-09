# Reviewed comments in the qualified December publisher

The M1 replay used operator `2e0c8b13925d13493339e279b28281df7a8e2b6f`, Python 3.13.12 and the historical generation of 3,543 rows. The physical December archive supplied all 9,620 earlier canonical decisions. Its SHA-256 is `1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`. The source and publication programs captured 50 and 53 files. The two programs share their original source files. [M1 capture](m1-operator.json)

Ardacin B was the first case. The subsequent replay selected its comment and two comments for L-asparagine monohydrate at original canonical positions 429, 1570 and 1571. Across 26 entries for the selected materials, the prospective publisher reproduced all three complete row corrections from #1887, including the prior rows and their source tokens. All three existing decisions remain WITHHOLD. The source qualification and full corrected December generation have separate application and review requirements. [Canary](ardacin-canary.json) · [Three-row replay](three-comments.json)

Use the pinned native generation directory, the December SSSOM archive and a checkout with the selected commit and its historical input commits. Run the canary first. The diagnostic creates a private checkout under the output directory for the native program and removes it when the read finishes.

```sh
operator=2e0c8b13925d13493339e279b28281df7a8e2b6f
PYTHONPATH=src python scripts/adhoc/diagnose_newly_held_publication_selection.py \
  "$PRODUCTS" "$REVIEWED_SSSOM_ARCHIVE" canary.json --only-position 429 --comment-operator "$operator"
cmp canary.json reports/successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json
PYTHONPATH=src python scripts/adhoc/diagnose_newly_held_publication_selection.py \
  "$PRODUCTS" "$REVIEWED_SSSOM_ARCHIVE" three.json --comment-operator "$operator"
cmp three.json reports/successor_sssom_20261208/qualified-reviewed-comments/three-comments.json
```
