# Source continuity for the December MIM candidate

The last completed source-correction application selected by the December marker covers 3,368 owners. The candidate has 9,980. The original native M5 manifest matches **all 3,368 predecessor Git files** by path and SHA-256. Both rejected CAS tokens match the original assessed operations and their corrected owner postimages. The five other CAS owners retain their original bytes throughout the audited sequence. [Per-commit evidence](intake-steps.json) · [Source transition tracker](https://github.com/CultureBotAI/MediaIngredientMech/issues/1734)

Eighteen first-parent commits added 6,612 owners and modified owners 163 times. The final comparison with the predecessor finds 142 modified incumbent paths and zero removed paths. For each of the 16 registry appends, the new IDs match the newly created owner files exactly, and an original native artifact contains the resulting registry's SHA-256. Both aggregate files changed across the sequence. The lifecycle and source marker retain their predecessor bytes.

The 29 indexed applications and readbacks match 6,774 of the 6,775 changed owner postimages by permanent ID, native path and SHA-256. A match can come from a later cohort readback. It establishes that the artifact observed those exact owner bytes. Native transaction authentication, the scientific authority of intervening changes and the complete unchanged complement still require source-transition verification.

The remaining historical postimage belongs to the cyclopentanol component on MIM:0000794. Commit `104eccc15` changed `reference_scope` from `EXTERNAL_TERM` to `MIM_CATALOG` after the standalone MIM:0003370 record registered CHEBI:16133. The recorded rationale identifies that field. A new native review at `783620bbf` independently reconstructs the one-field change, checks both individual records against their aggregate entries, and verifies current catalog partonomy. M5 checked 9,980 records, 413 decompositions and 2,341 components with zero violations. The historical application-receipt gap is still recorded in the audit. [Current field review](../../reviews/structured/20261209T050419Z-cyclopentanol-catalog-component/review.md) · [Original component issue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1649)

## Reproduction

Run the auditor in a MIM clone containing `1118cc679d1f5ccb292f2fa1a91e24c58f70ad01` and `783620bbf7b891aca8e849891b40f255c98f6e98`. Supply the original recorded M5 source checkout and the five additional readbacks at the relative paths listed in the [auditor](../../scripts/adhoc/audit_successor_owner_intake_continuity.py). The report's `evidence_file_sha256` table pins every selected file. The original M5 source checkout retains the completed application and immutable producer evidence. Historical material obtained through a separately stored receipt is compared by digest.

```bash
python scripts/adhoc/audit_successor_owner_intake_continuity.py \
  --archive "$MIM_COMPLETED_SOURCE" --native-readbacks "$MIM_INTAKE_READBACKS" \
  --commit 1aadd0e69 --output .temp/intake-continuity-canary.json
python scripts/adhoc/audit_successor_owner_intake_continuity.py \
  --archive "$MIM_COMPLETED_SOURCE" --native-readbacks "$MIM_INTAKE_READBACKS" \
  --output .temp/intake-continuity-full.json
```

The source transition still needs a native endpoint capable of authenticating the intake applications, checking all postimages and the unchanged owners, and replaying both aggregates, ledgers, mapping beforeimages and protected source marker as one consecutive chain. The current single-field assessment supplies present-day evidence for MIM:0000794. The historical application remains a separate obligation. [CAS diagnostic tracker](https://github.com/CultureBotAI/MediaIngredientMech/issues/1726)

## Verified intake evidence

The [native verification receipt](verified-intake-transition.json) binds the eighteen source commits to their complete owner inventories, native aggregate projections and append-only registries. At the final acquisition the verifier used the native inventory reader on all 9,980 physical owner files, checked each file against its Git blob, and rechecked the maintained inputs. It retained thirteen distinct states of the four protected publication paths across the first-parent history, including absent files. The registry receipt coverage is 16/16. Historical owner postimage coverage is 6,774/6,775. The receipt names the individual missing owner, revision and digest. [Coverage finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1738)

For the original two CAS withdrawals the verifier ran the native publication predicate against the archived owner beforeimages, recorded rejection operations and corresponding after-inventory. It verified the five held owners against the same original source step. The original endpoint uses the twelve-owner application’s own absolute source root. At the current candidate, the native publisher rejects that archival reference with `Curation successor: invalid/foreign successor endpoint`.

The native producer still needs a completed intake-expansion endpoint selected at the current source root. Its source transaction must authenticate the acquisition and every intermediate operation, including the missing historical MIM:0000794 owner-postimage receipt or a separately authorized prospective procedure for that change. The current scoped field review enters the receipt as current evidence, and its historical-application slot remains empty. [Native endpoint tracker](https://github.com/CultureBotAI/MediaIngredientMech/issues/1734)

Run the [bounded verifier](../../scripts/adhoc/verify_successor_intake_transition.py) from a checkout with its implementation and the original eighteen-step report. Supply the live detached acquisition at `783620bbf7b891aca8e849891b40f255c98f6e98`, with the frozen current cyclopentanol review at its recorded repository path. The archive and five early-cohort inputs are those used for the first audit above.

```bash
python scripts/adhoc/verify_successor_intake_transition.py --canary \
  --root "$MIM_ACQUISITION" --archive "$MIM_COMPLETED_SOURCE" \
  --native-readbacks "$MIM_INTAKE_READBACKS" --output .temp/intake-transition-canary.json
python scripts/adhoc/verify_successor_intake_transition.py --require-generation \
  --root "$MIM_ACQUISITION" --archive "$MIM_COMPLETED_SOURCE" \
  --native-readbacks "$MIM_INTAKE_READBACKS" --output .temp/intake-transition-full.json
```

The M5 canary covered one newly registered owner and its registry append. The complete run wrote and read back the receipt with SHA-256 `b414b26d084da1cf9894232ff4d773e65a4f4050653dfd30dd9b59ab5a91bf7b`. With `--require-generation` it exited 2 after recording the outstanding native endpoint requirement. Omitting that flag selects evidence inspection.
