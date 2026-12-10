"""Independently reopen quinic material identity for MIM #1985, 2026-12-10.

Inputs: pinned KG code, frozen original BacDive bytes, exact MIM target and owner.
Outputs: material-only canary/cohort receipts; no biological observations or graph rows.
The later native scientific judgment is authored separately from these checks.
"""

import argparse
import ast
import csv
import hashlib
import importlib
import io
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
KG_REV = "a91475679b95cfaf73927b28279b761a078320b8"
RAW_SHA = "57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2"
TARGET_SHA = "9256a9445372d076d345dd1a1e04d835ac46ba115cc4f204c779203286d942e7"
INSPECTION_SHA = "7b031425a86ba38e406e2711bfd3a804cbadb771491f8d749fb38d4fef579cc1"
SOURCE = "reports/bacdive_quinic_source_review_20261209/"
KG_FILES = (
    "kg_microbe/transform_utils/bacdive/material_occurrences.py",
    "kg_microbe/transform_utils/bacdive/ncit_category_claims.py",
    "kg_microbe/transform_utils/bacdive/material_namespace.py",
    "kg_microbe/transform_utils/constants.py",
    "kg_microbe/utils/ingredient_bundle_contract.py",
)
KG_RECEIPTS = {
    "docs/bacdive-material-readback-2002/quinic-occurrences/source-full.json":
        "842183886c2cd3493803ff67e10a655b640acc89dd0b5fa84ff17c6c72314dd6",
    "docs/bacdive-material-readback-2002/quinic-occurrences/writer-full.json":
        "4be31c84ab9444bc7f224e9bfa8629d896cc5269cd6f89b10122113453326e6c",
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def document(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=False, indent=2) + "\n").encode()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def persist(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "Persisted output differs")
    return sha(raw)


def hash_stream(stream):
    stream.seek(0)
    digest = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(chunk)
    stream.seek(0)
    return digest.hexdigest()


