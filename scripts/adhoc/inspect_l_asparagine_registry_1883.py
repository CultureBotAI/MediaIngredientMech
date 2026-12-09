"""Trace held L-asparagine monohydrate row 1571, 2026-12-09, MIM #1883.

Inputs: physical historical generation/release, exact owner Git bytes, retained
NCIT authority, and named KG material tables. Outputs: material-only source
receipts and original full SSSOM rows. No corrected mapping or admission.
"""

from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from datetime import datetime, timezone
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom, row_sha256

ROOT = Path(__file__).resolve().parents[2]
BASE = "a61317dce40759b9964153eaca58290c3f9e73f9"
OWNER_REV = "783620bbf7b891aca8e849891b40f255c98f6e98"
OLDER = "865c13d8e6be03144d555babcc4e916ba98eef68"
KG_REV = "42436b0c22edc3f5228f453d70ea84aceb00576a"
OWNER = "data/ingredients/mapped/L-Asparagine_Monohydrate.yaml"
MIM = "MIM:0001410"
HANDLE = "kgmicrobe.compound:l-asparagine_monohydrate"
SELECTION = "reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json"
EXPECTED = {
    "candidate.sssom.tsv": "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670",
    "generation.json": "98039a72d330009ce2de60b2562720d0f4d70b06c28dcf99426e15f4c5f05963",
    "C87433-evs.json": "7befcfcd48cd30dbae385a195da5f3d2b935bf859a7e9a47dbdf407d46a31261",
}
ARCHIVE_SHA = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])


def write(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "Output persistence differs")


def material_table(path, *, compressed=False):
    before = file_sha(path)
    opener = gzip.open if compressed else Path.open
    matches, rows = [], 0
    with opener(path, "rt", encoding="utf-8", newline="") as stream:
        reader = csv.DictReader((line for line in stream if not line.startswith("#")), delimiter="\t")
        fields = reader.fieldnames
        for row in reader:
            rows += 1
            if HANDLE not in (row.get("id"), row.get("subject_id"), row.get("object_id")):
                continue
            # Keep only identity-bearing chemical mapping content, never arbitrary KG rows.
            chemical_mapping = row.get("subject_id", "").startswith(("MIM:", "kgm.name:")) and row.get("object_id") == HANDLE
            imported_mim = row.get("subject_id", "").startswith("MIM:") or row.get("source", "").startswith("mediaingredientmech_reviewed[")
            matches.append({"position": rows, "row_sha256": row_sha256(row),
                            "mim_source_derived": imported_mim,
                            "chemical_mapping": row if chemical_mapping else None,
                            "node_identity": {key: row.get(key, "") for key in ("id", "name", "category", "xref", "synonym")}
                            if row.get("id") == HANDLE else None})
    require(file_sha(path) == before, "KG table changed during scoped search")
    return {"path": str(path.resolve()), "sha256": before, "header": fields,
            "rows_examined": rows, "exact_handle_matches": matches,
            "search_scope": "complete named physical table, including ignored files; exact ID match"}


