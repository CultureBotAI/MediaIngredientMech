# External SSSOM withdrawals in source identity candidates

A [native source identity candidate](SOURCE_IDENTITY_CANDIDATES.md) includes
four files from its external review. The supported and withheld SSSOM files,
mapping dispositions, and manifest each carry the `external-` filename prefix.

When the selected root carries the December withdrawal policy, `external_review`
must name the canonical projected mapping review or explicitly select
`reports/successor_sssom_20261208/mapping-review.json` with its SHA-256.
The producer never switches reviews when a projection has no supported rows.
The successor route verifies its selector, companion and policy assessment
using the [standalone exporter](CURRENT_REVIEWED_EXPORTS.md#explicit-december-successor-selection).
Both routes replay the frozen approval, apply the withdrawals and check
current owners and assertions. The candidate embeds the four
[standalone release](SSSOM_RELEASE.md) files
byte for byte. The candidate manifest records hashes for the policy and its
evidence.

An ordinary review keeps its original supported and withheld partitions when
both the selected Git revision and the working tree lack the release policy.