def check_original(args):
    """Use the ordinary native locator, exporting only label/chemical-ID and opaque digests."""
    inspection_raw = args.inspection.read_bytes()
    require(sha(inspection_raw) == INSPECTION_SHA, "Different native target inspection")
    inspection = json.loads(inspection_raw)
    require(inspection["targets"][0]["semantic_digest"]["sha256"] == TARGET_SHA, "Different target")
    require(len(inspection["payloads"]) == 1, "Different target population")
    payload = inspection["payloads"][0]
    require(len(payload["occurrences"]) == 96, "Different complete occurrence population")
    for name in (payload["source_path"], payload["occurrence_path"], payload["owner_record"]):
        require(sha((ROOT / name).read_bytes()) == inspection["inputs"][name], "Changed selected input")

    code = {name: git(args.kg_root, "show", f"{KG_REV}:{name}") for name in KG_FILES}
    for name, raw in code.items():
        require((args.kg_root / name).read_bytes() == raw, "Different native locator code")
    sys.path.insert(0, str(args.kg_root))
    material = importlib.import_module("kg_microbe.transform_utils.bacdive.material_occurrences")
    require(Path(material.__file__).resolve() == args.kg_root / KG_FILES[0], "Wrong native import")
    frozen = {}
    for name, expected in KG_RECEIPTS.items():
        raw = git(args.kg_root, "show", f"{KG_REV}:{name}")
        require(sha(raw) == expected, "Different frozen KG coordinate evidence")
        frozen[Path(name).name] = json.loads(raw)
    expected_all = {r["coordinate_sha256"]: r for r in frozen["source-full.json"]["selected"]}
    require(len(expected_all) == 96, "Repeated or missing captured source coordinate")
    typed = {}
    for occurrence in payload["occurrences"]:
        row = occurrence["row"]
        typed[row["coordinate_sha256"]] = {
            "coordinate_sha256": row["coordinate_sha256"],
            "record_sha256": row["record_sha256"],
            "field": ast.literal_eval(row["field"]),
            "item_sha256": row["item_sha256"],
        }
    require(typed == expected_all, "Native target differs from original coordinate selection")
    expected = dict(list(sorted(expected_all.items()))[:1]) if args.first else expected_all
    if not args.first:
        canary = json.loads(args.canary.read_bytes())
        require(canary["mode"] == "one_original_field" and canary["matched_coordinates"] == 1,
                "A persisted one-field canary is required before the full cohort")
        require(canary["original_source_sha256"] == RAW_SHA and canary["native_target_sha256"] == TARGET_SHA,
                "Canary inputs differ")
        require(canary["native_code_sha256"] == {n: sha(b) for n, b in code.items()}, "Canary path differs")

    matches, identities, classes, parents = {}, Counter(), Counter(), set()
    seen_records = 0
    with args.raw.open("rb") as stream:
        require(hash_stream(stream) == RAW_SHA, "Different frozen original source")
        for _, record in material._native_records(stream):
            seen_records += 1
            block = record.get(material.SCOPE[0], {}).get(material.SCOPE[1])
            parent_sha = None
            for path, item in material.material_items(block):
                kind = material.match(item)
                classes[kind] += 1
                if kind != "exact_material":
                    continue
                if parent_sha is None:
                    parent_sha = material.content_sha256(material.canonical_json(record))
                coordinate = material.coordinate(parent_sha, path, item)
                key = coordinate["coordinate_sha256"]
                if key not in expected:
                    require(args.first, "Unselected source occurrence for this exact material")
                    continue
                require(key not in matches and coordinate == expected[key], "Repeated or changed original field")
                matches[key] = coordinate
                identities[(item[material.METABOLITE_KEY], str(item[material.METABOLITE_CHEBI_KEY]))] += 1
                parents.add(parent_sha)
            if args.first and matches:
                break
        require(matches == expected, "Selected original fields are absent or changed")
        require(hash_stream(stream) == RAW_SHA, "Original source changed during readback")
    for name, raw in code.items():
        require((args.kg_root / name).read_bytes() == raw, "Native locator changed during readback")

    observed = {r["coordinate_sha256"]: r for r in frozen["writer-full.json"]["material_coordinates"]}
    missing = set(frozen["writer-full.json"]["fields_without_native_predicate"])
    require(len(observed) == 94 and len(missing) == 2 and observed.keys().isdisjoint(missing)
            and observed.keys() | missing == expected_all.keys(), "Writer accounting differs")
    require(all(expected_all[k] == v for k, v in observed.items()), "Writer changed an original field")
    selected = sorted(matches.values(), key=lambda r: r["coordinate_sha256"])
    result = {
        "scope": "original material identity only; no organism or observation assertions",
        "mode": "one_original_field" if args.first else "complete_single_material_cohort",
        "accessed_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "original_source_sha256": RAW_SHA,
        "native_target_sha256": TARGET_SHA,
        "native_inspection_sha256": INSPECTION_SHA,
        "native_kg_revision": KG_REV,
        "native_code_sha256": {n: sha(b) for n, b in code.items()},
        "native_locator_path": str(Path(material.__file__).resolve()),
        "runtime": sys.executable,
        "matched_coordinates": len(matches),
        "distinct_parent_digests": len(parents),
        "source_records_examined": seen_records,
        "material_identity_counts": [{"literal_material": k[0], "native_chemical_id": "CHEBI:" + k[1], "positions": v}
                                     for k, v in sorted(identities.items())],
        "selected_coordinates_sha256": material.content_sha256(material.canonical_json(selected)),
        "selected": selected,
        "complete_original_field_scan": not args.first,
        "label_only": classes["literal_label_only"] if not args.first else None,
        "native_id_only": classes["native_id_only"] if not args.first else None,
        "captured_writer_counts": {"emitted_native_endpoint": len(observed), "no_eligible_predicate": len(missing)},
        "writer_reexecuted": False,
        "accepted_source_bindings": 0,
        "scientific_disposition": "not_assigned_by_this_deterministic_check",
        "captured_kg_evidence": KG_RECEIPTS,
    }
    digest = persist(args.output, document(result))
    print(json.dumps({"output": str(args.output), "sha256": digest,
                      "matched_coordinates": len(matches), "mode": result["mode"]}))


