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
