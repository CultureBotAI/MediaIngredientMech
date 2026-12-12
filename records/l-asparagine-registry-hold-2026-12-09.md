# L-asparagine monohydrate: primary registry-row assessment

Keep row 1571 withheld. The exact native full-row proposal is
`3592f9cc7482a42f6ecae5677a3af15e4d5a832981aea1906d6692d5a9714ea7`.
The independently inspected NCIT concept supports the L-monohydrate material
owned by `MIM:0001410`; it does not establish the identity of the separate
`kgmicrobe.compound:l-asparagine_monohydrate` object. No corrected 13-field
registry candidate is warranted from the evidence inspected.

The [native YAML](../reviews/structured/20261209T213549Z-l-asparagine-registry-primary/review.yaml)
and [derived Markdown](../reviews/structured/20261209T213549Z-l-asparagine-registry-primary/review.md)
contain the primary scientific assessment, all 13 field judgments, two open
findings and scoped acceptance checks. This author is the primary investigator;
the review explicitly records `self_review` rather than claiming an independent
second opinion over its own findings.

## Exact sources and retained holds

The native comparison is commit
`a61317dce40759b9964153eaca58290c3f9e73f9`,
`reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json`
(SHA-256 `4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d`).
The original physical generation has 3,543 rows and SHA-256
`a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670`.
The actual selected release archive is
`1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9`;
its ledger retains WITHHOLD for all three owner rows, 1569–1571. The older
similarly named archive was not substituted.

Original row 1571 hash:
`343ca3013b5a3bd866b1db113569e94da93ff9e2deacf2a8205baa3dfcdc23e2`.
The original and native proposed rows are retained as complete 13-column TSVs
in [held-row.tsv](../reports/l_asparagine_registry_1883/held-row.tsv) and
[native-proposal.tsv](../reports/l_asparagine_registry_1883/native-proposal.tsv).

The prospective owner at `783620bbf7b891aca8e849891b40f255c98f6e98` has
SHA-256 `82f9cbcd49b0c111ef6c9dc9a156bdb80e5ea9dc14228e85cf883439e0e3d388`.
The original generation manifest pins those same owner bytes. The older owner
at `865c13d8e6be03144d555babcc4e916ba98eef68` is separately checked: its
CAS primary identity and NARROW_MATCH history are not rewritten.

## Chemical identity and local-handle provenance

