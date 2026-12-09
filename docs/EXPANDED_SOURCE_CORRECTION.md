# December four-owner source qualification

The December source contains 9,980 permanent owners. The earlier four-owner correction starts at a 3,368-owner predecessor. Use these commands to qualify the expanded source and request precisely the four reviewed proposals for MIM:0001521, MIM:0003275, MIM:0003279 and MIM:0003288. Run them with the installed MIM environment and `PYTHONPATH` pointing to `src` in a committed operator checkout. Keep the original operator checkout present at its recorded revision. A second matching checkout can replay the qualification. The command reopens and verifies the original code as data and executes the trusted local capture after comparing its module, dependencies and runtime with the recorded source.

## Qualify the starting source

`SOURCE` is the original December acquisition checkout. `HISTORICAL` is the physical checkout named by the original four-owner application. `EXPANSION_SHA` is the digest of the **completed** `reports/native_expanded_intake_20261209/application.json` in `SOURCE`. Its prepared manifest has digest `a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e`. Keep the original application, draft, predecessor and archive checkouts available. The command reopens the native acquisition and its correction ancestor on every run. The source must also contain the byte-identical source-state proof and mapping decision ledger at the paths recorded in this profile.

```sh
python -m mediaingredientmech.curate.expanded_source_qualification inspect --root "$SOURCE" --historical-four-root "$HISTORICAL" --expansion-sha256 "$EXPANSION_SHA"
python -m mediaingredientmech.curate.expanded_source_qualification prepare --root "$SOURCE" --historical-four-root "$HISTORICAL" --expansion-sha256 "$EXPANSION_SHA"
```

`inspect` reports the prepared content, exact review target and required assessment dimensions. `prepare` stores that content in `reports/qualified_four_owner_source_20261209/prepared.json`. An independent technical reviewer can then assess that artifact using the native record-review format. The review must identify the prepared artifact as supporting evidence and bind the original completed and prepared expansion, source-state proof and canonical decision ledger. Use the review bundle's source-relative YAML path as `QUALIFICATION_REVIEW`. The applicable review covers this exact source acquisition and four-owner purpose.

```sh
python -m mediaingredientmech.curate.expanded_source_qualification apply --root "$SOURCE" --historical-four-root "$HISTORICAL" --expansion-sha256 "$EXPANSION_SHA" --acceptance "$QUALIFICATION_REVIEW"
python -m mediaingredientmech.curate.expanded_source_qualification verify --root "$SOURCE" --historical-four-root "$HISTORICAL" --expansion-sha256 "$EXPANSION_SHA" --sha256 "$QUALIFICATION_SHA"
```

`apply` writes only `reports/qualified_four_owner_source_20261209/application.json`. Use the receipt digest it prints as `QUALIFICATION_SHA`. These artifacts authorize selection of the starting source for this four-owner correction. All four owner proposals, source-level holds, mapping dispositions and publication obligations still require their applicable native handling.

## Request the four-owner correction

Use a separate MIM correction checkout, `TARGET`, with the complete qualified starting inventory, aggregate files, ID ledgers, marker, publication states and captured operator files. Construct the [native successor request](CURATION_SUCCESSOR.md) with capability `reviewed-four-owner-correction-after-qualified-intake-v1`. In its `predecessor` object set the following fields.

| Field | Source |
| --- | --- |
| `kind` | `december-four-owner-source-predecessor-v1` |
| `identity` | The exact `source_identity` from the qualification manifest |
| `manifest` and `receipt` | Source-relative paths and byte SHA-256s of the two qualification artifacts |
| `publication_beforeimages` | The four native publication paths from `maintained_file_sha256`, including explicit nulls |
| `historical_reviews` | The full `historical_native_predecessor.historical_reviews` from the qualification manifest |

