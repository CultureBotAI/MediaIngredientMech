"""2026-12-08. Register and recheck the original BacDive tetramethylene polycarbonate at whole-polymer scope.

Read the identifier-only material role, native owner/hold history and the authentic chemical catalogue.
Use the existing MIM allocator and native transaction. No reaction-input category or external row is emitted.
"""

import argparse
import json
import re
import sqlite3
import subprocess
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import register_reviewed_reaction_substrates as intake
from verify_reviewed_substrate_additions import load, parse

native = intake.native
check = native.require
BASE = "957dd442950317fad86a142110fff12b18915fb8"
REGISTRY = "6e99a9f86e86098ee28384eee12701ec04ad3e01fd2f85cf5fb7d6b394828e96"
DOSSIER = "6edd8c5f43b2c36ced82870fce0796b6e544b310ae8f787335fd335a16ffed11"
CENSUS = "736e6707873d5de9bb6f7572572b260b8c3a373c5d28cf9d5d7ae41c59e58197"
SOURCE = "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969"
CATALOG = "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205"
LABEL = "poly(tetramethylene carbonate)"
SID = "bacdive.material-label:" + quote(LABEL, safe="")
ROLE = "native_tested_utilization_substrate"
CONTROL = "MIM:0002883"


def family(label):
    normalized = re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKC", label).casefold())
    if not (
        ("poly" in normalized or "oligo" in normalized)
        and any(t in normalized for t in ("carbonat", "carbonyl"))
    ):
        return ""
    for group, terms in (
        (
            "tetramethylene",
            (
                "tetramethylen",
                "butylen",
                "butanediyl",
                "butanediol",
                "butane14diyl",
                "butane14diol",
                "14butanediyl",
                "14butanediol",
                "butan14di",
                "but14di",
            ),
        ),
        (
            "hexamethylene",
            ("hexamethylen", "hexylen", "hexanediyl", "hexanediol", "hexane16diyl", "hexane16diol"),
        ),
    ):
        if any(t in normalized for t in terms):
            return group
    return ""


