"""Register two reviewed MediaDive ingredient identities, December 2026.

Inputs are hash-pinned ingredient-level extracts and chemical identity records.
The two accepted owner scopes are independent of source-binding decisions.
"""

import argparse
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

import intake_second_reviewed_cohort as intake

native = intake.native
PREDECESSOR = "bd66e14e3b78a24bac7cf30344f1671c68cb626c"
REPORT = "e6c21bee56e6fc221db776d073f8fc08b09afa85f7978c243f32ecfb0ff35369"
PUBCHEM = "e900490fb60855e890208f99cd60fd0407b0413f7be0690a88051a8d63fdf316"
STRUCTURE_REVIEW = "9dfff8deed5ddfaaad168c6dda4d49981b6a423334991cc0e7144525fa5c76c0"
SALT, KINETIN = "1035", "2437"
KINETIN_ATTRIBUTION = {
    "sources": ("DSMZ_MediaDive", "PubChem", "ChEBI"),
    "comment": "The MediaDive PubChem identifier and the ChEBI target agree on the complete Standard InChI.",
    "validation_method": "Reviewed the PubChem and ChEBI molecular formula, charge and complete Standard InChI",
}
UNMAPPED = Path("data/curated/unmapped_ingredients.yaml")


def source_case(args):
    native.require(native.file_sha(args.report) == REPORT, "original case review changed")
    review = json.loads(args.report.read_bytes())
    native.require(
        review["cohort_size"] == 32 and review["second_additional_admissions_screened"] == 59,
        "incomplete earlier owner review",
    )
    for name in ("compounds", "catalogue", "baseline", "ordinary", "chebi"):
        native.require(
            native.file_sha(getattr(args, name)) == review["input_sha256"][name],
            name + " evidence changed",
        )
    sid = "mediadive.ingredient:" + args.source
    case = next(r for r in review["cases"] if r["source_id"] == sid)
    i = int(args.source)
    raw = json.loads(args.compounds.read_bytes())[args.source]
    pos = int(case["catalogue_item_pointer"].removeprefix("/data/"))
    catalog = json.loads(args.catalogue.read_bytes())["data"][pos]
    role = intake.tsv(args.baseline.read_bytes())[case["baseline_line"] - 2]
    ordinary = intake.tsv(args.ordinary.read_bytes())[case["ordinary_line"] - 2]
    label = case["source_label"]
    native.require(
        raw["compound_id"] == catalog["id"] == i
        and raw["compound"] == catalog["name"] == label
        and native.sha(label.encode()) == case["source_name_sha256"]
        and case["before_image_pointer"] == "/" + args.source,
        "source material identity changed",
    )
    native.require(
        role["source_id"] == ordinary["source_id"] == sid
        and role["producer"] == "MediaDive"
        and role["role"] == case["source_role"] == "medium_ingredient"
        and int(ordinary["occurrences"]) == case["ordinary_observation_count"]
        and role["target_id"]
        == ordinary["ordinary_candidate_endpoints"]
        == case["ordinary_existing_endpoint"]
        and case["reviewed_owner_leads"] == []
        and case["documented_withholds"] == {},
        "source material status or prior review differs",
    )
    return case, catalog


def check_form(args, case, entry, db):
    if args.source == SALT:
        native.require(
            case["decision"] == "propose_new_source_local_unmapped"
            and case["external_id_suggestion"] is None
            and entry["ChEBI"] is None
            and entry["PubChem"] is None
            and entry["CAS-RN"] == "7782-82-3"
            and any(
                r["term_id"] == "CHEBI:29924" and r["status"] == "CHEBI_NO_MIM"
                for r in case["legacy_role_rows"]
            ),
            "unmapped salt evidence changed",
        )
        anion = intake.predecessor.authority(db, "CHEBI:29924")
        native.require(
            anion["chemrof:generalized_empirical_formula"] == {"HO3Se"}
            and anion["rdfs:label"] == {"hydrogenselenite"},
            "reviewed archival alternative changed",
        )
        return
    native.require(
        native.file_sha(args.pubchem) == PUBCHEM
        and native.file_sha(args.structure_review) == STRUCTURE_REVIEW,
        "chemical authority evidence changed",
    )
    confirmed = json.loads(args.structure_review.read_bytes())
    native.require(
        len(confirmed["verified"]) == 8
        and all(v is True for v in confirmed["verified"].values())
        and case["decision"] == "propose_new_defined_material"
        and case["external_id_suggestion"] == "CHEBI:27407"
        and case["structure_evidence"]["fixed_chebi_smiles_result"] == "unreadable_structure",
        "independent standard InChI evidence differs",
    )
    (chemical,) = json.loads(args.pubchem.read_bytes())["PropertyTable"]["Properties"]
    f = intake.predecessor.authority(db, "CHEBI:27407")
    native.require(
        chemical["CID"] == entry["PubChem"] == 3830
        and entry["ChEBI"] is None
        and "cas:" + entry["CAS-RN"] in f["oio:hasDbXref"]
        and f["rdfs:label"] == {entry["name"].lower()}
        and f["chemrof:inchi_string"] == {chemical["InChI"]}
        and f["chemrof:inchi_key_string"]
        == {chemical["InChIKey"]}
        == {confirmed["full_structure_key"]}
        and f["chemrof:generalized_empirical_formula"]
        == {chemical["MolecularFormula"]}
        == {entry["formula"]}
        and f["chemrof:charge"] == {str(chemical["Charge"])} == {"0"},
        "declared chemical identity differs between source and authorities",
    )


