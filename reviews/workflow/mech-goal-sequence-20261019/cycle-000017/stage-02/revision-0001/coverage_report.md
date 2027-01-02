# Cycle 17 Stage 2 (`causal_graphs`) — Corpus Coverage, Readiness & Blocker Assessment

- **Run ID:** `mech-goal-sequence-20261019`
- **Repository:** `CultureBotAI/MediaIngredientMech` (`mediaingredientmech`)
- **Cycle / Stage:** Cycle `17`, Stage `2` (`causal_graphs`), Revision `1` (`revision-0001`)
- **Workflow Token:** `[MECH-WORKFLOW-afbe3d51d051538c241d1cd1]`
- **Evaluated Commit (`main`):** `66b9d1bd1e1f37de733b4b45a48c7baa0f1e3dcc`
- **Governing Contracts:**
  - [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) Section 7 (`sha256: 6b52f2ac48109ddd5d81996a136b19776cab55efa69a5ec832cf716d6885a062`)
  - [src/mediaingredientmech/schema/mediaingredientmech.yaml](../../../../../../src/mediaingredientmech/schema/mediaingredientmech.yaml) (`sha256: bb43dee29b21fdee72a48022456e733e49e95824c4c09674f9b3165c290fe012`)
  - [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) (`sha256: de889fdea9ad18e6cf3502461d779e76ef6e99f923e374b0a5309fe163871d65`)
  - [.claude/skills/curate-causal-graphs/SKILL.md](../../../../../../.claude/skills/curate-causal-graphs/SKILL.md) (`sha256: ee59a36b5454f6b7218dddb1bda86c8678b4bb553baeb5772ab0fa2687aa1264`)
  - [.claude/skills/curate-yaml-record/SKILL.md](../../../../../../.claude/skills/curate-yaml-record/SKILL.md) (`sha256: 4ea8fcaf92b4c05f17c6bee8daa9485bc58da1bb93103a53a582dc1a891b6f7a`)
  - [.claude/skills/mediaingredientmech-evolve-workflow/SKILL.md](../../../../../../.claude/skills/mediaingredientmech-evolve-workflow/SKILL.md) (`sha256: 2c563dd9b5b76eacb067b20868c3171af622d6304452ed1318bca51fe3eff05d`)
- **Prior Verified Index Synchronized:** [reviews/workflow/latest.yaml](../../../../../../reviews/workflow/latest.yaml) (`sha256: 82fe7a70e929502938c0475a66c42825d107bea4428d67669d5c50f41d05cccb`, `48` closure entries through Cycle 16 Stage 6 PR `#1292`; Cycle 17 Stage 1 PR `#1293` has `required_outputs: []`)

---

## 1. Executive Summary

Every record across the MediaIngredientMech corpus (`2,956` per-record YAML files across [data/ingredients/mapped/](../../../../../../data/ingredients/mapped/) and [data/ingredients/unmapped/](../../../../../../data/ingredients/unmapped/), synchronized 1:1 with [data/curated/mapped_ingredients.yaml](../../../../../../data/curated/mapped_ingredients.yaml) (`sha256: 774718362b921a560f8474a5d77874f2779e44ac5a6afc992040084a701ea628`) and [data/curated/unmapped_ingredients.yaml](../../../../../../data/curated/unmapped_ingredients.yaml) (`sha256: 284adda3e7ac0940308770552afa0419aa4f30372ddb2074b39b6da630478fb1`); sorted per-record `shasum -a 256` manifest `sha256: 1e978e977f3ce6e522117a4e7e06d25b4fb9d2eeda34a05ede17ad0b250d322d`) was audited in Cycle 17 Stage 2 against the repository-local causal-graph and single-record curation contracts at `main` commit `66b9d1bd1e1f37de733b4b45a48c7baa0f1e3dcc` (following Cycle 16 Stage 6 PR `#1292` and Cycle 17 Stage 1 PR `#1293`):

