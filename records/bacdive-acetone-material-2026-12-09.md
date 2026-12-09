# BacDive acetone: bounded material review

The ten listed original acetone fields identify the same chemical material as
permanent `MIM:0000256`. The existing native writer preserved `CHEBI:15347` on
all ten scoped field replays. The source proposal remains withheld: the
inventory namespace has no selected authority declaration, and the ordinary
material-coordinate observer currently enrolls quinic acid only.

The [native YAML](../reviews/structured/20261209T211250Z-bacdive-acetone-material/review.yaml)
and [rendered Markdown](../reviews/structured/20261209T211250Z-bacdive-acetone-material/review.md)
record `pass_with_limitations`, scientific review, material identity SUPPORT,
and source-binding WITHHOLD. These are one-owner observations, not a native
whole-source identity vote. No accepted binding or finalized graph occurrence
was created.

## Exact evidence

- Inventory key: `bacdive.material-label:acetone`; one selected key from the
  frozen 131 proposals. The original spelling key is not a provider accession.
- Original provider SHA-256:
  `57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2`.
- Catalogue SHA-256:
  `bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205`;
  zero-based row 501 names acetone and chemical ID 15347.
- Proposal manifest revision:
  `3c3eda8773483e50b539e39e3e1caf3246442006`.
- Historical owner revision:
  `865c13d8e6be03144d555babcc4e916ba98eef68`; owner SHA-256
  `2b1bd94edb8712b6806f73d38f5796288fd2d906673f81f2d6ee0d2e16f725d1`.
- Prospective owner revision:
  `783620bbf7b891aca8e849891b40f255c98f6e98`; owner SHA-256
  `33f976bf04cb3d8901583674615dc46392f4ec866f224aafaea3140b0065d973`.
  Only inventory categories and appended curation history differ. The owner's
  CAS 67-64-1, C3H6O, InChI and `CC(C)=O` structure remain unchanged.
- Existing supported exact assertion: December position 289, row SHA-256
  `368d2b874b32550551f0bc77c7a8dba95011d61288a44288f53b489c75e3f024`.
  Its existing disposition is preserved; this review does not grant a new
  external mapping approval.

## Canary and scope

The [canary](../reports/bacdive_acetone_material_20261209/canary.json)
reopened one original material field, passed that unchanged dictionary to the
ordinary writer, parsed the serialized TSV endpoint, and persisted the receipt.
Its coordinate hash is
`fd2b5da2306d21ff065cdbd8fa7d47453a01f2a699fb97255100ce4e4ea01303`.
The receipt was reopened before the same helper, runtime, inputs and native code
processed the [ten-field cohort](../reports/bacdive_acetone_material_20261209/cohort.json).
All ten matched both literal acetone and its original chemical ID. There were
no label-only or ID-only matches within the typed source field class.

The source enumeration examined 99,392 original records and 881,958 typed
dictionary items, retaining only opaque parent/item hashes, original field
paths and chemical endpoints for the selected material. No organism, outcome,
condition, preparation or graph association is in the new evidence artifacts.
Graph rows used a neutral subject and existed only in memory.

The replay used KG source
`42436b0c22edc3f5228f453d70ea84aceb00576a`, verified local import paths and
committed source bytes, and the existing Python 3.11.5 runtime. The exact routing
template SHA-256 was
`8ef8929f3f8d3ed61ba41f062548a3d4d2e058932c522b7ddb3a01d1e06cef63`.
This is focused single-field transport evidence before deduplication; it does
not establish whole-transform or final-archive coordinate coverage.

## Remaining authority and producer limits

[KG issue 2002](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2002)
already records the unresolved authority and stable URI base for
`bacdive.material-label`. The exact selected prefix map and custom registry
were reopened directly. Neither declares that prefix. No namespace was guessed.

[KG issue 2007](https://github.com/Knowledge-Graph-Hub/kg-microbe/issues/2007)
already records original-coordinate transport through finalization. The selected
native observer is explicitly fixed to `(-)-quinic acid` and `CHEBI:17521`.
The ten acetone writer calls therefore yielded zero native material-coordinate
events. The [capability receipt](../reports/bacdive_acetone_material_20261209/source-capabilities.json)
records the exact code/declaration hashes. These existing issues are retained;
no duplicate blocker issue or speculative binding was created.

## Validation and reproduction

The strict owner validator passed one file with zero errors. Both helper scripts
passed Ruff. Native review validation and saving passed. The required historical
bundle check is running separately; its result must be recorded after it ends.
The earlier NaCl historical check ended before this one began.

Use the frozen inventory directory, the exact KG checkout, the selected routing
template, and the same existing KG runtime. The replay does not download sources
or modify the KG checkout. Outputs must be new paths; the cohort requires its
verified canary receipt. Helpers are retained in `scripts/adhoc/`.

```sh
"$KG_PY" scripts/adhoc/review_bacdive_acetone_source.py canary \
  --inventory "$INVENTORY" --kg "$KG_ROOT" --routing "$ROUTING" \
  --output .temp/bacdive-acetone/reproduced-canary.json
"$KG_PY" scripts/adhoc/review_bacdive_acetone_source.py cohort \
  --inventory "$INVENTORY" --kg "$KG_ROOT" --routing "$ROUTING" \
  --canary .temp/bacdive-acetone/reproduced-canary.json \
  --output .temp/bacdive-acetone/reproduced-cohort.json
```

Access timestamps are observations, so new receipt file hashes can differ.
The selected fields, identities, input hashes, runtime and code pins must agree.
The review records the local source receipt paths rather than embedding the
complete provider dataset. Historical owner revisions are not advanced to the
prospective target revision.

## Separate PR review

The read-only adversarial pass over draft PR 1941 found one minor workflow
issue: the replay helper validates its supplied canary receipt after the cohort
writer calls. [Issue 1942](https://github.com/CultureBotAI/MediaIngredientMech/issues/1942)
records the exact ordering and acceptance check for a future helper revision.
The recorded run explicitly reopened and verified the canary before launching
the cohort, so this does not change the saved material evidence. The finding is
left open as follow-up; the helper and native pair captured in this observation
remain immutable. No additional material-identity finding was identified.

## Terminal historical-check result

The already-running check subsequently finished with exit code 0: 1,020 valid
reviews, `declared_scopes_only`, including this saved pair. Command:
`PYTHONPATH=src:. python scripts/record_review.py check --base 783620bbf7b891aca8e849891b40f255c98f6e98`.
The [retained terminal log](../reports/bacdive_acetone_material_20261209/historical-check.log)
has SHA-256 `aff6b50c67c43859891de206d6ef687f2ebe9d4c5c0669450f7dd9fcde0de963`.
It contains only the existing topClass deprecation notice and successful
summary. No rerun was launched. This is native artifact/provenance validation,
not expansion of the scientific scope or admission of a source binding.
