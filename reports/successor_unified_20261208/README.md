# Unified comparison rebuild for the December MIM candidate

## Candidate source-owner decisions

The proposed [five source decisions](unified_source_owner_decisions.json) cover 78
original CultureMech components. The three magnesium spellings account for 36.
Their existing source-label routing and the unique legacy-to-permanent migration
support retaining MIM:0001680 as the sole endpoint. The comparison carries no
scientific primary, CAS, ChEBI term, graph-node alias or synonyms on those rows.
[Source-label review](https://github.com/CultureBotAI/MediaIngredientMech/issues/663)
[Identifier migration](https://github.com/CultureBotAI/MediaIngredientMech/issues/1245)

The 39 ferric occurrences have competing owner claims. The three chromium
occurrences identify the variable hydrate, but the reviewed chemical record
retains a separate source-membership hold. Both cohorts abstain. The owner IDs in
their input entries identify which historical owner owes the original parent veto.
The producer emits an empty owner for those 42 occurrences.
[Ferric owner question](https://github.com/CultureBotAI/MediaIngredientMech/issues/873)
[Chromium and magnesium review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1447)

For a candidate replay, place this JSON in an isolated MIM checkout at
`mappings/unified_source_owner_decisions.json`. The updated Claw producer and
MIM checker discover the file there. Use `--original-digest` on the source
readback below to reproduce each complete-component hash independently.
The file in this report directory has no effect on the historical release,
SSSOM decisions or production build.

## Source checks for the sulfate hydrates

The M5 occurrence table and the original CultureMech records at `13c710defa9eddf17dab531f40b915e449f68663` agree on 78 complete component descriptors across five source spellings. The three historical ledger labels account for 74 of them. Of the 78 original descriptors, 48 carry ChEBI identifiers for the anhydrous parents and 30 carry MediaDive source identifiers. The local lookup column gives the anhydrous ChEBI identifier in all 78 rows. [Counts by source spelling and original term](hydrate-source-counts.json)

Four original descriptors use the compact or middle-dot spelling of magnesium sulfate hexahydrate. Each names the hexahydrate and carries anhydrous `CHEBI:32599` as its original term. The added label-specific vetoes cover those two spellings even if the positive owner changes. The earlier checker accepted the anhydrous ID on both spellings when the owner was blank. The current checker rejects both and accepts the same ID on the unqualified magnesium sulfate control. [Magnesium form review](https://github.com/CultureBotAI/MediaIngredientMech/issues/663)

To reproduce the readback, pass the pinned M5 occurrence table and a CultureMech checkout containing the revision above.

```sh
python scripts/adhoc/verify_successor_hydrate_source_rows.py "$CULTUREMECH/output/ingredient_occurrences.tsv" "$CULTUREMECH"
```

The pinned Claw producer accepts 90 of the 93 rejection rules independently, including both new exclusions. The ordinary rebuild still stops on the first of the three historical owner pins. Chromium has three occurrences. Magnesium has 36 across its three spellings. Ferric sulfate has 39 for the historical ledger spelling and a competing unresolved owner. The current canonical SSSOM positions listed below remain withheld. [Chromium and magnesium routing](https://github.com/CultureBotAI/MediaIngredientMech/issues/1245) · [Ferric sulfate owner review](https://github.com/CultureBotAI/MediaIngredientMech/issues/873)

## Earlier comparison against the 91-rule ledger

Claw read all 9,980 MIM records and stopped on line 20 of the rejection ledger. Cumulative replay found 88 passing rejection checks and three conflicts among 91 rules. The ordinary producer exited before writing an artifact with either label index. The committed comparison and its freshness stamp still describe the earlier 4,170-row export.

| Source label | Required comparison identifier | Native identifier with regenerated index | Permanent record | Rejected parent ID |
|---|---|---|---|---|
| Fe2(SO4)3 x n H2O | `kgmicrobe.compound:fe2_so43_x_n_h2o` | `cas:15244-10-7` | `MIM:0001058` | `CHEBI:53438` |
| Cr2(SO4)3 x n H2O | `kgmicrobe.compound:cr2_so43_x_n_h2o` | `cas:15244-38-9` | `MIM:0000760` | `CHEBI:53471` |
| MgSO4 x 6 H2O | `kgmicrobe.compound:mgso4_x_6_h2o` | `cas:17830-18-1` | `MIM:0001680` | `CHEBI:32599` |

Claw's source scanner read 15,915 CultureMech records and counted 201,119 root occurrences plus 8,211 inline-stock occurrences across 4,170 names. The three exact labels account for 74 occurrences (39 iron, 3 chromium, 32 magnesium). In each case the scanner selected the rejected ChEBI parent as the source's representative term. A mechanical fallback would therefore erase the hydration distinction. Other spellings need their own occurrence reconciliation.

With the original label index, Claw resolved the ferric sulfate label to the competing `MIM:0002790` record (`UNMAPPED_0385`). The regenerated index selects `MIM:0001058`, whose current `identifier` differs from the ledger. The comparison's historical `mim_id` column carries the selected record's external or local identifier. Permanent MIM accessions in this table identify the records examined.

The current SSSOM review withholds both the historical local exact assertion and the broader ChEBI assertion for each record. Their canonical positions are 827–828 for chromium, 1176–1177 for iron and 1886–1887 for magnesium. The chemical evidence for the CAS identifiers and the scope of each source occurrence have separate reviews. The magnesium repair also needs to reconcile its three explicit occurrence routes and preserve the monohydrate control. The competing iron records need a source-bound identity decision. Keep the three parent exclusions in force during that work. [Candidate mapping dispositions](../successor_sssom_20261208/mapping-review.json) · [Chromium and magnesium routes](https://github.com/CultureBotAI/MediaIngredientMech/issues/1245) · [Competing iron records](https://github.com/CultureBotAI/MediaIngredientMech/issues/873) · [Current chemical evidence](https://github.com/CultureBotAI/MediaIngredientMech/issues/1447)

## Reproduction

Use MIM `783620bbf7b891aca8e849891b40f255c98f6e98` for the original index or `fc845f3d7e3de7ca2b6bfbea70b8dfbff7e2feba` for the regenerated index. Both runs used the same MIM ingredient Git tree `d2f87ecb359e2806bd341b5914231a7673013b8d`. The regenerated index SHA-256 is `59ccdcd5ddefd8b5854100c787ef31ed693595425b327c0f9c017db91e9e4e01`. The frozen [Claw producer](https://github.com/CultureBotAI/culturebotai-claw/blob/952f1c614e083a4ba7fbec8d47fe3fa22399b53c/scripts/build_unified_ingredient_mapping.py) and [CultureMech recipe inputs](https://github.com/CultureBotAI/CultureMech/tree/13c710defa9eddf17dab531f40b915e449f68663/data/normalized_yaml) were extracted directly from their Git revisions. The normalized recipe tree is `51a8acb97ff9b29f1615e49895c29cd453b63a9f`.

Set `CLAW`, `CULTUREMECH`, `MIM` and `CLAW_PYTHON` to the locations of the pinned sources and Claw environment. Running `just rebuild-unified "$CLAW" "$CULTUREMECH"` in an isolated checkout of the regenerated-index revision failed at line 224 of the recipe. The writer checks its ledger before opening its requested TSV. The independent diagnostic uses the same Claw rejection checker against the complete original ledger and all cumulative row probes. Its optional CultureMech scan counts the input occurrences independently of the failed join.

```sh
mkdir -p "$MIM/.temp/unified-rebuild"
CULTUREMECH_ROOT="$CULTUREMECH" MEDIAINGREDIENTMECH_ROOT="$MIM" \
  "$CLAW_PYTHON" "$CLAW/scripts/build_unified_ingredient_mapping.py" \
  --culturemech "$CULTUREMECH" --mim "$MIM" --format tsv \
  --output "$MIM/.temp/unified-rebuild/preview.tsv"

"$CLAW_PYTHON" scripts/adhoc/audit_successor_unified_rejections.py \
  --claw "$CLAW" --mim "$MIM" --culturemech "$CULTUREMECH"
```

The saved [original-index readback](original-index.json) and [regenerated-index readback](regenerated-index.json) identify the exact ledger, builder and index bytes. The regenerated-index readback also gives the scanner's original source term and occurrence count for each exact refused label. Preserve the original source terms as provenance when preparing the reviewed replacement.
