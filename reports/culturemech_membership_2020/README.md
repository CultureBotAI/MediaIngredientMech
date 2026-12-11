# JCM1503 recipe-membership candidate

The ordinary MIM collector and both native TSV writers reproduced the complete expected membership change at consumer commit `ad4dc946afd9d05b8ae623862bc4daf1ac488981`. The disputed CultureMech:015920 occurrence no longer assigns CHEBI:86360. The remaining 16 occurrences of the same source label retain their original evidence. [MIM finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/2020) · [CultureMech producer](https://github.com/CultureBotAI/CultureMech/pull/806).

| Complete MIM product | Historical | Candidate |
| --- | ---: | ---: |
| Material–recipe pairs | 201,486 | 201,485 |
| Occurrences across those pairs | 204,448 | 204,447 |
| Distinct MIM product identifiers | 948 | 948 |
| Recipes represented | 15,520 | 15,520 |
| Distinct upstream identifiers in the unknown-ID report | 56 | 56 |

The qualified CultureMech source at `fd895f2796a1f424f3bdedd546f6172576790e8d` covers 15,915 records. Its complete v3 artifact contains 209,784 positions, including 454 variant positions. The native producer compared every cell to the accepted v3 source, checked the original 209,330 base positions against v1, and fingerprinted the complete and base-only streams. One base position changed. Both separate variant ledgers retained their accepted digests. The v3 intake's 623 supported and 4,384 withheld decisions apply to source binding cases within their reviewed contexts. [CultureMech producer history](https://github.com/CultureBotAI/CultureMech/issues/687) · [Native MIM v3 intake](https://github.com/CultureBotAI/MediaIngredientMech/pull/1460).

The MIM consumer read the authenticated base projection once. It revalidated the five source-owner decisions, manganese owner and lifecycle records, and both historical products. It then read back the complete newly serialized tables and verified the exact header, canonical order, identifiers and counts. The one-recipe canary produced 12 pairs over 14 observed occurrences and zero unknown IDs. The full run retained the same 56 unknown IDs and their counts. [Canary receipt](membership-canary.json) · [Full readback](membership-full.json) · [Complete producer comparison](producer-full.json).

To repeat the consumer in a checkout of the recorded MIM commit, pass an ordered 23-column base stream from the separately qualified native CultureMech producer. A FIFO permits a single private handoff. The same command accepts the one-recipe projection with `--canary` and `producer-canary.json`.

```sh
python -I -B scripts/adhoc/rehearse_jcm1503_membership.py \
  --occurrences /path/to/base-stream \
  --producer-receipt reports/culturemech_membership_2020/producer-full.json
```

The complete source, base projection, native output and historical product SHA256s are in the receipts. These results qualify the candidate against the original MIM integration catalog. Promotion requires owner acceptance of the successor and qualification on the release build's integrated inputs. The maintained product files and the production KG-Microbe pin are still at their previously selected revisions. The crosswalk and the KG-Microbe graph each require their own endpoint verification.
