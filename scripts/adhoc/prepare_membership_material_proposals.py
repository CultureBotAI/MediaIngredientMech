"""Prepare native MIM intake proposals for #1799 from authenticated historical cases, 2026-12-09.

Use 9,980 committed MIM records, both native ID ledgers and canonical row dispositions.
Exercise the normal in-memory allocation and schema validation for proposed new records.
Emit review material only, omitting unallocated identifiers from the proposed native records.
"""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import yaml

from mediaingredientmech.stable_ids import (
    LIFECYCLE_PATH,
    REGISTRY_PATH,
    allocate_ids,
    parse_registry,
    validate_records,
)
from mediaingredientmech.validation.write_validated import validate_ingredient
from scripts.adhoc import audit_culturemech_membership_exclusions as prior
from scripts.adhoc import inspect_membership_material_intake as source
from scripts.demote_alphabet_letter_mapping import next_unmapped_id

# Source-material disposition. Each row identifies one original source case by its exact label.
CASES = {
    "Methoxyacetate": (
        "new_owner_proposal",
        None,
        "The archived DSMZ excerpt retained in CultureMech names methoxyacetate. The supplied form and counterion are unspecified. This source-named material proposal does not assert an external chemical identity.",
    ),
    "ATP": (
        "hold_supplied_form",
        None,
        "The source names ATP. Its provider-supplied counterion and protonation state are unspecified.",
    ),
    "Selenic acid": (
        "existing_owner_proposal",
        "MIM:0002901",
        "KOMODO names Se-acid. CultureMech normalized it to selenic acid. In the corresponding source context DSMZ uses the same literal constituent and points to ingredient 914, the original provider ID in UNMAPPED MIM:0002901. Review the source-material link to this existing owner. Preserve its UNMAPPED state and all historical holds.",
    ),
    "Zinc": (
        "hold_supplied_form",
        None,
        "The source label names zinc. It does not distinguish the metal, a salt, or the divalent aqueous ion.",
    ),
    "TeO": (
        "hold_conflicting_chemical",
        None,
        "The literal oxide label conflicts with the elemental tellurium identifier. The oxide stoichiometry requires original-provider verification.",
    ),
    "Cefsulodin": (
        "hold_supplied_form",
        None,
        "The generic label and free-compound annotation do not establish the sodium salt hydrate recorded in MIM.",
    ),
    "ACES (N-(2-Acetamido)-2-aminoethanesulfonic acid)": (
        "existing_owner_proposal",
        "MIM:0001745",
        "The source spells out the systematic chemical name of the selected owner. MIM:0000247 is a rejected duplicate record with an active registry ID and no lifecycle redirect. The broader source ChEBI class is retained separately.",
    ),
    "ACES buffer": (
        "hold_supplied_form",
        None,
        "The active neat ACES substance is related. The buffer label and grouping-class annotation leave the supplied preparation unresolved.",
    ),
    "Deferoxamine mesylate salt": (
        "new_owner_proposal",
        None,
        "The source explicitly names the mesylate. The free parent and the desferrioxamine class have different scopes.",
    ),
    "Tricine (pH 8)": (
        "hold_preparation",
        None,
        "Sigma T5816 identifies the constituent reagent MIM:0002542. The current source rejection holds the pH-qualified preparation identity.",
    ),
    "Cobalt ion": (
        "hold_supplied_form",
        None,
        "A cobalt ion is named. Its oxidation state and supplied counterion remain ambiguous at the provider-material level.",
    ),
    "Magnesium citrate": (
        "hold_supplied_form",
        None,
        "Magnesium dihydroxide conflicts with citrate. The ingredient label omits the stoichiometry needed to select magnesium hydrogen citrate or trimagnesium dicitrate.",
    ),
    "Disodium hydrogen phosphate dodecahydrate": (
        "existing_owner_proposal",
        "MIM:0001806",
        "The original label specifies disodium hydrogenphosphate with twelve waters. The native owner identifies this salt hydrate. The upstream phosphatidylcholine identifier conflicts with the source.",
    ),
}
BOUNDARIES = {
    "CHEBI:18170": ["MIM:0002901", "MIM:0002251"],
    "CHEBI:3507": ["MIM:0000641"],
    "CHEBI:39061": ["MIM:0001745", "MIM:0000247"],
    "CHEBI:4356": ["MIM:0000920"],
    "CHEBI:46760": ["MIM:0002542"],
    "CHEBI:6637": ["MIM:0001669"],
    "CHEBI:86416": ["MIM:0001806"],
    "CHEBI:30452": ["MIM:0003187"],
}
AUTHORITY = {
    "CHEBI:86416": ["91259"],
    "CHEBI:39061": ["39060"],
    "CHEBI:6637": ["131389", "131391"],
    "CHEBI:3507": ["31380"],
    "CHEBI:4356": ["50453"],
    "CHEBI:46760": ["39063"],
}
ALTERNATE_PINS = {
    "91259": "ceb0ca803b94094f67e2d1da8ee07d8921bc54b545c840b809b0080a49fad60b",
    "39060": "94a36fa082dd852ce1cffb8f0b328a51922dd5d0a52b6bfe2b3d73d738cdee2c",
    "39063": "c02b7a3acb3e49984830f94d4b869b02ea794355481cb26329de9deb382418f9",
    "131389": "099c5b142b162aff69507c5baf6a5de1119d2938116fe40d1a8079885128576b",
    "131391": "3ffb28ea0ad64538c79ab07ade24f40621d29c72652d4ed79aa30d36b703ebfb",
    "31380": "61b8d94084f667f6fdd0c04789678d0efa8273ec3dec122283a0bbbc6cc6feb5",
    "50453": "e548a9110d6f5ab1c49dc1e3b8e2ed9408193ed14308564cba2d258ebfcf319e",
    "CID62881": "486a3ed4fc4122aadbb4737c633dc19dfc75091b6866a7fbc9482d6f0caaded1",
}
NEW = {
    "Methoxyacetate": (
        "Methoxyacetate",
        ["methoxyacetate", "2-methoxyacetate", "2-methoxyacetate(1-)"],
    ),
    "Deferoxamine mesylate salt": (
        "Deferoxamine_mesylate_salt",
        [
            "deferoxamine mesylate",
            "desferrioxamine B mesylate",
            "deferoxamine mesilate",
            "138-14-7",
            "pubchem.compound:62881",
        ],
    ),
}


