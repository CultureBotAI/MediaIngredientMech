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
The current native source application, regenerated aggregates and mapping
review on that exact projected inventory remain outstanding.
