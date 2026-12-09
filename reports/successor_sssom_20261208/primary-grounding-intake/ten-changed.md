# Ten changed records in the December grounding review

The 523 MIM records identified by the full graph check now have original record
and mapping evidence for all ten cases where the historical owner bytes changed.
The other 513 were covered in [the original comparison](https://github.com/CultureBotAI/MediaIngredientMech/pull/1748).
The [ten-owner ledger](ten-changed-owners.json) retains the current and historical
source hashes, historical full-row decisions and current row status.

| Current records | Source finding | Action for the successor |
| --- | --- | --- |
| Six ChEBI chemicals | One native Rhea reaction-category event was appended. Their chemical and identity fields agree. All six match the original Rhea material key and both source evidence hashes. The exact ChEBI preferred label matched on two frozen ontology snapshots. | Submit benzene-1,2,4-triol, ethane and methanethiol with the three previously supported primary rows for ordinary current review. Keep the historical holds on resorcinol, retinol and (R,R)-butane-2,3-diol. Retain the native Rhea participant IDs. |
| Three named JCM stocks | All three current files exactly match the beforeimages of the completed correction that qualified the stock names. The original applied mapping rows retain the complete source-qualified RAW_TEXT labels. Components and identifiers agree. Current notes again restrict label use to an occurrence. | Reconcile the three source corrections on the expanded inventory before reusing the supported historical mappings. Preserve all preparation and source-applicability holds. [Scoped name evidence](https://github.com/CultureBotAI/MediaIngredientMech/issues/1419) |
| Levorin | The current local primary and resolving descriptor alias match the original corrective beforeimage. The historical corrected record used the specific MeSH concept M0352008 and a separately scoped broader relation. | Reassess the exact earlier correction through the current native source workflow. Preserve December row 1704's WITHHOLD on the exact match to descriptor D002174. [Source grounding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1188) |

All four affected owner files were read from the original M5 native source
publication. The validator checked the selected correction request, prepared
inventory, paired scientific assessments, independent technical acceptance,
physical beforeimages, proposed files and completed application. The current
four-owner work is tracked in [issue 1766](https://github.com/CultureBotAI/MediaIngredientMech/issues/1766).

The ten-owner ledger stores the top-level lengths of `inherited_holds` and
`residual_holds`. Those lengths count nine statements for Levorin and three
named sections for each stock. Within the stock sections, the original JCM 167,
340 and 933 assessments contain four, seven and seven `other_holds` statements,
respectively. Each has an empty `identity_holds` list, a separate statement of
preserved limits and a separate publication obligation. The full inherited
and residual values match for each owner. The December review independently
withholds Levorin’s descriptor at position 1704 and contains no rows for the
three stocks. [Typed restriction report](four-owner-hold-structure.json) ·
[Counting correction](https://github.com/CultureBotAI/MediaIngredientMech/issues/1781)

The typed report records the SHA-256 of each complete value using native MIM
JSON serialization. A source application must compare the original typed
values in the checksum-pinned assessed request. On M1 and M5, the one-stock
canary and the full comparison produced matching reports. To reproduce them,
run `scripts/adhoc/summarize_native_four_owner_holds.py` with `--historical`
pointing to the original four-owner source root, `--current` to the December
candidate and `--evidence` to `ten-changed-owners.json`. Add `--only-owner
MIM:0003275` for the canary.

The original six Rhea keys refer to reaction inputs. This review admits zero
KG-Microbe media ingredients and casts zero new canonical mapping votes.
The M5 ledger SHA-256 is
`0140152a2a8210f7544773012b50c8fa201cd16e193a41bb8efea47e465bf91e`.
A second checkout reproduced every record and historical receipt field using
a different frozen ChEBI node table.

## Four-proposal source trial

The Levorin canary validated the removal of the descriptor alias with all 9,980
owners loaded. The complete trial applied the four reviewed proposal files in
memory. All permanent IDs and owner paths were preserved, and the other 9,976
owner files retained their exact hashes. The ordinary MIM validators accepted
the four proposed records, the complete stable-ID registry and the projected
component relationships. The primary targets did not conflict with another
owner. M5 and a second machine produced the same [trial report](four-source-trial.json),
SHA-256 `3e5a4629d54bffba75ffab350f309ef4a0d5cd3245738258073ae9dbd62b19f0`.
The projected owner inventory has SHA-256
`9b821d4413239f08fcf3b9a3f19c91875ec4a2939c585dad514c20dfa067e8ba`.
The ordinary aggregate and owner-export commands then ran on an isolated M5
copy of the composed candidate. Starting the exporter with the original
filename and per-record preservation context reproduced every field and path
for all 9,980 projected owners. The two collection files contain 9,761 and
219 records in the mapped and unmapped directories, respectively. The
directory counts include records with other mapping statuses. [Ordinary
round-trip result](four-source-roundtrip.json)

The four-proposal round trip also completed on a second machine. Its result
matched the M5 report byte for byte, SHA-256
`df47d9ce42611467ae3c6e60706a0feea1059c605e83407bf402e65c3a65d979`.

The ordinary aggregate command stamps each collection with its generation
time. The independent single-correction canaries had different timestamps.
Every byte after the leading timestamp line was identical on both machines
in both collections. The current source application, installation of the
projected aggregates and mapping review remain outstanding.

## Reproduce the evidence

Use `scripts/adhoc/review_ten_changed_groundings.py` with the November
canonical publication directory, its original four-owner source root, the
December checkout containing the original 523-owner ledger, the pinned KGX
gap requirements, the Rhea material crosswalk and either of the two pinned
ChEBI node tables. The source root contains the four physical beforeimages,
proposals and original review bundles. A mirror must retain those relative
paths. On M5, `--publication` is the `.temp` directory in the original source
root. The full output contains ten rows. `--only-owner MIM:0001521` checks
Levorin and its original alias rejection.

`scripts/adhoc/trial_four_source_corrections.py` takes the December source
checkout (`--current`), the same historical root (`--historical-owners`) and
the M5 ten-owner JSON (`--evidence`). It compares the physical tree with the
original December Git commit before testing the four proposals in memory.

`scripts/adhoc/roundtrip_four_native_proposals.py` additionally takes the
composed candidate checkout (`--candidate`), the four-source trial JSON
(`--trial`) and a new directory outside both input trees (`--stage`). It runs
the normal aggregation and export commands on physical files, then checks
every returned owner. Per-run SHA-256 values for the literal aggregate bytes
are saved next to the products in `physical-aggregate-hashes.json`. The
portable report excludes only the generated timestamp from collection content
digests.