def freeze_authorities(directory, cases):
    pins = {
        sid.split(":")[1]: case["source_chemical"]["original_response_sha256"]
        for sid, case in cases.items()
    }
    for sid in cases:
        for accession in AUTHORITY.get(sid, []):
            pins[accession] = ALTERNATE_PINS[accession]
    if "CHEBI:4356" in cases:
        pins["CID62881"] = ALTERNATE_PINS["CID62881"]
    frozen = {}
    for accession, digest in pins.items():
        raw = (directory / (accession + ".json")).read_bytes()
        prior.verify(
            prior.sha(raw) == digest, "chemical authority bytes differ: " + accession
        )
        frozen[accession] = raw
    return frozen


def real_owner_index():
    records, digests, by_id = {}, {}, {}
    index = defaultdict(set)
    for path, raw in prior.owner_records():
        record = yaml.load(raw, Loader=yaml.CSafeLoader)
        records[path], digests[path] = record, prior.sha(raw)
        mid = record["mim_id"]
        prior.verify(mid not in by_id, "duplicate owner id")
        by_id[mid] = path
        mapping = record.get("ontology_mapping") or {}
        props = record.get("chemical_properties") or {}
        values = [
            record["preferred_term"],
            record.get("identifier"),
            mapping.get("ontology_id"),
            mapping.get("ontology_label"),
            props.get("cas_rn"),
            props.get("inchi"),
            props.get("inchi_key"),
            *record.get("legacy_identifiers", []),
        ]
        for item in record.get("additional_ontology_mappings") or []:
            values.extend([item.get("ontology_id"), item.get("ontology_label")])
        for item in record.get("synonyms") or []:
            values.append(item.get("synonym_text"))
        for item in record.get("supplied_form") or []:
            values.extend([item.get("form_label"), item.get("cas_rn")])
        for v in values:
            if v:
                index[str(v).strip().casefold()].add(mid)
    prior.verify(
        prior.sha(prior.compact(digests).encode()) == prior.CATALOG,
        "different current inventory",
    )
    return records, digests, by_id, index


def canonical(by_id):
    raw = source.snapshot(prior.ROOT, prior.MIM, prior.DECISIONS)
    prior.verify(prior.sha(raw) == prior.REVIEW_SHA, "wrong current row review")
    rows = prior.tsv(source.snapshot(prior.ROOT, prior.MIM, prior.SSSOM))
    owners, index = defaultdict(list), defaultdict(set)
    for pos, (row, decision) in enumerate(
        zip(rows, json.loads(raw)["decisions"], strict=True), 1
    ):
        mid = row["subject_id"]
        prior.verify(
            decision["source_position"] == pos
            and decision["owner_record"] == by_id[mid]
            and prior.sha(prior.compact(row).encode()) == decision["row_sha256"],
            "canonical decision differs",
        )
        owners[mid].append(
            {k: decision[k] for k in ("source_position", "row_sha256", "disposition")}
            | {k: row[k] for k in ("predicate_id", "object_id")}
        )
        for term in [row["object_id"], row["object_label"], *row["other"].split("|")]:
            index[term.strip().casefold()].add(mid)
    return owners, index


