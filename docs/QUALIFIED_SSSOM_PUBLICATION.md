# Generate SSSOM from the four corrected December owners

Use the completed four-owner source transaction in the physical checkout where it was applied. The source qualification, four-owner correction and resulting endpoint reference are described in [the source profile](EXPANDED_SOURCE_CORRECTION.md). Keep the original physical checkouts for the intake, qualification and correction available for verification.

The opt-in publisher executes the existing stable SSSOM commands with a separate capture of the qualified source producer. Use a committed operator checkout and stage its captured source files in the selected target. Supply current seven-case CAS dispositions bound to the corrected target and the digest of its actual endpoint reference. Use the current native three-local diagnostic proposal for this candidate.

```sh
python -m mediaingredientmech.curate.qualified_publication generate \
    --root "$TARGET" --claw-root "$CLAW" --kg-root "$KGM" --stage "$GENERATION" \
    --curation-successor "$ENDPOINT" --curation-successor-sha256 "$ENDPOINT_SHA" \
    --cas-dispositions "$CAS" --cas-dispositions-sha256 "$CAS_SHA" \
    --registry-retirement-proposal "$PROPOSAL" --registry-retirement-proposal-sha256 "$PROPOSAL_SHA"
```

Use the same module for the ordinary `inspect`, `prepare`, `apply` and `verify` commands of the stable SSSOM publication procedure. The native publisher checks the two earlier CAS withdrawals against their actual archived beforeimages. It verifies the subsequent intake and four changed owners in sequence. Its row selection carries forward the withheld Levorin assertion at December position 1704, including its history if it is removed. A candidate row that would restore a source-rejected identifier as an exact identity or a resolving alias for that owner must also be withheld. Separately reviewed inexact relations retain their own disposition.

Canonical installation requires a separate assessed row selection, independent scientific reviews, technical acceptance and the normal guarded transaction. Public release requires its own review.
