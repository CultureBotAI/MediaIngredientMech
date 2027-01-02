# Review of the 6,606 new candidate assertions

The December 8 candidate has 6,606 new exact material mappings. All 6,606
original rows report lexical matching. The intake procedures used source
identifiers together with chemical structure, form, or a whole-class
definition. The shared encoder filled in the method and confidence from the
exact-match grade. The original-payload decisions in `new_rows.tsv` withhold
those rows.

The corrected assertions use `semapv:CompositeMatching` and omit optional
confidence. The evidence supports the exact identities and records which
approaches were combined. It contains no independent row-level estimate of
0.99. Kinetin also names PubChem in its sources, comment and validation method,
matching the native DSMZ-to-PubChem-to-ChEBI review. All other source, label,
date, predicate, comment and validation-method cells retain their original
values. [SSSOM mapping justifications](https://mapping-commons.github.io/sssom/1.0/mapping-justifications/)
and [the SEMAPV matching vocabulary](https://mapping-commons.github.io/semantic-mapping-vocabulary/)
define the process terms.

| Evidence reviewed | Supported corrected rows | Withheld original rows |
|---|---:|---:|
| Rhea source identifier, formula, charge and structure key | 5,375 | 5,375 |
| Rhea declared molecular form and original InChI | 539 | 539 |
| Rhea whole chemical class and ChEBI definition | 618 | 618 |
| BacDive assay catalog or original material vocabulary | 72 | 72 |
| Madin material identifier and ChEBI form | 1 | 1 |
| DSMZ MediaDive PubChem identifier and full ChEBI/PubChem InChI | 1 | 1 |

Each entry in `corrected_new_rows.tsv` binds both full assertion hashes,
the canonical subject and object, the native owner path and bytes, the
original evidence record, and the reason. The algorithm checks the active
registry entry, unique exact target in the complete canonical source, source
and reviewer attribution, native timestamp, and evidence for the supplied
form or class. The decisions address material identity. Empirical assay
results, clinical roles, organism growth and production graph bindings would
each need their own evidence.

The comparison uses public-native revision
`1aadd0e69040c2a331b8e1e6c009fcdd921b36c0` and the released version
`865c13d8e6be03144d555babcc4e916ba98eef68`. Reproduce the evidence and the
canonical trial from a checkout containing both. Set `KGM_TRANSFORMS`
to the KG-Microbe `data/transformed/ontologies` directory used for the build.

```sh
python scripts/adhoc/review_successor_new_rows.py --kgm-transforms "$KGM_TRANSFORMS" --output .temp/new-row-canary --only MIM:0003444
python scripts/adhoc/review_successor_new_rows.py --kgm-transforms "$KGM_TRANSFORMS" --output .temp/new-row-review
```

The canary is benzyl acetate, MIM:0003444 / CHEBI:52051, at position 3089.
The two decisions bind different payloads at the same position and the same
owner. The trial leaves the first 3,014 December data rows byte-identical.
Its complete SHA-256 is
`915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e`.
The KG-Microbe check uses the native term and label validator and the exact
`chebi_nodes.tsv` transform with SHA-256
`c161f8aea7ffeb1a2557f24100b3b3b67bfd62196d484b33c675921154c8b152`.
The row counts, term check and file hashes are in `new_row_validation.json`.
The output is a candidate mapping table for the successor package and paired
QC. The original registry and original review remain reproducible from the
two pinned commits.

The corrected native intake writers reproduced all 6,606 proposed assertion
rows. Each writer receives provenance for the actual procedure and leaves an
unscored confidence blank. The data file passes SSSOM JSON Schema validation.
The native whole-canonical invariant scan returned 81 findings on both input
and corrected bytes. The two reject files were identical. In the reviewed
release selection all 81 findings belong to withheld rows (one B1, two D,
75 E and three K).

## Compatibility of the supported selection with KG-Microbe

Of the 8,312 supported rows, 7,951 match the accession and a preferred name
or synonym in the local KG-Microbe transform or ontology stub. This includes
all 34 BTO and MICRO rows. KG-Microbe selects the stub identifiers from graph
references and populates their labels from ontology sources. These checks
assess the vocabulary available to the consumer. Another 360 supported rows
use CAS or KG-Microbe's own identifiers outside the ontology term check.

One additional supported MeSH row at source position 1202 uses an alternate
term missing from its KG-Microbe stub. The NLM record C016600 assigns
“ferrous citrate” (T096719) and “monoferrous acid citrate” (T096720) to the
same preferred concept, M0066717. The former is its preferred term. MIM's
object label is a valid entry term. Four absent NCIT targets and one absent
MeSH target occur in the withheld product.
[NLM MeSH record C016600](https://meshb.nlm.nih.gov/record/ui?ui=C016600)

`successor-term-qc.json` contains the exact reviewed source and selection
hashes, per-prefix stub and transform hashes, counts, and exception positions.
The checker pins the reviewed canonical table, ordinary selection, eight KG-Microbe
input files and complete native reject table. It requires every native reject
to match exactly one source fingerprint, with no duplicate findings and all
81 findings accounted for. The labels and reported input hashes come from the
same captured file bytes.
Regenerate it from the review branch with the following commands. The first
command reports the 81 canonical findings and writes their TSV.

```sh
python scripts/validate_sssom_invariants.py mappings/ingredient_mappings.sssom.tsv --reject-tsv .temp/new-row-review/native-rejects.tsv
python scripts/adhoc/check_successor_kgm_terms.py --source mappings/ingredient_mappings.sssom.tsv --review reports/successor_sssom_20261208/mapping-review.json --rejects .temp/new-row-review/native-rejects.tsv --transforms "$KGM_TRANSFORMS" --output .temp/new-row-review/successor-term-qc.json
```