def main(args):
    args.output.mkdir(parents=True, exist_ok=False)
    selected_raw = git(ROOT, "show", f"{BASE}:{SELECTION}")
    require((ROOT / SELECTION).read_bytes() == selected_raw, "Native comparison changed")
    selection = json.loads(selected_raw)
    entries = [r for r in selection["all_subject_rows"] if r["subject_id"] == MIM]
    (entry,) = [r for r in entries if r["original_generation_position"] == 1772]
    (preimage,) = entry["canonical_preimages"]
    require(preimage["original_position"] == 1571 and preimage["release_disposition"] == "WITHHOLD", "Different held assertion")
    originals = {name: (args.originals / name).read_bytes() for name in EXPECTED}
    for name, expected in EXPECTED.items():
        require(sha(originals[name]) == expected, f"Original differs: {name}")
    _, fields, generation = read_sssom(Path("candidate.sssom.tsv"), content=originals["candidate.sssom.tsv"])
    require(len(fields) == 13 and len(generation) == 3543 and generation[1771] == entry["generated_row"],
            "Physical generated row differs")
    canonical = git(ROOT, "show", f"{OWNER_REV}:mappings/ingredient_mappings.sssom.tsv")
    _, old_fields, old_rows = read_sssom(Path("canonical"), content=canonical)
    require(fields == old_fields and len(old_rows) == 9620 and old_rows[1570] == preimage["row"],
            "Physical canonical row differs")
    require(sha(canonical) == selection["canonical_sha256"] and row_sha256(preimage["row"]) == preimage["row_sha256"],
            "Canonical pin drift")
    archive = args.archive.read_bytes()
    require(sha(archive) == ARCHIVE_SHA, "Different held release archive")
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as packed:
        ledger = list(csv.DictReader(io.StringIO(packed.extractfile("mapping-dispositions.tsv").read().decode()), delimiter="\t"))
    holds = [r for r in ledger if r["subject_id"] == MIM]
    require({int(r["source_position"]) for r in holds} == {1569, 1570, 1571}
            and all(r["disposition"] == "WITHHOLD" for r in holds), "Sibling hold scope changed")
    require(ledger[1570]["row_sha256"] == preimage["row_sha256"], "Physical ledger differs")
    owner_raw = git(ROOT, "show", f"{OWNER_REV}:{OWNER}")
    previous_raw = git(ROOT, "show", f"{OLDER}:{OWNER}")
    require((ROOT / OWNER).read_bytes() == owner_raw and sha(owner_raw) == entry["owner_sha256"], "Prospective owner changed")
    owner, previous = yaml.safe_load(owner_raw), yaml.safe_load(previous_raw)
    require(owner["mim_id"] == previous["mim_id"] == MIM and owner["identifier"] == "NCIT:C87433"
            and owner["chemical_properties"]["cas_rn"] == previous["chemical_properties"]["cas_rn"] == "5794-13-8",
            "Different material owner")
    manifest = json.loads(originals["generation.json"])
    (historical_owner,) = [r for r in manifest["source_inputs"] if r["path"].endswith("/" + OWNER)]
    require(historical_owner["sha256"] == sha(owner_raw), "Historical generation owner differs")
    ncit = json.loads(originals["C87433-evs.json"])
    properties = {r["type"]: r["value"] for r in ncit["properties"]}
    require(ncit["code"] == "C87433" and ncit["name"] == "Asparagine Monohydrate" and ncit["active"] is True
            and properties["CAS_Registry"] == "5794-13-8" and properties["Chemical_Formula"] == "C4H8N2O3.H2O"
            and any(r["name"] == "L-Asparagine Monohydrate" and r["source"] == "NCI" for r in ncit["synonyms"]),
            "Authoritative hydrate identity differs")
    ncit_identity = {"code": ncit["code"], "name": ncit["name"], "active": ncit["active"], "version": ncit["version"],
                     "synonyms": ncit["synonyms"],
                     "properties": {key: properties[key] for key in ("CAS_Registry", "Chemical_Formula", "FDA_UNII_Code")},
                     "source_sha256": EXPECTED["C87433-evs.json"],
                     "source_url": "https://api-evsrest.nci.nih.gov/api/v1/concept/ncit/C87433",
                     "provenance": json.loads((args.originals / "C87433-evs-provenance.json").read_bytes())}
    write(args.output / "ncit-material-identity.json", ncit_identity)
    require(git(args.kg, "rev-parse", "HEAD").decode().strip() == KG_REV, "Different KG source revision")
    tables = []
    for name in ("mappings/ingredient_mappings.sssom.tsv", "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz"):
        path = args.kg / name
        require(path.read_bytes() == git(args.kg, "show", f"{KG_REV}:{name}"), "Different KG mapping input")
        tables.append(material_table(path, compressed=name.endswith(".gz")))
    for producer in ("mediadive", "metatraits", "microbedecoder", "metatraits_gtdb"):
        tables.append(material_table(args.nodes / producer / "nodes.tsv"))
    input_pins = {str((args.originals / name).resolve()): expected for name, expected in EXPECTED.items()}
    input_pins[str(args.archive.resolve())] = ARCHIVE_SHA
    result = {
        "accessed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_revision": BASE, "owner_revision": OWNER_REV, "historical_owner_revision": OLDER,
        "owner_path": OWNER, "owner_sha256": sha(owner_raw), "older_owner_sha256": sha(previous_raw),
        "historical_generation_owner_sha256": historical_owner["sha256"],
        "older_owner_identifier": previous["identifier"], "current_owner_identifier": owner["identifier"],
        "older_mapping_quality": previous["ontology_mapping"]["mapping_quality"],
        "current_mapping_quality": owner["ontology_mapping"]["mapping_quality"],
        "owner_chemical_properties": {key: owner["chemical_properties"][key] for key in ("cas_rn", "molecular_formula", "smiles", "inchi")},
        "selection_sha256": sha(selected_raw), "canonical_sha256": sha(canonical),
        "withheld_canonical_position": 1571, "withheld_canonical_row": preimage["row"],
        "withheld_row_sha256": preimage["row_sha256"], "historical_generation_position": 1772,
        "historical_generated_row": entry["generated_row"], "generated_row_sha256": row_sha256(entry["generated_row"]),
        "native_registry_proposal": entry["proposed_row"], "native_proposal_sha256": entry["proposed_sha256"],
        "sibling_material_rows": entries, "archived_sibling_holds": holds,
        "authority_identity_file": "ncit-material-identity.json", "kg_revision": KG_REV,
        "kg_material_search": tables, "original_input_sha256": input_pins,
        "new_corrected_candidate_created": False, "release_decisions_added": 0, "source_bindings_added": 0,
        "limits": ["Named KG node files are local observations, not a claim of coverage over all historical graphs.",
                   "An imported MIM mapping is dependent provenance; it cannot independently authenticate its own KG handle.",
                   "NCIT chemical form evidence does not identify a separate KG-local registry handle.",
                   "No biological association, source occurrence, or source-coordinate claim is assessed."],
    }
    write(args.output / "row-evidence.json", result)
    for name, row in (("held-row.tsv", preimage["row"]), ("native-proposal.tsv", entry["proposed_row"])):
        raw = _tsv(fields, [row])
        with (args.output / name).open("xb") as stream:
            stream.write(raw)
        require(list(csv.DictReader(io.StringIO((args.output / name).read_text()), delimiter="\t")) == [row], "Full-row TSV changed")
    print(json.dumps({"output": str(args.output), "row_evidence_sha256": file_sha(args.output / "row-evidence.json"),
                      "native_proposal_sha256": entry["proposed_sha256"],
                      "kg_table_exact_matches": [{"path": r["path"], "matches": len(r["exact_handle_matches"])} for r in tables]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("originals", "archive", "kg", "nodes", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    main(parser.parse_args())
