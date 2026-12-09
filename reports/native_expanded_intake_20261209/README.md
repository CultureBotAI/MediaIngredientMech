# December source inventory for candidate generation

The [guarded M5 preparation](prepared-guarded.json) selects 9,980 native owner files at `783620bbf7b891aca8e849891b40f255c98f6e98`. Its complete owner inventory digest is `ed8e04991f92a133f3008eca134918be44e6f40bb25fbb0809aa43740fc7c73b`. Seventeen [original source-only intake applications](original-applications.json) contributed 6,774 changed owner postimages. Each application matched its original authorized dry run and all declared outputs at the original Git revision. The eighteenth change concerns the catalog scope of one component. Its [present-day application](../prospective_component_scope_20261209/application-v2.json) preserves the missing historical assessed-edit receipt and the original withheld external assertion. The [source history](../successor_owner_intake_continuity_20261209/verified-intake-transition.json) retains every intermediate owner inventory, registry checks, both native aggregates, the prior publication path states and seven protected CAS owners.

M5 completed the original source application on December 9, 2026. Its native process exited successfully, and the SHA-256 it printed matches the [966-byte application receipt](application.json), `8b7dcbfc989614fba8193dfe583325f343bee16fd0e24a2de5327096e62a9435`. The [independent technical review](../../reviews/structured/20261209T120635Z-whole-source-inventory-technical/review.yaml) accepted the exact preparation `a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e`. The receipt authorizes the 9,980-owner inventory as a generation input. It records zero source-binding edges, zero maintained-file writes and no release approval.

Use the original M5 acquisition, the original immutable twelve-owner source checkout and the 34 original intake receipt files under their preserved names. All three command arguments below must use their canonical absolute paths. The `prepare` command verifies the genuine source inputs and writes an immutable preparation. The original-run selector can be reproduced with `scripts/adhoc/prepare_original_intake_applications.py`, first with `--canary`, then on all operations. The source directory contains the evidence identified by the exact hashes in the preparation. The original recipes and provider data remain in the acquisition.

```bash
python -m mediaingredientmech.curate.intake_source_expansion prepare \
  --root "$SOURCE" --originals "$RECEIPTS" --archive "$PREDECESSOR"
python -m mediaingredientmech.curate.intake_source_expansion apply \
  --root "$SOURCE" --originals "$RECEIPTS" --archive "$PREDECESSOR" \
  --acceptance "$INDEPENDENT_TECHNICAL_REVIEW"
python -m mediaingredientmech.curate.intake_source_expansion verify \
  --root "$SOURCE" --originals "$RECEIPTS" --archive "$PREDECESSOR" \
  --sha256 "$APPLICATION_SHA256"
```

The `apply` operation requires independent acceptance of this exact prepared manifest and strict reconstruction of the genuine archived source endpoint through its original producer. The completed receipt has the fixed path `reports/native_expanded_intake_20261209/application.json`. For ordinary SSSOM generation, provide the exact application and prepared manifest at those same relative paths in the integrated generation checkout. Use the normal `stable_sssom_publication generate` entry point with `--curation-successor` and `--curation-successor-sha256`. The loader reopens the original source operation, checks the complete target inventory against its own Git commit and verifies identical maintained files and required absences. A generation-only source decision leaves source binding, chemical mapping approval and canonical publication to their own processes.