def acquire_structure(args):
    """Capture the authoritative chemical-only MOL record without biological source fields."""
    url = "https://www.ebi.ac.uk/chebi/backend/api/public/molfile/17521"
    with urlopen(Request(url, headers={"User-Agent": "MIM-material-identity-review"}), timeout=60) as response:
        raw = response.read(1024 * 1024)
        require(response.status == 200 and b"M  END" in raw and len(raw) < 1024 * 1024,
                "Invalid or incomplete ChEBI MOL response")
    digest = persist(args.output, raw)
    print(json.dumps({"path": str(args.output), "sha256": digest, "source_url": url, "bytes": len(raw)}))


def acquire_term(args):
    """Keep the unmodified authority response privately for a material-only projection."""
    url = "https://www.ebi.ac.uk/chebi/backend/api/public/compound/17521/"
    with urlopen(Request(url, headers={"User-Agent": "MIM-material-identity-review"}), timeout=60) as response:
        raw = response.read(1024 * 1024)
        require(response.status == 200 and len(raw) < 1024 * 1024, "Invalid ChEBI response")
    parsed = json.loads(raw)
    digest = persist(args.output, raw)
    print(json.dumps({"path": str(args.output), "sha256": digest, "source_url": url,
                      "bytes": len(raw), "keys": list(parsed)}))


