"""Prepare a source-backed Ristocetin B registry assertion for review (#1960, 2026-12-09).

Read two Git histories, the November generated rows, the December archive and
the physical MIM owner. Write the native TSV, JSON review target and provenance.
"""

import argparse
import csv
import io
import json
import tarfile
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
from scripts.adhoc.prepare_ardacin_registry_row import (
    DECLARATION,
    IMPORT,
    KG,
    OWNER,
    digest,
    git_file,
    structured_row,
    verified,
)

RECORD = "data/ingredients/mapped/Ristocetin_B.yaml"
MIM_ID = "MIM:0002208"
HANDLE = "kgmicrobe.compound:ristocetin_b"
OWNER_SHA = "cf71f190e0582733f6d46664a09a2333aea59e48b4f00ab98a72afab4b68334c"
HELD_SHA = "45bf121ef3b2eed2ba0eb5fcb5c468aeae542cc7d91adab5a0d52da1d20157e4"
ARCHIVE_SHA = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
NOVEMBER_SHA = "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"


def material_row(rows):
    hits = [
        (i, row)
        for i, row in enumerate(rows, 1)
        if row["subject_id"] == MIM_ID and row["object_id"] == HANDLE
    ]
    if len(hits) != 1 or hits[0][1]["predicate_id"] != "skos:exactMatch":
        raise ValueError("Expected one exact registry assertion for the selected MIM owner")
    return hits[0]


def prepare(mim, kg, owner_root, archive, generation):
    source = git_file(
        kg, KG, DECLARATION, "9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4"
    )
    reader = csv.DictReader(io.StringIO(source.decode()), delimiter="\t", strict=True)
    declarations = [
        (reader.line_num, row["chemical_name"], row["ontology_name"], row["category"])
        for row in reader
        if row["ontology_id"] == HANDLE
    ]
    if declarations != [(72, "ristocetin B", "ristocetin B", "biolink:ChemicalEntity")]:
        raise ValueError("Original KG material declaration differs")
    imported = git_file(
        mim, IMPORT, RECORD, "6daaeb6340a6f3a329c1d4e31d28e389d5a6f4d7ce83b811b79513c32806812f"
    )
    owner = git_file(mim, OWNER, RECORD, OWNER_SHA)
    if (owner_root / RECORD).read_bytes() != owner:
        raise ValueError("Current physical owner differs from the pinned owner")
    first, current = yaml.safe_load(imported), yaml.safe_load(owner)
    if not (
        first["identifier"] == current["identifier"] == HANDLE
        and first["preferred_term"] == current["preferred_term"] == "Ristocetin B"
        and first["curation_history"][0]["action"] == "CREATED_FROM_KGM_PLACEHOLDER"
        and HANDLE in first["curation_history"][0]["changes"]
        and current["mim_id"] == MIM_ID
    ):
        raise ValueError("KG registry import and permanent owner do not agree")
    november = verified(generation.read_bytes(), NOVEMBER_SHA, "November generation")
    _, schema, generated = read_sssom(generation, content=november)
    generated_position, original_row = material_row(generated)
    raw = verified(archive.read_bytes(), ARCHIVE_SHA, "Frozen December successor")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as release:
        table = release.extractfile("withheld_mappings.sssom.tsv").read()
        ledger = release.extractfile("mapping-dispositions.tsv").read()
    _, held_schema, held_rows = read_sssom(Path("withheld_mappings.sssom.tsv"), content=table)
    _, held = material_row(held_rows)
    decisions = list(csv.DictReader(io.StringIO(ledger.decode()), delimiter="\t", strict=True))
    decision = decisions[2465]
    if (
        held_schema != schema
        or len(schema) != 13
        or row_sha256(held) != HELD_SHA
        or (
            decision["source_position"],
            decision["row_sha256"],
            decision["owner_record"],
            decision["owner_record_sha256"],
            decision["disposition"],
        )
        != ("2466", HELD_SHA, RECORD, OWNER_SHA, "WITHHOLD")
    ):
        raise ValueError("The historical release row, owner or disposition differs")
    kg_url = f"https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/{KG}/{DECLARATION}#L72"
    import_url = f"https://github.com/CultureBotAI/MediaIngredientMech/blob/{IMPORT}/{RECORD}"
    row = dict(
        held,
        source=f"{kg_url}|{import_url}",
        mapping_date="2026-12-09",
        confidence="",
        comment="KG-Microbe declared this local Ristocetin B identifier. MIM imported the same identifier and retains it on this permanent record.",
        mapping_justification="semapv:MappingReview",
        other="",
        validation_method="",
    )
    target = {
        "proposed_row": row,
        "proposed_row_sha256": row_sha256(row),
        "historical_replacement_sha256": row_sha256(original_row),
        "owner_path": RECORD,
        "owner_sha256": OWNER_SHA,
        "historical_held_registry_sha256": HELD_SHA,
    }
    tsv, review_json = structured_row(schema, target)
    evidence = {
        "status": "PROPOSED_FOR_INDEPENDENT_REVIEW",
        "source_position": 2466,
        "archive_sha256": ARCHIVE_SHA,
        "november_generation_sha256": NOVEMBER_SHA,
        "generated_position": generated_position,
        "historical_disposition": decision["disposition"],
        "historical_reason": decision["review_reason"],
        "parent_rows_covered": 0,
        "kg_source": kg_url,
        "kg_file_sha256": digest(source),
        "mim_import": import_url,
        "mim_import_sha256": digest(imported),
        "mim_owner_revision": OWNER,
        "mim_owner_sha256": digest(owner),
        "proposal_json_sha256": digest(review_json),
        "proposal_tsv_sha256": digest(tsv),
        "source_bindings_admitted": 0,
        "release_decisions_changed": 0,
    }
    return {
        "proposal.json": review_json,
        "proposal.tsv": tsv,
        "provenance.json": (json.dumps(evidence, indent=2, sort_keys=True) + "\n").encode(),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ("mim", "kg", "owner_root", "archive", "generation", "output"):
        parser.add_argument(field, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    products = prepare(args.mim, args.kg, args.owner_root, args.archive, args.generation)
    if not args.check:
        args.output.mkdir(parents=True, exist_ok=True)
    for name, data in products.items():
        path = args.output / name
        if not args.check:
            path.write_bytes(data)
        if path.read_bytes() != data:
            raise ValueError(f"Artifact differs: {name}")


if __name__ == "__main__":
    main()
