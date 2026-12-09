# Private evidence mirror for the December four-owner target

The explicitly selected union from original assessed request
`b77759b4186396de912305dac125341cdc7add6b454945f1061f7c7cdf40fcb6`
was read from its recorded M5 source root and mirrored on M1. Selection includes
only `operational_policy`, `source_context`, the four proposal references and
their direct evidence references. Each original relative path is preserved.
The native primary and skeptical vote references were not selected as current
votes. Historical review documents present within the requested evidence union
remain historical source evidence.

The saved helper is `scripts/adhoc/mirror_four_owner_private_evidence.py`, SHA256
`286462f57b5a2239d7c03267afa872d74864670de717759290c7b2409615b07c`.
It validates the original request pin, deduplicates references by exact path,
rejects contradictory digests and unsafe local paths, reads M5 using SSH with
only file tests and `cat`, verifies the received bytes before exclusive local
writes, and reopens every selected file. Existing local files must already
match. Receipts remain outside the exact evidence union.

The plan selected 44 distinct files. The live single-file canary transported
the 128-byte operational policy with digest
`9201981938cbf239841340d3324d5496b6112edf620e04fbe72511f947bf1773`.
An independent shell readback confirmed its actual size and hash. Only then did
the same helper, Python environment, SSH path and destination process the full
union. The complete transfer and a separate local `verify` both passed:
44 files, 123,200,584 bytes. No source records were altered and no M5 write
commands or current scientific decisions were issued.

Private destination, relative to XMechBay:
`.local/records/m5-kgm-all-source-vocabulary-20261207/december-four-owner-target/evidence/`.
All original paths start at its `.temp/four-owner-successor-inputs-9b437dd0-v2/`.
The request's original source identity is retained as provenance; this transport
does not requalify the historical Git endpoint or scientific content.

Receipts beside that destination retain every file's expected SHA256, actual
byte length and selection roles:

| Private receipt | SHA256 |
| --- | --- |
| `evidence-canary-receipt.json` | `9b65db10b8b38441662bc0fb9aed2bec16bd57994af616b2b470a27c62790635` |
| `evidence-transfer-receipt.json` | `64a662d0d5dca1cfd5b6d604de82dbda9febedf8c1a5820968ecd9a8b7fbb824` |
| `evidence-local-readback-receipt.json` | `fd7bc9c86d601c9dd6a0a45b4a9234dee5a9b32785ab79066e4ab9abb4709378` |

The exact path-to-digest map has SHA256
`9fa33ca5fdb6f5989a00f27baea2862fa844f1af9544a609dd49d372ce08af0f`,
using the helper's sorted, indented UTF-8 JSON plus final newline. This is a
manifest checksum, not a digest of concatenated file bytes.

Validation: Ruff passed; `plan`, the real `canary`, complete `all`, and local
`verify` completed successfully. The request digest was checked again before
the final receipts. Source files and private receipts are not committed.

To repeat a local readback, use the maintained Python executable with
`scripts/adhoc/mirror_four_owner_private_evidence.py verify --request REQUEST
--destination EVIDENCE --receipt FRESH_RECEIPT`. For a new remote mirror, run
`plan`, then `canary` with a fresh receipt; `all` requires that exact canary via
`--canary-receipt` and a separate fresh `--receipt`. The helper does not apply
source corrections, import review votes, or run publication commands.

## Separate read-only PR audit

Reviewed draft #1928 at `89732020f` against base `865c13d8e` without edits or
pushes during the review. The two-file diff contains only the helper and this
provenance summary. The audit checked exact reference selection, deduplication,
canary binding, shell quoting, read-only remote commands, exclusive local writes,
terminal digest and membership checks, and absence of private evidence in the
PR. Recomputed private receipt hashes match the table. No actionable finding
was identified; no issue was manufactured. The draft remains unmerged.
