# Inspect the two historical redirects after the December four-owner correction

Issue [#1587](https://github.com/CultureBotAI/MediaIngredientMech/issues/1587) identifies two rejected records with surviving reciprocal merge events. The inspection selects these exact source and target records.

| Rejected source | Live target | Historical identifier |
| --- | --- | --- |
| MIM:0001818 | MIM:0002307 | CHEBI:66870 |
| MIM:0001897 | MIM:0001884 | CHEBI:53437 |

The inspected change adds an absent `representative` and one attributed history event to each rejected record. Each retains its status, path, permanent ID and all other properties. The payload includes the prior source-specific and property holds documented in the [original scientific review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1587#issuecomment-7279013127), the authenticated four-owner canonical obligations and a digest of the current source closure.

Each review row also names its proposed YAML by relative path and SHA-256. The inspector obtains these from the frozen input used by the native parser, so a change in serialization or filename changes the review target. The per-operation `inherited_holds` and `residual_holds` must both equal the latest authenticated earlier operation's complete structured hold list, including order and metadata. When the native chain reaches adoption without an operation for that owner, both fields must be empty lists. The separate source-specific and property holds continue to appear in the row.

## Verify the two operators

Run the module from a trusted checkout containing this adapter. It uses the installed [original December source reader](https://github.com/CultureBotAI/MediaIngredientMech/blob/a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2/src/mediaingredientmech/curate/qualified_publication_producer.py) in its own execution context. Historical acquisition and Claw inputs stay under that reader's native guards. The target supplies the [#1592 restoration inspector](https://github.com/CultureBotAI/MediaIngredientMech/blob/5395aec07b81fa5777773bb07eb8cc26b3c08822/src/mediaingredientmech/curate/curation_successor.py). The adapter verifies every executable restoration input against its original Git blob before executing it.

The adapter checkout needs both pinned Git commits. A single-branch clone can retrieve the restoration commit explicitly.

```bash
git fetch origin 5395aec07b81fa5777773bb07eb8cc26b3c08822
python -B -m mediaingredientmech.curate.post_four_redirect_reader check-operators \
  --restoration-root "$RESTORATION_CHECKOUT"
```

A clean restoration checkout suffices for this preflight. The output identifies the 53 source-provider files and 28 restoration-provider files. It also records that the endpoint has yet to be reopened and that the command added no scientific approval.

### Select the prospective correction producer

For a correction originally produced at `18177bf08a69784be9f5f575c5c91da8c5968d8b`, select the trusted checkout for that exact program and the CPython 3.13.2 environment recorded in [the #2081 capture](https://github.com/CultureBotAI/MediaIngredientMech/blob/eb1570bd80139b3902b453c34dfddc2683bded50/reports/successor_sssom_20261208/prospective-correction-validator-2072/native-capture.json). Keep the adapter, prospective program, restoration target and completed source in separate checkouts. The adapter needs the #1592 revision above and the evidence commit `eb1570bd80139b3902b453c34dfddc2683bded50` in its Git object store.

```bash
git -C "$ADAPTER" fetch origin eb1570bd80139b3902b453c34dfddc2683bded50
PYTHONPATH="$PROSPECTIVE/src" "$PYTHON" -B \
  "$ADAPTER/src/mediaingredientmech/curate/post_four_redirect_reader.py" check-operators \
  --prospective-operator "$PROSPECTIVE" --restoration-root "$RESTORATION_CHECKOUT"
```

The preflight verifies the original 50 correction and 53 publication files, runtime and the unchanged 28 restoration files. It reports both physical checkout identities. Once the real four-owner transaction has completed, use the same interpreter, adapter and `--prospective-operator` selection with `inspect --root "$RESTORATION_TARGET" --request "$UNSIGNED_REQUEST"`. The native source verifier then authenticates the endpoint; the adapter checks its original producer and pre-application target revisions before emitting the two review payloads.

To repeat the two-record fixture, set `MIM_1587_RESTORATION_ROOT` to that same checkout and run `pytest tests/test_post_four_redirect_reader.py` in the adapter environment. This exercises the original restoration validator on the two rejected records, their reciprocal targets, and the native registry. The test's proposed curation events exist only in memory. A separate fixture reads the original predecessor class from `1118cc679d1f5ccb292f2fa1a91e24c58f70ad01`, an ancestor of #1592. That historical adoption exposes the authenticated reference kind and predates the later successor flag.

## Inspect a real completed source

1. Retain the actual [four-owner correction](https://github.com/CultureBotAI/MediaIngredientMech/pull/1940), its completed source endpoint reference, manifest, application receipt, input roots and native Claw checkout. The endpoint reference must sit underneath that source checkout so the original publication reader can verify its relative path and digest.
2. Select a distinct restoration target descended from the completed source's Git revision. It needs all 9,980 exact postimage owners, the original aggregate/ledger files, lineage marker, and all four publication beforeimages or absences. It also needs all 28 matching restoration-provider files. The adapter checkout, target and source stay separate. The inspector checks content equality and identity through the native interfaces.
3. Prepare a normal unsigned #1592 request on the target. Select capability `inspect-historical-redirects-after-qualified-four-v1` and exactly the two operations above. The `predecessor` object has five fields. `kind` must be `completed-qualified-four-for-historical-redirects-v1`. `identity` identifies the original completed checkout. `endpoint` selects the physical source reference by relative `path` and `sha256`. `historical_reviews` and `publication_beforeimages` must match the original replay. The request's `claw_root` must identify the same acquisition as the completed source. Both operations must cite #1587. Populate the registered native restoration proof, event digests and evidence before running the inspector.

```bash
python -B -m mediaingredientmech.curate.post_four_redirect_reader inspect \
  --root "$RESTORATION_TARGET" --request "$UNSIGNED_REQUEST"
```

The adapter starts each inspection in a fresh namespace from its committed bytes and binds their SHA-256 and revision into the payloads. The original publication reader reopens the completed correction and checks the whole after-inventory, four installed corrections, seven protected CAS owners and the intake's native ancestry. The restoration reader compares both rejected records and their live targets to their earlier source bytes. The original restoration inspector verifies the current target registry, unique live representatives, reciprocal events, history, holds and proposed deltas. Standard output holds `context`, the two `payloads`, digest-bound `targets` and `scientific_approval_added: false`.

The operator and two-record fixtures can run on M1. A live inspection still requires the actual completed M5 endpoint and a qualified restoration target. Each resulting payload needs a primary and an independent scientific review on those exact bytes. Preparation and application of any eventual correction require separate native writer qualification. The four-owner correction keeps its own original scope and receipts.