def pinned_document(path, expected):
    raw = path.read_bytes()
    observed = prior.sha(raw)
    prior.verify(observed == expected, "unexpected original evidence: " + str(path))
    return json.loads(raw), observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("current", "historical", "authority", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--only", help="inspect one current source identifier")
    args = parser.parse_args()
    current, current_sha = pinned_document(
        args.current, "60eebb99a38ae748cb6c166b88fa5124374d2a71c3e0a6feb322d058ee06f469"
    )
    history, history_sha = pinned_document(
        args.historical,
        "335731546811603521f88dd9043d8cfd0763e68bd08faf6929a197e611b7c57e",
    )
    selection = (
        current["cases"] if not args.only else {args.only: current["cases"][args.only]}
    )
    authorities = freeze_authorities(args.authority, selection)
    records, digests, by_id, index = real_owner_index()
    canonical_rows, canonical_index = canonical(by_id)
    rr = {
        str(p): source.snapshot(prior.ROOT, prior.MIM, str(p))
        for p in (REGISTRY_PATH, LIFECYCLE_PATH)
    }
    registry = parse_registry(rr[str(REGISTRY_PATH)], rr[str(LIFECYCLE_PATH)])
    validate_records(registry, records)
    cases, proposed, seen = [], {}, set()
    for sid, case in selection.items():
        raw_authority = json.loads(authorities[sid.split(":")[1]])
        for label in sorted({r["label"] for r in case["originals"]}):
            action, selected, explanation = CASES[label]
            hist = [
                r
                for r in history["matches"]
                if r["source_id"] == sid and r["historical_source_label"] == label
            ]
            occurrence_hashes = sorted(
                r["source_component_sha256"]
                for r in case["originals"]
                if r["label"] == label
            )
            full_case = {r["combined_source_id"] for r in hist}
            prior.verify(
                len(full_case) == 1
                and all(
                    r["same_component_bytes"]
                    and r["old_disposition"] == "WITHHOLD"
                    and r["historical_owner"] == "source/bundle/manifest.json"
                    for r in hist
                )
                and sorted(r["historical_component_sha256"] for r in hist)
                == occurrence_hashes,
                "original historical cases and current occurrence coordinates differ",
            )
            (sid_ref,) = full_case
            prior.verify(sid_ref not in seen, "historical entity split")
            seen.add(sid_ref)
            denominators = {r["historical_case_occurrences"] for r in hist}
            prior.verify(
                len(denominators) == 1, "inconsistent original source denominator"
            )
            (full_count,) = denominators
            prior.verify(
                full_count >= len(hist), "selected more than original source population"
            )
            if selected and len(hist) != full_count:
                raise ValueError(
                    "a whole-source owner proposal requires its complete original population"
                )
            native = {
                "source_position": int(hist[0]["combined_position"]),
                "owner_record": by_id[selected] if selected else None,
                "holds": [explanation],
                "primary": None,
                "skeptic": None,
            }
            result = {
                "source_id": sid_ref,
                "upstream_chemical_id": sid,
                "source_label": label,
                "historical_case_id": hist[0]["case_id"],
                "historical_decision_sha256": hist[0]["binding_decision_sha256"],
                "original_components_sha256": occurrence_hashes,
                "observed_occurrences": len(hist),
                "all_historical_case_occurrences": full_count,
                "historical_disposition": "WITHHOLD",
                "proposed_action": action,
                "reason": explanation,
                "candidate_owner": selected,
                "native_source_case_for_inspection": native,
                "current_source_holds": case["source_holds"],
                "scope_owners": [],
                "chemical_authorities": [case["source_chemical"]]
                + [
                    source.authority_bytes(authorities[n], "CHEBI:" + n)
                    for n in AUTHORITY.get(sid, [])
                ],
            }
            if "provider_material_evidence" in case:
                result["provider_material_evidence"] = case[
                    "provider_material_evidence"
                ]
            for mid in BOUNDARIES.get(sid, []):
                path = by_id[mid]
                record = records[path]
                result["scope_owners"].append(
                    {
                        "id": mid,
                        "record": path,
                        "owner_sha256": digests[path],
                        "label": record["preferred_term"],
                        "identifier": record["identifier"],
                        "mapping_status": record["mapping_status"],
                        "registry_state": registry.states[mid][0],
                        "canonical_rows": canonical_rows[mid],
                    }
                )
            if selected:
                owner_record = records[by_id[selected]]
                expected_status = "UNMAPPED" if selected == "MIM:0002901" else "MAPPED"
                prior.verify(
                    owner_record["mapping_status"] == expected_status
                    and registry.states[selected][0] == "active",
                    "proposed owner status or registry state differs",
                )
                if selected == "MIM:0002901":
                    prior.verify(
                        owner_record["preferred_term"] == "Se-acid"
                        and "(source_id=mediadive.ingredient:914)" in owner_record["notes"],
                        "existing owner lacks the original provider identity",
                    )
                    result["constituent_comparison"] = {
                        "evidence_pr": "https://github.com/CultureBotAI/MediaIngredientMech/pull/1814",
                        "operator_commit": "138a19509acb3ed66f7c2f1e8af8d4b994d1c09a",
                        "aggregate_receipt_sha256": "5cbf7d88d50ae76d1c8501f4430c96ad1b8336a624c67220ab00d3cb11fbd011",
                        "provider_ingredient": "mediadive.ingredient:914",
                        "scope": "selected_constituent_only",
                    }
            if action == "new_owner_proposal":
                slug, names = NEW[label]
                keys = [*names, label]
                if sid != "CHEBI:4356":
                    keys.extend(
                        [
                            sid,
                            *case["source_chemical"]["cas"],
                            case["source_chemical"]["inchi_key"],
                            raw_authority["default_structure"]["standard_inchi"],
                        ]
                    )
                else:
                    raw = authorities["CID62881"]
                    (alt,) = json.loads(raw)["PropertyTable"]["Properties"]
                    prior.verify(
                        alt["CID"] == 62881
                        and alt["MolecularFormula"] == "C26H52N6O11S"
                        and alt["Title"].casefold() == "deferoxamine mesylate",
                        "wrong salt",
                    )
                    keys.append(alt["InChIKey"])
                    result["mesylate_authority"] = {
                        "url": "https://pubchem.ncbi.nlm.nih.gov/compound/62881",
                        "sha256": prior.sha(raw),
                        **alt,
                    }
                hits = {}
                for key in keys:
                    found = index[key.casefold()] | canonical_index[key.casefold()]
                    if found:
                        hits[key] = sorted(found)
                result["duplicate_screen"] = {
                    "examined_keys": sorted(set(keys)),
                    "hits": hits,
                }
                prior.verify(
                    not hits,
                    "existing exact identity evidence needs review: " + str(hits),
                )
                path = "data/ingredients/unmapped/" + slug + ".yaml"
                prior.verify(path not in records, "existing proposed record path")
                record = {
                    "preferred_term": label,
                    "mapping_status": "UNMAPPED",
                    "ingredient_type": "SINGLE_INGREDIENT",
                    "notes": "CultureMech source-material proposal. " + explanation,
                }
                proposed[path] = record
                result["proposed_record_path"] = path
                result["proposed_record_fields"] = record.copy()
            cases.append(result)
    prior.verify(bool(cases), "empty selection")
    if proposed:
        drafts = {}
        known = list(records.values())
        for p, fields in sorted(proposed.items()):
            r = {**fields, "identifier": next_unmapped_id(known)}
            known.append(r)
            drafts[p] = r
        plan = allocate_ids(registry, drafts, minted_on="2026-12-09")
        for p, r in drafts.items():
            r["mim_id"] = plan.assignments[p]
            errors = validate_ingredient(r)
            prior.verify(not errors, f"schema rejected proposal {p}: {errors}")
        validate_records(plan.registry, {**records, **drafts})
    out = {
        "status": "proposed_for_review",
        "native_owner_count": len(records),
        "native_record_inventory_sha256": prior.CATALOG,
        "canonical_review_sha256": prior.REVIEW_SHA,
        "ledger_inputs": {k: prior.sha(v) for k, v in rr.items()},
        "current_input_sha256": current_sha,
        "original_case_rejoin_sha256": history_sha,
        "new_records_passing_native_in_memory_validation": len(proposed),
        "persisted_ids": 0,
        "admitted_bindings": 0,
        "cases": sorted(
            cases,
            key=lambda c: c["native_source_case_for_inspection"]["source_position"],
        ),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(out, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
