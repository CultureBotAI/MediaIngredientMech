"""Independently reopen Ardacin B registry-row evidence for MIM #1949, 2026-12-09.

Inputs: frozen proposal, original KG/MIM Git blobs, original held and generated
TSVs. Outputs: one material-only provenance trace and native input inspection.
No source occurrences, biological associations, admissions or graph writes.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom
from mediaingredientmech.review_claims import payload_sha256
from scripts import record_review

ROOT = Path(__file__).resolve().parents[2]
BASE = "89cb43e510825dc29036997f95c29eb7f5bd8979"
KG = "78a0234605a5315fb2926ec4fdc61b3cda0345e0"
OLDER_KG = "65829feddfd24f5ab088571c272cd3bc4b6f9fe4"
RECENT_KG = "e98807d982bc0a5dfaaafe5097764d66935ebf8b"
IMPORT = "64765dc94ef1e18cbae8042ea9209c5678b2b1c4"
OWNER_REV = "783620bbf7b891aca8e849891b40f255c98f6e98"
OWNER = "data/ingredients/mapped/Ardacin_B.yaml"
MIM = "MIM:0000376"
HANDLE = "kgmicrobe.compound:ardacin_b"
DECLARATION = "kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv"
CUSTOM = "kg_microbe/transform_utils/custom_curies.yaml"
PROPOSAL_DIR = "reports/ardacin_registry_identity_20261209"
OUT = "reports/ardacin_registry_skeptic_20261209"
TARGET_SHA = "03d0401069c70555750328601788da574a2640214ef25fd347331459f87efcb6"
FIELDS = ["subject_id", "subject_label", "predicate_id", "object_id", "object_label", "object_source",
          "mapping_justification", "source", "mapping_date", "confidence", "comment", "other", "validation_method"]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args])


def write(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "Persisted output differs")


def tsv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t", strict=True))


def main(args):
    require(git(ROOT, "rev-parse", "HEAD").decode().strip() == BASE, "Review base changed before capture")
    originals = []

    def blob(repo, revision, path):
        raw = git(repo, "show", f"{revision}:{path}")
        originals.append({"repository": "Knowledge-Graph-Hub/kg-microbe" if repo == args.kg else "CultureBotAI/MediaIngredientMech",
                          "revision": revision, "path": path, "sha256": sha(raw)})
        return raw

    proposal_bytes = blob(ROOT, BASE, f"{PROPOSAL_DIR}/proposal.json")
    proposal = json.loads(proposal_bytes)
    require(sha(proposal_bytes) == "efae492e35e2338fd9d21836224bcbf7c947fe8a60ad89fbce0799f61842fd2d", "Different proposal file")
    candidate_bytes = blob(ROOT, BASE, f"{PROPOSAL_DIR}/candidate-row.tsv")
    candidate = tsv(candidate_bytes)
    require(len(candidate) == 1 and list(candidate[0]) == FIELDS, "Not exactly one full 13-field row")
    row = candidate[0]
    require(row == proposal["proposed_row"], "TSV and JSON differ")
    require(payload_sha256(row) == proposal["proposed_row_sha256"] == TARGET_SHA, "Different complete-row target")

    # Establish the producer declaration without importing the proposal helper or a historical vote.
    raw = blob(args.kg, KG, DECLARATION)
    declaration_rows = [(n + 2, r) for n, r in enumerate(tsv(raw)) if r["ontology_id"] == HANDLE]
    require(len(declaration_rows) == 1, "Ambiguous original declaration")
    line, declaration = declaration_rows[0]
    require(line == 79 and declaration["chemical_name"] == declaration["ontology_name"] == "ardacin B", "Declaration mismatch")
    projected = {k: declaration[k] for k in ("chemical_name", "ontology_id", "ontology_name", "category")}
    older = [r for r in tsv(blob(args.kg, OLDER_KG, DECLARATION)) if r["ontology_id"] == "KGM:ardacin_b"]
    require(len(older) == 1 and older[0]["chemical_name"] == "ardacin B", "Original predecessor differs")
    custom = yaml.safe_load(blob(args.kg, KG, CUSTOM))["kgmicrobe.compound"]["ardacin_b"]
    recent_custom = yaml.safe_load(blob(args.kg, RECENT_KG, CUSTOM))["kgmicrobe.compound"]["ardacin_b"]
    require(custom["label"] == recent_custom["label"] == "ardacin B", "Producer local entry label differs")
    consumer = blob(args.kg, KG, "kg_microbe/transform_utils/metatraits/metatraits.py").decode()
    require('def _load_special_chemical_mappings(' in consumer and '"curie": row["ontology_id"].strip()' in consumer
            and '"name": row["ontology_name"].strip()' in consumer, "Original consumer code differs")
    migration = blob(args.kg, KG, "scripts/migrate_kgm_prefixes.py").decode()
    require('"biolink:ChemicalEntity": "kgmicrobe.compound"' in migration, "Namespace migration differs")

    imported = yaml.safe_load(blob(ROOT, IMPORT, OWNER))
    owner_raw = blob(ROOT, OWNER_REV, OWNER)
    owner = yaml.safe_load(owner_raw)
    require(owner_raw == blob(ROOT, BASE, OWNER) == (ROOT / OWNER).read_bytes(), "Pinned prospective owner changed")
    require(sha(owner_raw) == proposal["owner_sha256"], "Proposal does not pin actual owner")
    require(imported["identifier"] == owner["identifier"] == HANDLE, "Imported handle not retained")
    require(imported["preferred_term"] == owner["preferred_term"] == row["subject_label"] == row["object_label"] == "Ardacin B", "Material names differ")
    require(imported["curation_history"][0]["action"] == "CREATED_FROM_KGM_PLACEHOLDER", "Import history differs")
    require(HANDLE in imported["curation_history"][0]["changes"] and owner["mim_id"] == row["subject_id"] == MIM, "Wrong imported or permanent identity")
    owner_matches = git(ROOT, "grep", "-l", "-E", f"^mim_id: {MIM}$", OWNER_REV, "--", "data/ingredients").decode().splitlines()
    require(owner_matches == [f"{OWNER_REV}:{OWNER}"], "Permanent owner not unique in tracked pinned corpus")
    mint_rows = tsv(blob(ROOT, OWNER_REV, "data/ids/mim_id_registry.tsv"))
    mint = [r for r in mint_rows if r["mim_id"] == MIM]
    lifecycle = tsv(blob(ROOT, OWNER_REV, "data/ids/mim_id_lifecycle.tsv"))
    require(len(mint) == 1 and mint[0]["label_at_minting"] == "Ardacin B"
            and mint[0]["status"] == "active" and not mint[0]["replaced_by"], "Mint proof differs")
    require(not [r for r in lifecycle if r["mim_id"] == MIM], "Owner has a terminal lifecycle event")

    chronology = {label: git(repo, "show", "-s", "--format=%cI", revision).decode().strip()
                  for label, repo, revision in [("kg_typed_declaration", args.kg, KG), ("mim_import", ROOT, IMPORT), ("proposal", ROOT, BASE)]}
    require(datetime.fromisoformat(chronology["kg_typed_declaration"]) < datetime.fromisoformat(chronology["mim_import"]), "Declaration does not predate import")
    require(row["mapping_date"] == "2026-12-09" == datetime.fromisoformat(chronology["proposal"]).date().isoformat(), "Proposed curation date differs")
    require(row["predicate_id"] == "skos:exactMatch" and row["object_id"] == HANDLE and row["object_source"] == "kgm:compound", "Registry assertion fields differ")
    require(row["mapping_justification"] == "semapv:ManualMappingCuration", "Method differs")
    require(all(row[f] == "" for f in ("confidence", "other", "validation_method")), "Unreviewed auxiliary payload")
    expected_sources = [f"https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/{KG}/{DECLARATION}#L79",
                        f"https://github.com/CultureBotAI/MediaIngredientMech/blob/{IMPORT}/{OWNER}"]
    require(row["source"].split("|") == expected_sources, "Provenance locators differ")

    historical = []
    for label, path, expected in [("original_generated", args.generation, "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"),
                                  ("withheld", args.withheld, "7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e")]:
        raw = path.read_bytes()
        require(sha(raw) == expected, "Historical table changed")
        _, fields, rows = read_sssom(path, content=raw)
        require(fields == FIELDS, "Historical schema differs")
        material_rows = [{"position": i + 1, "row_sha256": payload_sha256(r), "object_id": r["object_id"], "predicate_id": r["predicate_id"]}
                         for i, r in enumerate(rows) if r["subject_id"] == MIM]
        historical.append({"kind": label, "path": str(path.resolve()), "sha256": sha(raw), "material_rows": material_rows})
        require(path.read_bytes() == raw, "Historical input changed while reading")
    require({r["row_sha256"] for r in historical[1]["material_rows"]} == {
        "1133bb7ad1421b4c3e84d39b3ef1956bfd056394835db39dc482817bb585a822",
        "fad8d62dd99d70bdc9ba0f8f40b4056c6b77c1b69bf5036b3c6f002716e3b8cf"}, "Original holds differ")
    require(proposal["historical_replacement_sha256"] in {r["row_sha256"] for r in historical[0]["material_rows"]}, "Original generated row differs")
    trace = {"status": "verified_original_material_inputs", "accessed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "proposal_commit": BASE, "full_row_sha256": TARGET_SHA, "full_row": row,
             "original_git_inputs": originals, "declaration_line": line, "material_declaration": projected,
             "local_namespace_entry": {k: custom[k] for k in ("label", "category")},
             "recent_local_namespace_entry": {k: recent_custom[k] for k in ("label", "category")},
             "predecessor_identifier": "KGM:ardacin_b", "chronology": chronology,
             "imported_material": {"identifier": imported["identifier"], "preferred_term": imported["preferred_term"],
                                   "creation_action": imported["curation_history"][0]["action"], "creation_timestamp": imported["curation_history"][0]["timestamp"]},
             "permanent_owner": {"path": OWNER, "sha256": sha(owner_raw), "mim_id": owner["mim_id"],
                                 "identifier": owner["identifier"], "preferred_term": owner["preferred_term"], "mint": mint[0], "terminal_events": 0},
             "owner_search_scope": "All tracked data/ingredients files at the exact pinned commit; exact full mim_id line. Ignored live files are outside that immutable corpus.",
             "historical_inputs": historical, "historical_votes_used_for_new_judgment": False,
             "accepted_bindings_written": 0, "release_decisions_written": 0,
             "scope": "Material identifiers, named substance boundary and provenance only. Biological/occurrence annotations are not extracted or assessed."}
    write(ROOT / OUT / "evidence.json", trace)
    targets = [{"target_id": "registry-row", "kind": "snapshot_row", "path": f"{PROPOSAL_DIR}/proposal.json",
                "selector": "proposed_row", "label": "Ardacin B registry identity: complete 13-field candidate",
                "semantic_digest": {"algorithm": "sha256", "sha256": TARGET_SHA, "description": "Native payload_sha256 of all 13 proposed_row string fields."},
                "owner_paths": [{"repository": "CultureBotAI/MediaIngredientMech", "path": OWNER, "role": "Maintained permanent material owner"}]}]
    extras = [f"{PROPOSAL_DIR}/candidate-row.tsv", f"{PROPOSAL_DIR}/provenance.json", OWNER, "data/ids/mim_id_registry.tsv",
              "data/ids/mim_id_lifecycle.tsv", "MAPPING_SEMANTICS.md", f"{OUT}/evidence.json", "scripts/adhoc/inspect_ardacin_registry_skeptic.py"]
    write(ROOT / OUT / "input-inspection.json", record_review.inspect_source(ROOT, targets, extras))
    print(json.dumps({"status": trace["status"], "target_sha256": TARGET_SHA, "evidence_sha256": sha((ROOT / OUT / "evidence.json").read_bytes())}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kg", type=Path, required=True)
    parser.add_argument("--generation", type=Path, required=True)
    parser.add_argument("--withheld", type=Path, required=True)
    main(parser.parse_args())
