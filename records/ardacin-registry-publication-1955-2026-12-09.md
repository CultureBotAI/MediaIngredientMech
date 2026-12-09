# Ardacin B registry-publication implementation phase

Issue: https://github.com/CultureBotAI/MediaIngredientMech/issues/1955

The implementation starts at `45ccdc360cf706bcd5a0e2cd29974b2d3159a556`, the
byte-confirmed candidate and paired-review packet in draft PR #1949. Scientific
judgments are unchanged. The new full-row assertion is
`9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75`.

The original canary reopened the complete native TSV and canonical/withheld
originals, then passed both Ardacin rows through the existing native selector.
Its scoped positions preserve explicit correspondence to original native
447/448 and canonical 428/429. The selector reproduced the prior registry
payload `78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37`.
The existing primary-only method admission correctly refused the registry
sibling. All 40 original scientific-review inputs were acquired and rehashed.
The persisted original canary was read back before the new admission ran.

The separate captured registry publisher changes only explicit registry-row
metadata after the qualified publisher derives its complete source selection.
It binds the entire selected entry, generated and historical row, owner,
original typed KG declaration and MIM import, complete proposed row, both native
review pairs and every declared review input. It retains the original selection
and its source tokens, leaves parent entries and mandatory holds unchanged, and
supplies no installation or release disposition. Both complete publication
reviews must additionally bind all registry admission inputs.

The integrated one-owner canary uses this same captured admission function and
the genuine reviews. It reproduces the exact reviewed row and refuses a missing
qualified source. This is a scoped implementation check, not a qualified source
receipt. No enrollment index, canonical mappings, owner, ID, graph or release
was changed. The original held rows and earlier method hold remain unchanged.

Validation includes 52 passing focused tests covering full-row/input mutations,
missing or non-independent skeptical reviews, complete entry binding, mandatory
holds, the existing primary and qualified publication guards, and producer
reconstruction in a separate filesystem root. The latter proves portable
producer-byte validation, not a completed portable full-source publication.
Early test attempts found a mismatched expected refusal string, an invalid
synthetic independence enum, and sparse-checkout fixture omissions; these were
test setup issues and their failed logs are retained. An initial historical
native canary selected a directory that did not contain a Claw checkout; the
corrected invocation pins the existing Claw source checkout in its command.
That original publisher canary passed its real native prepare, apply and
historical verify sequence in an isolated synthetic fixture (one test,
264.55 seconds). It does not constitute an Ardacin full-source publication.

The implementation review found that the original source Endpoint requires the
existing native publication receipt capability. This is recorded in issue
#1965. The corrected wrapper retains that contract and identifies its extension
in captured code and explicit selection context. The native archival regression
now reaches the original beforeimage checks. The earlier canary receipts remain
as historical implementation evidence; `compatible-canary.json` selects the
corrected producer and the same unchanged scientific row.

Read-only review of pushed PR #1969 at `15ef86ecfa4e768b9c40e36afa08322950a12d59`
identified a secondary-verifier gap (#1970): the helper trusted a nested digest
label without recomputing the nested row. The native admission and genuine
canary already checked the actual row. The helper now compares the entire
payload to the rehashed frozen proposal and recomputes its canonical digest.
Five focused mutation controls passed. The first immutable phase receipt is
retained, and a successor receipt records verification with the corrected helper.

Reproduction helpers are `scripts/adhoc/replay_ardacin_registry_publication_1955.py`
and `scripts/adhoc/verify_registry_publication_phase_1955.py`. The committed
receipt records the exact implementation commit, preserved operator digests,
canary hashes and final native-test logs. The authentic acquisitions stay in
`.temp/registry-publication-1955/inputs`; the public evidence records their
hashes and original locations without duplicating private source files.

Remaining integration: reopen the actual complete qualified four-owner source
and current seven-case CAS proof; derive the full native selection and bind its
exact entry rather than the scoped canary's positions; obtain the two complete
publication assessments and technical acceptance; exercise native preparation
and historical verification. Canonical application and ordinary external-row
release review remain separate authorized steps.