Set `source_context` to the original source-context reference and stage its exact bytes. Select the original assessed operation for each listed owner using the pinned historical request. Carry forward the original beforeimage, proposal bytes, rejected IDs, rejected labels and complete residual hold value. Levorin has nine native hold strings. Each stock has a nested object containing `concept_holds_verbatim`, `preserved_limits` and `publication_obligation_verbatim`. The inspected correction payloads also include December's canonical obligations. Among the four owners, only Levorin has a canonical row, the withheld `skos:exactMatch` to `mesh:D002174` at row 1704.

```sh
python -m mediaingredientmech.curate.qualified_correction inspect --root "$TARGET" --request "$REQUEST"
python -m mediaingredientmech.curate.qualified_correction prepare --root "$TARGET" --request "$ASSESSED_REQUEST" --stage "$STAGE"
python -m mediaingredientmech.curate.qualified_correction apply --root "$TARGET" --stage "$STAGE" --acceptance "$ACCEPTANCE" --receipt "$RECEIPT"
python -m mediaingredientmech.curate.qualified_correction apply --root "$TARGET" --stage "$STAGE" --acceptance "$ACCEPTANCE" --receipt "$RECEIPT" --apply
python -m mediaingredientmech.curate.qualified_correction verify --root "$TARGET" --stage "$STAGE" --receipt "$RECEIPT/application.json"
```

`inspect` produces the new context and owner payloads. Obtain current primary and skeptical scientific reviews for all four targets, then use the assessed request for `prepare`. The native technical acceptance binds the resulting stage. The first `apply` checks readiness. Use `--apply` for the authorized source transaction. `verify` reopens the original physical source, technical and scientific reviews and completed transaction. Canonical generation and release have their own admission procedures.

## Handoff to SSSOM generation

When the prospective correction uses a different stable publisher, its ordinary predecessor reader can reopen the recorded `e16099f31eeea8d902698e677a66a8ace5deb7ff` qualification. Keep the actual original operator checkout, source acquisition and earlier source checkouts at the paths recorded by the original qualification. The reader first requires a complete source receipt referencing the selected prepared manifest. It authenticates the recorded runtime, Git identity, the 46-file original publisher roster and four additional original compiler files. It then reconstructs the qualification through the original private compiler with its source-acquisition and ancestor guards. The prospective correction continues through its own native reviewed operations, preparation and application. Scientific and technical review requirements continue to apply independently.

For a code-only control, run `scripts/adhoc/check_original_qualification_operator.py --write-native-reference PATH` with the original operator's `src` on `PYTHONPATH`. Use the prospective operator's `src` with `--reopen PATH` to verify that its runtime can reopen the same original compiler. The resulting portable receipt records code verification. Source qualification additionally requires its original native prepared manifest, independent technical assessment and completed application.

The M1 control used the prospective publisher at `2e0c8b13925d13493339e279b28281df7a8e2b6f` and the correction adapter at `3a4c78ace5f663fa2a265808590b6aa334802e7c`. Their clean Git composition has tree `effe8e2d2918c22f7af7223ada98b14af3b40b8c`. The semantic acquisition reader reopened all 50 relocated compiler members for the historical publisher and retained the 47-member shape for the same-program control. The original qualification guard independently refused substitution of the prospective publisher. [M1 operator and portable-reader receipt](../reports/successor_sssom_20261208/primary-grounding-intake/e160-qualification-operator-replay.json)

The completed correction endpoint reference has `schema_version: 1`, `capability: reviewed-four-owner-correction-after-qualified-intake-v1`, the exact `root` and relative `stage`, a `manifest` reference to `STAGE/manifest.json`, a `receipt` reference to `RECEIPT/application.json`, and the stage manifest's exact `producer` object. Both file references carry their exact byte digests.

The existing `stable_sssom_publication._successor` can open the original intake for candidate generation or a legacy correction through its captured `curation_successor.Endpoint`. The four-owner correction needs an explicit release-side selection of this versioned producer's `Endpoint` before it can enter ordinary SSSOM generation. Passing the source qualification receipt, changing a capability label, or copying either receipt into the legacy workflow cannot perform that replay. Canonical publication additionally requires its own applicable review and transaction.
