"""Prepare the registry-only row 1118 review target in #1884 (2026-12-09).

Compare the original Git declaration and import, frozen owner, November table,
December release and native selected row. Probe the original #1972 authority
check. Write one new evidence directory, or compare with existing results.
"""

import argparse
import csv
import io
import json
import subprocess
import tarfile
from pathlib import Path
from types import ModuleType
from unittest.mock import patch

import yaml

import mediaingredientmech
from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom, row_sha256
from scripts.adhoc.diagnose_newly_held_publication_selection import (
    NATIVE,
    OWNER_REV,
    RELEASE,
    ROOT,
    blob,
    checked,
    require,
    sha,
)

KG_REV = "78a0234605a5315fb2926ec4fdc61b3cda0345e0"
IMPORT = "64765dc94ef1e18cbae8042ea9209c5678b2b1c4"
OP = "2a4a57947953928dd6a80e8d6e6bc54bba0cd916"
OP_PATH = "src/mediaingredientmech/curate/registry_rows.py"
DECL = "kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv"
KG_HASH = "9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4"
OWNER = "data/ingredients/mapped/E_4_Aminostyryl_Acetate.yaml"
MINT_HASH = "826f4ebd869cb09a330121cac5dcdf93d8a187c7c6e5a78021c0272633ae631b"
OWNER_HASH = "d8a2278df599dbbb3b252785b72ccb913a04b8e6883708f337b575f652f4f1cd"
SELECTION = "reports/successor_sssom_20261208/native-selection-newly-held-17/selection.json"
SELECTION_HASH = "4e58933d83ebd4b7cd0c3cca3dd05ebb59c810ee9b9ba63b0cec33e930dce29d"
SELECTED = "5f255310dd83ef004951f1ef5b43772675f6d5c5fed9ca817b82a7b910d9f83e"
HELD = "7e814d28e81a33f6a89e897487c503c1fbd45e7ea04a24ae7a15c9d6d09c6ab1"
SUBJECT = "MIM:0000998"
HANDLE = "kgmicrobe.compound:e_4_aminostyryl_acetate"
NAME = "(E)-4-Aminostyryl acetate"
EARLIER_NAME = "E 4 Aminostyryl Acetate"
KG_URL = f"https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/{KG_REV}/{DECL}#L186"
MINT_URL = f"https://github.com/CultureBotAI/MediaIngredientMech/blob/{IMPORT}/{OWNER}"


def tsv(raw):
    return csv.DictReader(io.StringIO(raw.decode()), delimiter="\t", strict=True)


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def owner_and_declaration(kg):
    source = subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(kg), "cat-file", "blob", f"{KG_REV}:{DECL}"]
    )
    checked(source, KG_HASH, DECL)
    declarations = tsv(source)
    matches = [
        (declarations.line_num, r["chemical_name"], r["ontology_name"], r["category"])
        for r in declarations
        if r["ontology_id"] == HANDLE
    ]
    require(
        matches == [(186, NAME, NAME, "biolink:ChemicalEntity")],
        "Original typed declaration differs",
    )
    minted = checked(blob(IMPORT, OWNER), MINT_HASH, "original MIM import")
    current = yaml.safe_load(checked(blob(OWNER_REV, OWNER), OWNER_HASH, "frozen owner"))
    prior = yaml.safe_load(minted)
    require(
        prior["identifier"]
        == prior["ontology_mapping"]["ontology_id"]
        == current["identifier"]
        == current["ontology_mapping"]["ontology_id"]
        == HANDLE
        and prior["preferred_term"] == EARLIER_NAME
        and current["preferred_term"] == NAME
        and prior["curation_history"][0]["action"] == "CREATED_FROM_KGM_PLACEHOLDER"
        and HANDLE in prior["curation_history"][0]["changes"]
        and current["mim_id"] == SUBJECT
        and current["mapping_status"] == "MAPPED"
        and current["ontology_mapping"]["mapping_quality"] == "FALLBACK_REGISTRY",
        "MIM identity or original import chain differs",
    )
    actions = [h["action"] for h in current["curation_history"]]
    require(
        "SOURCE_REVIEW_PROPOSAL" in actions
        and "CORRECTED_AGENT_MAPPING_EVIDENCE_PROVENANCE" in actions,
        "Missing owner evidence correction",
    )
    return source, minted


def verify_authority(row, source, minted):
    # Execute the actual decision and its require() from the immutable native blob.
    # Its authority path reads exactly the two captured original byte strings.
    primary_path = "src/mediaingredientmech/primary_mapping_methods.py"
    primary_bytes = blob(OP, primary_path)
    primary = ModuleType("original_primary_mapping_methods")
    exec(compile(primary_bytes, f"{OP}:{primary_path}", "exec"), primary.__dict__)
    program = blob(OP, OP_PATH)
    module = ModuleType("original_registry_authority")
    with patch.object(mediaingredientmech, "primary_mapping_methods", primary, create=True):
        exec(compile(program, f"{OP}:{OP_PATH}", "exec"), module.__dict__)
    inputs = {DECL: source, OWNER: minted}
    read_paths = []

    def read(path, expected):
        read_paths.append(path)
        return checked(inputs[path], expected, path)

    refs = {
        "declaration": {"path": DECL, "source_url": KG_URL, "sha256": KG_HASH},
        "import": {"path": OWNER, "source_url": MINT_URL, "sha256": MINT_HASH},
    }
    try:
        module._authority(refs, row, read)
    except ValueError as exc:
        reason = str(exc)
        require(
            reason == "Reviewed registry row: original MIM import identifies another material"
            and read_paths == [DECL, OWNER],
            "Unexpected native authority result",
        )
    else:
        raise ValueError("Historical authority unexpectedly accepted")
    return {
        "revision": OP,
        "path": OP_PATH,
        "sha256": sha(program),
        "result": "REFUSED",
        "primary_mapping_methods_sha256": sha(primary_bytes),
        "native_reason": reason,
        "originals_read": read_paths,
    }


