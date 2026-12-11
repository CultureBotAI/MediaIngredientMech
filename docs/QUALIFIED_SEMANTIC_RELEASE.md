# Portable evidence for the December ingredient source

The ordinary `capture-transition` command accepts the versioned four-owner publication handoff after its writer verifies the completed publication on the original acquisition. The resulting evidence directory contains private source receipts and stock review material. Keep the directory in private storage. The distributable reviewed SSSOM tables have a separate release path.

The semantic reader checks the original adoption and correction chain through its 3,368-owner endpoint. It then follows 18 changes to the 9,980-owner candidate. Seventeen source operations have original dry-run and application pairs. The remaining component change has an observed postimage and a separate prospective three-role acceptance. The historical assessed application for that field remains unknown. The reader preserves the final canonical hold, the seven protected CAS owners and both documented withdrawals. It requires the whole-input acceptance, the separate qualification for four corrections, each current scientific pair, the technical acceptance and the completed correction before it checks the resulting publication.

The mapping file changed twelve times over the intake interval. Original source drafts identify eleven changes. The final mapping-review selection identifies the twelfth, including all 9,620 row positions and full-row hashes. The 8,312 supported and 1,308 withheld decisions describe that reviewed input. A later publication requires its own row selection and review.

To verify the original intake interval, set `RELEASE_ROOT` to the absolute path of the release checkout being tested. For the final release, use the checkout at the approved landed commit. Set `ORIGINAL_INTAKE` to the separate original intake checkout whose Git HEAD contains `reports/native_expanded_intake_20261209/prepared-guarded.json`. Set `ORIGINALS` to the private directory containing the 17 original dry-run and application pairs in the layout declared by that manifest.

```sh
set -eu
cd "${RELEASE_ROOT:?Set RELEASE_ROOT to the release checkout}"
PYTHONPATH=src uv run --frozen python scripts/adhoc/replay_portable_intake_history.py \
  --root "${ORIGINAL_INTAKE:?Set ORIGINAL_INTAKE to the prepared intake checkout}" \
  --consumer-root "$PWD" --originals "${ORIGINALS:?Set ORIGINALS to the private receipts}" --canary
PYTHONPATH=src uv run --frozen python scripts/adhoc/replay_portable_intake_history.py \
  --root "$ORIGINAL_INTAKE" --consumer-root "$PWD" --originals "$ORIGINALS"
```

The canary reopens the original pair for commit `020bf5288414b045ff85ec7a1780827262aad1b4` and checks its one changed owner. The full command also checks the intake ancestry in the release checkout and verifies the original receipt coverage and twelve mapping changes. It writes a JSON summary to standard output. Its SHA-256 for the selected inputs is `2e3b5249bf060302aa8c7ad6a192c6561e59dcafe5a051f4ec8e0feb7d5167c3`. This replay can run before the current four-owner correction is complete.
