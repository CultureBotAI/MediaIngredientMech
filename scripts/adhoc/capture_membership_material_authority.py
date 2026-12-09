"""Acquire the official ChEBI JSON for a selected #1799 source/owner, 2026-12-09.

Input is an explicit numeric ChEBI accession. Preserve original response and metadata for
the private shared-literature catalog. Existing captures are validated and reused.
"""

import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


def capture(directory, identifier):
    if identifier == "CID62881":
        capture_mesylate(directory)
        return
    if not re.fullmatch(r"[1-9][0-9]*", identifier):
        raise ValueError("expected numeric ChEBI accession")
    url = f"https://www.ebi.ac.uk/chebi/backend/api/public/compound/{identifier}/"
    directory.mkdir(exist_ok=True, parents=True)
    raw = directory / f"{identifier}.json"
    provenance = directory / f"{identifier}.provenance.json"
    if raw.exists() != provenance.exists():
        raise ValueError("incomplete authority acquisition")
    if not raw.exists():
        result = subprocess.run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "30",
                url,
            ],
            stdout=subprocess.PIPE,
            check=True,
        )
        data = json.loads(result.stdout)
        if (
            data["id"] != int(identifier)
            or data["chebi_accession"] != "CHEBI:" + identifier
        ):
            raise ValueError("unexpected authority response identity")
        now = (
            datetime.now(timezone.utc)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z")
        )
        meta = {
            "provider": "EMBL-EBI",
            "dataset": "ChEBI",
            "dataset_version": "",
            "retrieved_at": now,
            "source_modified_at": data.get("modified_on"),
            "request": {
                "method": "GET",
                "parameters": {"accession": "CHEBI:" + identifier, "format": "json"},
                "body_sha256": None,
                "summary": "Public ChEBI compound record in JSON representation",
            },
        }
        with raw.open("xb") as target:
            target.write(result.stdout)
        with provenance.open("x") as target:
            target.write(json.dumps(meta, indent=2) + "\n")
    data = json.loads(raw.read_bytes())
    meta = json.loads(provenance.read_bytes())
    if (
        data["chebi_accession"] != "CHEBI:" + identifier
        or data["id"] != int(identifier)
        or meta["request"]["parameters"]["accession"] != data["chebi_accession"]
    ):
        raise ValueError("wrong acquisition")
    print(
        identifier, len(raw.read_bytes()), hashlib.sha256(raw.read_bytes()).hexdigest()
    )


def capture_mesylate(directory):
    url = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/62881/property/Title,MolecularFormula,InChIKey/JSON"
    raw = directory / "CID62881.json"
    provenance = directory / "CID62881.provenance.json"
    directory.mkdir(exist_ok=True, parents=True)
    if raw.exists() != provenance.exists():
        raise ValueError("incomplete PubChem acquisition")
    if not raw.exists():
        result = subprocess.run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--location",
                "--max-time",
                "30",
                url,
            ],
            stdout=subprocess.PIPE,
            check=True,
        )
        (entry,) = json.loads(result.stdout)["PropertyTable"]["Properties"]
        if entry["CID"] != 62881 or entry["MolecularFormula"] != "C26H52N6O11S":
            raise ValueError("unexpected mesylate molecule")
        now = (
            datetime.now(timezone.utc)
            .replace(microsecond=0)
            .isoformat()
            .replace("+00:00", "Z")
        )
        meta = {
            "provider": "NCBI",
            "dataset": "PubChem Compound",
            "dataset_version": "",
            "retrieved_at": now,
            "source_modified_at": None,
            "request": {
                "method": "GET",
                "parameters": {"accession": "CID62881", "format": "JSON"},
                "body_sha256": None,
                "summary": "Public chemical identity properties for the mesylate salt",
            },
        }
        with raw.open("xb") as target:
            target.write(result.stdout)
        with provenance.open("x") as target:
            target.write(json.dumps(meta, indent=2) + "\n")
    print(
        "CID62881", len(raw.read_bytes()), hashlib.sha256(raw.read_bytes()).hexdigest()
    )


def register(directory, identifier, program, defer):
    raw = directory / f"{identifier}.json"
    accession = f"source:chebi:{identifier}-json"
    title = f"Official ChEBI {identifier} compound record"
    url = f"https://www.ebi.ac.uk/chebi/backend/api/public/compound/{identifier}/"
    if identifier == "CID62881":
        accession = "source:pubchem:CID62881-properties-json"
        title = "PubChem CID 62881 mesylate chemical properties"
        url = "https://pubchem.ncbi.nlm.nih.gov/compound/62881"
    pin = hashlib.sha256(raw.read_bytes()).hexdigest()
    try:
        existing = subprocess.run(
            [
                str(program),
                "get",
                "--id",
                accession,
                "--kind",
                "artifact",
                "--sha256",
                pin,
            ],
            timeout=10,
            stdout=subprocess.PIPE,
        )
    except subprocess.TimeoutExpired:
        existing = None
    if existing is not None and existing.returncode == 0:
        print(accession, "catalogued", pin)
        return
    result = subprocess.run(
        [
            str(program),
            "ingest-artifact",
            str(raw),
            "--id",
            accession,
            "--media-type",
            "application/json",
            "--source-url",
            url,
            "--rights",
            "open-access",
            "--title",
            title,
            "--provenance-file",
            str(directory / f"{identifier}.provenance.json"),
            *(["--defer"] if defer else []),
        ],
        stdout=subprocess.PIPE,
    )
    receipt = json.loads(result.stdout)
    if (
        result.returncode not in (0, 2)
        or receipt["object_sha256"] != pin
        or receipt["status"] not in ("pending", "shared")
    ):
        raise ValueError("source registration did not preserve captured object")
    print(accession, receipt["status"], pin, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("accession", nargs="+")
    parser.add_argument(
        "--register",
        type=Path,
        help="register validated source bytes through the shared-literature CLI",
    )
    parser.add_argument(
        "--defer",
        action="store_true",
        help="defer publication to the configured library sync",
    )
    args = parser.parse_args()
    for accession in args.accession:
        capture(args.directory, accession)
        if args.register:
            register(args.directory, accession, args.register, args.defer)
