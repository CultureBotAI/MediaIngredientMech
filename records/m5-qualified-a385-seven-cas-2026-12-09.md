# M5 combined operator and seven-CAS preflight, 2026-12-09

The actual M5 capture of operator
`a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2` succeeded, followed by the real
row-1841 canary and then all seven original CAS cases. This branch adds the
third witness as an explicit selector option; it preserves the two historical
witness hashes and the existing default. There is no new scientific review,
source binding, claim file, release vote or change to canonical dispositions.

Before writing, the new operator path was confirmed absent and the original
`qualified-ancestor-e16099f31` sibling still selected
`e16099f31eeea8d902698e677a66a8ace5deb7ff`. M5 had 6,912,232 KiB available at
the final preflight. The 67,685-byte bundle from the prior M1 canary was copied
and SHA256-verified as
`c5df598af86afc01a52d087d692d96df94e8d704a8cbd8b53996385c3e711ff6`.
It was imported into a new repository with a private index and refs. Its Git
object alternates point read-only to the existing shared MIM object store;
large datasets were not duplicated. Native capture used the existing M5 MIM
environment, with no dependency installation.

The new physical root is:

```text
/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/qualified-operator-a385e9ed7
```

The native capture began at `2026-12-09T20:12:42Z`. Its exact output is retained
at `.temp/transfer/m5-operator.json` and copied byte-for-byte to
`reports/successor_sssom_20261208/qualified-seven-cas-1879/m5-composed-operator.json`.
SHA256 is `f9b400e184773bb51430670df45a08e7279ccbf6849d0fd14c49acd44012a577`.
All 50 source and 53 publication hashes equal the M1 a385 capture. The complete
CPython 3.13.2/package runtime equals both prior M5 captures. The original
e160 checkout and both old physical witness files were rechecked unchanged
after the seven-case run. No signal or process-control command targeted the
ongoing qualification job, PID 96462; it remained running at final observation.

The M5 selectors used these existing originals:

- Acquisition: `/Users/marcin/agent-work/MediaIngredientMech/successor-flat-783620bbf/five-held-cas-native`, selecting the December acquisition at `783620bbf7b891aca8e849891b40f255c98f6e98`.
- Claw: `/Users/marcin/Documents/VIMSS/ontology/KG-Hub/KG-Microbe/culturebotai-claw`, Git HEAD `5669421db46a6e6142479caecd761dc57928ac78`.
- Historical claims: `/Users/marcin/Documents/VIMSS/ontology/Mechs/MediaIngredientMech/.temp/all-unmatched-20261107/integration/stable-full-combined-source-target-20261117-v1/.temp/current-source-diagnostics-7bcc5a5b-20261126-v1/CLAIMS.json`, SHA256 `fa167316cc8208e8b950d5108e172d46bbcfc725f2886c787ce7155c6793c14b`.

The three selector helpers were copied into the new operator's
`.temp/cas-a385/` directory and their SHA256 values compared across the transfer
before execution. The hashes are retained in `composed-m5-helper.sha256` beside
the published evidence. Bytecode writes were disabled for the CAS runs. Every
diagnostic artifact remained in the new private operator tree; the existing
acquisition, historical inputs and earlier witnesses were read-only.

The canary produced `composed-m5-canary.json` with SHA256
`cc21bf029ff557de5c74d2a26951996279214628009a4c95eaeb7ed5f8c1639c`.
After its row, owner, invalid tokens, action and no-write flags were verified,
the seven-case run produced `composed-m5-full.json`, SHA256
`00bbc6b79b9870449b47d6ec04e2011f6e6f07f62d8346838d75a7fb56124eba`.
All fields except operator revision and witness hash equal the earlier repaired
M5 receipts. Positions 953 and 2487 retain historical diagnostic retirements;
1266, 1548, 1841, 1868 and 2173 retain diagnostic holds. No binding was invoked.

The checked commands are kept in:

```text
scripts/adhoc/stage_qualified_a385_m5_operator.sh
scripts/adhoc/run_composed_m5_cas_1914.sh
scripts/adhoc/verify_composed_m5_witness_1914.py
```

The first two scripts refuse collisions instead of overwriting a prior operator
or receipt. The comparison helper reads the immutable M1 capture at `2d1b23fcd`
and prior witnesses at `f535f80ba` and `17c338f18`; these Git objects must be
available for reproduction. It checks all program maps, runtime, historical
hashes and complete diagnostic payloads. The focused selector suite passed
14 tests under M1 CPython 3.13.12, separately from the real M5 executions.
The coverage plugin reported that the native package was not imported by this
unit-test suite; actual operator loading was exercised by the M5 canary and full run.

The clean M5 sparse operator occupied 7,660 KiB after the CAS receipts were
added. No cache, witness, user file or large dataset was deleted. The earlier
M1-only receipt remains an M1 transfer proof; this is the distinct actual M5
capture and preflight. The real source qualification and correction endpoint
remain owned by the separate running workflow.

Draft [PR 1934](https://github.com/CultureBotAI/MediaIngredientMech/pull/1934)
preserves the implementation and raw evidence at
`5cd661a52ac4aa60aa84ef826a255bfbb083a8b7`, stacked on the unchanged
`17c338f1860a68670288bd88344bb026408f9c9e` base from PR 1880. A separate
read-only adversarial pass inspected the full committed diff, witness-selection
checks, transport and run helpers, comparison logic, tests and provenance.
It reproduced the comparison output byte for byte, rechecked the three raw
receipt hashes and confirmed no diff in `src`, `data`, `mappings` or `schema`.
The historical witness files are absent from the changed-file list and the
working tree was clean. No further finding required an issue; no merge occurred.
