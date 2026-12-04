## Changes since mim-sssom-2026-09-21

The earlier release at commit `484082707b2a175cffebad3cbf46f3b39f66ca3d`
documented 3,018 source rows, 1,763 supported and 1,255 withheld, with only
exactMatch among its supported rows. At this reviewed release boundary there
are 3,014 source rows, 1,723 supported and 1,291 withheld. Prior reviewed
curation changed the source inventory and dispositions; the final negative
layer withdraws exactly the 16 rows listed in the committed withdrawal manifest.
No claim from the deferred 750-record import is approved here.

Every subject ID has changed from a filename-based `MIM:<slug>` to a permanent
seven-digit MIM identifier. `subject-id-migration.tsv` gives the explicit
old-to-new owner addresses from the proved identity-only migration. Do not join
the two releases on the literal subject ID without that table; the migration
does not collapse distinct ingredients or confer ontology equivalence.

The supported subset now includes two reviewed asymmetric `skos:broadMatch`
relations: D-(+)-melezitose monohydrate (`MIM:0000836`) to `CHEBI:6731`, and
sodium perchlorate monohydrate (`MIM:0002339`) to `CHEBI:132103`. Each hydrate
retains its separate exact local-registry identity. These relations express
supplied-form-to-parent mappings; neither is an exact identity nor an automatic
subclass edge. Consumers must preserve the predicate and direction.

Project-authored data and documentation use CC-BY-4.0 (`LICENSE-DATA`); code
uses BSD-3-Clause. Retain upstream source attributions and third-party terms.
Earlier releases retain the licences offered with those releases.

Rows 830 and 1570 retain their CAS numbers as owner properties: withdrawing
their old mapping approval does not declare those CAS assignments false.
Rows 1413 and 1487 changed local identifier; their replacements receive no
approval from this release withdrawal.

## Known alias notes

Five supported rows remain byte-identical to the frozen reviewed rows, including
these six alias tokens. The newer, scientifically unapproved import proposes
rejecting those aliases. The owner selected mapping withdrawals only; this
candidate neither applies those alias proposals nor gives them new approval.

| Source position | Permanent owner | Mapping target | Alias tokens in the pending proposal |
| --- | --- | --- | --- |
| 1082 | MIM:0000967 | CHEBI:16494 | Lipoate |
| 1122 | MIM:0001002 | CHEBI:4735 | 2,2',2'',2'''-(ethane-1,2-diyldiammonio)tetraacetate, 2,2',2'',2'''-(ethane-1,2-diyldiazaniumyl)tetraacetate |
| 1196 | MIM:0001074 | CHEBI:31604 | FerriSeltz |
| 1822 | MIM:0001622 | CHEBI:28869 | Hemodal |
| 2108 | MIM:0001893 | CHEBI:15940 | Nicotinate |

The withdrawal list removes 16 previously supported active-target/relation rows
from this standalone mapping release only. Their unchanged payloads remain in
the withheld table. It does not change owner records, canonical SSSOM, the
frozen migration proof, component/role decisions, or the supported graph.
No withdrawn or disputed replacement claim is promoted.

Read-only native reconstruction confirms that the unchanged graph dispositions
still mark all 16 withdrawn mapping edges APPROVED. Therefore this standalone
SSSOM withdrawal does not make the supported graph safe for the same release
scope. No current graph bundle was built or certified in this checkpoint.
