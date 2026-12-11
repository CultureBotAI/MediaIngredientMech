# December membership identifier coverage

Run `just check-membership-identifiers --canary` and then `just check-membership-identifiers` to validate the revised unified table and its published material identifiers against the active MIM catalog. The canary checks one actual hydrate label and permanent ID. The full check also verifies the other two spellings, the two owner vetoes and the 9,980-record inventory. For the historical profile, pass `--root` with a checkout of release candidate `55f29309e`. [Unified lookup correction](https://github.com/CultureBotAI/MediaIngredientMech/pull/2030) · [Combined candidate](https://github.com/CultureBotAI/MediaIngredientMech/pull/2033).

The four aggregate receipt files under `reports/culturemech_membership_2029` come byte-for-byte from commit `8e3588303c05a75d614a8c4c10a6cdb50d7c85ac`. Their native readback verified the difference between the predecessor and the corrected product in memory. The existing predecessor table and the recorded complete-product SHA256 were available for this check. The native run retained its aggregate receipt. [Native readback evidence](https://github.com/CultureBotAI/MediaIngredientMech/tree/8e3588303c05a75d614a8c4c10a6cdb50d7c85ac/reports/culturemech_membership_2029).

The [withdrawal fingerprint reader](../../scripts/adhoc/derive_material_withdrawal_fingerprints.py) authenticates the original seven reviewed decisions and derives [seven opaque line fingerprints and their grouped material counts](withdrawal-fingerprints.json). The ordinary coverage check reads the predecessor, verifies its SHA256, and feeds the surviving bytes directly to a hash. It requires an exact match to the native corrected product SHA256 and byte length. It groups those verified bytes by material ID and compares their sorted ID, membership-count and occurrence-count digest with the independently computed material-level withdrawals. This detects a count moving between two surviving IDs with equal grand totals. The report records both material digests. Each published identifier also requires a non-rejected owner with an active permanent ID. The earlier five source-group decisions and six external mapping holds retain their original receipt. [Native correction method](https://github.com/CultureBotAI/MediaIngredientMech/blob/2c9d93869bfe6de6364d2154f189d0f5ac330549/scripts/adhoc/rehearse_jcm1503_membership.py#L115).

All 948 published material identifiers have an active registered owner. The native readback reported 56 additional unknown identifiers. Its complete source projection covers 209,330 base positions. The two revised hydrate owners are `MIM:0001827` and `MIM:0002928`. The checked-in results are the [one-material canary](canary.json) and [full material-coverage report](full.json).

This check produces identifier coverage and aggregate counts. The frozen recipe-membership builder continues to authenticate its own occurrence input separately. Its ordinary generation on the revised lookup still requires separate source admission. [Tracked integration boundary](https://github.com/CultureBotAI/MediaIngredientMech/issues/2034).

## Verify the archived withdrawal decisions

The historical source commit for the optional fingerprint check is outside the release branch. In a clean single-branch checkout, run the following from the repository root. The command retrieves one source file from its immutable #2031 commit. The helper verifies SHA256 `64f374ef24c33ccffbc90d78f1cbffd2475bde6254e4f1ed33ad9e800b381805` before parsing the two archived declarations. `cmp` verifies the regenerated JSON byte-for-byte against the tracked artifact, whose SHA256 is `0cbb08a111da59e7da07c91a8dd5ba558bce7de47cc7cfd4bcc7cb2548a77d0c`.

```sh
curl --fail --silent --show-error --location \
  https://raw.githubusercontent.com/CultureBotAI/MediaIngredientMech/2c9d93869bfe6de6364d2154f189d0f5ac330549/scripts/adhoc/rehearse_jcm1503_membership.py |
  python3 scripts/adhoc/derive_material_withdrawal_fingerprints.py --archived-source-stdin |
  cmp - reports/culturemech_membership_2034/withdrawal-fingerprints.json
```

When the original commit is already installed, running the helper with no arguments reads the same bytes from Git. The ordinary `just check-membership-identifiers` command uses the tracked fingerprints offline.