def material_context(args):
    """Preserve compact portable material evidence, including the complete native external row."""
    import yaml

    sys.path.insert(0, str(ROOT / "src"))
    from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

    owner_path = "data/ingredients/mapped/(-)-quinic_Acid.yaml"
    owner_raw = (ROOT / owner_path).read_bytes()
    owner = yaml.safe_load(owner_raw)
    mol_raw = (args.staging / "chebi-17521.mol").read_bytes()
    require(sha(mol_raw) == "f6d513451b4e322d85ee96689f0a011a9d97f9272fa323c1f368fd87d6efe52a", "Changed ChEBI MOL")
    authority_raw = (args.staging / "chebi-17521-original.json").read_bytes()
    require(sha(authority_raw) == "a187383d6b589aa064c560d410c5550a798090062219078e8df10de709fb1b64",
            "Different ChEBI original JSON")
    authority = json.loads(authority_raw)
    require(authority["chebi_accession"] == "CHEBI:17521" and authority["stars"] == 3
            and authority["ascii_name"] == "(-)-quinic acid", "Wrong chemical authority identity")
    properties = {
        "inchi": authority["default_structure"]["standard_inchi"],
        "inchikey": authority["default_structure"]["standard_inchi_key"],
        "smiles": authority["default_structure"]["smiles"],
        "formula": authority["chemical_data"]["formula"],
        "net_charge": authority["chemical_data"]["charge"],
    }
    require(properties["inchi"] == owner["chemical_properties"]["inchi"], "Stereochemical owner/authority mismatch")
    require(properties["inchikey"] == "AAWZDTNXLSGCEK-WYWMIBKRSA-N"
            and properties["formula"] == owner["chemical_properties"]["molecular_formula"] == "C7H12O6"
            and properties["smiles"] == owner["chemical_properties"]["smiles"]
            and properties["net_charge"] == 0, "Different chemical form")
    sssom_path = ROOT / "mappings/ingredient_mappings.sssom.tsv"
    sssom_raw = sssom_path.read_bytes()
    _, fields, mappings = read_sssom(sssom_path, content=sssom_raw)
    row = mappings[1]
    require(len(row) == len(fields) == 13, "Incomplete SSSOM row")
    require(row_sha256(row) == "dd5def43b995bbdc92c7800557c0f1edfabfa82cf6ce07dad78933183aaa3ead", "Changed complete row")
    require((row["subject_id"], row["predicate_id"], row["object_id"])
            == ("MIM:0000002", "skos:exactMatch", "CHEBI:17521"), "Different external assertion")
    canary_raw = (args.staging / "original-canary.json").read_bytes()
    cohort_raw = (args.staging / "original-cohort.json").read_bytes()
    canary, cohort = json.loads(canary_raw), json.loads(cohort_raw)
    require(cohort["matched_coordinates"] == 96 and cohort["label_only"] == cohort["native_id_only"] == 0,
            "Unexpected source material identity accounting")
    # Local runtime/source paths are provenance of the check, not portable input dependencies.
    for result in (canary, cohort):
        result.pop("native_locator_path")
        result.pop("runtime")
    evidence = {
        "scope": "Single source spelling and all 96 original material coordinates; no graph acceptance",
        "original_field_canary": {"receipt_sha256": sha(canary_raw), **canary},
        "original_field_cohort": {"receipt_sha256": sha(cohort_raw), **cohort},
        "chemical_authority": {
            "provider": "EMBL-EBI ChEBI", "identifier": authority["chebi_accession"],
            "name": authority["name"], "ascii_name": authority["ascii_name"],
            "definition": authority["definition"], "stars": authority["stars"],
            "record_url": "https://www.ebi.ac.uk/chebi/CHEBI:17521",
            "original_json_url": "https://www.ebi.ac.uk/chebi/backend/api/public/compound/17521/",
            "original_json_sha256": sha(authority_raw),
            "original_json_retrieved_at": "2026-12-10T00:58:44Z",
            "projection_rule": "Only chemical identity, structure, definition and form; other API fields excluded",
            "structure_url": "https://www.ebi.ac.uk/chebi/backend/api/public/molfile/17521",
            "raw_mol_sha256": sha(mol_raw), "raw_mol": mol_raw.decode(),
            "properties_from_original_json": properties,
            "independent_mol_to_inchi": "unavailable: RDKit absent in both existing selected Python environments",
            "structure_retrieved_at": args.structure_retrieved_at,
            "authority_boundary": {
                "opposite_enantiomer": "CHEBI:36124",
                "opposite_enantiomer_inchi_layer": "/m0/s1",
                "conjugate_base": "CHEBI:29751", "conjugate_base_charge": -1,
            },
        },
        "current_owner": {
            "path": owner_path, "sha256": sha(owner_raw), "mim_id": owner["mim_id"],
            "identifier": owner["identifier"], "preferred_term": owner["preferred_term"],
            "mapping_status": owner["mapping_status"], "chemical_properties": owner["chemical_properties"],
        },
        "native_external_assertion": {
            "path": str(sssom_path.relative_to(ROOT)), "file_sha256": sha(sssom_raw),
            "one_based_position": 2, "row_sha256": row_sha256(row), "complete_row": row,
            "disposition_scope": "Inspected as the existing owner-to-chemical assertion; not a source identity vote",
        },
        "scientific_disposition": "not_assigned_by_this_deterministic_check",
    }
    digest = persist(args.output, document(evidence))
    provenance = {
        "provider": "EMBL-EBI ChEBI", "dataset": "ChEBI chemical structure", "dataset_version": "",
        "retrieved_at": args.structure_retrieved_at, "source_modified_at": None,
        "request": {"method": "GET", "parameters": {"id": "17521", "format": "mol"},
                    "body_sha256": None, "summary": "Public chemical-only ChEBI 17521 MOL structure"},
    }
    persist(args.staging / "chebi-provenance.json", document(provenance))
    print(json.dumps({"output": str(args.output), "sha256": digest, "chemical_properties": properties,
                      "complete_row": row}, indent=2))


