# CultureMech material proposals for the December MIM candidate

Twelve excluded ChEBI endpoints resolve to 13 original CultureMech material cases. The two ACES labels have separate source IDs. All 41 current component coordinates match the historical component bytes and account for every occurrence of these 13 cases. All 13 prior source decisions were WITHHOLD. The M5 intake contained 5,007 cases overall. The 23 active CultureMech references identified in the preceding audit belong to the recipe work. [Original exclusion audit](../README.md) · [Review queue #1806](https://github.com/CultureBotAI/MediaIngredientMech/issues/1806)

| Proposed disposition | Cases | Source materials |
| --- | ---: | --- |
| Review an existing permanent owner | 3 | The spelled-out ACES acid at position 1,083 → MIM:0001745, disodium hydrogen phosphate dodecahydrate at 2,204 → MIM:0001806, and the source “Se-acid” constituent at 3,924 → UNMAPPED MIM:0002901. The ACES and phosphate exact ChEBI assertions remain WITHHOLD. |
| Review a new native record | 2 | Methoxyacetate and deferoxamine mesylate salt. Both proposed records retain UNMAPPED status. The native registry planner, complete 9,980-owner consistency check and IngredientRecord schema validator accepted both in memory. Identifier allocation awaits admission. |
| Retain the original hold | 8 | ATP, zinc, TeO, cefsulodin, ACES buffer, pH-qualified Tricine, cobalt ion and magnesium citrate. |

The source dodecahydrate annotation CHEBI:86416 names a phosphatidylcholine. The owner records the explicitly named twelve-water phosphate salt. The generic ACES buffer case lacks the acid case's explicit chemical name. MIM:0000247 is a rejected duplicate record with an active registry ID. Its curation history records the merge into the selected owner. The lifecycle ledger has no redirect for that ID. [Incorrect ChEBI annotation](https://www.ebi.ac.uk/chebi/CHEBI:86416) · [Phosphate hydrate](https://www.ebi.ac.uk/chebi/CHEBI:91259) · [ACES registry review](https://github.com/CultureBotAI/MediaIngredientMech/issues/1816)

MIM:0002542 identifies the Sigma T5816 Tricine reagent. The historical source holds the pH-qualified material separately. For magnesium citrate, the source annotates magnesium hydroxide. MIM:0001669 identifies the 3:2 salt and retains chemical properties for the 1:1 form. The source label leaves the ratio unspecified. The mesylate source names a salt with a separate PubChem compound ID from its free parent. [Sigma T5816](https://www.sigmaaldrich.com/US/en/product/sigma/t5816) · [Source hold #1025](https://github.com/CultureBotAI/MediaIngredientMech/issues/1025) · [Magnesium citrate owner review #1190](https://github.com/CultureBotAI/MediaIngredientMech/issues/1190) · [PubChem CID 62881](https://pubchem.ncbi.nlm.nih.gov/compound/62881)

KOMODO’s original wording was “Se-acid”. CultureMech normalized it to selenic acid. A cross-provider comparison identified the corresponding constituent as DSMZ ingredient 914. Existing permanent owner MIM:0002901 explicitly records that provider identifier. The proposed link covers this single constituent. The owner remains UNMAPPED. The DSMZ dictionary independently gives formula H₂SeO₄ and CAS 7783-08-6. [Constituent comparison](https://github.com/CultureBotAI/MediaIngredientMech/pull/1814) · [Scientific finding](https://github.com/CultureBotAI/MediaIngredientMech/issues/1813) · [DSMZ ingredient 914](https://mediadive.dsmz.de/ingredients/914)

The NBRC catalogue explicitly names the mesylate salt in the revised native canary. For methoxyacetate, the DSMZ excerpt retained in CultureMech gives only the material name. The supplied form and counterion remain open. [NBRC source 1265](https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1265)

[Material proposals](native-proposals.json) include the original global source positions and case IDs, draft native record fields, scientific scope, current permanent record hashes, and all current canonical decisions for the comparison owners. The three native source-review case amendments carry no primary or skeptical scientific vote. They belong in a complete, current combined-source request. Native stable IDs for the two new records require separate admission against the registry and records current at that time. [Current source evidence](current-material-evidence.json) · [M5 historical case rejoin](original-case-rejoin.json)

## Reproduce

Use the MIM and CultureMech revisions recorded in the evidence, the original occurrence input identified in the preceding audit, and the native M5 intake directory containing `intake.json`, `source-mentions.tsv` and `source-held-mentions.tsv`. The complete case queue has SHA256 `d13433daddd156a34f55bcd2f12dd66f1de4cdb53c63159b92638e1a0c9773ce`. The private authority directory contains the original ChEBI responses plus the PubChem properties response. The JSON evidence records object hashes. Reuse the originals for exact replay if the databases have changed.

```sh
export PYTHONPATH=src:.
python scripts/adhoc/capture_membership_material_authority.py "$AUTHORITY" 46760 39063
python scripts/adhoc/inspect_membership_material_intake.py --source-dir "$MEMBERSHIP_INPUTS" --culturemech "$CULTUREMECH" --authority "$AUTHORITY" --only CHEBI:46760 --output "$SCRATCH/tricine.json"
python scripts/adhoc/rejoin_membership_intake_cases.py --root "$HISTORICAL_INTAKE" --queue "$HISTORICAL_CASE_QUEUE" --coordinate-input "$SCRATCH/tricine.json" --output "$SCRATCH/tricine-history.json"
```

The canary returns the original source position 678, the retained preparation hold and a 1/1 exact historical component match. If the original intake resides on M5, pass `--on "$M5_HOST"` to the rejoin command. It reads the original tables there and returns only identity and digest evidence.

```sh
python scripts/adhoc/capture_membership_material_authority.py "$AUTHORITY" 132097 15422 18170 29105 30452 3507 39061 4356 48828 6637 86416 91259 39060 131391 131389 31380 50453 CID62881
python scripts/adhoc/inspect_membership_material_intake.py --source-dir "$MEMBERSHIP_INPUTS" --culturemech "$CULTUREMECH" --authority "$AUTHORITY" --output "$SCRATCH/current.json"
python scripts/adhoc/rejoin_membership_intake_cases.py --root "$HISTORICAL_INTAKE" --queue "$HISTORICAL_CASE_QUEUE" --coordinate-input "$SCRATCH/current.json" --output "$SCRATCH/history.json"
python scripts/adhoc/prepare_membership_material_proposals.py --current "$SCRATCH/current.json" --historical "$SCRATCH/history.json" --authority "$AUTHORITY" --only CHEBI:4356 --output "$SCRATCH/mesylate.json"
python scripts/adhoc/prepare_membership_material_proposals.py --current "$SCRATCH/current.json" --historical "$SCRATCH/history.json" --authority "$AUTHORITY" --output "$SCRATCH/native-proposals.json"
```

The single-record native allocation canary returns one validated prospective deferoxamine mesylate salt record, zero catalog collisions in the checked keys and zero persisted IDs. The two-record result preserves all pre-existing native records and both registry ledgers.
