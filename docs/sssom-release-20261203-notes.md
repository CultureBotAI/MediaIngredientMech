## Changes since mim-sssom-2026-09-21

This release replaces `mim-sssom-2026-09-21`. The earlier release at commit
`484082707b2a175cffebad3cbf46f3b39f66ca3d` has $prior_source source rows,
$prior_supported supported and $prior_withhold withheld. This selection has
$source source rows, $supported supported and $withhold withheld. After translating
legacy subjects through the migration table, $kept mappings are kept, $gone are
gone and $new are new. A mapping key is the permanent subject, predicate and
object; this comparison does not assert unchanged annotations or evidence.
The prior source SHA256 is `$prior_source_sha256`; its review SHA256 is
`$prior_review_sha256`. Counts are generated from these pinned prior rows and
the actual current selection, not maintained as fixed prose.

The negative layer withdraws $withdrawal_count rows listed in the committed
withdrawal manifest. No claim from the deferred import is approved here.

Every subject ID has changed from a filename-based `MIM:<slug>` to a permanent
seven-digit MIM identifier. `subject-id-migration.tsv` gives the explicit
old-to-new owner addresses from the proved identity-only migration. Do not join
the two releases on the literal subject ID without that table; the migration
does not collapse distinct ingredients or confer ontology equivalence.

The supported subset contains $asymmetric_count asymmetric mappings:

$asymmetric_table

The historical form reviews cover D-(+)-melezitose monohydrate (`MIM:0000836`)
and sodium perchlorate monohydrate (`MIM:0002339`). A selected asymmetric
mapping retains its separate exact local-registry identity. These supplied-form
to parent relations are neither exact identity nor automatic subclass edges.
Consumers must preserve each actual predicate and direction.

The project-authored data licence changes from **CC0 to CC BY 4.0 (CC-BY-4.0)**
for this replacement release; see `LICENSE-DATA`. Code uses BSD-3-Clause.
Retain upstream source attributions and third-party terms. The September
artifacts keep their original CC0 licence; their bytes are not relabelled.

Rows 830 and 1570 retain their CAS numbers as owner properties: withdrawing
their old mapping approval does not declare those CAS assignments false.
Rows 1413 and 1487 changed local identifier; their replacements receive no
approval from this release withdrawal.

## Known alias notes

Five supported rows remain byte-identical to the frozen reviewed rows, including
these six alias tokens. The newer, scientifically unapproved import proposes
rejecting those aliases. The owner selected mapping withdrawals only; this release neither applies those alias proposals nor gives them new approval.

| Source position | Permanent owner | Mapping target | Alias tokens in the pending proposal |
| --- | --- | --- | --- |
| 1082 | MIM:0000967 | CHEBI:16494 | Lipoate |
| 1122 | MIM:0001002 | CHEBI:4735 | 2,2',2'',2'''-(ethane-1,2-diyldiammonio)tetraacetate, 2,2',2'',2'''-(ethane-1,2-diyldiazaniumyl)tetraacetate |
| 1196 | MIM:0001074 | CHEBI:31604 | FerriSeltz |
| 1822 | MIM:0001622 | CHEBI:28869 | Hemodal |
| 2108 | MIM:0001893 | CHEBI:15940 | Nicotinate |

The withdrawal list removes $withdrawal_count previously supported active-target/relation rows
from this standalone mapping release only. Their unchanged payloads remain in
the withheld table. It does not change owner records, canonical SSSOM, the
frozen migration proof, component/role decisions, or the supported graph.
No withdrawn or disputed replacement claim is promoted.

Read-only native reconstruction confirms that the unchanged graph dispositions
still mark the withdrawn mapping edges APPROVED. Therefore this standalone
SSSOM withdrawal does not make the supported graph safe for the same release
scope. No current graph bundle was built or certified by this SSSOM package.