def physical_rows(generation, archive):
    selected_data = checked(
        (ROOT / SELECTION).read_bytes(), SELECTION_HASH, "original 17-row selection"
    )
    (entry,) = [
        r for r in json.loads(selected_data)["all_subject_rows"] if r["subject_id"] == SUBJECT
    ]
    (preimage,) = entry["canonical_preimages"]
    require(
        entry["owner_sha256"] == OWNER_HASH
        and entry["owner_path"] == OWNER
        and preimage["original_position"] == 1118
        and preimage["release_disposition"] == "WITHHOLD"
        and row_sha256(preimage["row"]) == HELD
        and row_sha256(entry["proposed_row"]) == SELECTED,
        "Selected full-row or original hold does not match",
    )
    november = checked(generation.read_bytes(), NATIVE, "November SSSOM")
    _, fields, rows = read_sssom(generation, content=november)
    require(
        len(rows) == 3543 and len(fields) == 13 and rows[1214] == entry["generated_row"],
        "Native November generation differs",
    )
    raw = checked(archive.read_bytes(), RELEASE, "December release")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as release:
        decisions = list(tsv(release.extractfile("mapping-dispositions.tsv").read()))
        require(len(decisions) == 9620, "Unexpected December denominator")
        expected = {
            "source_position": "1118",
            "subject_id": SUBJECT,
            "object_id": HANDLE,
            "row_sha256": HELD,
            "owner_record_sha256": OWNER_HASH,
            "owner_record": OWNER,
            "disposition": "WITHHOLD",
        }
        require(
            all(decisions[1117][k] == v for k, v in expected.items()),
            "Archived disposition differs",
        )
        for filename, count, same_owner in (
            ("ingredient_mappings.sssom.tsv", 8312, []),
            ("withheld_mappings.sssom.tsv", 1308, [preimage["row"]]),
        ):
            data = release.extractfile(filename).read()
            _, header, part = read_sssom(Path(filename), content=data)
            require(
                header == fields
                and len(part) == count
                and [r for r in part if r["subject_id"] == SUBJECT] == same_owner,
                "Physical partition differs",
            )
    return fields, entry


def prepare(kg, generation, archive):
    declaration, minted = owner_and_declaration(kg)
    fields, entry = physical_rows(generation, archive)
    generated, selected = entry["generated_row"], entry["proposed_row"]
    require(
        {k for k in fields if selected[k] != generated[k]} == {"source"}
        and selected["mapping_justification"] == "semapv:ManualMappingCuration"
        and selected["confidence"] == "0.9"
        and selected["subject_id"] == SUBJECT
        and selected["object_id"] == HANDLE
        and selected["predicate_id"] == "skos:exactMatch"
        and selected["subject_label"] == selected["object_label"] == NAME,
        "Selected identity differs",
    )
    row = dict(
        selected,
        mapping_date="2026-12-09",
        mapping_justification="semapv:MappingReview",
        confidence="",
        source=f"{KG_URL}|{MINT_URL}",
        comment="KG-Microbe declared this local identifier with the E-isomer spelling. MIM imported the same identifier with a flattened label and retained it when correcting the preferred name.",
    )
    target = {
        "proposed_row": row,
        "proposed_row_sha256": row_sha256(row),
        "owner_path": OWNER,
        "owner_sha256": OWNER_HASH,
        "historical_replacement_sha256": row_sha256(generated),
        "historical_held_registry_sha256": HELD,
    }
    table = _tsv(fields, [row])
    require(list(tsv(table)) == [row], "TSV representation differs")
    evidence = {
        "source_position": 1118,
        "generated_position": 1215,
        "owner_revision": OWNER_REV,
        "source_declaration_sha256": KG_HASH,
        "mim_import_sha256": MINT_HASH,
        "archive_sha256": RELEASE,
        "november_generation_sha256": NATIVE,
        "native_selection_sha256": SELECTION_HASH,
        "selected_row_sha256": SELECTED,
        "candidate_json_sha256": sha(encoded(target)),
        "candidate_tsv_sha256": sha(table),
        "changed_fields_from_native_selection": sorted(k for k in fields if row[k] != selected[k]),
        "native_authority_check": verify_authority(row, declaration, minted),
        "recommendation": "Retain WITHHOLD for the published row and for the inherited manual-method and confidence claims. Review the new cross-reference between the two local records using the original typed handle and the documented spelling correction.",
        "source_bindings_admitted": 0,
        "release_decisions_changed": 0,
    }
    return {
        "proposal.tsv": table,
        "proposal.json": encoded(target),
        "provenance.json": encoded(evidence),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("kg", "generation", "archive", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    products = prepare(args.kg, args.generation, args.archive)
    if not args.check:
        args.output.mkdir(parents=True, exist_ok=False)
        for name, content in products.items():
            (args.output / name).write_bytes(content)
    for name, content in products.items():
        require((args.output / name).read_bytes() == content, f"Changed result: {name}")


if __name__ == "__main__":
    main()
