"""Independently inspect the Ristocetin B proposal and original sources, #1963.

Inputs: pinned proposal/owner, original Git objects, November generation,
December archive and retained method authorities. Outputs: private raw captures
and a material/provenance-only receipt. No mapping or release changes. 2026-12-09.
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

ROOT = Path(__file__).resolve().parents[2]
PRIVATE = ROOT / ".temp/ristocetin-primary"
SOURCE = "bca2d50df926ba95be2161402dea5434dcc3c6dd"
OWNER = "data/ingredients/mapped/Ristocetin_B.yaml"
PROPOSAL = "reports/ristocetin_registry_identity_20261209/proposal.json"
KG = "78a0234605a5315fb2926ec4fdc61b3cda0345e0"
IMPORT = "64765dc94ef1e18cbae8042ea9209c5678b2b1c4"
HANDLE = "kgmicrobe.compound:ristocetin_b"
SUBJECT = "MIM:0002208"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())


def require(value, reason):
    if not value:
        raise ValueError(reason)


def git(repo, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(repo), *args])


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == raw, f"Refusing changed retained input: {path.name}")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    require(path.read_bytes() == raw, "Persisted bytes differ")


def rows(raw):
    lines = "\n".join(line for line in raw.decode().splitlines() if not line.startswith("#"))
    return list(csv.DictReader(io.StringIO(lines), delimiter="\t", strict=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("kg", "generation", "archive", "authorities"):
        parser.add_argument("--" + field, type=Path, required=True)
    args = parser.parse_args()
    owner = git(ROOT, "show", f"{SOURCE}:{OWNER}")
    require(sha(owner) == "cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c", "Owner differs")
    require((ROOT / OWNER).read_bytes() == owner, "Physical owner differs")
    proposal_raw = git(ROOT, "show", f"{SOURCE}:{PROPOSAL}")
    require(sha(proposal_raw) == "ffa5989517b3754ab9227db9af30838c3590978e8cfcb1e92b453e01c83e5fee", "Proposal differs")
    require((ROOT / PROPOSAL).read_bytes() == proposal_raw, "Physical proposal differs")
    proposal = json.loads(proposal_raw)
    candidate = proposal["proposed_row"]
    require(len(candidate) == 13 and row_sha(candidate) == proposal["proposed_row_sha256"], "Full row differs")
    tsv = (ROOT / "reports/ristocetin_registry_identity_20261209/proposal.tsv").read_bytes()
    require(rows(tsv) == [candidate], "Physical TSV differs from complete JSON")
    declaration = git(args.kg, "show", f"{KG}:kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv")
    require(sha(declaration) == "9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4", "KG declaration differs")
    matches = [(i + 2, {key: row[key] for key in ("chemical_name", "ontology_id", "ontology_name", "category")})
               for i, row in enumerate(rows(declaration)) if row["ontology_id"] == HANDLE]
    require(matches == [(72, {"chemical_name": "ristocetin B", "ontology_id": HANDLE,
                             "ontology_name": "ristocetin B", "category": "biolink:ChemicalEntity"})], "Different original KG material")
    original = git(ROOT, "show", f"{IMPORT}:{OWNER}")
    require(sha(original) == "6daaeb6340a6f3a329c1d4e31d28e389d5a6f4d7ce83b811b79513c32806812f", "Original import differs")
    old, current = yaml.safe_load(original), yaml.safe_load(owner)
    require(old["identifier"] == current["identifier"] == HANDLE, "Different retained identifiers")
    require(old["preferred_term"] == current["preferred_term"] == "Ristocetin B", "Different material labels")
    require(old["curation_history"][0]["action"] == "CREATED_FROM_KGM_PLACEHOLDER"
            and HANDLE in old["curation_history"][0]["changes"], "Different original import activity")
    require(current["mim_id"] == SUBJECT, "Different permanent owner")
    mint = [row for row in rows((ROOT / "data/ids/mim_id_registry.tsv").read_bytes()) if row["mim_id"] == SUBJECT]
    require(len(mint) == 1 and mint[0]["status"] == "active", "Ambiguous or inactive permanent mint")
    require(SUBJECT.encode() not in (ROOT / "data/ids/mim_id_lifecycle.tsv").read_bytes(), "Lifecycle requires review")
    generation = args.generation.read_bytes()
    require(sha(generation) == "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670", "November input differs")
    generated = [row for row in rows(generation) if row["subject_id"] == SUBJECT and row["object_id"] == HANDLE]
    require(len(generated) == 1 and row_sha(generated[0]) == proposal["historical_replacement_sha256"], "Wrong generated preimage")
    archive_raw = args.archive.read_bytes()
    require(sha(archive_raw) == "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9", "December archive differs")
    with tarfile.open(args.archive, "r:gz") as archive:
        manifest = json.load(archive.extractfile("manifest.json"))
        for name, expected in manifest["files"].items():
            require(sha(archive.extractfile(name).read()) == expected, "Changed archive member")
        held = archive.extractfile("withheld_mappings.sssom.tsv").read()
        ledger = archive.extractfile("mapping-dispositions.tsv").read()
    held_local = [row for row in rows(held) if row["subject_id"] == SUBJECT]
    registry = [row for row in held_local if row["object_id"] == HANDLE]
    require(len(registry) == 1 and row_sha(registry[0]) == proposal["historical_held_registry_sha256"], "Wrong December preimage")
    preserved = [row for row in rows(ledger) if row["owner_record"] == OWNER]
    require(len(preserved) == 2 and all(row["disposition"] == "WITHHOLD" for row in preserved), "Original holds differ")
    identity_fields = ("subject_id", "subject_label", "predicate_id", "object_id", "object_label", "object_source")
    require(all(candidate[key] == registry[0][key] for key in identity_fields), "Material pair changed")
    for name, raw in (("kg-declaration.tsv", declaration), ("original-mim-owner.yaml", original),
                      ("native-generation.tsv", generation), ("withheld_mappings.sssom.tsv", held),
                      ("mapping-dispositions.tsv", ledger)):
        write(PRIVATE / name, raw)
    for name, expected in {
        "semapv.html": "7bca9af9799e4b46516a7574d16feba2c9c04e04fdbecd6e17eb8b16ea348b4d",
        "sssom-guidance.html": "c8ee06f3aca6e3f204b8831715c46f7ff7b22668aa569c56ae3f8df34051daf4",
        "sssom-slot.html": "7d25fff24e21b49c31855e40b64043e6afaeb8bc2400c563e50bd7f8a71cf69d",
    }.items():
        raw = (args.authorities / name).read_bytes()
        require(sha(raw) == expected, "Different method authority")
        write(PRIVATE / name, raw)
    receipt = {"source_revision": SOURCE, "proposal_json_sha256": sha(proposal_raw),
               "proposal_tsv_sha256": sha(tsv), "row_sha256": row_sha(candidate),
               "owner_path": OWNER, "owner_sha256": sha(owner), "original_kg_material": matches,
               "original_mim_import_sha256": sha(original), "mint": mint[0],
               "historical_generated_row_sha256": row_sha(generated[0]),
               "historical_held_row_sha256": row_sha(registry[0]),
               "retained_holds": [{key: row[key] for key in ("source_position", "row_sha256", "disposition")} for row in preserved],
               "archive_sha256": sha(archive_raw), "all_archive_member_hashes_verified": True,
               "private_input_files": {str((PRIVATE / name).relative_to(ROOT)): sha((PRIVATE / name).read_bytes())
                                       for name in ("kg-declaration.tsv", "mapping-dispositions.tsv",
                                                    "native-generation.tsv", "original-mim-owner.yaml",
                                                    "semapv.html", "sssom-guidance.html", "sssom-slot.html",
                                                    "withheld_mappings.sssom.tsv")},
               "release_decisions_changed": 0}
    output = ROOT / "reports/ristocetin_primary_1963/inspection.json"
    write(output, (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode())
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