1. **Corpus-wide `causal_graphs` population:** `0 / 2,956` records (`0.00%`) currently carry a populated `causal_graphs` slot (`0 / 2,681` in `data/ingredients/mapped/*.yaml`, `0 / 275` in `data/ingredients/unmapped/*.yaml`, and `0` in `data/curated/{mapped,unmapped}_ingredients.yaml`). In `data/ingredients/mapped/`, `2,611` records have `mapping_status: MAPPED` and `70` are `REJECTED` merge tombstones; in `data/ingredients/unmapped/`, `262` records have `mapping_status: UNMAPPED`, `1` (`Unknown.yaml`) has `mapping_status: AMBIGUOUS`, and `12` are `REJECTED` merge tombstones.
2. **Contract Rollout State ([docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) Status Table & §10):**
   - **Included (Steps 1–2, PR `#852`):**
     - Curator contract ([docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md)) and identity/bridge/link-admissibility rules in [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) Section 7.
     - LinkML schema classes (`CausalGraph`, `CausalNode`, `CausalEdge`, `EvidenceItem`, `ProteinExample`) and enums (`IngredientGraphKindEnum`, `CausalGraphScopeEnum`, `CausalNodeTypeEnum`, `BridgeKindEnum`, `AssertionBasisEnum`, `IngredientGraphPredicateEnum`, `SiblingMechEnum`, `ProteinGroundingStatusEnum`, `UniProtEntryStatusEnum`) in [src/mediaingredientmech/schema/mediaingredientmech.yaml](../../../../../../src/mediaingredientmech/schema/mediaingredientmech.yaml#L881-L1161) and [src/mediaingredientmech/schema/mediaingredientmech.yaml](../../../../../../src/mediaingredientmech/schema/mediaingredientmech.yaml#L1804-L2271), plus closed-schema and fleet-shape parity tests in [tests/test_causal_graph_schema.py](../../../../../../tests/test_causal_graph_schema.py) and readiness scorer [scripts/score_causal_graph_readiness.py](../../../../../../scripts/score_causal_graph_readiness.py) ([tests/test_score_causal_graph_readiness.py](../../../../../../tests/test_score_causal_graph_readiness.py); `66` passed in `2.83s`).
   - **Planned / Unshipped Prerequisites ([docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) Status Table Steps 3–7 & Phase 2):**
     1. **B1 — Offline semantic gate (`just qc-causal-graphs`) and committed snapshots (Step 3):** `conf/sibling_pins.yaml`, committed snapshots (`mappings/cross_mech_references.tsv`, `mappings/cross_mech_assertions.jsonl`, `mappings/ontology_facts.tsv`, `mappings/cross_mech_links.tsv`, `references_cache/UniProtKB_<acc>.json`), refresh recipes (`just refresh-cross-mech-snapshot`, `just refresh-ontology-facts`, `just fetch-uniprot`), and `just qc-causal-graphs` are marked `planned` and do not exist on `main`.
     2. **B2 — Graph writer, canary (`Na2moo4_X_2_H2o.yaml`), and `proposals/causal_graphs/` pipeline (Step 5 & Step 7):** Marked `planned`; no validated causal-graph writer CLI or module exists under `src/mediaingredientmech/` or `scripts/`.
     3. **B3 — Consumer & flat-export integrations (Step 4 & Step 6):** Readiness-scorer graph columns, ingredient-page panels, `docs/data/cross_mech_links.json`, and browser export projection in [src/mediaingredientmech/utils/browser_export.py](../../../../../../src/mediaingredientmech/utils/browser_export.py) remain `planned`.
3. **Adherence to Skill Guardrail:** Per [.claude/skills/curate-causal-graphs/SKILL.md](../../../../../../.claude/skills/curate-causal-graphs/SKILL.md) (*"Schema validity alone is insufficient to authorize mechanistic curation... While prerequisites are absent, complete the useful source-grounded inventory, claim review and proposed native graph/protein candidate table... Keep the curation goal blocked rather than marking unsupported writes complete"*), **zero YAML ingredient records were modified** in Cycle 17 Stage 2 (`0` fabricated edges, `0` hand-edited `causal_graphs` blocks, `0` changes to `identifier`, `ontology_mapping`, `components`, or [mappings/ingredient_mappings.sssom.tsv](../../../../../../mappings/ingredient_mappings.sssom.tsv)).

---

## 2. Full-Corpus Eligibility & Readiness Audit (`2,956` Records)

All `2,956` per-record YAML files were evaluated against the Identity Gate ([MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7.1 A1–A7), Bridge Kinds (§7.2), Link Admissibility (§7.3), Delegation (§7.4), and Scope Gate ([docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) §6 G1–G8), and cross-checked with [scripts/score_causal_graph_readiness.py](../../../../../../scripts/score_causal_graph_readiness.py) (`2,611` active `MAPPED` rows scored by default; `2,681` rows with `--include-rejected`).

### 2.1 Corpus-Wide Disjoint Partition Table (`2,956` Records)

| Partition | Cohort Code | Definition / Gate Criterion | Record Count | Share of Corpus (`2,956`) | Causal-Graph Eligibility & Readiness Status |
| :--- | :--- | :--- | ---: | ---: | :--- |
| **Ineligible (`460`)** | `I1` | `data/ingredients/unmapped/*.yaml` with `mapping_status: UNMAPPED` and `ingredient_type != NAMED_MEDIUM` (`90` `UNDEFINED_MIXTURE`, `71` `SINGLE_INGREDIENT`) | `161` | `5.45%` | **Blocked (`IDENTITY_GATE` A2):** `UNMAPPED_NNNN` placeholder identifiers; schema rule requires `mapping_status: MAPPED`. |
| **Ineligible (`460`)** | `I2` | `data/ingredients/unmapped/*.yaml` with `mapping_status: UNMAPPED` and `ingredient_type: NAMED_MEDIUM` | `101` | `3.42%` | **Blocked (`IDENTITY_GATE` A2):** Unmapped complete growth media; schema rule forbids `causal_graphs` on `NAMED_MEDIUM`. |
| **Ineligible (`460`)** | `I3` | `mapping_status: REJECTED` merge tombstones whose `identifier` is not in [mappings/duplicate_identifier_baseline.tsv](../../../../../../mappings/duplicate_identifier_baseline.tsv) (`68` in `mapped/`, `12` in `unmapped/`) | `80` | `2.71%` | **Blocked (`IDENTITY_GATE` A2):** Tombstoned records (`Merged into ...`); causal graphs attach only to active `MAPPED` records. |
| **Ineligible (`460`)** | `I4` | `mapping_status: REJECTED` merge tombstones in `mapped/` whose `identifier` also appears in [mappings/duplicate_identifier_baseline.tsv](../../../../../../mappings/duplicate_identifier_baseline.tsv) (`Mgcl2x_6_H2o.yaml` on `CHEBI:86345`, `Bacto_Soytone.yaml` on `FOODON:03315720`) | `2` | `0.07%` | **Blocked (`IDENTITY_GATE` A2):** Tombstoned merge records within tracked duplicate-identifier families. |
| **Ineligible (`460`)** | `I5` | `data/ingredients/unmapped/Unknown.yaml` (`mapping_status: AMBIGUOUS`, `identifier: UNMAPPED_0209`) | `1` | `0.03%` | **Blocked (`IDENTITY_GATE` A2):** Ambiguous placeholder record (`mapping_status != MAPPED`). |
| **Ineligible (`460`)** | `I6` | `data/ingredients/mapped/*.yaml` with `mapping_status: MAPPED` and `ingredient_type: NAMED_MEDIUM` (`23` `FALLBACK_REGISTRY`, `2` `CLOSE_MATCH`, `1` `EXACT_MATCH` — `lb_broth.yaml`) | `26` | `0.88%` | **Excluded (`IDENTITY_GATE` A2 / Schema Rule N1):** `NAMED_MEDIUM` records carry no `causal_graphs`; CultureMech owns the recipe and constituent records carry the mechanisms. |
| **Ineligible (`460`)** | `I7` | `data/ingredients/mapped/*.yaml` with `mapping_status: MAPPED`, `ingredient_type != NAMED_MEDIUM`, and `ontology_mapping.mapping_quality: PLACEHOLDER` (`44` `UNDEFINED_MIXTURE`, `7` `STOCK_SOLUTION`, `3` `SINGLE_INGREDIENT`) | `54` | `1.83%` | **Blocked (`IDENTITY_GATE` A2):** Provisional `PLACEHOLDER` mapping quality cannot anchor a causal graph until re-curated to a specific ontology or registry term. |
| **Ineligible (`460`)** | `I8` | `data/ingredients/mapped/*.yaml` with `mapping_status: MAPPED`, `ingredient_type != NAMED_MEDIUM`, `mapping_quality != PLACEHOLDER`, whose `identifier` is listed in [mappings/duplicate_identifier_baseline.tsv](../../../../../../mappings/duplicate_identifier_baseline.tsv) (`15` shared CURIEs across `35` active `MAPPED` records) | `35` | `1.18%` | **Blocked (`IDENTITY_GATE` A2):** Duplicate primary `identifier` collision (tracked baseline `15` CURIEs / `35` active records / `20` excess); must merge or disambiguate before causal graph attachment. |
| **Eligible (`2,496`)** | `E1` | Passes `IDENTITY_GATE` A2 (`mapping_status: MAPPED`, non-`NAMED_MEDIUM`, `mapping_quality != PLACEHOLDER`, unique `identifier`), **>= 1 functional role with an external locator (`has_external_role_evidence`: `pmid`/`doi`/`url`/`reference_text`) and 0 roles with empty `evidence: []`** (`110` have explicit `pmid`/`doi`/`url` fields) | `277` | `9.37%` | **Identity & Role-Evidence Ready (Blocked by B1/B2/B3):** Ready for `causal_graphs` curation once Step 3 (`just qc-causal-graphs` + committed snapshots) and Step 5 (graph writer) land. |
| **Eligible (`2,496`)** | `E2a` | Passes `IDENTITY_GATE` A2, **>= 1 functional role assigned, all roles have non-empty `evidence`, but 0 roles carry an external locator** (`MANUAL_CURATION` / `COMPUTATIONAL_PREDICTION` only) | `540` | `18.27%` | **Source-Limited (Scope Gate G2/G6):** Role evidence is computational/manual without external literature locators; requires verbatim cached literature (`references_cache/PMID_<n>.md`) or verified sibling/ontology facts for `MECHANISTIC` scope. |
| **Eligible (`2,496`)** | `E2b` | Passes `IDENTITY_GATE` A2, **>= 1 functional role assigned, and >= 1 role entry has `evidence: []` (empty evidence list)** (`11` sulfate/mineral records missing evidence on `nutritional_roles#MINERAL_SOURCE`) | `11` | `0.37%` | **Source-Limited (`role_missing_evidence`):** Carries `SULFUR_SOURCE` and `MINERAL_SOURCE` (`4`–`5,688` occurrences), with `evidence: []` on `MINERAL_SOURCE`; requires role citation backfill alongside `SPECIATION` / `ASSIMILATION` graph curation. |
| **Eligible (`2,496`)** | `E3` | Passes `IDENTITY_GATE` A2, **`0` functional roles (`nutritional_roles: []`, `physicochemical_roles: []`, `cellular_metabolic_roles: []`)** | `1,668` | `56.43%` | **Role & Source Limited (Scope Gate G6 / `EXPLAINS_UNKNOWN_ROLE`):** Because `CausalGraph.explains` must reference existing roles on the record (or the graph must be a `NONMECHANISTIC` `SPECIATION` graph), mechanistic graphs require curating role assignments first. |
| **Total** | — | **All YAML ingredient records in `data/ingredients/{mapped,unmapped}/*.yaml`** | **`2,956`** | **`100.00%`** | **`2,496` (`84.44%`) pass `IDENTITY_GATE` A2; `460` (`15.56%`) excluded/blocked by identity, tombstone, or `NAMED_MEDIUM` gates.** |

---

## 3. Detailed Breakdown of Ineligible / Identity-Blocked Cohorts (`460` Records)

### 3.1 `I7` — `MAPPED` Records with `mapping_quality: PLACEHOLDER` (`54` Records)

Per [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7.1 A2 and [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) §5, a record with `ontology_mapping.mapping_quality: PLACEHOLDER` is ineligible to anchor a causal graph until its ontology grounding is upgraded. In the current corpus, `54` active `MAPPED` records (excluding `NAMED_MEDIUM`) have `mapping_quality: PLACEHOLDER`:
- **`UNDEFINED_MIXTURE` (`44` records):** Grounded to provisional registry or broad terms (e.g., [data/ingredients/mapped/Soyton.yaml](../../../../../../data/ingredients/mapped/Soyton.yaml) on `kgmicrobe.ingredient:soyton`, [data/ingredients/mapped/Blood.yaml](../../../../../../data/ingredients/mapped/Blood.yaml) on `CHEBI:24432`).
- **`STOCK_SOLUTION` (`7` records):** Examples include [data/ingredients/mapped/Vitamin_Solution.yaml](../../../../../../data/ingredients/mapped/Vitamin_Solution.yaml), [data/ingredients/mapped/Trace_Element_Solution.yaml](../../../../../../data/ingredients/mapped/Trace_Element_Solution.yaml), and [data/ingredients/mapped/Mineral_Solution.yaml](../../../../../../data/ingredients/mapped/Mineral_Solution.yaml).
- **`SINGLE_INGREDIENT` (`3` records):** [data/ingredients/mapped/Coenzyme_M.yaml](../../../../../../data/ingredients/mapped/Coenzyme_M.yaml), [data/ingredients/mapped/H2.yaml](../../../../../../data/ingredients/mapped/H2.yaml), and [data/ingredients/mapped/Hematite.yaml](../../../../../../data/ingredients/mapped/Hematite.yaml).

### 3.2 `I8` & `I4` — Duplicate-Identifier Baseline Collisions (`15` Shared CURIEs, `35` Active `MAPPED` Records + `2` `REJECTED` Tombstones)

Per [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7.1 A2, records whose `identifier` appears in [mappings/duplicate_identifier_baseline.tsv](../../../../../../mappings/duplicate_identifier_baseline.tsv) (`sha256: 723f613de746bf44b38e19be9786cd1ee7fb719256fbc6195b8b1e20477d5720`) are blocked from causal-graph authoring regardless of disposition. [scripts/audit_duplicate_identifiers.py](../../../../../../scripts/audit_duplicate_identifiers.py) (`--check` exit `0`) confirms the exact `15` duplicate CURIE groups across `35` active `MAPPED` records (`I8`, `20` excess) plus `2` `REJECTED` tombstones (`I4`):

1. `CHEBI:29377` (`UNREVIEWED`, `2` active): `Na2co3.yaml`, `Sodium_Carbonate_Solution.yaml`
2. `CHEBI:86149` (`HYDRATE_FAMILY_UNREVIEWED`, `2` active): `Nh42ni_So42.yaml`, `Nh42ni_So42_X_6_H2o.yaml`
3. `CHEBI:86345` (`HYDRATE_FAMILY_UNREVIEWED`, `2` active + `1` `REJECTED`): `Magnesium_Chloride.yaml`, `Mgcl2_X_6_H2o.yaml` (plus `REJECTED` `Mgcl2x_6_H2o.yaml` in `I4`)
4. `CHEBI:86477` (`HYDRATE_FAMILY_UNREVIEWED`, `2` active): `Na2so3.yaml`, `Na2so3_X_5_H2o.yaml`
5. `ENVO:00001998` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `2` active): `Cr1_Soil.yaml`, `Soil.yaml`
6. `FOODON:03315719` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `2` active): `Casamino_Acids.yaml`, `Casein_Peptone.yaml`
7. `FOODON:03315720` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `4` active + `1` `REJECTED`): `Phytone.yaml`, `Soy_Peptone.yaml`, `Soya_Pepton.yaml`, `Soya_Peptone.yaml` (plus `REJECTED` `Bacto_Soytone.yaml` in `I4`)
8. `MICRO:0000175` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `2` active): `Trypticase.yaml`, `Trypticase_Peptone.yaml`
9. `MICRO:0000178` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `2` active): `Bacto_Peptone.yaml`, `Peptone.yaml`
10. `MICRO:0000182` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `3` active): `Bacto-tryptone.yaml`, `Tryptone.yaml`, `Tryptone_Peptone.yaml`
11. `MICRO:0000193` (`NEEDS_OWN_ID_MEMBER_UNDECIDED`, `3` active): `Bacto_Brain_Heart_Infusion.yaml`, `Brain_Heart_Infusion.yaml`, `Brain_Heart_Infusion_Broth.yaml`
12. `MICRO:0001363` (`NEEDS_OWN_ID`, `3` active): `Liver_Extract.yaml`, `Liver_Extract_Concentrate.yaml`, `Liver_Extract_Infusion.yaml`
13. `cas:39280-21-2` (`NEEDS_OWN_ID`, `2` active): `Rhamnogalacturonan_From_Soy_Bean_Pectic_Fibre.yaml`, `Rhamnogalacturonan_I_From_Potato_Pectic_Fiber.yaml`
14. `cas:84082-64-4` (`NEEDS_OWN_ID`, `2` active): `Mucin_From_Porcine_StomachType_II.yaml`, `Mucin_From_Porcine_Stomach_Type_III.yaml`
15. `cas:9036-88-8` (`NEEDS_OWN_ID`, `2` active): `B-Mannan_Borohydrate_Reduced_Carob_Seed.yaml`, `Mannan_From_Saccharomyces_Cerevisiae.yaml`

