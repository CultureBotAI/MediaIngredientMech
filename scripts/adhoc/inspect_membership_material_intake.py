"""Inspect the #1799 original material occurrences and matching native evidence, 2026-12-09.

Inputs are the frozen occurrence table and receipt, original CultureMech and MIM Git blobs,
and official ChEBI JSON. Output excludes concentrations and formulation text. A source
decision can only be made after a separate independent review.
"""

import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import yaml

from scripts import reviewed_recipe_membership as membership
from scripts.adhoc import audit_culturemech_membership_exclusions as prior

ROOT = prior.ROOT
DIRECTORY = Path("reports/successor_unified_20261208/membership-exclusions")
PRIOR = "a29f03093f6d205f4abf83963fab602c10615630cb6867cf617559e2849ed5cc"
SOURCE_HOLDS = "mappings/unified_mapping_rejections.tsv"
SUFFIX = "data/normalized_yaml/"
CAS = re.compile(r"(?<!\d)\d{2,7}-\d\d-\d(?!\d)")
FORM = re.compile(
    r"\b(?:monohydrate|dihydrate|dodecahydrate|hexahydrate|anhydrous|monosodium|disodium|trisodium|trimagnesium|mesylate|methanesulfonate|cation|free acid|sodium salt|hydrated|commercial|zinc chloride|cobalt chloride|tellurium dioxide)\b",
    re.I,
)


def snapshot(root, revision, name):
    return prior.git(root, "show", revision + ":" + name)


def authority(directory, identifier):
    accession = identifier.split(":")[1]
    return authority_bytes((directory / (accession + ".json")).read_bytes(), identifier)


def authority_bytes(raw, identifier):
    accession = identifier.split(":")[1]
    parsed = json.loads(raw)
    prior.verify(
        parsed["id"] == int(accession) and parsed["chebi_accession"] == identifier,
        "unexpected authority accession",
    )
    return {
        "id": identifier,
        "label": parsed["ascii_name"] or parsed["name"],
        "url": "https://www.ebi.ac.uk/chebi/CHEBI:" + accession,
        "original_response_sha256": prior.sha(raw),
        "inchi_key": (parsed["default_structure"] or {}).get("standard_inchi_key"),
        "cas": sorted(
            {
                v["accession_number"]
                for v in parsed["database_accessions"].get("CAS", [])
            }
        ),
        "formula": (parsed["chemical_data"] or {}).get("formula"),
        "charge": (parsed["chemical_data"] or {}).get("charge"),
    }


def original(row, cm):
    name = SUFFIX + row["source_path"]
    raw = snapshot(cm, prior.CM, name)
    doc = yaml.load(raw, Loader=yaml.CSafeLoader)
    obj = doc
    for token in row["component_field"].split("/"):
        obj = obj[int(token)] if isinstance(obj, list) else obj[token]
    component = obj[int(row["component_index"])]
    prior.verify(
        component == json.loads(row["ingredient_json"])
        and doc["id"] == row["recipe_id"],
        "original occurrence differs from the frozen CultureMech component",
    )
    descriptor = [
        row["source_path"],
        row["recipe_id"],
        row["component_field"],
        int(row["component_index"]),
        component,
    ]
    occurrence = {
        "source_record_id": row["recipe_id"],
        "component_field": row["component_field"],
        "component_index": int(row["component_index"]),
        "file_sha256": prior.sha(raw),
        "source_component_sha256": prior.sha(prior.compact(descriptor).encode()),
        "source_occurrence_sha256": prior.sha(prior.compact(row).encode()),
        "label": row["preferred_term"],
        "local_identifier": row["local_identifier"],
        "source_compound_id": row["source_compound_id"],
        "resolution_source": row["resolution_source"],
        "component_term": component.get("term"),
        "component_keys": sorted(component),
    }
    return occurrence, component


