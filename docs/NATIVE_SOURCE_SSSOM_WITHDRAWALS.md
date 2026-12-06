# External SSSOM withdrawals in source identity candidates

A [native source identity candidate](SOURCE_IDENTITY_CANDIDATES.md) includes
four files from its external review. The supported and withheld SSSOM files,
mapping dispositions, and manifest each carry the `external-` filename prefix.

When the selected root carries the December withdrawal policy, `external_review`
must name the canonical projected mapping review. The producer replays the
frozen approval, applies the withdrawals and checks current owners and
assertions. It embeds the four [standalone release](SSSOM_RELEASE.md) files
byte for byte. The candidate manifest records hashes for the policy and its
evidence.

An ordinary review keeps its original supported and withheld partitions when
both the selected Git revision and the working tree lack the release policy.
