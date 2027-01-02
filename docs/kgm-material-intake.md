# KG-Microbe ingredient and substrate intake

MIM tracks a permanent record for each distinct material. To check coverage,
start with the source materials that KG-Microbe actually processes. Include
ingredients whose graph endpoints already resolve to an ontology ID. An
external endpoint can still lack a MIM record.

The December inventory expands [the source-review queue](https://github.com/CultureBotAI/MediaIngredientMech/issues/1638).
It preserves source spellings, source IDs, material roles, proposed target IDs
and earlier source decisions. It also covers biochemical reaction inputs.
An explicit negative utilization test identifies the tested material. It gives
no evidence of positive utilization. Reagent-only and ontology-role candidates
need evidence of an ingredient or substrate role before record creation.

### December coverage

| Source view | Producer and source-key pairs |
| --- | ---: |
| MediaDive medium ingredients | 1,214 |
| CultureMech material references | 5,007 |
| Typed substrate records across five producers | 2,188 |
| Rhea biochemical reaction inputs | 15,555 |
| Additional original spellings | 760 |
| Candidates requiring evidence of a qualifying role | 547 |
| Total | 25,271 |

The typed substrate count includes 951 BacDive spellings, 113 Madin endpoints,
515 MetaTraits endpoints, 474 MetaTraits/GTDB endpoints and 135 MicrobeDecoder
endpoints. BacDive contributes another 167 reagent or lookup candidates. The
prior source decision ledger contains nine supported links and one explicitly
held link. Chemical identifier matches and candidate MIM owners are recorded
alongside those decisions.

The chemical identity screen considered all 25,271 source keys against ChEBI and
both MIM registries. It reserved the 14 proposed records in [PR #1648](https://github.com/CultureBotAI/MediaIngredientMech/pull/1648)
and identified 5,766 further ChEBI IDs for review. Of these, 75 have provider
evidence for a tested material, six have a positive substrate endpoint in
transformed data, and 5,685 have only a biochemical reaction-input role. The
screen holds ambiguous chemical forms, including identical full structures
assigned to distinct active ChEBI IDs. Each entry carries its evidence digest
so a later review can identify the source observations used for that entry.
[ChEBI review list](../reports/kgm_material_intake_20261207/chebi-review-ids.tsv) ·
[Screening decisions](../reports/kgm_material_intake_20261207/chebi-review-summary.json)

Reaction inputs qualify for permanent MIM records in the distinct native
category `BIOCHEMICAL_REACTION_SUBSTRATE`. The first native intake created
5,375 permanent IDs and added the category to 154 existing records. M5 read
all 5,529 back through KG-Microbe and persisted 8,818 material nodes. The
native evidence identifies each substance as a reaction input. Culture-medium
use and empirical testing require their own evidence.
[Native records and review](https://github.com/CultureBotAI/MediaIngredientMech/pull/1666) ·
[KG-Microbe reader](https://github.com/Knowledge-Graph-Hub/kg-microbe/pull/1973)

On the [completed Rhea intake](https://github.com/CultureBotAI/MediaIngredientMech/pull/1685)
at `957dd442950317fad86a142110fff12b18915fb8`, the M5 registry had 9,979
permanent IDs. The [BacDive intake](https://github.com/CultureBotAI/MediaIngredientMech/pull/1690)
then added poly(tetramethylene carbonate) as `MIM:0009980`, an unmapped
tested material. KG-Microbe verified its graph ID as `MIM.ingredient:0009980`.
Of 15,555 original Rhea material keys, 6,698 had a reviewed
link to a permanent material in the native category evidence. The other
8,857 remained open or held. The 6,698 include four unmapped, source-defined
polymers. KG-Microbe retained all four IDs and their class granularity.

| Native mapping status | Published December registry | Candidate including BacDive |
| --- | ---: | ---: |
| Mapped | 2,611 | 9,691 |
| Unmapped | 262 | 203 |
| Rejected | 82 | 84 |
| Ambiguous | 1 | 2 |
| **Permanent IDs** | **2,956** | **9,980** |

Of the 262 originally unmapped owners, 64 are mapped on this candidate,
two are rejected and 196 retain unmapped status. Each retains its permanent
ID. Of the 1,723 supported SSSOM rows in the December release, 1,506 have
byte-identical native owners on the candidate and 217 have changed owner
records. The comparison identifies which records need their changes checked
before carrying the original approval into another release. M5 also replayed
the ordinary December registry transform and merge against the frozen release.
All 7,430 graph nodes and 4,475 edges matched the previous output.

Follow-up review covered all 84 empirical candidates on the original docket.
It supported 59 distinct BacDive materials, held 23 identities for further
evidence and excluded two cases. Review of all 32 MediaDive ingredients in the
possible-new-record queue found 16 leads to existing owners, 14 unresolved
cases, one chemically defined material, and one source-defined salt suitable
for an unmapped record. A native MIM accession can represent that salt while
its exact external mapping is unresolved.
[Decisions for all 116 cases](../reports/kgm_material_intake_20261207/administrative-review-ids.tsv)

Two source checks identified 150 proposed links to existing MIM records. The
BacDive proposals cover 131 original material spellings and 130 distinct
owners. The DSMZ proposals cover 19 ingredients and 19 owners. Each row in
the public table carries the SHA-256 of the original UTF-8 source key and the
digest of its source proposal. The M5 handoff retains the original source keys.
These proposals can enter native source review. The December build continues
to admit the nine source links already verified.
[Proposed source links](../reports/kgm_material_intake_20261207/existing-owner-proposals.tsv)

The November CultureMech review supported the identities of 623 of its 5,007
material references and withheld 4,384. On M5, 459 of the 623 supported
references reproduce both the original native record and its current permanent
MIM owner through the exact before-and-after hashes of the ID migration. All
459 also retain their supported exact external mapping in the December release.
They identify 326 distinct permanent MIM records. The other 164 have additional
record changes and need a current review. KG-Microbe has separately admitted
two CultureMech source links. The M5 handoff retains the individual comparisons.
[CultureMech continuity counts](../reports/kgm_material_intake_20261207/culturemech-material-continuity.json)

The independent [DSMZ ingredient catalogue](https://mediadive.dsmz.de/ingredients/)
contains all 1,214 IDs in this build and 30 additional IDs. A separate comparison
keeps the provider's ChEBI, CAS and PubChem identifiers and records nonstandard
values. Sixteen BacDive medium references fall outside the frozen medium index
and 436 distinct URLs did not resolve. None of those references establishes
the identity of a missing ingredient. [Provider comparison](../reports/kgm_material_intake_20261207/mediadive-provider-catalog.json)

## Reproduce the inventory

Use the MIM environment and the frozen KGM source checkout and December handoff.
Run each collector first on one case or one producer and verify the TSV persisted.
The readbacks use input and output SHA-256 values. Each output directory should
be a fresh path.

| Input | Collector under `scripts/adhoc/` | Required source |
| --- | --- | --- |
| MediaDive and the previous source queue | `collect_december_material_baseline.py` | December endpoint census, original compounds, case index, prior queue and accepted source links |
| BacDive | `collect_bacdive_material_vocabulary.py` | Frozen BacDive source, assay dictionary, correction policy and medium-reference checks |
| Other producers | `collect_other_kgm_material_vocabulary.py` | KGM finalized source tables, merge profiles, scalar source terms, METPO predicates and ChEBI |

Each collector writes one TSV with the columns `producer`, `role`, `source_id`,
`label` and `target_id`. Source-specific keys for original spellings identify
the spelling until its identity has been resolved. Keep the source receipts with
the tables so a new build can compare the source versions and coverage.

```bash
just audit-kgm-material-inventory "$RUN" "$PRIOR" "$RELEASE/mapping-dispositions.tsv" "$RUN/coverage"

python scripts/adhoc/check_pending_material_owners.py \
  --repo "$MIM_REPO" --published-revision "$PUBLISHED_REV" --pending-revision "$PENDING_REV" \
  --coverage "$RUN/coverage" --out "$RUN/intake"

python scripts/adhoc/verify_material_inventory_coverage.py \
  --vocab "$RUN/baseline.tsv" "$RUN/bacdive.tsv" "$RUN/other.tsv" \
  --coverage "$RUN/coverage" --intake "$RUN/intake" --verified "$PRIOR/verified-links.tsv" \
  --prior "$PRIOR/priority-queue.tsv" --out "$RUN/readback.json"
```

The source-link checks use frozen ChEBI 253 and RDKit 2026.03.2 to check
complete chemical forms. `check_mediadive_existing_owner_bindings.py` reads
the DSMZ ingredient catalogue. `check_bacdive_existing_owner_links.py` reads
the original material-only BacDive catalogue and corroborates its additional
PubChem identifier from the [CID 15541 property record](https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/15541/property/InChI,InChIKey,MolecularFormula/JSON).
`project_kgm_source_proposals.py` takes the two checked output directories
and writes the hashed proposal table. The administrative review table is
reproduced by `project_reviewed_material_dockets.py`.

To test proposed stable IDs before release, run `check_kgm_draft_registry.py`
in the KGM environment with `--mim-repo`, `--kgm-repo`, `--base`,
`--revision`, one or more `--native-readback` files and a fresh `--out`
path. This invokes KGM's own registry reader from its Git commit, compares the
actual native record bytes for every addition and checks the graph ID spelling.
The production transform additionally authenticates the MIM release archive
and its mapping manifest.

To resolve the original Rhea material keys, run
`scripts/adhoc/link_rhea_material_accessions.py` with the frozen `other.tsv`
as `--vocabulary` and the candidate's `registered-materials.tsv` as
`--materials`. Supply the independently recorded SHA-256 for each table,
the MIM Git repository, its full revision and a fresh output directory.
The neighboring `native-input-manifest.json` identifies the same generation.
The resulting `rhea-material-ids.tsv` retains every frozen input key. A
populated row contains the source's material ID, the permanent MIM accession,
its KG-Microbe graph ID, its native mapping status and the evidence digests.
A blank accession means this generation has no reviewed Rhea category
event linking that key to a permanent MIM record. A source-defined material
can have a populated accession and an `UNMAPPED` external mapping status.

`scripts/adhoc/package_kgm_material_build_inputs.py` puts the published
supported and withheld SSSOM tables, the December KG-Microbe registry graph,
the draft material nodes and the source-to-MIM lookup in one ZIP. It takes
the original release selection and verification receipt, the candidate
material and source directories, and independent SHA-256 pins for both
tables and their receipts. `status.json` compares the two generations by
permanent accession. `comparison/released-mapping-owners.tsv` identifies
which individual published decisions still have byte-identical owner records
in the candidate. A changed record can reflect a new inventory category or a
scientific correction. The published disposition and its source evidence stay
available for that review.
Supply `--all-source-inventory`, its independent
`--all-source-readback-sha256` and the original `--source-coverage` table
to include the complete producer-by-source-key status in the same download.
The packager checks every producer and source key against the frozen December
coverage table. The status table distinguishes native material
registrations, proposed identities and previously admitted build links for
every selected source.

## Read and act on the results

* `material-coverage.tsv` has one row per producer and source key. The same material
  may have multiple keys and appear in multiple producers. Roles, raw labels
  and target IDs are preserved as lists when they identify standalone materials.
  For suppressed source text, the baseline keeps the source key and any unique
  canonical MIM name match as an owner lead. An opaque key without a readable
  identity goes to source recovery. The source decision and the evidence
  for an existing owner are separate fields.
* `owner-intake.tsv` adds the next curation action and any matching owner on the
  unpublished adoption lineage. Check an original spelling against the
  transformed endpoint before minting a record. Reconcile conflicting chemical
  forms, existing holds and unpublished owners before assigning a permanent ID.
* An `assess_material_for_new_owner` row has no indexed lead in the selected
  snapshots. Check the complete chemical form, synonyms, identifiers and
  source role, then use the [native stable-ID workflow](STABLE_MIM_IDS.md) for a
  distinct material. Record a source-link decision separately when warranted.
* Keep the reaction-input, source-spelling and candidate-only totals visible
  beside the medium-ingredient and typed-substrate totals. The [December counts](../reports/kgm_material_intake_20261207/summary.json)
  use producer/source keys. Adding those totals across sources counts repeated
  materials and cannot give the number of distinct new MIM records needed.
