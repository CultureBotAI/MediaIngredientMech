"""Independently reopen the Ardacin B MappingReview proposal for MIM #1954.

Inputs: exact JSON/TSV candidate, original KG/MIM Git objects, native generation
and December package. Outputs: private native inputs and a material-only receipt.
This helper neither infers a scientific vote nor changes any source. 2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

import yaml

from mediaingredientmech.review_claims import payload_sha256

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL = "reports/ardacin_registry_identity_20261209/mapping-review-proposal.json"
OWNER = "data/ingredients/mapped/Ardacin_B.yaml"
EXPECTED = "9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75"
KG = "78a0234605a5315fb2926ec4fdc61b3cda0345e0"
MIM = "64765dc94ef1e18cbae8042ea9209c5678b2b1c4"
TABLE = "kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv"


def sha(body):
    return hashlib.sha256(body).hexdigest()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(body)
    require(path.read_bytes() == body, "persisted bytes differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kg-root", "generation", "archive"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    private = ROOT / ".temp/ardacin-mapping-primary"
    raw = (ROOT / PROPOSAL).read_bytes()
    require(sha(raw) == "45f96efbbdc77cfe2fffd8826ac9d6d69421020a0753e6e645be54c67ecdbf9d", "different proposal")
    proposal = json.loads(raw)
    row = proposal["proposed_row"]
    require(payload_sha256(row) == proposal["proposed_row_sha256"] == EXPECTED, "different complete row")
    previous_raw = (ROOT / "reports/ardacin_registry_identity_20261209/proposal.json").read_bytes()
    previous = json.loads(previous_raw)
    require(sha(previous_raw) == proposal["supersedes_proposal_sha256"], "different earlier proposal")
    require(payload_sha256(previous["proposed_row"]) == proposal["supersedes_row_sha256"], "different earlier row")
    changed = sorted(key for key in row if row[key] != previous["proposed_row"][key])
    require(changed == ["mapping_justification"] and row["mapping_justification"] == "semapv:MappingReview", "unexpected change")
    tsv = ROOT / "reports/ardacin_registry_identity_20261209/mapping-review-row.tsv"
    reader = csv.DictReader(io.StringIO(tsv.read_text()), delimiter="\t", strict=True)
    fields, rows = reader.fieldnames, list(reader)
    require(len(fields) == 13 and rows == [row] and tsv.read_bytes().endswith(b"\t\t\n"), "physical TSV differs")
    owner_raw = (ROOT / OWNER).read_bytes()
    require(sha(owner_raw) == proposal["owner_sha256"], "different maintained owner")
    owner = yaml.safe_load(owner_raw)
    require(owner["mim_id"] == row["subject_id"] == "MIM:0000376", "different permanent subject")
    require(owner["identifier"] == row["object_id"] == "kgmicrobe.compound:ardacin_b", "different retained identifier")
    require(row["subject_label"] == row["object_label"] == owner["preferred_term"] == "Ardacin B", "different material name")
    captures = {}
    for name, root, revision, path, expected in (
        ("kg-declaration.tsv", args.kg_root, KG, TABLE, "9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4"),
        ("original-mim-owner.yaml", ROOT, MIM, OWNER, "5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c"),
    ):
        body = subprocess.check_output(["git", "-C", str(root), "show", f"{revision}:{path}"])
        require(sha(body) == expected, "original Git object differs")
        write(private / name, body)
        captures[name] = expected
    reader = csv.DictReader(io.StringIO((private / "kg-declaration.tsv").read_text()), delimiter="\t")
    native = [(reader.line_num, record) for record in reader if record["ontology_id"] == row["object_id"]]
    require(len(native) == 1 and native[0][0] == 79, "different original declaration")
    native = native[0][1]
    require(native["chemical_name"] == native["ontology_name"] == "ardacin B", "different original factor")
    imported = yaml.safe_load((private / "original-mim-owner.yaml").read_bytes())
    require(imported["identifier"] == owner["identifier"] and imported["preferred_term"] == owner["preferred_term"], "original import differs")
    require(imported["curation_history"][0]["action"] == "CREATED_FROM_KGM_PLACEHOLDER", "different import mechanism")
    with (ROOT / "data/ids/mim_id_registry.tsv").open() as stream:
        minted = [item for item in csv.DictReader(stream, delimiter="\t") if item["mim_id"] == row["subject_id"]]
    require(len(minted) == 1 and minted[0]["status"] == "active", "ambiguous or inactive permanent identifier")
    generation = args.generation.read_bytes()
    require(sha(generation) == "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670", "different original generation")
    write(private / "native-generation.tsv", generation)
    with tarfile.open(args.archive, "r:gz") as archive:
        manifest = json.load(archive.extractfile("manifest.json"))
        for name, expected in manifest["files"].items():
            body = archive.extractfile(name).read()
            require(sha(body) == expected, "December package member differs")
            if name == "withheld_mappings.sssom.tsv":
                write(private / name, body)
    authorities = {}
    for name, expected, phrase in (
        ("semapv.html", "7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d", "performed by a human agent"),
        ("sssom-guidance.html", "c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4", "validity of a specific given mapping"),
        ("sssom-slot.html", "7d25fff24e21b49c31855e40b64043e6afaeb8bc2400c563e50bd7f8a71cf69d", "equals_string: semapv:MappingReview"),
    ):
        body = (private / name).read_bytes()
        require(sha(body) == expected and phrase in body.decode(), "authority snapshot differs")
        authorities[name] = expected
    receipt = {"proposal_sha256": sha(raw), "row_sha256": EXPECTED, "field_count": len(fields),
               "tsv_sha256": sha(tsv.read_bytes()), "owner_sha256": sha(owner_raw),
               "changed_fields_from_previous_proposal": changed, "method_authority_snapshots": authorities,
               "original_captures": captures, "mint_entry": minted[0],
               "material_declaration": {key: native[key] for key in ("chemical_name", "ontology_id", "ontology_name", "category")},
               "december_archive_sha256": sha(args.archive.read_bytes()),
               "native_generation_sha256": sha(generation), "historical_holds_changed": False,
               "review_scope": "Exact complete registry identity row only; no source-occurrence or graph claim"}
    output = ROOT / "reports/ardacin_mapping_primary_1954/inspection.json"
    write(output, (json.dumps(receipt, sort_keys=True, indent=2) + "\n").encode())
    target = {"target_id": "ardacin-mapping-review-full-row", "kind": "snapshot_row", "path": PROPOSAL,
              "label": "December 9 Ardacin B MappingReview registry proposal", "selector": "proposed_row; all 13 fields",
              "semantic_digest": {"algorithm": "sha256", "sha256": EXPECTED,
                                  "description": "Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False"},
              "owner_paths": [{"repository": "CultureBotAI/MediaIngredientMech", "path": OWNER,
                               "role": "Maintained material identity owner"}]}
    write(private / "targets.yaml", yaml.safe_dump({"targets": [target]}, sort_keys=False).encode())
    print(json.dumps({"inspection_sha256": sha(output.read_bytes()), "row_sha256": EXPECTED}))


if __name__ == "__main__":
    main()