---

## 4. Detailed Breakdown of Eligible Records (`2,496` Records Passing `IDENTITY_GATE`)

### 4.1 Readiness Score Distribution (`scripts/score_causal_graph_readiness.py`)

Running [scripts/score_causal_graph_readiness.py](../../../../../../scripts/score_causal_graph_readiness.py) across the corpus computes a deterministic `readiness_score` (`0.000` to `100.000`) summing `identity_score` (max `20.0`), `role_content_score` (max `40.0`), `role_evidence_score` (max `30.0`), and `component_score` (max `10.0`), sorted ascending so the least graph-ready records appear at rank `1` and the most graph-ready records appear at rank `2,611`:

| Population | Record Count | Score Range (`min` – `max`) | Mean Score | Median Score | Score `>= 80.0` | Score `60.0–79.9` | Score `40.0–59.9` | Score `< 40.0` |
| :--- | ---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **All Active `MAPPED` (`--out`)** | `2,611` | `7.000` – `81.500` | `36.761` | `27.000` | `1` | `322` | `553` | `1,735` |
| **Eligible Cohort (`IDENTITY_GATE` Pass)** | `2,496` | `9.000` – `81.500` | `36.967` | `27.000` | `1` | `316` | `511` | `1,668` |
| **`E1` (Role + External Locator, No Empty Role Evidence)** | `277` | `52.000` – `81.500` | `70.968` | `69.000` | `1` | `274` | `2` | `0` |
| **`E2a` (Role + Non-External Evidence Only)** | `540` | `41.500` – `62.500` | `57.005` | `58.250` | `0` | `34` | `506` | `0` |
| **`E2b` (Role + `>= 1` Empty Role Evidence `[]`)** | `11` | `54.750` – `70.250` | `62.545` | `63.500` | `0` | `8` | `3` | `0` |
| **`E3` (`0` Assigned Roles)** | `1,668` | `9.000` – `30.000` | `24.665` | `27.000` | `0` | `0` | `0` | `1,668` |

