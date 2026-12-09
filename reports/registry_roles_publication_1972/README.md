# Explicit registry roles: tested implementation phase for #1972

The new opt-in native publisher accepts an explicitly selected local registry
assertion whose frozen owner uses that identifier as its primary ontology ID.
It also exposes an explicit sibling role which delegates to the unchanged #1969
adapter. The roles are separate and contradictory selections fail. This branch
starts at frozen #1969 commit `077c592b76e9466ecacbb7c73d390f1da0d4179f`.

No index is enrolled. No source, material owner, historical review, canonical
mapping, release hold or graph was modified. These receipts assess implementation;
they do not add a scientific judgment or release disposition.

## Actual material canaries

The first run reopened the original Ardacin generated and held rows and the
genuine native primary/skeptic pair. The second run required that first receipt
to exist, validated its persisted input packet and full proposed row, and required
the same captured producer bytes before proceeding with Ristocetin.

| Material and role | Exact proposed full row | Persisted canary SHA256 | Original scientific input files |
| --- | --- | --- | --- |
| Ardacin B, registry sibling | `9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75` | `3fe062f384f7cff0a4b1e516cfacf4665a49eb7857712c70c17168f2652e7618` | 40 |
| Ristocetin B, primary registry identifier | `ecea10c11e8d6f68b37d028379690f1ae50844c1a080977c4a246abf248ba0e0` | `479ecdbd3d78bd6e8b3c84921d84f253f940d78e755917c416eac94855e6c3f9` | 27 |

Both original KG declarations were reopened at commit
`78a0234605a5315fb2926ec4fdc61b3cda0345e0`, and both original MIM imports at
`64765dc94ef1e18cbae8042ea9209c5678b2b1c4`. Owners remain pinned to
`783620bbf7b891aca8e849891b40f255c98f6e98`. Every declared input of each actual
scientific review was reopened and rehashed. The Ristocetin review pair is from
primary `17a5c40a94e913b9d4ddb65a2c872cf84a50543b` and skeptic
`daf4fe9a4b504160a955af78aa3ed562342c5383`; the full native primary reader is
used without changing those assessments.

Ristocetin original generator position 2775 and held canonical positions
2465/2466 were read from the exact original full TSVs. Its proposed registry row
replaces only five reviewed metadata fields. The old parent is retained as a
separate selection entry, and the complete prior registry selection is saved
inside the admission proof. All original source tokens remain in that history.
Empty scoped suppression sidecars were checked against both original files.

The scoped canaries call the captured publisher's ordinary admission function
after the historical native selector. They do **not** supply a completed
qualified four-owner source endpoint. The normal qualified selector refuses
that absence; the normal public CLI refusal is recorded separately by the
immutable phase verifier. Neither scoped receipt is a publication receipt.

## Reproduction and tests

Use the project's existing Python environment with `PYTHONPATH=src:.`.
Original private evidence stays under `.temp/registry-roles-1972/inputs` and is
not committed. Material-only receipts contain input hashes and original pins.

```sh
python scripts/adhoc/replay_registry_roles_1972.py ardacin \
  --products ../../records/m5-kgm-all-source-vocabulary-20261207 \
  --kg ../kgm-bacdive-reviewed-material-writer-20261209 \
  --output reports/registry_roles_publication_1972/ardacin-canary.json
python scripts/adhoc/replay_registry_roles_1972.py ristocetin \
  --products ../../records/m5-kgm-all-source-vocabulary-20261207 \
  --kg ../kgm-bacdive-reviewed-material-writer-20261209 \
  --prior-canary reports/registry_roles_publication_1972/ardacin-canary.json \
  --output reports/registry_roles_publication_1972/ristocetin-canary.json
python -m pytest tests/test_registry_roles_publication.py \
  tests/test_registry_sssom_publication.py tests/test_primary_mapping_methods.py \
  tests/test_registry_phase_verification.py -q --no-cov
```

The focused suite passed 64 tests. It checks both roles, exact entry preimages,
altered declaration/import/owner/review inputs, missing skeptics, changed
reviewed source, duplicated entries, portable producer capture, unchanged
historical/qualified/sibling captures and native transaction code, and the
original archival receipt and beforeimage guards. The synthetic fixtures grant
no scientific approval. The separate actual-input canaries supply the genuine
review-pair evidence.

The phase verifier binds every captured producer file to an immutable code
commit, rehashes the actual admitted 13-field payload against its captured
proposal, reopens all original inputs, replays both native admissions, and
rejects six mutations of each actual input packet. It also invokes the normal
public CLI and confirms that missing qualified-source digests fail before any
generation stage is created.

The successful immutable implementation pin is
`cd2de221e9731574de59d8f40a6f4319eafcc8a1`. Its successor receipt is
`immutable-phase-verification-successor.json`, SHA256
`1aec1abbc41365f393ece074e01fbc7141079a420c7667e5db024cf3560337d3`.
Both exact admissions reproduced, all 12 actual-input mutations were refused,
and the normal CLI exited 1 before creating a generation stage. The prior
failed helper run is retained for review finding #1978; its correction passed
three additional path regressions. The 64 native/adapter checks and the three
helper checks therefore supply 67 passing focused tests across the two logs.

```sh
python scripts/adhoc/verify_registry_roles_phase_1972.py \
  --commit cd2de221e9731574de59d8f40a6f4319eafcc8a1 \
  --output reports/registry_roles_publication_1972/immutable-phase-verification-successor.json
```

## Remaining qualified publication step

Supply the actual completed qualified full source and current CAS dispositions
once their existing job has produced its verified receipt. Regenerate the
complete native selection, bind the reviewed registry assertions to those
exact full-selection entry preimages, and obtain separate complete publication
assessments covering the selection and all admission inputs. Only then can the
ordinary native prepare/apply/verify workflow proceed under its existing
authorization. No duplicate M5 job was started for this phase.
