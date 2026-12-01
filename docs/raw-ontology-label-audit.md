# Supplemental raw ontology label audit

`scripts/adhoc/validate_raw_ontology_labels.py` reads a hash-selected SSSOM
candidate and retained KG-Microbe raw ontologies. It writes an exclusive private
evidence directory. It never edits mappings or changes the native B4 gate.

The seven B4 namespaces are CHEBI, FOODON, UBERON, ENVO, BTO, MICRO and PATO.
`--include-ncit` adds NCIT. Every other namespace receives an explicit
`OUTSIDE_SELECTED_ONTOLOGY_SCOPE` row, including CAS/local registry identifiers;
those rows are not reported as validated labels. A missing required raw file
refuses the run. Missing terms are absent only from the selected raw snapshot,
not declared nonexistent everywhere.

```sh
python scripts/adhoc/validate_raw_ontology_labels.py \
  --candidate /work/candidate.sssom.tsv --candidate-sha256 EXPECTED_SHA256 \
  --raw-root /work/kg-microbe/data/raw --output .temp/label-check/canary \
  --row 1 --include-ncit
```

Choose a real ontology row for the canary. Verify its nonempty `summary.json`,
`row-findings.json`, `linkml-result.json` and `artifacts.json`; then omit `--row`
and supply `--expected-inputs .temp/label-check/canary/inputs.json` with a new
output directory. The runner rehashes all inputs before and after each run and
refuses a changed candidate, raw source, import inventory or canary input pin.
Raw acquisition provenance is explicitly unavailable when only local files are
known; recorded hashes and version metadata are not download receipts.

SQLite is opened with URI `mode=ro` and `query_only`. OBO Graph JSON and local
RDF/XML are parsed directly. MICRO's declared imports must all resolve through
an explicit local filename catalog, recursively; missing, ambiguous and
unreferenced modules refuse without a network request. This establishes the
selected local import coverage, not the remote origin of those files.

The strict comparison preserves case, stereochemical notation, punctuation and
charge; it only collapses whitespace. Canonical labels or exact synonyms pass.
Related, broad and narrow synonyms, obsolete/missing IDs, ambiguous labels and
unknown deprecation values remain findings. Label agreement alone does not
establish chemical identity, mapping predicate correctness or scientific release
acceptance.

LinkML-term-validator's schema API is used for compatibility with installed
0.3.0. Its ontology is a projection of raw canonical labels whose entire content
is checked against OAK after loading; no installed environment or shared cache
is changed. LinkML's punctuation-normalized canonical result is retained
separately. Its expected mismatch on a valid exact synonym does not fail the
strict policy, but lookup/operational errors or unexpected mismatches do.
The strict raw check supplies obsolescence validation missing from 0.3.0.
Package versions, helper hash, raw labels/synonym scopes, source versions and
all row findings are retained in the private outputs. Exit 2 means completed
with selected-scope findings; exceptions mean the audit did not complete.

Focused synthetic tests cover source parsing, read-only SQLite, charge and case
preservation, synonym scope, obsolete/missing IDs, import completeness (#1561)
and LinkML failure accounting (#1562).