### 4.2 Breakdown of the `2,496` Eligible Records by Type, Ontology Source, and Mapping Quality

- **By `ingredient_type`:**
  - `SINGLE_INGREDIENT`: `2,036` (`81.57%`)
  - `None` (untyped records, explicitly permitted to carry graphs by Schema Case P2 and [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7.1 A2): `227` (`9.09%`)
  - `STOCK_SOLUTION`: `120` (`4.81%`)
  - `UNDEFINED_MIXTURE`: `113` (`4.53%`)
- **By `ontology_mapping.ontology_source`:**
  - `CHEBI`: `1,967` (`78.81%`)
  - `kgmicrobe.ingredient`: `129` (`5.17%`)
  - `MESH`: `92` (`3.69%`)
  - `CAS`: `79` (`3.17%`)
  - `NCIT`: `79` (`3.17%`)
  - `MICRO`: `59` (`2.36%`)
  - `FOODON`: `46` (`1.84%`)
  - `kgmicrobe.compound`: `23` (`0.92%`)
  - `ENVO`: `17` (`0.68%`)
  - `UBERON`: `4` (`0.16%`)
  - `BTO`: `1` (`0.04%`)
- **By `ontology_mapping.mapping_quality`:**
  - `EXACT_MATCH`: `1,546` (`61.94%`)
  - `CAS_RN_LOOKUP`: `252` (`10.10%`)
  - `FALLBACK_REGISTRY`: `229` (`9.17%`)
  - `SYNONYM_MATCH`: `196` (`7.85%`)
  - `NARROW_MATCH`: `188` (`7.53%`)
  - `CLOSE_MATCH`: `69` (`2.76%`)
  - `LEXICAL_MATCH`: `14` (`0.56%`)
  - `MANUAL_CURATION`: `1` (`0.04%` — [data/ingredients/mapped/Vitamin_B12.yaml](../../../../../../data/ingredients/mapped/Vitamin_B12.yaml))
  - `BROAD_MATCH`: `1` (`0.04%` — [data/ingredients/mapped/Disodium_Succinate_Hexahydrate.yaml](../../../../../../data/ingredients/mapped/Disodium_Succinate_Hexahydrate.yaml))
- **By Structural Decomposition & Supplied-Form Slots:**
  - `components` populated (`StockComponent` partonomy): `59` eligible records (`27` `STOCK_SOLUTION` + `32` `UNDEFINED_MIXTURE`; `24` additional decomposed records lie in the `460` ineligible slice, totaling `83` decomposed records corpus-wide with `502` components per `validate_component_partonomy.py`).
  - `supplied_form` populated (`SuppliedForm` commercial/hydrate provenance, which per [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7.1 A6 is never a graph node): `11` eligible records (`(2)-D-lyxose.yaml`, `2-Keto-D-gluconic_Acid_Hemicalcium_Salt_Monohydrate.yaml`, `Bovine_Serum_Albumin.yaml`, `Carboxymethyl_Cellulose.yaml`, `Cefsulodin_Sodium_Salt_Hydrate.yaml`, `Chlorhexidine_Diacetate_Salt_Hydrate.yaml`, `D-Maltose_Monohydrate.yaml`, `Locust_Bean_Gum.yaml`, `N-acetylmuramic_Acid.yaml`, `Sn-Glycerol_3-phosphate_Lithium_Salt.yaml`, `Tara_Gum.yaml`).

---

## 5. Representation/Writer Blockers & Source-Limited Gaps

### 5.1 Representation, Validator, and Writer Blockers (Infrastructure Layer)

| Blocker ID | Component / Surface | Verified State on `main` (`66b9d1bd1e1f37de733b4b45a48c7baa0f1e3dcc`) | Contract Reference & Required Resolution |
| :--- | :--- | :--- | :--- |
| **B1** | **Offline Semantic Gate (`just qc-causal-graphs`) & Committed Snapshots (Step 3)** | [justfile](../../../../../../justfile) has `88` recipes (`check_instruction_refs.py` exit `0`), `0` recipes matching `qc-causal-graphs`, `refresh-cross-mech-snapshot`, `refresh-ontology-facts`, or `fetch-uniprot`, and none of `conf/sibling_pins.yaml`, `mappings/cross_mech_references.tsv`, `mappings/cross_mech_assertions.jsonl`, `mappings/ontology_facts.tsv`, or `mappings/cross_mech_links.tsv` exist yet. | Marked `planned` in [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) Status Table (Step 3) and §7: *"Complete step 3 of the status table before adding a graph to a maintained ingredient record. The schema delivered here is a prerequisite, not a replacement for that gate."* |
| **B2** | **Validated Graph Writer, Canary (`Na2moo4_X_2_H2o.yaml`), & Proposals Pipeline (Steps 5 & 7)** | No CLI or Python writer module exists under `src/mediaingredientmech/` or `scripts/` to construct, validate, and emit `CausalGraph` instances or `proposals/causal_graphs/<stem>.yaml` files. | Marked `planned` in [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) Status Table (Steps 5 & 7) and required by [.claude/skills/curate-causal-graphs/SKILL.md](../../../../../../.claude/skills/curate-causal-graphs/SKILL.md). |
| **B3** | **Evidence-Walker, Readiness-Scorer, Page-Panel, and Flat-Export Integrations (Steps 4 & 6)** | `scripts/run_shared_evidence_validator.py` (`just qc-evidence`) does not walk `causal_graphs[].edges[].evidence[]` or `protein_examples[].evidence[]`; `scripts/score_causal_graph_readiness.py` does not yet emit graph/link columns; and `src/mediaingredientmech/utils/browser_export.py` projects 11 fields without `causal_graphs` or `docs/data/cross_mech_links.json`. | Marked `planned` / `separate integration work` in [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) Status Table (Steps 4 & 6) and §§6, 9.1. |

*(Per the Stage 2 `infrastructure_note_policy`, [INFRA_TASKS.md](../../../../../../INFRA_TASKS.md) was not modified during Stage 2; its digest remains `dda5707f52661e91f46d96fcbabfc256ac39d4cc865a28a3e5ab6f0536958a5e`.)*

### 5.2 Source-Limited Gaps Across the `2,496` Eligible Records

1. **`1,668` Eligible Records Have Zero Functional Roles (`E3`, `66.83%` of eligible records):**
   - Carry no `nutritional_roles`, `physicochemical_roles`, or `cellular_metabolic_roles`. Under [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) §2 (`explains`) and §10 Step 2 (*"Name what the graph explains: existing roles only, in `explains`. A missing role is curated first, with its own evidence"*), any non-`SPECIATION` graph on these records requires curating role assignments first.
2. **`540` Eligible Records Carry Only Computational or Manual Role Evidence (`E2a`, `21.63%` of eligible records):**
   - Have assigned roles backed only by `COMPUTATIONAL_PREDICTION` or `MANUAL_CURATION` without external literature or database locators (`role_lacks_external_evidence`). Under Scope Gate G2/G6 ([docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) §6), `MECHANISTIC` scope requires confirmed `LITERATURE` (`PMID:`/`doi:` with verbatim cached snippets in `references_cache/`) and warns when an explained role rests solely on computational prediction.
3. **`11` Eligible Records Carry Roles with Empty Evidence Lists (`E2b`, `0.44%` of eligible records):**
   - Eleven sulfate/mineral records carry both `nutritional_roles#SULFUR_SOURCE` and `nutritional_roles#MINERAL_SOURCE`, where `MINERAL_SOURCE` has `evidence: []` (`role_missing_evidence:nutritional_roles.MINERAL_SOURCE`):
     - [data/ingredients/mapped/Na2so4.yaml](../../../../../../data/ingredients/mapped/Na2so4.yaml) (`CHEBI:32149`, `1,305` occ, score `70.250`, scorer rank `2,515 / 2,611`)
     - [data/ingredients/mapped/Magnesium_Sulfate.yaml](../../../../../../data/ingredients/mapped/Magnesium_Sulfate.yaml) (`CHEBI:32599`, `645` occ, score `67.250`, scorer rank `2,356 / 2,611`)
     - [data/ingredients/mapped/Mgso4_X_7_H2o.yaml](../../../../../../data/ingredients/mapped/Mgso4_X_7_H2o.yaml) (`CHEBI:31795`, `5,688` occ, score `67.250`, scorer rank `2,355 / 2,611`)
     - [data/ingredients/mapped/Caso4.yaml](../../../../../../data/ingredients/mapped/Caso4.yaml) (`CHEBI:31346`, `15` occ, score `63.500`, scorer rank `2,330 / 2,611`)
     - [data/ingredients/mapped/K2so4.yaml](../../../../../../data/ingredients/mapped/K2so4.yaml) (`CHEBI:32036`, `134` occ, score `63.500`, scorer rank `2,329 / 2,611`)
     - [data/ingredients/mapped/Caso4_X_2_H2o.yaml](../../../../../../data/ingredients/mapped/Caso4_X_2_H2o.yaml) (`CHEBI:32583`, `158` occ, score `63.500`, scorer rank `2,328 / 2,611`)
     - [data/ingredients/mapped/Mgso4h2o.yaml](../../../../../../data/ingredients/mapped/Mgso4h2o.yaml) (`cas:14168-73-1`, `19` occ, score `62.250`, scorer rank `2,326 / 2,611`)
     - [data/ingredients/mapped/Mgso4_X_6_H2o.yaml](../../../../../../data/ingredients/mapped/Mgso4_X_6_H2o.yaml) (`kgmicrobe.compound:mgso4_x_6_h2o`, `35` occ, score `62.250`, scorer rank `2,325 / 2,611`)
     - [data/ingredients/mapped/Na2so4_X_10_H2o.yaml](../../../../../../data/ingredients/mapped/Na2so4_X_10_H2o.yaml) (`CHEBI:32586`, `6` occ, score `58.750`, scorer rank `2,160 / 2,611`)
     - [data/ingredients/mapped/K2so4_X_7_H2o.yaml](../../../../../../data/ingredients/mapped/K2so4_X_7_H2o.yaml) (`kgmicrobe.compound:k2so4_x_7_h2o`, `4` occ, score `54.750`, scorer rank `1,894 / 2,611`)
     - [data/ingredients/mapped/Caso4_X_7_H2o.yaml](../../../../../../data/ingredients/mapped/Caso4_X_7_H2o.yaml) (`kgmicrobe.compound:caso4_x_7_h2o`, `4` occ, score `54.750`, scorer rank `1,893 / 2,611`)
4. **Chemistry Bridge & Delegation (`SPECIATION`) Requirements Across Salts, Hydrates, and Parent-Anchored Records:**
   - Per [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §§7.2, 7.4, each graph's single `INGREDIENT` anchor node must carry `grounding == record.identifier` (the supplied form), and active species must be separate `CHEMICAL` nodes reached via closed `bridge_kind` edges (`HYDRATE_PART`, `ION_PART`, `PROTONATION`, `TAUTOMER`, `STRUCTURAL_FORM`, `FORM_OF_PARENT`, `COMPONENT`) recomputed from committed `mappings/ontology_facts.tsv`, or delegated via `graph_kind: SPECIATION` (`scope_status: NONMECHANISTIC`) to the species' own MIM record.

---

## 6. Spot-Check of Representative Candidates Across Archetypes

Twelve representative records across `E1`, `E2a`, `E2b`, `E3`, and `I8` were inspected against [MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) Section 7 and [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md):

| # | Record File (`data/ingredients/mapped/`) | SHA-256 Digest | Identifier & Mapping Quality | Readiness Score (Scorer Rank / `2,611`) | Cohort | Proposed Native Causal-Graph Structure & Current Blocker |
| :-: | :--- | :--- | :--- | :---: | :---: | :--- |
| 1 | [Mineral_3B_Solution.yaml](../../../../../../data/ingredients/mapped/Mineral_3B_Solution.yaml) | `eff04f2159aaf8dbba19fdb7028199270bdadfdb0e9ea6d2bcdbbc98c43155e9` | `kgmicrobe.ingredient:mineral_3b_solution` (`FALLBACK_REGISTRY`) | `81.500` (`2,611 / 2,611`) | `E1` | **Decomposed `STOCK_SOLUTION` (`9` occ, `5` roles):** Highest readiness score in corpus; if given a graph, uses `graph_kind: SPECIATION` (`scope_status: NONMECHANISTIC`) with `bridge_kind: COMPONENT` (`BFO:0000051`, `assertion_basis: [RECORD_COMPONENT]`) delegating to constituent mineral records. Blocked by B1/B2/B3. |
| 2 | [Biotin.yaml](../../../../../../data/ingredients/mapped/Biotin.yaml) | `26056efadc5e57f081cde6e4ce0c2e25c03530c6d564ef0df25da3bcacb59c30` | `CHEBI:15956` (`EXACT_MATCH`) | `79.500` (`2,599 / 2,611`) | `E1` | **Vitamin cofactor (`2,829` occ):** `graph_kind: COFACTOR_FUNCTION`, `explains: ["nutritional_roles#VITAMIN_SOURCE"]`; `INGREDIENT` anchor `CHEBI:15956` (biotin) -> `MOLECULAR_FUNCTION` transport (`RO:0002020`) / `QUALITY` `COFACTOR_REQ_*` (`MIM.vocab:satisfies_cofactor_requirement`). Blocked by B1/B2/B3. |
| 3 | [Resazurin.yaml](../../../../../../data/ingredients/mapped/Resazurin.yaml) | `b7aee64c3b58a3c1c0f2bb01c7a75e035dbd9a7e036828872a5513b5b5bac59a` | `CHEBI:8806` (`EXACT_MATCH`) | `79.500` (`2,597 / 2,611`) | `E1` | **Redox indicator (`3,671` occ):** `graph_kind: MEDIUM_CONDITIONING`, `scope_status: NONMECHANISTIC`, `explains: ["physicochemical_roles#REDOX_INDICATOR"]`; `INGREDIENT` anchor `CHEBI:8806` (resazurin). Blocked by B1/B2/B3. |
| 4 | [Na2s2o3_X_5_H2o.yaml](../../../../../../data/ingredients/mapped/Na2s2o3_X_5_H2o.yaml) | `9f44114f08227176ff8d8981123a2943407ef1585543287c6e66b1914b0090dd` | `CHEBI:32150` (`EXACT_MATCH`) | `77.000` (`2,584 / 2,611`) | `E1` | **Hydrate salt (`716` occ):** `INGREDIENT` anchor `CHEBI:32150` (sodium thiosulfate pentahydrate) -> `HYDRATE_PART` (`BFO:0000051`) -> anhydrous sodium thiosulfate -> `ION_PART` (`BFO:0000051`, `stoichiometry: 1`) -> `CHEMICAL` thiosulfate(2-) (`CHEBI:26955`) -> Sox oxidation / sulfur assimilation. Blocked by B1/B2/B3. |
| 5 | [Cyanocobalamin.yaml](../../../../../../data/ingredients/mapped/Cyanocobalamin.yaml) | `c5040ab3a4bc376296676ced54da7265cce36b34c573668be6e28592161d260c` | `CHEBI:17439` (`EXACT_MATCH`) | `76.500` (`2,574 / 2,611`) | `E1` | **Corrinoid cofactor (`275` occ):** `graph_kind: COFACTOR_FUNCTION`, `explains: ["nutritional_roles#VITAMIN_SOURCE"]`; `INGREDIENT` anchor `CHEBI:17439` -> `MOLECULAR_FUNCTION` `EC:7.6.2.8` (`RO:0002233` `has input` via `GENERIC_SPECIALISATION` on `CHEBI:140785`). Blocked by B1/B2/B3. |
| 6 | [Na2moo4_X_2_H2o.yaml](../../../../../../data/ingredients/mapped/Na2moo4_X_2_H2o.yaml) | `d8ecba6c664d94d9d0f0da89410808b99c3d6ad4cfeb55f122b5df2d7d8b5612` | `CHEBI:75213` (`EXACT_MATCH`) | `76.500` (`2,548 / 2,611`) | `E1` | **Planned Step 5 Canary (`4,008` occ):** `INGREDIENT` anchor `CHEBI:75213` (sodium molybdate dihydrate) -> `HYDRATE_PART` (`BFO:0000051`, `ONTOLOGY_AXIOM`) -> `CHEBI:75215` (anhydrous) -> `ION_PART` (`BFO:0000051`, `stoichiometry: 1`, `ONTOLOGY_AXIOM`) -> `CHEBI:36264` (molybdate) -> ModABC transport / molybdoenzyme cofactor assembly. Blocked by B1/B2/B3. |
| 7 | [Feso4_X_7_H2o.yaml](../../../../../../data/ingredients/mapped/Feso4_X_7_H2o.yaml) | `becd0250e47dc561b10ebceb0d366018bd4790156c055cd299489f0cb034f172` | `CHEBI:75836` (`SYNONYM_MATCH`) | `75.500` (`2,542 / 2,611`) | `E1` | **Hydrate salt (`2,779` occ):** `INGREDIENT` anchor `CHEBI:75836` (iron(2+) sulfate heptahydrate) -> `HYDRATE_PART` (`BFO:0000051`) -> `CHEBI:75832` (iron(2+) sulfate anhydrous) -> `ION_PART` (`stoichiometry: 1`) -> `CHEBI:29033` (iron(2+)) -> FeoB transport (`TCDB:9.A.8`, `UniProtKB:P33650`). Blocked by B1/B2/B3. |
| 8 | [Mgcl2_X_6_H2o.yaml](../../../../../../data/ingredients/mapped/Mgcl2_X_6_H2o.yaml) | `896ab2f6a5f8eba30d091824988472827f6d10d3eaaa1e82c29bd215e6ac0baa` | `CHEBI:86345` (`EXACT_MATCH`) | `75.500` (`2,541 / 2,611`) | `I8` | **Blocked by `IDENTITY_GATE` A2 (`duplicate_identifier:HYDRATE_FAMILY_UNREVIEWED`):** Shares `CHEBI:86345` with `Magnesium_Chloride.yaml` in [mappings/duplicate_identifier_baseline.tsv](../../../../../../mappings/duplicate_identifier_baseline.tsv); must re-ground `Magnesium_Chloride.yaml` to anhydrous `CHEBI:6636` before `Mgcl2_X_6_H2o.yaml` can anchor a causal graph. |
| 9 | [D-glucose.yaml](../../../../../../data/ingredients/mapped/D-glucose.yaml) | `dd603850555b5735acd54dcc6f4695a23a0d789b120d77000db239427bad0914` | `CHEBI:17634` (`EXACT_MATCH`) | `73.500` (`2,535 / 2,611`) | `E1` | **Structure-less supplied class (`1,250` occ):** Demonstrated in [tests/test_causal_graph_schema.py](../../../../../../tests/test_causal_graph_schema.py#L49-L80): `CHEMICAL` `CHEBI:4167` (D-glucopyranose) `rdfs:subClassOf` (`bridge_kind: STRUCTURAL_FORM`, `ONTOLOGY_AXIOM` + `CHEMICAL_STRUCTURE`) `INGREDIENT` `CHEBI:17634` (D-glucose) -> PTS uptake / glycolysis. Also has `role_lacks_external_evidence:nutritional_roles.ENERGY_SOURCE`. Blocked by B1/B2/B3. |
| 10 | [Na2so4.yaml](../../../../../../data/ingredients/mapped/Na2so4.yaml) | `a58a2bf0cb953270beb578b442267e856098cc72abb3470742c6f6a50b5e2e81` | `CHEBI:32149` (`EXACT_MATCH`) | `70.250` (`2,515 / 2,611`) | `E2b` | **Worked example in [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md) §2 (`1,305` occ):** `INGREDIENT` `CHEBI:32149` (sodium sulfate) -> `ION_PART` (`BFO:0000051`, `stoichiometry: 1`, `CHEMICAL_STRUCTURE`) -> `CHEMICAL` `CHEBI:16189` (sulfate) <- `RO:0002020` (`transports`) `MOLECULAR_FUNCTION` `TCDB:2.A.121` (CysZ family). Also has `evidence: []` on `nutritional_roles#MINERAL_SOURCE`. Blocked by B1/B2/B3. |
| 11 | [2-Hydroxybutyric_Acid_Sodium_Salt.yaml](../../../../../../data/ingredients/mapped/2-Hydroxybutyric_Acid_Sodium_Salt.yaml) | `8a2c69adcb8c2dff48034d0fdb7c5b271f64da8c03fa4bee355cd70ad9957173` | `cas:5094-24-6` (`NARROW_MATCH` -> `CHEBI:1148`) | `54.500` (`1,850 / 2,611`) | `E2a` | **CAS-anchored salt (`0` media occ, `CARBON_SOURCE` computational prediction):** Demonstrates `FORM_OF_PARENT` bridge ([MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7.2): `INGREDIENT` anchor `cas:5094-24-6` -> `skos:broadMatch` (`bridge_kind: FORM_OF_PARENT`, `assertion_basis: [RECORD_SSSOM]`) -> `CHEMICAL` `CHEBI:1148` (2-hydroxybutyric acid). Blocked by B1/B2/B3 + missing external literature (`E2a`). |
| 12 | [Uracil.yaml](../../../../../../data/ingredients/mapped/Uracil.yaml) | `aa1282ae9e8737fa46ae6a24682f90ea29ff40a4251cc7b7fcca3122273ff516` | `CHEBI:17568` (`EXACT_MATCH`) | `27.000` (`761 / 2,611`) | `E3` | **Nucleobase (`35` occ, `0` roles):** Demonstrates `E3` role prerequisite: before authoring a uracil salvage `ASSIMILATION` graph (`UraA` -> `Upp`), `nutritional_roles` / `cellular_metabolic_roles` must be populated with literature-backed role assignments so `explains` can reference them. |

---

## 7. Verification of Contract Invariants Across All Records

| Invariant ([MAPPING_SEMANTICS.md](../../../../../../MAPPING_SEMANTICS.md) §7 & [docs/CAUSAL_GRAPH_CONTRACT.md](../../../../../../docs/CAUSAL_GRAPH_CONTRACT.md)) | Corpus Verification Result |
| :--- | :--- |
| **Identity Gate & Anchor Independence (§7.1 A1–A7)** | Verified: `0` records modified; all `2,956` `identifier` and `ontology_mapping` blocks and all rows in [mappings/ingredient_mappings.sssom.tsv](../../../../../../mappings/ingredient_mappings.sssom.tsv) (`sha256: d5f76fc404967477903fafc79eaba86ecfef9e2c391926ec08c3c1af4a5220b6`) remain untouched (`validate_sssom_invariants.py` passed Rules A, B1, B2, B3, B5, C–L with `0` rejected rows). |
| **Closed Bridge Kinds (§7.2)** | Verified: Hydrate (`HYDRATE_PART`), salt (`ION_PART`), protonation (`PROTONATION`), tautomer (`TAUTOMER`), structural form (`STRUCTURAL_FORM`), SSSOM parent (`FORM_OF_PARENT`), and mixture (`COMPONENT`) bridge requirements are mapped across all eligible cohorts without collapsing distinct chemical forms. |
| **Component Partonomy & Named-Medium Separation (§6 & §7.1 A2)** | Verified: `validate_component_partonomy.py` passed with `0` violations across `2,956` records (`83` decompositions, `502` components). All `127` `NAMED_MEDIUM` records (`26` in `mapped/` + `101` in `unmapped/`) are excluded from `causal_graphs`. |
| **Reciprocal Link Admissibility & Genome Firewall (§7.3 & Contract §§3, 8)** | Verified: Closed schema rules (`test_causal_graph_schema.py` Cases N5, N6, N10, N15) reject `UniProtKB:`, `NCBITaxon:`, and `ncbi.assembly:` node groundings and `TAXON` node types; no unsupported cross-Mech links were fabricated. |
| **Evidence & Scope Gate (Contract §6 G1–G8)** | Verified: Zero unverified or uncited causal edges were authored while `just qc-causal-graphs` and committed snapshots remain `planned`. |