The original [NCIT EVS response](https://api-evsrest.nci.nih.gov/api/v1/concept/ncit/C87433),
version 26.11e, has SHA-256
`7befcfcd48cd30dbae385a195da5f3d2b935bf859a7e9a47dbdf407d46a31261`.
Its active concept, CAS 5794-13-8, formula C4H8N2O3.H2O and NCI FULL_SYN
“L-Asparagine Monohydrate” support the exact hydrate form. The molecular
formula equals the owner's C4H10N2O4. The owner preserves stereochemistry in
its InChI; its non-isomeric SMILES alone does not establish L configuration.
Only chemical identity fields are retained in the
[authority projection](../reports/l_asparagine_registry_1883/ncit-material-identity.json).

The shared catalog lists that exact original hash as
`source:ncit:C87433-json`. Catalog `get` failed locally and with network
permission. The pre-existing retained original was reopened and checked;
this record claims no new shared retrieval or publication.

The KG mapping tables at `42436b0c22edc3f5228f453d70ea84aceb00576a`
contain one legacy MIM mapping and three unified material mappings for the
handle. All three unified mappings cite only the reviewed-MIM manifest
`b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703`.
The exact ID is absent from the four complete named local node files examined.
Paths, file hashes, complete-table counts and the matching chemical rows are in
[row-evidence.json](../reports/l_asparagine_registry_1883/row-evidence.json).
Ignored files were included by opening each explicit physical input directly.
This bounded search does not establish nonexistence in other or historical
graphs. The existing hold remains because separate local-object identity has
not been established, not because a new global slug-lookup gate was invented.

The full proposed row also preserves obsolete “broadMatch subject” and
“parent NCIT:C87433” wording. Its inherited 0.99 confidence is not endorsed or
recalibrated; the source and mapping date describe historical MIM provenance,
not a new independent KG validation. The scientific findings are tracked in
[existing issue #1883](https://github.com/CultureBotAI/MediaIngredientMech/issues/1883)
and [new issue #1944](https://github.com/CultureBotAI/MediaIngredientMech/issues/1944).

## Reproduction and validation

Helpers are retained in `scripts/adhoc/`:

- `inspect_l_asparagine_registry_1883.py`: reopens the frozen originals, exact
  owner commits, original authority, release ledger and bounded KG tables.
- `save_l_asparagine_held_review.py`: authors this primary assessment, rechecks
  input hashes and uses native validation and append-only saving.
- `verify_l_asparagine_primary_pair.py`: uses the native pair reader and
  provenance reader, then checks every declared input against a supplied
  committed revision.

The trace command uses `--originals` pointing to
`XMechBay/.local/records/m5-kgm-all-source-vocabulary-20261207/native-three-original`,
`--archive` pointing to the selected tarball under
`mim-nacl-successor-skeptic-20261209/.temp/mediadive-release-inputs`,
`--kg` pointing to `kgm-bacdive-quinic-occurrence-2007`, and `--nodes`
pointing to the local KG-Microbe `data/transformed` directory. `--output`
must be a new directory. Exact absolute paths and hashes are in the trace.
No batch, source replay or KG writer runs in this investigation.

Use the maintained Python 3.13 environment with `PYTHONPATH=src:.`.
The original trace completed successfully. Strict validation of the one owner
found zero errors. Ruff passed after import formatting. Native validation
initially refused missing search-scope and ownership metadata; both were
completed before the first native bundle was saved. No saved bundle was edited.
Native save and YAML/Markdown validation passed. The separate committed-input
verification and historical bundle-check result will be appended after they
finish; the preceding acetone historical check is still running.

Saved pair SHA-256:

- YAML: `b7c27cb8ae5e911eb1cc95a4fbfdd43ba16694a1bc89603b4cb99c03ca5f4d96`
- Markdown: `db6a7000a1f6434f71a6cccbcc81e6fbaf6ac255830476962c9df6aa1aacd7a8`

The changes are evidence and review artifacts only. They make no new source
coordinate claim, source binding, release decision or graph assertion.

## Immutable native pair verification

Scientific commit `d87d2fcac2cb41bb13ac8eee480254cda03d4e67` retains the pair
and all 15 declared inputs. The native pair parser and reader passed; each
input's current and committed bytes matched its declared SHA-256.
[Verification receipt](../reports/l_asparagine_registry_1883/native-verification.json)
SHA-256: `7b73b1e0d430f7b37130137451da18f310d96822faeef55c006a8e89fef96dcd`.
The native provenance result remains `working_tree_attestation` against the
original source base, as authored. The separate 15-input committed-byte check
adds proof without rewriting that original declaration.

The first verification invocation called `assert_current_source` after the
commit and correctly refused the advanced working-tree base. The verification
helper now retains the old source base and compares every local and committed
input directly, then reports the actual native reader result. No scientific
bundle or source input was changed. The required historical all-bundle check
began only after the acetone check had terminated successfully.

## Separate PR review

[Draft PR 1945](https://github.com/CultureBotAI/MediaIngredientMech/pull/1945)
was reviewed read-only at `a0de4f96ea0c539269c6abaa50f3c34750675e1f`.
The actual GitHub file list contains only the 15 new evidence, review and helper
files relative to the pinned comparison branch. The pass checked full-row
scope, the four-input original receipt, six-table search bounds, dependent KG
provenance, NCIT synonym semantics, inherited confidence, unchanged sibling
holds, truthful primary attribution and native verification claims. No further
finding was identified beyond open issues 1883 and 1944. No files or outputs
were edited during that review pass.

## Terminal historical-check result

The existing native check completed with exit code 0: 1,020 valid reviews,
`declared_scopes_only`, including the saved primary pair. Command:
`PYTHONPATH=src:. python scripts/record_review.py check --base a61317dce40759b9964153eaca58290c3f9e73f9`.
The [terminal log](../reports/l_asparagine_registry_1883/historical-check.log)
has SHA-256 `aff6b50c67c43859891de206d6ef687f2ebe9d4c5c0669450f7dd9fcde0de963`.
It contains the known topClass deprecation notice and successful summary.
The identical summary hash to the separate acetone run reflects the same
1,020-review count and log text, not shared execution or a substituted check.