def sources(a):
    for p, h in (
        (a.census, CENSUS),
        (a.dossier, DOSSIER),
        (a.materials, SOURCE),
        (a.catalog, CATALOG),
        (a.chebi, intake.CHEBI),
    ):
        check(native.file_sha(p) == h, "original material source changed")
    proof = json.loads(a.dossier.read_bytes())
    (case,) = [r for r in proof["cases"] if r["source_id"] == SID]
    (older,) = [r for r in json.loads(a.census.read_bytes())["results"] if r["source_id"] == SID]
    check(
        case["source_label"] == LABEL
        and case["disposition"] == "PROPOSE_SOURCE_DEFINED_UNMAPPED_CLASS"
        and case["external_target"] is None
        and not case["current_native_name_or_alias_matches"]
        and not case["chebi_current_or_synonym_family_matches"]
        and not any(
            older[k]
            for k in (
                "possible_native_owners",
                "native_rejected_targets",
                "prior_withheld_registry_owners",
                "current_native_target_ids",
                "supplied_target_ids",
            )
        )
        and proof["source_census_sha256"] == CENSUS
        and proof["source_material_vocabulary_sha256"] == SOURCE,
        "unqualified curator scope",
    )
    p = case["source_role_proof"]
    catalog = json.loads(a.catalog.read_bytes())["metabolites"]
    row = {
        k: catalog[578][k] for k in ("name", "chebi_id", "pubchem_cid", "utilization_test_types")
    }
    check(
        row
        == {
            "name": LABEL,
            "chebi_id": [],
            "pubchem_cid": [],
            "utilization_test_types": ["degradation"],
        }
        and p["catalog_material"] == row
        and intake.digest_json(row) == p["catalog_material_projection_sha256"]
        and p["catalog_position_zero_based"] == 578
        and p["native_substance_vocabulary_lines"] == [4513],
        "unverified original catalogue identity or role",
    )
    native_rows = intake.previous.tsv(a.materials.read_bytes())
    want = {"producer": "bacdive", "role": ROLE, "source_id": SID, "label": LABEL, "target_id": ""}
    check(
        native_rows[4511] == want
        and [i for i, r in enumerate(native_rows, 2) if r == want] == [4513],
        "physical typed material line differs",
    )
    with sqlite3.connect(a.chebi.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as db:
        for cid, word in db.execute(
            "SELECT subject,value FROM statements WHERE predicate IN "
            "('rdfs:label','oio:hasExactSynonym','oio:hasRelatedSynonym','oio:hasBroadSynonym','oio:hasNarrowSynonym') "
            "AND (lower(value) LIKE '%carbonat%' OR lower(value) LIKE '%carbonyl%')"
        ):
            check(
                family(word) != "tetramethylene",
                "possible authority alias for the whole polymer: " + cid,
            )
    return {
        "source_material_id": SID,
        "chebi_id": None,
        "source_evidence_sha256": intake.digest_json(want),
        "identity_evidence_sha256": intake.digest_json(case),
        "catalog_projection_sha256": intake.digest_json(row),
    }


def owner(owners, row, when):
    from demote_alphabet_letter_mapping import next_unmapped_id

    from mediaingredientmech.curate.curation_event import record_curation_event

    compounds = {}
    for path, rec in owners.items():
        words = [
            rec["preferred_term"],
            *(s["synonym_text"] for s in (rec.get("synonyms") or []) if s.get("synonym_text")),
        ]
        check(
            not any(family(s) == "tetramethylene" for s in words),
            "possible native owner: " + rec["mim_id"],
        )
        if rec["mim_id"] == CONTROL:
            compounds[path] = rec
    (control_path,) = compounds
    control = compounds[control_path]
    check(
        family(control["preferred_term"]) == "hexamethylene"
        and control["identifier"] == "cas:61630-98-6",
        "different hexamethylene owner not found",
    )
    held = intake.previous.tsv(
        native.git("show", f"{BASE}:mappings/unified_mapping_rejections.tsv")
    )
    check(
        not any(family(r["ingredient_name"]) == "tetramethylene" for r in held),
        "historical rejection applies",
    )
    placeholder = next_unmapped_id(list(owners.values()))
    for ref in (native.PUBLIC, native.BASE, "2d542a71e0fd34309c1345ac48e134a20f0b177e", BASE):
        result = subprocess.run(
            [
                "git",
                "grep",
                "-l",
                "-w",
                "-F",
                placeholder,
                ref,
                "--",
                "data",
                "mappings",
                "history",
                "reports",
            ],
            cwd=native.ROOT,
            capture_output=True,
        )
        check(
            result.returncode == 1,
            "historical placeholder collision or unreadable source: " + placeholder,
        )
    rec = {
        "identifier": placeholder,
        "mapping_status": "UNMAPPED",
        "ingredient_type": "CHEMICAL_CLASS",
        "preferred_term": LABEL,
        "notes": "BacDive names the whole polycarbonate material with a tetramethylene repeat segment. The source does not specify a chain length, end groups or external identifier.",
    }
    action = f"BacDive /metabolites/578 lists this whole polymer as a tested substrate in its degradation test catalogue. Source key {SID}. Material line 4513 SHA-256 {row['source_evidence_sha256']}. Reviewed whole-material identity SHA-256 {row['identity_evidence_sha256']}."
    record_curation_event(
        rec,
        curator="codex_defined_substrate_intake",
        action="CREATED_FROM_ASSAY_SUBSTRATE",
        changes=action,
        new_status="UNMAPPED",
        llm_assisted=True,
        llm_model="GPT-6",
        timestamp=when,
    )
    return Path("data/ingredients/unmapped") / (intake.owner_filename(LABEL, SID) + ".yaml"), rec


def readback(a, row):
    from mediaingredientmech.stable_ids import load_registry, validate_records
    from mediaingredientmech.validation.write_validated import validate_ingredient

    def original(p):
        return native.git("show", f"{BASE}:{p}")

    stage = json.loads(a.applied.read_bytes())
    check(
        stage["state"] == "dependent_native_draft"
        and stage["category"] is None
        and stage["source_role"] == ROLE
        and stage["source_sha256"] == SOURCE
        and stage["manifest_sha256"] == DOSSIER
        and stage["new_owners"] == 1
        and set(stage["members"]) == {SID},
        "unqualified native admission",
    )
    h = stage["members"][SID]
    owners = native.read_owners()
    validate_records(load_registry(native.ROOT), owners)
    rec = owners[h["owner_path"]]
    check(
        not validate_ingredient(rec)
        and set(rec)
        == {
            "identifier",
            "mim_id",
            "preferred_term",
            "mapping_status",
            "ingredient_type",
            "curation_history",
            "notes",
        }
        and rec["mim_id"] == h["mim_id"]
        and rec["identifier"] == h["native_identifier"]
        and h["source_material_id"] == SID
        and h["external_target"] is None
        and h["chebi_id"] is None
        and h["inventory_categories"] == []
        and rec["ingredient_type"] == h["ingredient_type"] == "CHEMICAL_CLASS"
        and rec["mapping_status"] == h["record_mapping_status"] == "UNMAPPED"
        and rec["preferred_term"] == h["label"] == LABEL
        and h["owner_sha256"] == native.file_sha(native.ROOT / h["owner_path"]),
        "incorrect source-only polymer",
    )
    (ev,) = rec["curation_history"]
    check(
        ev["action"] == "CREATED_FROM_ASSAY_SUBSTRATE"
        and all(
            s in ev["changes"]
            for s in (
                SID,
                row["source_evidence_sha256"],
                row["identity_evidence_sha256"],
                "/metabolites/578",
                "line 4513",
            )
        ),
        "incorrect empirical material evidence",
    )
    ledger = (native.ROOT / native.REGISTRY_PATH).read_bytes()
    prev = original(native.REGISTRY_PATH)
    check(
        native.sha(prev) == REGISTRY
        and ledger.startswith(prev)
        and len(owners) == len(ledger.splitlines()) - 1 == 9980,
        "registry differs",
    )
    (mint,) = parse(prev.splitlines(keepends=True)[0] + ledger[len(prev) :])
    check(mint["mim_id"] == rec["mim_id"] and mint["label_at_minting"] == LABEL, "wrong allocation")
    for p in (native.SSSOM, native.LIFECYCLE_PATH, native.AGGREGATE):
        check(
            (native.ROOT / p).read_bytes() == original(p),
            "mapped chemistry or previous external table changed",
        )
    agg = native.AGGREGATE.with_name("unmapped_ingredients.yaml")
    old = load(original(agg))
    now = load((native.ROOT / agg).read_bytes())
    check(
        now["ingredients"] == old["ingredients"] + [rec]
        and now["unmapped_count"] == old["unmapped_count"] + 1
        and now["total_count"] == old["total_count"] + 1,
        "unmapped inventory changed outside new record",
    )
    edited = set(
        native.git("diff", "--name-only", BASE, "--", "data", "mappings").decode().splitlines()
    )
    required = {str(agg), str(native.REGISTRY_PATH)}
    check(edited in (required, required | {h["owner_path"]}), "unexpected historical record change")
    return {
        "baseline": BASE,
        "registry_count": len(owners),
        "registry_sha256": native.sha(ledger),
        "new_owners": 1,
        "existing_owners": 0,
        "owners": {h["mim_id"]: {**h, **row, "source_id": SID, "source_role": ROLE}},
        "external_assertions_added": 0,
        "source_binding_edges_added": 0,
        "canonical_sssom_sha256": native.sha(original(native.SSSOM)),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for k in ("census", "dossier", "catalog", "materials", "chebi", "claw", "receipt"):
        p.add_argument("--" + k, type=Path, required=True)
    p.add_argument("--accept-dry-run", type=Path)
    p.add_argument("--applied", type=Path)
    a = p.parse_args()
    check(not a.receipt.exists(), "fresh native receipt required")
    row = sources(a)
    if a.applied:
        result = readback(a, row)
    else:
        head = native.git("rev-parse", "HEAD").decode().strip()
        intake.check_snapshot(head, BASE)
        approved = json.loads(a.accept_dry_run.read_bytes()) if a.accept_dry_run else None
        when = approved["timestamp"] if approved else datetime.now(timezone.utc).isoformat()
        originals = native.read_owners()
        check(
            len(originals) == 9979
            and native.file_sha(native.ROOT / native.REGISTRY_PATH) == REGISTRY,
            "incorrect current native authority",
        )
        path, rec = owner(originals, row, when)
        check(not (native.ROOT / path).exists(), "existing native filename")
        a.phase = "assay_substrate"
        a.manifest_sha256 = DOSSIER
        result = intake.persist_plans(
            a,
            {SID: row},
            head,
            when,
            approved,
            originals,
            {path: (rec, True, SID)},
            {SID: {"action": "NEW_UNMAPPED_TESTED_POLYMER"}},
            case_count=1,
            canary_id=SID,
            baseline=BASE,
            source_role=ROLE,
            source_sha256=SOURCE,
            category=None,
        )
    with a.receipt.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2)
        stream.write("\n")
    print(result.get("state", "verified"), result["registry_count"])


if __name__ == "__main__":
    main()
