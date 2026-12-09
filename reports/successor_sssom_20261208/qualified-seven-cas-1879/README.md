# Seven CAS diagnostics for the corrected source

The M1 preflight checked the seven original December rows and their native owners against the final 9,620-row mapping review. It used the 53 publication programs and CPython 3.13.2 environment recorded by the [M5 operator](https://github.com/CultureBotAI/MediaIngredientMech/blob/f535f80ba73dd1c82a0ac8bc6d6a5f8b97d510d1/reports/successor_sssom_20261208/qualified-operator-1871/m5-operator.json). The complete original population includes five mandatory holds and two historical withdrawals eligible for diagnostic omission. All seven rows remain withheld in the selected mapping release.

| Original source check | Physical output | SHA-256 |
| --- | --- | --- |
| MIM:0001639 at position 1841, invalid CAS object and annotation | [canary.json](canary.json) | `b3ec91d46db30dbfd089f7df28a74291cf54e3b81ef9609403ffaab3f144d030` |
| All seven original rows, including the two historical withdrawals | [full.json](full.json) | `7f4851cd9b9327becc1e7b2d80e48129eeb0da748ebcb535729701a12a46ff6f` |

Set `ACQUISITION` to the original December MIM checkout at `783620bbf7b891aca8e849891b40f255c98f6e98`, `CLAW` to the original row verifier at `5669421db46a6e6142479caecd761dc57928ac78` and `HISTORICAL` to the original November diagnostic `CLAIMS.json` with hash `fa167316cc8208e8b950d5108e172d46bbcfc725f2886c787ce7155c6793c14b`. `OPERATOR` selects the separate qualified publication checkout. The reported preflight ran it at `f535f80ba73dd1c82a0ac8bc6d6a5f8b97d510d1`. Use `--operator-witness` to name the same M5 record explicitly if the operator checkout predates its deposit.

```sh
CHECK=(python scripts/adhoc/prepare_qualified_seven_cas.py
       --acquisition "$ACQUISITION" --claw "$CLAW" --historical "$HISTORICAL"
       --operator "$OPERATOR")
"${CHECK[@]}" preflight --position 1841
"${CHECK[@]}" preflight
```

Each retained claim must match the complete original row across both acquisition reads. The qualified preflight and both source-binding routes compare every claim again with the corresponding row in the captured canonical file. A change to a single annotation fails the check. [Complete CAS row readback](https://github.com/CultureBotAI/MediaIngredientMech/issues/1882)

The source-bound operation requires the actual completed four-owner correction. Use the original corrected target, its actual Git HEAD, and the target-relative path and SHA-256 of its native endpoint reference. The reference identifies the stage manifest and completed application. The selector reopens them, checks both original withdrawals through the native predecessor sequence and records both files in the evidence for every selected row.

```sh
"${CHECK[@]}" bind --target "$TARGET" --target-head "$TARGET_HEAD" \
  --endpoint "$ENDPOINT" --endpoint-sha256 "$ENDPOINT_SHA" --write
```

Successful binding writes `reports/successor_sssom_20261208/qualified-four-owner-seven-cas-claims.json` in the corrected target. Two new independent scientific review records must bind these exact claims for ordinary Claw generation. Canonical withdrawals and publication retain their own approval procedures.

The M1 refusal control supplied actual prepared intake manifest `a542f0004c44a58d5d5d0a9315f6819ac69dadf4ac285547fd19194d3e3ccb0e` from MIM revision `ee93fd8d9d5c319e9cdff5080beb3b7a68503e33`. The captured publisher rejected it as an incomplete source selection before emitting any bound claims. Positive binding awaits the actual completed four-owner source.

## Repaired M5 operator

Both the diagnostic preflight and a successful `bind` print the selected operator revision and M5 witness SHA-256. The fields in the binding command's output accompany the separately established source-correction reference and the SHA-256 of the unsigned claims file.

For the December correction running on `e16099f31eeea8d902698e677a66a8ace5deb7ff`, pass `--operator-witness reports/successor_sssom_20261208/qualified-seven-cas-1879/m5-repaired-operator.json` to the same command, with `--operator` set to the repaired checkout. Both complete M5 captures have 50 source files, 53 publication files and the same runtime. Only `src/mediaingredientmech/curate/intake_source_producer.py` changed. The original witness refused that file on the repaired checkout. Replaying the historical checkout with its original witness reproduced its original row-1841 output byte for byte.

The real M5 check started with row 1841, then verified all seven rows. Both receipts identify the repaired operator and exact witness `15891835ed20173cc22be564f6c0c1c02786e2ec28d57d2a7aa45de9014366ab`. All seven original owners, rows and diagnostic actions agree with the earlier selection. Five remain diagnostic holds and two retain their historical invalid-CAS retirement decisions. The corrected source still requires a completed endpoint and two independent reviews of its bound claims. [M5 capture](m5-repaired-operator.json) · [Canary](repaired-m5-canary.json) · [Seven-row replay](repaired-m5-full.json)

## Combined M5 operator for issue 1914

An actual M5 native capture on 2026-12-09 selected
`a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2` in the separate physical checkout
`/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7`.
Its [raw witness](m5-composed-operator.json) has SHA256
`f9b400e184773bb51430670df45a08e7279ccbf6849d0fd14c49acd44012a577`.
All 50 source and 53 publication hashes match the M1 capture from PR 1917.
The CPython 3.13.2 runtime and all recorded package versions match both prior
M5 witnesses. Exactly the four publication members listed in issue 1914 differ
from the repaired e160 operator. The earlier witnesses remain byte-identical.
[Complete comparison](composed-m5-comparison.json).

The selector accepts this third hash only when it is explicitly supplied with
`--operator-witness`; its original default remains unchanged. The real M5
row-1841 canary passed before the seven-case preflight. Both receipts differ
from the repaired-M5 receipts only in the selected operator revision and witness
hash. Five diagnostic holds and two historical retirements remain unchanged.
All seven canonical release assertions remain withheld.

| M5 check | Receipt | SHA-256 |
| --- | --- | --- |
| Row 1841, MIM:0001639 | [Canary](composed-m5-canary.json) | `cc21bf029ff557de5c74d2a26951996279214628009a4c95eaeb7ed5f8c1639c` |
| All seven original rows | [Full preflight](composed-m5-full.json) | `00bbc6b79b9870449b47d6ec04e2011f6e6f07f62d8346838d75a7fb56124eba` |

Use the same `CHECK` command above with the combined physical operator and
`--operator-witness` pointing to this new witness. The actual M5 inputs,
transport, helper hashes and bounded commands are recorded in
[the operation record](../../../records/m5-qualified-a385-seven-cas-2026-12-09.md).
No source binding or scientific approval was produced. Completion of the real
corrected endpoint and two independent reviews of bound claims remain separate.
