# Six hydrate-parent withdrawals in candidate recipe membership

Two sulfite-pentahydrate positions and four citrate-trihydrate positions assigned their respective ChEBI parent as the resolved ingredient. The reviewed material records for MIM:0001827 and MIM:0002928 retain these parents as NARROW_MATCH. The native CultureMech successor withholds the six source assertions pending coordinate-level evidence for replacements. Four source terms originally carried the parent ChEBI identifier. The other two carried mediadive.compound:1201 and mediadive.compound:1997. Each original descriptor and diagnostic identifier remains traceable. [Source coordinates and original descriptor fingerprints](source-coordinates.json) · [Producer fix](https://github.com/CultureBotAI/CultureMech/pull/810) · [MIM identity finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/2029).

The qualified source compares 209,784 native positions across 15,915 input records against accepted CultureMech v3 and all 209,330 base positions against v1. Seven original positions change grounding, including the previously reviewed JCM1503 position. All 454 variant positions and both variant ledgers retain their original values. The v3 output and base-only projection have distinct, fixed SHA256s. [Full source qualification](producer-full.json) · [JCM1503 predecessor](../culturemech_membership_2020/README.md).

MIM verifies both material owner records, their registry and lifecycle state, the reviewed five-group source policy and the exact earlier JCM1503 candidate. The ordinary collector consumes the complete base projection and independently rereads its two newly serialized ID tables. A single-source native canary produced 23 material–recipe pairs from 24 source positions, with zero unknown IDs. A separate replay of the earlier JCM1503 canary reproduced both earlier output hashes. [Successor canary](membership-canary.json) · [Earlier source canary](../culturemech_membership_2020/membership-canary.json).

The complete native readback at consumer `2c9d93869bfe6de6364d2154f189d0f5ac330549` preserved all 948 identifiers, 15,520 represented recipes and 56 unknown-ID counts. Each of the six withdrawn endpoints had occurred once. The full membership table now has 201,479 material–recipe pairs and 204,441 occurrences. The preceding JCM1503 candidate had 201,485 pairs and 204,447 occurrences. The aggregate receipt records the exact source, producer, consumer and both newly serialized product hashes. [Full native readback](membership-full.json).

To repeat the checker with the complete qualified base stream, use the recorded consumer commit and run the command below. The same executable accepts the one-source projection with `--canary` and `producer-canary.json`. A local FIFO permits a single read with no retained raw occurrence table.

```sh
python -I -B scripts/adhoc/rehearse_jcm1503_membership.py \
  --occurrences /path/to/base-stream \
  --producer-receipt reports/culturemech_membership_2029/producer-full.json \
  --include-hydrate-parents
```

This candidate used the MIM owner decisions and unified source inputs that preceded PR #2030. Production adoption requires qualification of the corrected unified table, its rejection ledger and the corrected occurrence source together. The loaded KG-Microbe graph also requires its own verification. [Combined-source admission](https://github.com/CultureBotAI/MediaIngredientMech/issues/2033).
