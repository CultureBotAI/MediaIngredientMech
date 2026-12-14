"""MIM #1638, 2026-12-07: independently adjudicate 32 DSMZ ingredient identities.

Inputs are pinned identifier-only projections, the original compound name and
two reviewed owner lineages. Output is a private case file. An intake decision
does not register a new owner, assign a mapping or approve a source link.
"""

import argparse
import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

from adjudicate_32_dsmz_materials import CATALOG, csvrows, public_ids
from collect_december_material_baseline import CHEBI_PIN
from collect_other_kgm_material_vocabulary import digest
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from review_kgm_original_84_tail import PUBLIC, STAGED, archive_terms, facts
from shortlist_defined_kgm_materials import (
    ROOT_PINS,
    annotations,
    fixed_form,
    identity_key,
    owner_aliases,
    structural_collisions,
    word,
)

EXISTING = "existing_owner_lead"
HOLD = "hold_identity_or_owner"
LOCAL = "propose_new_source_local_unmapped"
DEFINED = "propose_new_defined_material"
# Manually reviewed, literal provider material names. Roles and hashes are checked separately.
DECISIONS = {
    205: (
        "Na3-citrate",
        HOLD,
        [2554, 2928, 3193],
        "The citrate form has multiple registry owners and a withheld ChEBI claim.",
    ),
    228: (
        "Na-aspartate",
        HOLD,
        [1412],
        "The name omits stereochemistry and sodium stoichiometry. The catalogue formula contains two sodium atoms; the existing named owner specifies L form and hydration.",
    ),
    285: (
        "Tris-HCl buffer",
        EXISTING,
        [2553, 3192],
        "The buffer name resolves to the buffer owner. The CAS points at the discrete salt owner and cannot identify the preparation.",
    ),
    418: (
        "Deionized water",
        EXISTING,
        [3220, 963],
        "The grade-specific native name is present; the ordinary water identifier does not independently establish grade.",
    ),
    423: (
        "Sea Salt",
        EXISTING,
        [2247],
        "The broad salt material is already registered under its plural spelling. No artificial or synthetic material is selected.",
    ),
    452: (
        "Tris-HCl",
        EXISTING,
        [3192, 2553],
        "Salt name and CAS point to the registered hydrochloride; keep the buffer separate.",
    ),
    537: (
        "Na-meta silicate",
        EXISTING,
        [2329],
        "The stated metasilicate and provider CAS agree with the existing owner. No hydrate was specified.",
    ),
    594: (
        "Tris HCl",
        HOLD,
        [2553, 3192],
        "An old alias leads to the buffer; the salt CAS and the independent salt name support a second owner.",
    ),
    604: (
        "Na-glycerol phosphate",
        EXISTING,
        [2354],
        "The general sodium glycerophosphate owner exists. The source does not establish a positional isomer or hydrate.",
    ),
    627: (
        "Fe(III)NH4-EDTA",
        EXISTING,
        [3015],
        "The existing owner describes the ammonium salt of ferric EDTA and shares the reported CAS.",
    ),
    710: (
        "(NH4)6Mo7O24",
        HOLD,
        [930, 327, 3029],
        "The literal alias on the diammonium molybdate owner conflicts with the six-ammonium heptamolybdate formula. Existing defined hydrate records do not establish source hydration.",
    ),
    722: (
        "Cheese whey",
        HOLD,
        [2984],
        "An existing undefined-mixture owner carries the unspecified cheese whey key with a source-scoped preferred name. The catalogue alone does not resolve overlap.",
    ),
    787: (
        "Glacial acetic acid",
        EXISTING,
        [252],
        "The disclosed CAS matches the native acetic acid. Keep the grade qualification on the source.",
    ),
    788: (
        "Absolute ethanol",
        EXISTING,
        [1030],
        "The disclosed CAS matches native ethanol. Keep the source grade qualification.",
    ),
    823: (
        "Na2SiO3",
        HOLD,
        [1825, 2329],
        "No hydrate is stated in the name. The existing literal alias belongs to a nonahydrate; the registered generic metasilicate remains separate.",
    ),
    928: (
        "Potassium Phosphate",
        HOLD,
        [612, 1400],
        "The generic phosphate name and the specific monobasic identifier have competing owners. Preserve the existing withheld claim.",
    ),
    936: (
        "Betaine Hydrochloride",
        EXISTING,
        [483],
        "Name and CAS identify the existing hydrochloride record. Its external CAS claim remains withheld.",
    ),
    942: (
        "Potassium Glutamate",
        HOLD,
        [1419],
        "The existing specific owner declares an L monohydrate. The source does not declare either stereochemistry or hydration.",
    ),
    958: (
        "DNA",
        HOLD,
        [918, 1099],
        "The generic catalogue label has multiple ChEBI owner leads and a current withheld claim.",
    ),
    1035: (
        "NaHSeO3",
        LOCAL,
        [],
        "The literal sodium hydrogen selenite material differs from the sodium-free archived hydrogenselenite anion and the registered disodium salts. Keep the source-local owner free of external identifiers.",
    ),
    1036: (
        "Fe(NH4)2(SO4)2 x 12 H2O",
        HOLD,
        [1082],
        "The reported hydration and iron/ammonium stoichiometry lack an independent confirming identity. A general ferrous ammonium sulfate record is insufficient.",
    ),
    1044: (
        "Elemental sulfur",
        HOLD,
        [2427, 2430, 2431],
        "One general sulfur term has multiple candidate owners. The source does not distinguish allotrope.",
    ),
    1118: (
        "Sodium polygalacturonate",
        EXISTING,
        [2082],
        "The exact native material name is present; preserve the specifically withheld external CAS claim.",
    ),
    1289: (
        "Co Carboxylase",
        HOLD,
        [2493],
        "The historical alias leads to thiamine pyrophosphate while the catalogue describes a chloride-containing form. The exact counterion state requires curation.",
    ),
    1323: (
        "Li2B4O7",
        EXISTING,
        [3090],
        "The formula name and the supplied CAS identify the same registered owner.",
    ),
    1331: (
        "L-Ornithine HCl",
        EXISTING,
        [1472],
        "The L hydrochloride is explicit in both the provider label and native name and the supplied CAS matches.",
    ),
    1515: (
        "Carboxymethylcellulose",
        EXISTING,
        [591],
        "A matching native cellulose derivative exists. Preserve the provider spelling without inferring a sodium salt.",
    ),
    1609: (
        "Corn steep liquor",
        EXISTING,
        [2990],
        "A pending registered mixture has the same material name; the provider supplies no external identifier.",
    ),
    1747: (
        "L-Sodium lactate",
        HOLD,
        [1779, 2323],
        "The name and CAS identify two owners in the registry.",
    ),
    1976: (
        "SrSO4",
        EXISTING,
        [3174],
        "The source formula name and CAS agree on the same existing strontium sulfate owner.",
    ),
    2161: (
        "Glutamine",
        HOLD,
        [1458],
        "The source name does not resolve stereochemistry and has multiple whole-name ChEBI matches. A stereospecific native owner cannot settle it.",
    ),
    2437: (
        "Kinetin",
        DEFINED,
        [],
        "Original source name, provider CAS and formula agree with the unique active fixed-structure ChEBI material and the ordinary ingredient endpoint.",
    ),
}
LEGACY = (
    "reports/step7d_mapping_901_20261103/unified-rebuild-v1/output/UNIFIED_INGREDIENT_MAPPING.tsv"
)
PINS = {
    "ordinary": "904fec173117196625edfbf1531f5b84a0dc89cac9f6284b227d17e99825518b",
    "legacy": "f6a8eb844e578d79da9538abf99c244fc25b2c928c50c64c0477b1218092a0f1",
    "compounds": "5401db0bc697249c9b2b0ad0b950fd3c2b7629f0cdd10c7feaf1e40b0a3a4729",
    "baseline": "613ae48c658dd7df11e17a9898812b315aafc32a36c7f7cf6b2d9c4a4a039a6a",
    "identity": "df675c46ebe2648e48538d59c405e082971802634cc25f99c2b4c39aeaceaf15",
    "first": "1e4616d94924d0a77df53c4f5c7a5b23118f2a4321269959078c2acc22c96e99",
    "last": "3a2ba806cdf5bd51d44430ffd64eef35f84541598a1686eeceb2e183f0a76283",
    "decisions": "f1616e0275447b1906d6f08adecca33570b97422806d674054e1d700b6f9818c",
    "initial_14": "69159b4e73a0bdf3334c70e8df71a940cc0c28c5b51c5d6aab256f5d9694f211",
    "catalogue": CATALOG,
    "chebi": CHEBI_PIN,
    "intake": ROOT_PINS["intake"],
}


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def pin(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(a):
    files = {
        "catalogue": a.run / "mediadive-catalog-download.json",
        "chebi": a.chebi,
        "identity": a.run / "mediadive-32/identity-evidence.json",
        "legacy": a.pending / LEGACY,
        "ordinary": a.ordinary,
        "compounds": a.compounds,
        "intake": a.run / "intake/summary.json",
        "baseline": a.run / "source-inputs/baseline.tsv",
        "first": a.run / "second-cohort/first-42.json",
        "last": a.run / "second-cohort/last-42.json",
        "decisions": a.decisions,
        "initial_14": a.run / "defined-substrate-batch/applied.json",
    }
    for key, file in files.items():
        digest(file, PINS[key])
    intake = json.loads(files["intake"].read_bytes())
    aliases, names, rejects, structures = owner_aliases(a.pending, intake, a.decisions)
    by_id = {r["source_id"]: r for r in json.loads(files["identity"].read_bytes())}
    catalog = {
        r["id"]: (i, r) for i, r in enumerate(json.loads(files["catalogue"].read_bytes())["data"])
    }
    original = json.loads(a.compounds.read_bytes())
    before = {r["source_id"]: (i, r) for i, r in enumerate(csvrows(a.ordinary), 2)}
    baseline = {
        r["source_id"]: (i, r)
        for i, r in enumerate(csvrows(files["baseline"]), 2)
        if r["producer"] == "MediaDive"
    }
    legacy = defaultdict(list)
    for line, item in enumerate(csvrows(files["legacy"]), 2):
        if item["ingredient_name"] in {c[0] for c in DECISIONS.values()}:
            legacy[item["ingredient_name"]].append(
                {
                    "line": line,
                    "term_id": item["chebi_id"],
                    "prior_owner": item["mim_id"],
                    "status": item["mapping_status"],
                }
            )
    ids = json.loads(files["initial_14"].read_bytes())["new_owners"]
    targets14 = set(ids.values()) | {"CHEBI:30860"}
    reviewed = json.loads(files["first"].read_bytes()) + json.loads(files["last"].read_bytes())
    positive = [r for r in reviewed if r["decision"] == "ADMIT"]
    check(
        len(reviewed) == 84 and len(positive) == 59 and len(targets14) == 14,
        "Additional registered/qualified cohorts differ",
    )
    targets = {r["chebi_id"] for r in reviewed} | targets14
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?immutable=1&mode=ro", uri=True) as db:
        meta = annotations(db, targets | {"CHEBI:27407", "CHEBI:29924"})
        new_identifiers, new_names, new_keys = set(), set(), set()
        for cid in targets:
            material = meta[cid]
            new_identifiers.update(
                identity_key(v)
                for v in {cid} | material["oio:hasDbXref"] | material["oio:hasAlternativeId"]
            )
            new_names.update(
                word(v) for v in material["rdfs:label"] | material["oio:hasExactSynonym"]
            )
            new_keys.update(material["chemrof:inchi_key_string"])
        kine = meta["CHEBI:27407"]
        raw = facts(db, "CHEBI:27407")
        parsed = Chem.MolFromInchi(next(iter(kine["chemrof:inchi_string"])))
        check(
            parsed is not None
            and Chem.MolToInchiKey(parsed) == "QANMHLXAZMSUEX-UHFFFAOYSA-N"
            and kine["chemrof:inchi_key_string"] == {"QANMHLXAZMSUEX-UHFFFAOYSA-N"}
            and rdMolDescriptors.CalcMolFormula(parsed) == "C10H9N5O"
            and Chem.GetFormalCharge(parsed) == 0,
            "Frozen official Kinetin InChI does not corroborate its identity",
        )
        smiles_state = fixed_form(kine)
        check(
            smiles_state in {"", "unreadable_structure"},
            "Kinetin serializations specify conflicting chemical structures",
        )
        check(
            kine["rdfs:label"] == {"kinetin"}
            and "cas:525-79-1" in kine["oio:hasDbXref"]
            and raw["chemrof:generalized_empirical_formula"] == {"C10H9N5O"}
            and not (raw["owl:deprecated"] - {"false", "0"})
            and not raw["IAO:0100001"]
            and not structural_collisions(db, meta, {"CHEBI:27407"}),
            "Kinetin structure/form is ambiguous",
        )
        check(
            facts(db, "CHEBI:29924")["chemrof:generalized_empirical_formula"] == {"HO3Se"}
            and meta["CHEBI:29924"]["rdfs:label"] == {"hydrogenselenite"},
            "Historical anion identity changed",
        )
        cas_to_terms = defaultdict(set)
        relevant_cas = {
            r["provider_ids"]["CAS-RN"] for r in by_id.values() if "CAS-RN" in r["provider_ids"]
        }
        for term, handle in db.execute(
            "SELECT subject,value FROM statements WHERE predicate='oio:hasDbXref' AND value IN ("
            + ",".join("?" for _ in relevant_cas)
            + ")",
            tuple(sorted(relevant_cas)),
        ):
            cas_to_terms[handle].add(term)
    shared_terms = {
        1035: {
            "NaHSeO3",
            "sodium hydrogenselenite",
            "sodium hydrogen selenite",
            "sodium biselenite",
            "monosodium selenite",
            "sodium hydroselenite",
            "cas:7782-82-3",
            "7782-82-3",
            "pubchem.compound:23669629",
            "mediadive.ingredient:1035",
        },
        2437: {
            "kinetin",
            "CHEBI:27407",
            "525-79-1",
            "cas:525-79-1",
            "pubchem.compound:3830",
            "mediadive.ingredient:2437",
        }
        | kine["oio:hasAlternativeId"]
        | kine["chemrof:inchi_key_string"]
        | kine["oio:hasExactSynonym"],
    }
    # Check curated records and substantive holds in both lineages separately from provider captures and derived indexes.
    archive = {
        ref: archive_terms(a.repo, ref, set.union(*shared_terms.values()))
        for ref in (PUBLIC, STAGED)
    }
    existing_ids = {r["mim_id"] for r in csvrows(a.pending / "data/ids/mim_id_registry.tsv")}
    assert len(existing_ids) == 3368
    review = []
    check(
        set(by_id) == {"mediadive.ingredient:" + str(i) for i in DECISIONS},
        "Closed provider set differs",
    )
    for n, (label, status, owners, reason) in DECISIONS.items():
        if a.only and n != a.only:
            continue
        sid = "mediadive.ingredient:" + str(n)
        position, entry = catalog[n]
        br, ordinary = before[sid]
        line, base = baseline[sid]
        data = by_id[sid]
        orig = original[str(n)]
        check(
            entry["name"] == label
            and orig["compound_id"] == n
            and orig["compound"] == label
            and base["role"] == "medium_ingredient"
            and base["target_id"] == ordinary["ordinary_candidate_endpoints"],
            "Source name/role/ordinary disagreement: " + sid,
        )
        owner_ids = [f"MIM:{o:07d}" for o in owners]
        check(set(owner_ids) <= existing_ids, "Unknown owner")
        fields = {
            "source_id": sid,
            "source_label": label,
            "source_role": "medium_ingredient",
            "decision": status,
            "reviewed_owner_leads": owner_ids,
            "clinical_or_external_assertions_added": 0,
            "stable_ids_allocated": 0,
            "reason": reason,
            "catalogue_item_pointer": f"/data/{position}",
            "before_image_pointer": "/" + str(n),
            "catalogue_identifiers": public_ids(entry),
            "source_name_sha256": data["provider_name_sha256"],
            "baseline_line": line,
            "ordinary_line": br,
            "ordinary_existing_endpoint": base["target_id"],
            "ordinary_observation_count": int(ordinary["occurrences"]),
            "documented_withholds": data["withheld"],
            "legacy_role_rows": legacy[label],
            "official_frozen_chebi_cas_index_hits": sorted(
                cas_to_terms.get(public_ids(entry).get("CAS-RN", ""), set())
            ),
            "external_id_suggestion": None,
        }
        if n in shared_terms:
            terms = shared_terms[n]
            add = (
                ({"CHEBI:27407"} | kine["oio:hasAlternativeId"] | kine["oio:hasDbXref"])
                if n == 2437
                else set()
            )
            handles = set(public_ids(entry).values()) | {base["target_id"]} | add
            synonyms = (
                kine["oio:hasExactSynonym"] | kine["rdfs:label"]
                if n == 2437
                else {
                    "sodium hydrogenselenite",
                    "sodium hydrogen selenite",
                    "sodium biselenite",
                    "monosodium selenite",
                    "sodium hydroselenite",
                }
            )
            check(
                not any(
                    aliases[identity_key(t)]
                    or identity_key(t) in rejects
                    or identity_key(t) in new_identifiers
                    for t in handles
                )
                and not any(names[word(t)] or word(t) in new_names for t in synonyms | {label}),
                "Direct owner/hold on proposed material",
            )
            if n == 2437:
                check(
                    not any(
                        structures[k] or k in new_keys
                        for k in kine["chemrof:inchi_key_string"] | kine["chemrof:inchi_string"]
                    ),
                    "Kinetin owner shares structure",
                )
                check(
                    data["unique_chemical_name_terms"] == ["CHEBI:27407"]
                    and cas_to_terms["cas:525-79-1"] == {"CHEBI:27407"}
                    and entry["formula"] == "C10H9N5O",
                    "Independent chemistry disagrees",
                )
                fields["external_id_suggestion"] = "CHEBI:27407"
                fields["structure_evidence"] = {
                    "official_inchi_roundtrip": True,
                    "formula_charge_and_key_agree": True,
                    "fixed_chebi_smiles_result": smiles_state or "passed",
                    "inchi_key": "QANMHLXAZMSUEX-UHFFFAOYSA-N",
                    "exact_external_assertion_authorized": False,
                }
            else:
                check(
                    legacy[label]
                    and {r["term_id"] for r in legacy[label]} == {"CHEBI:29924"}
                    and not cas_to_terms["cas:7782-82-3"],
                    "Sodium salt discrepancy is no longer bounded",
                )
                fields["competing_owner_boundaries"] = [
                    "MIM:0001821",
                    "MIM:0001822",
                    "MIM:0001823",
                    "MIM:0002252",
                ]
            hits = {
                ref: sorted({p for t in terms for p in archive[ref][t.casefold()]})
                for ref in archive
            }
            substantive = {
                ref: [p for p in paths if p.startswith(("data/ingredients/", "data/ids/"))]
                for ref, paths in hits.items()
            }
            check(not any(substantive.values()), "Direct source hit in a native owner or registry")
            fields["archival_filename_matches_by_revision"] = hits
        review.append(fields)
    result = {
        "scope": "Administrative ingredient identity review only; source observations, owner allocations and external mappings require their own admission.",
        "input_sha256": PINS,
        "original_public_owners": 2956,
        "pending_native_owners": 3368,
        "first_additional_owners": 14,
        "second_additional_admissions_screened": 59,
        "complete_second_roster_screened": 84,
        "cohort_size": 32,
        "reviewed": len(review),
        "dispositions": dict(Counter(r["decision"] for r in review)),
        "cases": review,
    }
    with a.out.open("x", encoding="utf-8") as dest:
        json.dump(result, dest, indent=2, sort_keys=True, ensure_ascii=False)
        dest.write("\n")
    check(json.loads(a.out.read_bytes()) == result, "Persisted final report failed readback")
    print(
        json.dumps(
            {
                "output_sha256": pin(a.out),
                "reviewed": len(review),
                "decisions": result["dispositions"],
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("run", "repo", "pending", "decisions", "chebi", "compounds", "ordinary", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--only", type=int, choices=sorted(DECISIONS))
    run(ap.parse_args())
