# Use the same MIM release code from source qualification through publication

The December source contains 9,980 registered materials. Its original whole-inventory application is the input to the next four material corrections. Preserve the application and its acquisition checkout at their original revisions. Run the new qualification, four-owner correction and qualified SSSOM publication with one immutable operator checkout. Each new receipt records the dependency files it used. The qualified publisher and portable reader reopen those dependencies when checking the result. [Source qualification](EXPANDED_SOURCE_CORRECTION.md) · [Qualified publication](QUALIFIED_SSSOM_PUBLICATION.md) · [Portable release evidence](QUALIFIED_SEMANTIC_RELEASE.md)

Use the maintained Python environment. In the committed operator checkout, inspect the files and runtime selected by the actual correction and publication commands. Save the JSON next to the run evidence and compare it when provisioning another machine.

```sh
PYTHONPATH=src python scripts/adhoc/check_qualified_successor_operator_1871.py inspect
```

On the acquisition machine, check that the combined publisher can reopen the 29 files used to prepare the December source. Supply the original acquisition checkout and the digest recorded for its preparation. This reads and compiles the original aggregator. The JSON receipt identifies both aggregator versions. The full source application has its own completion receipt.

```sh
PYTHONPATH=src python scripts/adhoc/replay_captured_intake_preparation.py \
  --producer-only --target "$PWD" --source "$ORIGINAL_INTAKE_ROOT" \
  --manifest-sha256 a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e
```

For an existing Claw diagnostic, use its original MIM, Claw and KG-Microbe roots and an independently recorded generation-manifest digest. The command verifies the full input inventory, the enrolled primary-method index and the three regenerated files. The receipt identifies the MIM operator independently of the earlier diagnostic's source revisions.

```sh
PYTHONPATH=src python scripts/adhoc/check_qualified_successor_operator_1871.py replay \
  "$MIM_INPUT_ROOT" "$CLAW_INPUT_ROOT" "$KG_INPUT_ROOT" "$GENERATION_MANIFEST" \
  --manifest-sha256 "$GENERATION_MANIFEST_SHA256"
```

For the December operation, start the source qualification with the digest of its **completed** whole-inventory application. Review the four proposed source corrections, preserve their existing holds and produce the corresponding correction receipt. Supply that precise source endpoint and the seven independently reviewed CAS decisions to the qualified publisher. Record the original materials, primary-method index and applicable scientific reviews at the generation target. A replay of an earlier diagnostic establishes the behavior of the operator. Release acceptance depends on the actual current source, generated rows and publication reviews.