def author_review(args):
    """Save this agent's independently authored judgment through the native review writer."""
    import yaml

    sys.path.insert(0, str(ROOT))
    sys.path.insert(0, str(ROOT / "src"))
    from scripts import record_review as native
    from mediaingredientmech.review_claims import payload_sha256

    inspection_raw = (ROOT / ".temp/bacdive-source-keys/quinic-native-inspection.json").read_bytes()
    require(sha(inspection_raw) == INSPECTION_SHA, "Different native identity inspection")
    inspection = json.loads(inspection_raw)
    (payload,) = inspection["payloads"]
    require(payload_sha256(payload) == TARGET_SHA, "Native payload digest differs")
    require(payload["holds"] == [] and payload["mim_id"] == "MIM:0000002", "Source hold or owner changed")
    required = [payload["source_path"], payload["occurrence_path"], payload["owner_record"],
                "data/ids/mim_id_registry.tsv", "data/ids/mim_id_lifecycle.tsv"]
    evidence_path = SOURCE + "skeptic-evidence.json"
    evidence_raw = (ROOT / evidence_path).read_bytes()
    evidence = json.loads(evidence_raw)
    require(sha(evidence_raw) == "40363bcc2fdb311cd4109dc952059c7990c18cee51304b6ef76b603771194433",
            "Different independently reopened material evidence")
    for path in required:
        require(sha((ROOT / path).read_bytes()) == inspection["inputs"][path], "Native gate input changed")
    extra = [*required, evidence_path, SOURCE + "source-evidence.json", SOURCE + "source-roles.tsv",
             "MAPPING_SEMANTICS.md", "mappings/ingredient_mappings.sssom.tsv",
             "schema/record_review.yaml", "scripts/record_review.py",
             "src/mediaingredientmech/export/source_bindings.py",
             str(Path(__file__).resolve().relative_to(ROOT))]
    target_file = args.staging / "targets.json"
    persist(target_file, document({"targets": inspection["targets"]}))
    inspect_command = [sys.executable, "scripts/record_review.py", "--repo-root", str(ROOT),
                       "inspect", "--targets", str(target_file)]
    for path in sorted(set(extra)):
        inspect_command.extend(["--input", path])
    captured = subprocess.run(inspect_command, cwd=ROOT, capture_output=True, check=False)
    require(captured.returncode == 0, "Native source inspection failed: " + captured.stderr.decode())
    persist(args.staging / "review-inputs.json", captured.stdout)
    source = json.loads(captured.stdout)["source"]
    inputs = {r["path"]: r["sha256"] for r in source["inputs"]}
    require(all(inputs[p] == inspection["inputs"][p] for p in required), "Native input pin drift")
    finished = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    review_id = finished.replace("-", "").replace(":", "") + "-bacdive-quinic-skeptic"
    accessed = finished
    source_evidence = SOURCE + "source-evidence.json"
    owner_path = payload["owner_record"]
    evidence_ids = ["original-fields", "chemical-authority", "owner", "external-row", "namespace"]

    def item(key, kind, reference, locator, summary, support="supports"):
        return {"evidence_id": key, "kind": kind, "reference": reference, "locator": locator,
                "accessed_at": accessed, "support": support, "summary": summary,
                "snapshot_sha256": inputs[reference]}

    review = {
        "schema_version": "1.0.0", "review_id": review_id, "kind": "record",
        "repository": "CultureBotAI/MediaIngredientMech",
        "title": "Independent source identity: all 96 frozen BacDive (-)-quinic acid positions",
        "started_at": "2026-12-10T00:50:38Z", "finished_at": finished,
        "reviewer": {
            "identity": "codex:/root/nacl_successor_skeptic", "kind": "agent",
            "model": "GPT-Rosalind (system-identified model; xhigh review requested)",
            "independence": "independent",
            "independence_basis": "This agent did not author the quinic source request or primary scientific assessment. I reopened the frozen originals and authority and authored this judgment independently. My earlier technical #1985 review supplied no scientific vote. Historical external-row dispositions were treated only as retained provenance, not as evidence deciding this source identity.",
        },
        "skill": "lbnl-mech-record-review", "completion": "completed",
        "verdict": "pass_with_limitations", "native_verdict": "same_material",
        "scientific_review": True,
        "summary": "SUPPORT same_material for bacdive.material-label:%28-%29-quinic%20acid to permanent MIM:0000002, at the exact 96-occurrence native target. Every selected original typed field pairs the literal (-)-quinic acid with ChEBI 17521. The current owner and the independently retrieved three-star ChEBI authority agree in full stereochemical InChI, SMILES, formula and neutral charge. This is a material-designation identity review, without organism associations, experimental interpretation or graph-production acceptance.",
        "source": source,
        "scope": {
            "description": "One KG-Microbe-defined BacDive material spelling, including all 96 captured original typed material positions, the current permanent MIM owner and its exact existing 13-field chemical row.",
            "selection": "Native source_position 1, source-1, semantic mim-source-identity-sha256-v1 digest " + TARGET_SHA,
            "coverage": "full", "population_size": 1, "reviewed_target_ids": ["source-1"],
            "exclusions": [
                {"target": "Organisms, observations, media, conditions and growth predicates", "reason": "Only the material designation at each opaque source coordinate was assessed."},
                {"target": "Other spellings, other materials and future source versions", "reason": "This decision binds the selected frozen source entity and its exact captured occurrence population."},
                {"target": "Production graph and release enrollment", "reason": "A native scientific report alone grants neither publication nor consumer admission."},
            ],
        },
        "targets": inspection["targets"],
        "checks": [
            {"check_id": "original-canary", "name": "Exactly one original typed field reopened", "status": "passed", "required": True, "target_ids": ["source-1"],
             "command": "review_bacdive_quinic_identity_skeptic_20261210.py original --first (exact paths retained in helper and private canary)", "exit_code": 0,
             "summary": "Persisted one-field receipt was reread before cohort execution; original source hash, complete parent/item commitments and exact material pair agreed.", "evidence_ids": ["original-fields"]},
            {"check_id": "original-cohort", "name": "Complete original material cohort reopened", "status": "passed", "required": True, "target_ids": ["source-1"],
             "command": "review_bacdive_quinic_identity_skeptic_20261210.py original --canary .temp/bacdive-quinic-skeptic-20261210/original-canary.json (full 96-position scope)", "exit_code": 0,
             "summary": "All 96 coordinates across 95 parent digests matched. The complete typed-field scan found zero label-only or identifier-only cases. Original bytes were hashed before and after. Captured writer coverage reconciled as 94 plus 2 without predicates; writer was not rerun.", "evidence_ids": ["original-fields"]},
            {"check_id": "chemical-form", "name": "Current owner versus independently captured chemical authority", "status": "passed", "required": True, "target_ids": ["source-1"],
             "command": "review_bacdive_quinic_identity_skeptic_20261210.py context --staging .temp/bacdive-quinic-skeptic-20261210 --output reports/bacdive_quinic_source_review_20261209/skeptic-evidence.json --structure-retrieved-at 2026-12-10T00:55:52Z", "exit_code": 0,
             "summary": "Owner and fresh ChEBI JSON match full InChI and stereochemical SMILES; C7H12O6, neutral charge, 3-star CHEBI:17521. The complete 13-field row was reopened with native read_sssom and row_sha256.", "evidence_ids": ["chemical-authority", "owner", "external-row"]},
            {"check_id": "native-target", "name": "Native exact target and five required input pins", "status": "passed", "required": True, "target_ids": ["source-1"],
             "command": "scripts/record_review.py inspect --targets .temp/bacdive-quinic-skeptic-20261210/targets.json --input <five native source-review inputs and selected scientific evidence>", "exit_code": 0,
             "summary": "Native inspect captured current inputs. The original native payload digest was recomputed; source row, all occurrences, both ID ledgers and owner hashes match the frozen target.", "evidence_ids": ["original-fields", "owner", "namespace"]},
            {"check_id": "mol-recalculation", "name": "Optional independent MOL-to-InChI calculation", "status": "unavailable", "required": False, "target_ids": ["source-1"],
             "summary": "RDKit is absent from both existing selected Python environments. No package was installed. Chemical comparison instead uses the authority's actual captured standard InChI and SMILES, with unmodified chemical-only MOL retained as corroboration.", "evidence_ids": ["chemical-authority"]},
        ],
        "evidence": [
            item("original-fields", "primary_source", evidence_path, "original_field_canary and original_field_cohort.selected[0:96]", "Independently streamed the hash-pinned original BacDive file through the ordinary typed material locator. Only material labels, chemical IDs and opaque parent/item/coordinate commitments are exported; all 96 positions agree and no typed label/ID conflicts were found."),
            item("chemical-authority", "database", evidence_path, "chemical_authority", "Fresh ChEBI CHEBI:17521 JSON material-only projection and original MOL; exact neutral (−)-quinic acid structure. Full InChIKey AAWZDTNXLSGCEK-WYWMIBKRSA-N. The opposite enantiomer has the /m0/s1 layer; quinate carries -1 charge and is outside this identity."),
            item("owner", "record_content", owner_path, "mim_id, identifier, preferred_term, ontology_mapping, chemical_properties", "Current permanent MIM:0000002 is the neutral stereospecific (−)-quinic acid; full structure agrees with the independent ChEBI authority. Historical occurrence statistics and curation votes were not interpreted as source-identity proof."),
            item("external-row", "record_content", evidence_path, "native_external_assertion.complete_row (all 13 fields, physical position 2)", "The unchanged MIM:0000002 skos:exactMatch CHEBI:17521 row has digest dd5def43b995bbdc92c7800557c0f1edfabfa82cf6ce07dad78933183aaa3ead. Its LexicalMatching method, 0.99 confidence, dates and provenance remain historical row metadata, not the method or certainty of this new source review."),
            item("namespace", "authority", source_evidence, "kg_commit, kg_prefix_base, source_iri, selected_catalogue", "The selected KG-Microbe a91475679 namespace declares a project-owned exact-spelling URL. It does not claim to be a BacDive-issued accession. The frozen source spelling, native chemical ID and current owner agree; percent encoding preserves the original literal."),
        ],
        "assessments": [{
            "assessment_id": "disposition", "area": "identity", "topic": "Complete source-entity material identity",
            "outcome": "supported", "target_ids": ["source-1"], "evidence_ids": evidence_ids,
            "summary": "same_material: the source designation and every captured typed occurrence denote the same neutral (−)-quinic acid as MIM:0000002.",
            "details": "The original label explicitly supplies the negative optical-rotation stereodescriptor and its paired native identifier is ChEBI:17521 in all 96 positions. That authority specifies the (−)-enantiomer and matches the owner's entire stereochemical InChI, not merely connectivity or formula. I therefore find no generic-quinic-acid, opposite-enantiomer, salt or conjugate-base collapse. The 94/2 writer partition reflects predicate eligibility, not a chemical disagreement: the two non-emitted positions retain the same verified material identity. The evidence establishes the identity of the dataset's material designation, not analytical certification of experimental specimens or any strain-specific association.",
            "dimensions": [
                {"name": "source_identity_scope", "value": "all_source_occurrences", "definition": "All 96 captured original positions in the exact native target; no sampling.", "evidence_ids": ["original-fields"]},
                {"name": "source_identity_disposition", "value": "same_material", "definition": "Independent scientific support for this source material designation to permanent MIM:0000002.", "evidence_ids": evidence_ids},
                {"name": "chemical_form", "value": "neutral_minus_quinic_acid", "definition": "The (−)-enantiomer, C7H12O6, net charge 0; the opposite enantiomer and quinate are excluded.", "evidence_ids": ["chemical-authority", "owner"]},
                {"name": "publication_scope", "value": "scientific_candidate_only", "definition": "No production binding, external mapping replacement or graph admission is performed.", "evidence_ids": ["namespace", "external-row"]},
            ],
        }],
        "findings": [], "actions": [],
        "limitations": [
            "Material identity of the explicit source designation is assessed; experimental specimen purity, absolute stereochemical measurement and physical supply form were not measured.",
            "Original fields were independently reopened on M1. The historical ordinary writer was not rerun; its exact captured 94/2 material-only partition was reconciled with the complete original coordinate set.",
            "The optional MOL-to-InChI recalculation was unavailable. The actual ChEBI standard InChI and stereochemical SMILES were retrieved and compared exactly to the owner instead.",
            "This working-tree review pins actual input bytes and base commit; it does not claim those new evidence bytes were committed before the native save.",
            "The 13-field external row remains separately governed. Its prior review, numerical confidence and method were not adopted as this review's scientific judgment.",
        ],
        "links": ["https://www.ebi.ac.uk/chebi/CHEBI:17521", "https://www.ebi.ac.uk/chebi/CHEBI:36124", "https://www.ebi.ac.uk/chebi/CHEBI:29751"],
        "tags": ["source-identity", "bacdive", "quinic-acid", "independent-skeptic", "material-only"],
    }
    draft = args.staging / "authored-review.yaml"
    persist(draft, native._dump_document(review).encode())
    for command in (
        [sys.executable, "scripts/record_review.py", "validate", str(draft)],
        [sys.executable, "scripts/record_review.py", "--repo-root", str(ROOT), "save", "--content", str(draft)],
    ):
        call = subprocess.run(command, cwd=ROOT, capture_output=True, check=False)
        require(call.returncode == 0, "Native review command failed: " + call.stderr.decode() + call.stdout.decode())
        print(call.stdout.decode(), end="")
    relative = "reviews/structured/" + review_id + "/review.yaml"
    yaml_raw = (ROOT / relative).read_bytes()
    markdown_raw = (ROOT / relative).with_name("review.md").read_bytes()
    parsed = native.parse_review_bundle(relative, yaml_raw, markdown_raw, ROOT / "schema/record_review.yaml")
    native.assert_current_source(ROOT, parsed)
    provenance = native.source_provenance(ROOT, parsed)
    require(provenance["status"] == "working_tree_attestation", "Unexpected native provenance")
    receipt = {"review_path": relative, "yaml_sha256": sha(yaml_raw), "markdown_sha256": sha(markdown_raw),
               "native_provenance": provenance, "input_count": len(inputs), "native_target_sha256": TARGET_SHA,
               "scientific_disposition": "same_material", "source_revision": source["git_revision"],
               "parse_review_bundle": "passed", "assert_current_source": "passed"}
    persist(args.staging / "native-save-receipt.json", document(receipt))
    print(json.dumps(receipt, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    check = commands.add_parser("original")
    check.add_argument("--kg-root", type=Path, required=True)
    check.add_argument("--raw", type=Path, required=True)
    check.add_argument("--inspection", type=Path, required=True)
    check.add_argument("--output", type=Path, required=True)
    check.add_argument("--first", action="store_true")
    check.add_argument("--canary", type=Path)
    acquire = commands.add_parser("structure")
    acquire.add_argument("--output", type=Path, required=True)
    term = commands.add_parser("term")
    term.add_argument("--output", type=Path, required=True)
    context = commands.add_parser("context")
    context.add_argument("--staging", type=Path, required=True)
    context.add_argument("--output", type=Path, required=True)
    context.add_argument("--structure-retrieved-at", required=True)
    author = commands.add_parser("author")
    author.add_argument("--staging", type=Path, required=True)
    args = parser.parse_args()
    {"original": check_original, "structure": acquire_structure, "term": acquire_term,
     "context": material_context, "author": author_review}[args.mode](args)


if __name__ == "__main__":
    main()