def ingredient(args, case, entry, owners, old, when):
    from demote_alphabet_letter_mapping import next_unmapped_id

    from mediaingredientmech.curate.curation_event import record_curation_event

    salt = args.source == SALT
    label = case["source_label"]
    terms = {label.casefold()}
    if salt:
        terms.update(
            {
                "sodium hydrogen selenite",
                "sodium hydrogenselenite",
                "sodium biselenite",
                "cas:7782-82-3",
                "7782-82-3",
            }
        )
    else:
        terms.update({"chebi:27407", "cas:525-79-1", "525-79-1", "qanmhlxazmsuex-uhfffaoysa-n"})
    for record in [*old.values(), *owners.values()]:
        keys = {
            str(v).casefold()
            for v in (
                record["preferred_term"],
                record["identifier"],
                (record.get("ontology_mapping") or {}).get("ontology_id", ""),
                (record.get("chemical_properties") or {}).get("cas_rn", ""),
                *(record.get("legacy_identifiers") or []),
                *(s["synonym_text"] for s in record.get("synonyms") or [] if s.get("synonym_text")),
            )
        }
        native.require(
            not keys.intersection(terms),
            f"current or earlier owner claims {label}: {record['mim_id']}",
        )
    if salt:
        placeholder = next_unmapped_id([*old.values(), *owners.values()])
        import subprocess

        for ref in (native.PUBLIC, native.BASE, PREDECESSOR):
            prior = subprocess.run(
                [
                    "git",
                    "grep",
                    "-w",
                    "-F",
                    "-l",
                    placeholder,
                    ref,
                    "--",
                    "data",
                    "mappings",
                    "reports",
                    "history",
                ],
                cwd=native.ROOT,
                capture_output=True,
            )
            native.require(
                prior.returncode == 1,
                f"potential historical placeholder collision for {placeholder} at {ref}",
            )
        record = {
            "identifier": placeholder,
            "preferred_term": label,
            "mapping_status": "UNMAPPED",
            "ingredient_type": "SINGLE_INGREDIENT",
            "notes": "DSMZ MediaDive ingredient 1035 explicitly names NaHSeO3. The archived hydrogenselenite term omits sodium. The salt has no accepted external identifier.",
        }
        group = "unmapped"
    else:
        source = (
            "DSMZ MediaDive ingredient 2437. The catalogue supplies CAS "
            + entry["CAS-RN"]
            + " and PubChem CID 3830."
        )
        record = {
            "identifier": "CHEBI:27407",
            "preferred_term": label,
            "mapping_status": "MAPPED",
            "ingredient_type": "SINGLE_INGREDIENT",
            "ontology_mapping": {
                "ontology_id": "CHEBI:27407",
                "ontology_label": "kinetin",
                "ontology_source": "CHEBI",
                "mapping_quality": "EXACT_MATCH",
                "evidence": [
                    {
                        "evidence_type": "DATABASE_MATCH",
                        "evidence_source": "DATABASE",
                        "source": "DSMZ MediaDive, PubChem and ChEBI",
                        "notes": source
                        + " ChEBI and PubChem agree on the complete standard InChI, key QANMHLXAZMSUEX-UHFFFAOYSA-N, neutral charge and formula. The frozen ChEBI SMILES could not be parsed.",
                    }
                ],
            },
            "chemical_properties": {"molecular_formula": entry["formula"]},
        }
        group = "mapped"
    record_curation_event(
        record,
        curator="codex_defined_substrate_intake",
        action="CREATED_FROM_SOURCE_MATERIAL",
        changes=f"Registered the original MediaDive material identity, {case['source_id']}.",
        new_status=record["mapping_status"],
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=when,
    )
    return record, Path("data/ingredients") / group / (native.sanitize_filename(label) + ".yaml")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in (
        "compounds",
        "catalogue",
        "baseline",
        "ordinary",
        "chebi",
        "report",
        "pubchem",
        "structure-review",
        "claw",
        "receipt",
    ):
        parser.add_argument("--" + key, type=Path, required=True)
    parser.add_argument("--source", choices=(SALT, KINETIN), required=True)
    parser.add_argument("--salt-receipt", type=Path)
    parser.add_argument("--inspect-source", action="store_true")
    parser.add_argument("--accept-dry-run", type=Path)
    a = parser.parse_args()
    native.require(not a.receipt.exists(), "receipt exists")
    case, entry = source_case(a)
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        check_form(a, case, entry, db)
    if a.inspect_source:
        with a.receipt.open("x") as target:
            json.dump(
                {
                    "state": "inspected_source_only",
                    "source_id": case["source_id"],
                    "source_name_sha256": case["source_name_sha256"],
                    "decision": case["decision"],
                    "original_review_sha256": REPORT,
                },
                target,
                indent=2,
                sort_keys=True,
            )
            target.write("\n")
        return
    head = native.git("rev-parse", "HEAD").decode().strip()
    current, owners = intake.load_registry(native.ROOT), native.read_owners()
    intake.validate_records(current, owners)
    native.require(
        not native.git("status", "--short", "--", "data", "mappings"), "unclean source data"
    )
    if a.source == SALT:
        native.require(
            head == PREDECESSOR and len(current.entries) == 3441 and not a.salt_receipt,
            "wrong native salt parent",
        )
    else:
        native.require(
            a.salt_receipt
            and native.git("rev-parse", "HEAD^").decode().strip() == PREDECESSOR
            and len(current.entries) == 3442,
            "wrong native kinetin parent",
        )
        prior = json.loads(a.salt_receipt.read_bytes())
        native.require(
            prior["source_id"] == "mediadive.ingredient:1035"
            and prior["baseline"] == PREDECESSOR
            and prior["mapping_status"] == "UNMAPPED"
            and prior["state"] == "dependent_native_draft",
            "invalid salt receipt",
        )
        for path, digest in prior["draft_sha256"].items():
            native.require(
                native.sha(native.git("show", f"{head}:{path}")) == digest,
                "prior salt bytes changed",
            )
    approved = json.loads(a.accept_dry_run.read_bytes()) if a.accept_dry_run else None
    when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
    record, path = ingredient(a, case, entry, owners, intake.predecessor.published_owners(), when)
    native.require(not (native.ROOT / path).exists(), "existing filename")
    old_sssom = (native.ROOT / native.SSSOM).read_bytes()
    screening = {
        "original_review_sha256": REPORT,
        "source_id": case["source_id"],
        "decision": case["decision"],
        "material_sha256": case["source_name_sha256"],
        "mapped_target": case["external_id_suggestion"],
    }
    _, digests, additions, count = intake.predecessor.publish(
        {path: (record, "DSMZ_MediaDive")},
        owners,
        current,
        when,
        head,
        screening,
        approved,
        a.claw,
        attribution={path: KINETIN_ATTRIBUTION} if a.source == KINETIN else None,
    )
    if a.source == SALT:
        native.require(
            (native.ROOT / native.SSSOM).read_bytes() == old_sssom
            and "ontology_mapping" not in record,
            "source-only registration changed the external table",
        )
    result = {
        "state": "dependent_native_draft" if approved else "dry_run_only",
        "timestamp": when,
        "baseline": head,
        "source_id": case["source_id"],
        "mim_id": additions[0]["mim_id"],
        "identifier": record["identifier"],
        "mapping_status": record["mapping_status"],
        "source_binding_edges": 0,
        "screening": screening,
        "draft_sha256": digests,
        "registry_count": count,
    }
    with a.receipt.open("x") as f:
        json.dump(result, f, indent=2, sort_keys=True)
        f.write("\n")
    print(result["state"], result["mim_id"], result["mapping_status"])


if __name__ == "__main__":
    main()