def inspect(args):
    source = (ROOT / DIRECTORY / "evidence.json").read_bytes()
    prior.verify(prior.sha(source) == PRIOR, "unexpected exclusion evidence")
    selected = {
        r["source_id"]: r
        for r in json.loads(source)["identifiers"]
        if r["evidence_lane"] == "no_literal_native_or_canonical_match"
    }
    prior.verify(len(selected) == 12, "wrong material population")
    if args.only:
        selected = {args.only: selected[args.only]}
    scope_raw = (args.source_dir / "reviewed-actual.json").read_bytes()
    prior.verify(
        prior.sha(scope_raw) == membership.RECEIPT_SHA, "different reviewed membership"
    )
    scope = json.loads(scope_raw)
    results = {sid: [] for sid in selected}
    original_evidence = defaultdict(list)
    labels = {name for r in selected.values() for name in r["source_names"]}
    all_label_rows = Counter()
    for row, endpoint, reviewed in membership.occurrences(
        args.source_dir / "ingredient_occurrences.tsv", scope
    ):
        if row["preferred_term"] in labels:
            all_label_rows[row["preferred_term"]] += 1
        if endpoint in selected:
            prior.verify(not reviewed, "unexpected membership decision")
            occ, rec = original(row, args.culturemech)
            results[endpoint].append(occ)
            original_evidence[endpoint].append(rec)
    ledger = snapshot(ROOT, prior.MIM, SOURCE_HOLDS)
    rejections = list(prior.tsv(ledger))
    output = {}
    for sid, reference in selected.items():
        rows, originals = results[sid], original_evidence[sid]
        prior.verify(
            len(rows) == reference["occurrences"]
            and len({r["source_record_id"] for r in rows})
            == reference["distinct_recipes"],
            "occurrence counts changed",
        )
        source_names = {r["label"] for r in rows}
        source_holds = [r for r in rejections if r["ingredient_name"] in source_names]
        source_text = [
            prior.compact(
                {k: c.get(k) for k in ("preferred_term", "notes", "source", "evidence")}
            )
            for c in originals
        ]
        proof = {
            "originals": rows,
            "literal_source_form_tokens": sorted(
                {m.casefold() for s in source_text for m in FORM.findall(s)}
            ),
            "literal_source_cas_tokens": sorted(
                {m for s in source_text for m in CAS.findall(s)}
            ),
            "source_label_population_all_endpoints": {
                s: all_label_rows[s] for s in sorted(source_names)
            },
            "authorization": "unreviewed",
            "source_chemical": authority(args.authority, sid),
            "source_holds": [
                {
                    "label": r["ingredient_name"],
                    "rejected_id": r["rejected_id"],
                    "legacy_owner": r["mim_id"],
                    "full_row_sha256": prior.sha(prior.compact(r).encode()),
                }
                for r in source_holds
            ],
        }
        if sid == "CHEBI:18170":
            (descriptor,) = originals
            note = descriptor["notes"]
            prior.verify(
                "Se-acid" in note and "normalized here as Selenic acid" in note,
                "upstream and normalized selenium names require reassessment",
            )
            proof["provider_material_evidence"] = {
                "provider": "KOMODO",
                "source_record": "Medium 2075",
                "material_wording": "Se-acid",
                "normalized_label": descriptor["preferred_term"],
                "scope": "oxidation_state_unspecified",
                "source_note_sha256": prior.sha(note.encode()),
            }
        if sid == "CHEBI:4356":
            (descriptor,) = originals
            note = descriptor["notes"]
            prior.verify(
                "NBRC Medium 1265 specifies" in note
                and "Deferoxamine mesylate salt" in note,
                "NBRC salt evidence differs",
            )
            proof["provider_material_evidence"] = {
                "provider": "NBRC",
                "source_record": "Medium 1265",
                "material_wording": "Deferoxamine mesylate salt",
                "provider_url": "https://www.nite.go.jp/nbrc/catalogue/NBRCMediumDetailServlet?NO=1265",
                "scope": "named_mesylate_salt",
                "source_note_sha256": prior.sha(note.encode()),
            }
        if sid == "CHEBI:46760":
            owner_path = "data/ingredients/mapped/Tricine.yaml"
            raw_owner = snapshot(ROOT, prior.MIM, owner_path)
            owner = yaml.load(raw_owner, Loader=yaml.CSafeLoader)
            child = authority(args.authority, owner["identifier"])
            received = json.loads((args.authority / "46760.json").read_bytes())
            children = sorted(
                r["init_id"]
                for r in received["ontology_relations"]["incoming_relations"]
                if r["relation_type"] == "is a"
            )
            evidence = [
                a["explanation"] for c in originals for a in c.get("evidence", [])
            ]
            prior.verify(
                children == [39063, 46759]
                and "5704-04-1" in child["cas"]
                and owner["chemical_properties"]["cas_rn"] == "5704-04-1"
                and owner["mim_id"] == "MIM:0002542"
                and source_names == {"Tricine (pH 8)"}
                and len(source_holds) == 1
                and source_holds[0]["rejected_id"] == sid
                and any("Sigma T 5816" in a for a in evidence),
                "Tricine evidence differs",
            )
            proof["supplied_reagent"] = {
                "permanent_owner": owner["mim_id"],
                "path": owner_path,
                "owner_sha256": prior.sha(raw_owner),
                "authority": child,
                "catalog_code": "T5816",
                "catalog_url": "https://www.sigmaaldrich.com/US/en/product/sigma/t5816",
                "grouping_class_children": children,
            }
            proof["proposed_owner_for_whole_source"] = None
            proof["intake"] = "retain_preparation_hold_record_constituent_evidence"
        output[sid] = proof
    return {
        "source_revision": prior.CM,
        "mim_revision": prior.MIM,
        "original_occurrences_sha256": scope["occurrences_sha256"],
        "prior_exclusions_sha256": PRIOR,
        "unified_source_hold_ledger_sha256": prior.sha(ledger),
        "cases": output,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-dir", "authority", "culturemech", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--only")
    args = parser.parse_args()
    result = inspect(args)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    )
