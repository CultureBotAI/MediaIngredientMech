"""Reconcile held row 1822 with its generated and selected replacements for #1698.

2026-12-09. Input: the historical Claw SSSOM, candidate release archive and
retained ChEBI SQLite. Output: a JSON evidence receipt on stdout. No decisions are written.
"""

import argparse
import csv
import hashlib
import io
import json
import sqlite3
import tarfile
from contextlib import closing
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

ROOT = Path(__file__).resolve().parents[2]
SELECTION = (
    "reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json"
)
OWNER = "data/ingredients/mapped/Menadione.yaml"
TARGET = "CHEBI:28869"
SUBJECT = "MIM:0001622"
DB_SHA = "081d065c12487e567fac48ab8c5ee87cc533b2ac89e22f47c119be4ee37ff0b7"


def require(value, message):
    if not value:
        raise ValueError(message)


def checked(path, expected):
    raw = path.read_bytes()
    require(
        hashlib.sha256(raw).hexdigest() == expected,
        f"Input digest differs: {path.name}",
    )
    return raw


def chemical_statements(path):
    # Open the same immutable physical SQLite used for the KG build.
    before = path.stat()
    with path.open("rb") as source:
        require(
            hashlib.file_digest(source, "sha256").hexdigest() == DB_SHA,
            "Wrong ChEBI edition",
        )
    with closing(
        sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
    ) as db:
        rows = db.execute(
            "SELECT predicate, value FROM statements WHERE subject = ? AND value IS NOT NULL",
            (TARGET,),
        ).fetchall()
    after = path.stat()
    require(
        (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
        == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
        "ChEBI snapshot changed",
    )
    return set(rows)


def audit(generation, archive, database):
    canonical_name = "mappings/ingredient_mappings.sssom.tsv"
    original = checked(
        ROOT / canonical_name,
        "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e",
    )
    generated = checked(
        generation, "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"
    )
    selected = checked(
        ROOT / SELECTION,
        "4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d",
    )
    data = checked(
        archive, "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
    )
    subject_rows = [
        x
        for x in json.loads(selected)["all_subject_rows"]
        if x["subject_id"] == SUBJECT
    ]
    require(len(subject_rows) == 1, "Unexpected subject history")
    entry = subject_rows[0]
    old = read_sssom(Path(canonical_name), content=original)[2][1821]
    native = read_sssom(generation, content=generated)[2][2048]
    require(
        entry["canonical_preimages"]
        == [
            {
                "original_position": 1822,
                "release_disposition": "WITHHOLD",
                "row": old,
                "row_sha256": row_sha256(old),
            }
        ]
        and entry["original_generation_position"] == 2049
        and entry["generated_row"] == native,
        "Selected historical or generated row differs from physical input",
    )
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
        with tar.extractfile("mapping-dispositions.tsv") as member:
            ledger = list(
                csv.DictReader(io.StringIO(member.read().decode()), delimiter="\t")
            )

        def payload(name):
            with tar.extractfile(name) as member:
                return read_sssom(Path(name), content=member.read())[2]

        require(
            old in payload("withheld_mappings.sssom.tsv")
            and not any(
                r["subject_id"] == SUBJECT
                for r in payload("ingredient_mappings.sssom.tsv")
            ),
            "Release tables disagree with the held subject",
        )
    decision = ledger[1821]
    require(
        decision["source_position"] == "1822"
        and decision["disposition"] == "WITHHOLD"
        and decision["row_sha256"] == row_sha256(old)
        and decision["owner_record_sha256"] == entry["owner_sha256"]
        and decision["owner_record"] == OWNER,
        "Physical release decision or material owner differs",
    )
    owner = yaml.safe_load(checked(ROOT / OWNER, entry["owner_sha256"]))
    proposed = entry["proposed_row"]
    expected_source = "|".join(
        dict.fromkeys((old["source"] + "|" + native["source"]).split("|"))
    )
    require(
        proposed == dict(native, source=expected_source)
        and row_sha256(proposed) == entry["proposed_sha256"],
        "Proposed full row differs from native source history",
    )
    require(
        owner["mim_id"] == native["subject_id"] == SUBJECT
        and owner["identifier"] == native["object_id"] == TARGET
        and owner["ontology_mapping"]["ontology_id"] == TARGET,
        "Wrong primary chemical owner",
    )
    terms = chemical_statements(database)
    props = owner["chemical_properties"]
    structure = {
        "inchi": props["inchi"],
        "formula": props["molecular_formula"],
        "cas": props["cas_rn"],
    }
    require(
        {
            ("rdfs:label", native["object_label"]),
            ("chemrof:inchi_string", structure["inchi"]),
            ("chemrof:generalized_empirical_formula", structure["formula"]),
            ("chemrof:charge", "0"),
            ("oio:hasDbXref", "cas:" + structure["cas"]),
        }
        <= terms,
        "Neutral identity disagrees",
    )
    synonyms = {s["synonym_text"]: s for s in owner["synonyms"]}
    tokens = native["other"].split("|")
    old_tokens = old["other"].split("|")
    require(
        synonyms["Hemodal"]["synonym_type"] == "REJECTED_LABEL"
        and "Hemodal" in old_tokens
        and not any(token.casefold() == "hemodal" for token in tokens),
        "Original label hold failed",
    )
    names = {}
    for token in tokens:
        predicates = sorted(
            {
                p
                for p, val in terms
                if p
                in (
                    "oio:hasExactSynonym",
                    "oio:hasRelatedSynonym",
                    "rdfs:label",
                    "oio:hasDbXref",
                )
                and val.casefold() == token.casefold()
            }
        )
        own = synonyms.get(token, {})
        require(
            predicates
            or (
                token == "Menadione (Vitamin K3)"
                and own.get("synonym_type") == "RAW_TEXT"
                and own.get("source", "").startswith("ATCC Medium 1257")
            ),
            "Unaccounted name: " + token,
        )
        names[token] = {
            "chebi_predicates": predicates,
            "owner_synonym_type": own.get("synonym_type"),
        }
    return {
        "subject": SUBJECT,
        "object": TARGET,
        "owner_sha256": entry["owner_sha256"],
        "source_position": 1822,
        "original_row_sha256": row_sha256(old),
        "generated_position": 2049,
        "generated_row_sha256": row_sha256(native),
        "selected_row_sha256": row_sha256(proposed),
        "selected_row": proposed,
        "physical_release_decision": decision,
        "selected_history_sha256": hashlib.sha256(selected).hexdigest(),
        "generator_table_sha256": hashlib.sha256(generated).hexdigest(),
        "archive_sha256": hashlib.sha256(data).hexdigest(),
        "chebi_sha256": DB_SHA,
        "chemical_identity": structure,
        "added_names": sorted(set(tokens) - set(old_tokens)),
        "removed_names": sorted(set(old_tokens) - set(tokens)),
        "aliases": names,
        "source_decisions_added": 0,
        "release_decisions_added": 0,
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("generation", "archive", "database"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    print(
        json.dumps(
            audit(args.generation, args.archive, args.database),
            sort_keys=True,
            indent=2,
        )
    )
