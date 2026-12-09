"""Prepare a review-only identifier mapping for Ardacin B (#1883, 2026-12-09).

Inputs are two Git histories, the native November generation and the December
withheld table. Outputs are a TSV row, its JSON review input and provenance.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

import yaml

from mediaingredientmech.export.reviewed_sssom import _tsv, read_sssom
from mediaingredientmech.review_claims import payload_sha256

KG = "78a0234605a5315fb2926ec4fdc61b3cda0345e0"
IMPORT = "64765dc94ef1e18cbae8042ea9209c5678b2b1c4"
OWNER = "783620bbf7b891aca8e849891b40f255c98f6e98"
EARLIER_SELECTION = "116c30c8fc7ac1e7f46528969066fad2d322a344"
DECLARATION = "kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv"
RECORD = "data/ingredients/mapped/Ardacin_B.yaml"
SELECTION = "reports/successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json"
HANDLE = "kgmicrobe.compound:ardacin_b"
MIM_ID = "MIM:0000376"
HISTORICAL = "1133bb7ad1421b4c3e84d39b3ef1956bfd056394835db39dc482817bb585a822"
PARENT = "fad8d62dd99d70bdc9ba0f8f40b4056c6b77c1b69bf5036b3c6f002716e3b8cf"
KG_SOURCE = f"https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/{KG}/{DECLARATION}#L79"
MIM_SOURCE = f"https://github.com/CultureBotAI/MediaIngredientMech/blob/{IMPORT}/{RECORD}"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def verified(content, expected, name):
    if digest(content) != expected:
        raise ValueError(f"{name} differs from the reviewed input")
    return content


def git_file(repo, revision, path, sha):
    content = subprocess.check_output(["git", "-C", str(repo), "show", f"{revision}:{path}"])
    return verified(content, sha, path)


def declaration_line(raw):
    rows = csv.DictReader(io.StringIO(raw.decode()), delimiter="\t", strict=True)
    matches = [(rows.line_num, row) for row in rows if row["ontology_id"] == HANDLE]
    if len(matches) != 1:
        raise ValueError("Expected one original compound declaration")
    line, row = matches[0]
    if (line, row["chemical_name"], row["ontology_name"]) != (79, "ardacin B", "ardacin B"):
        raise ValueError("Original compound name or locator changed")
    return line


def structured_row(fields, review_input):
    """Require the reviewer's complete JSON target to round-trip through the 13-column TSV."""
    table = _tsv(fields, [review_input["proposed_row"]])
    review_json = (json.dumps(review_input, indent=2, sort_keys=True) + "\n").encode()
    decoded = list(csv.DictReader(io.StringIO(table.decode()), delimiter="\t", strict=True))
    if decoded != [json.loads(review_json)["proposed_row"]]:
        raise ValueError("TSV and structured review input describe different rows")
    return table, review_json


def prepare(mim, kg, generation, withheld):
    declaration = git_file(
        kg, KG, DECLARATION, "9d917e8ef4082764d989e1c1cdb63e6533b228e46466af0217386c2c3861d5a4"
    )
    line = declaration_line(declaration)
    original = git_file(
        mim, IMPORT, RECORD, "5126d2cdcc9db8ebe99477353c9fb34b30db7ce27d51ed82f1514030442e0e6c"
    )
    current = git_file(
        mim, OWNER, RECORD, "985a4649b83da818ede8bf9798bf0af3dda517d26991d5cb6974132c08443f2a"
    )
    imported, owner = yaml.safe_load(original), yaml.safe_load(current)
    if (
        imported["identifier"] != HANDLE
        or imported["curation_history"][0]["action"] != "CREATED_FROM_KGM_PLACEHOLDER"
        or owner["identifier"] != HANDLE
        or owner["mim_id"] != MIM_ID
        or imported["preferred_term"] != owner["preferred_term"]
        or owner["preferred_term"] != "Ardacin B"
    ):
        raise ValueError("Source import and frozen permanent owner must identify the same record")

    proposal = git_file(
        mim,
        EARLIER_SELECTION,
        SELECTION,
        "0994dd0a83b7007af54d84f36ac83ebbd61b2a4c6cdc132151fc2e632f1848c3",
    )
    earlier = json.loads(proposal)["corrections"][0]
    generated_bytes = verified(
        generation.read_bytes(),
        "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670",
        "November generation",
    )
    _, fields, generated = read_sssom(generation, content=generated_bytes)
    if generated[447] != earlier["generated_row"] or len(fields) != 13:
        raise ValueError("November registry row or schema mismatch")
    held_bytes = verified(
        withheld.read_bytes(),
        "7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e",
        "December withheld table",
    )
    _, held_fields, held = read_sssom(withheld, content=held_bytes)
    local_holds = {payload_sha256(row) for row in held if row["subject_id"] == MIM_ID}
    if held_fields != fields or local_holds != {HISTORICAL, PARENT}:
        raise ValueError("December held registry and parent rows do not match")
    baseline = earlier["corrected_row"]
    if (
        earlier["release_disposition"] != "WITHHOLD"
        or baseline["subject_id"] != MIM_ID
        or baseline["object_id"] != HANDLE
        or baseline["predicate_id"] != "skos:exactMatch"
        or payload_sha256(baseline) != earlier["corrected_sha256"]
    ):
        raise ValueError("Earlier full-row proposal mismatch")

    candidate = dict(
        baseline,
        source=f"{KG_SOURCE}|{MIM_SOURCE}",
        comment="KG-Microbe declared this local Ardacin B identifier. MIM imported the same identifier and retains it on this permanent record.",
        mapping_date="2026-12-09",
        confidence="",
    )
    review_input = {
        "proposed_row": candidate,
        "proposed_row_sha256": payload_sha256(candidate),
        "historical_replacement_sha256": payload_sha256(generated[447]),
        "owner_path": RECORD,
        "owner_sha256": digest(current),
        "historical_held_registry_sha256": HISTORICAL,
    }
    table, review_json = structured_row(fields, review_input)
    corrected = dict(candidate, mapping_justification="semapv:MappingReview")
    corrected_table, corrected_json = structured_row(
        fields,
        {
            **review_input,
            "proposed_row": corrected,
            "proposed_row_sha256": payload_sha256(corrected),
            "supersedes_proposal_sha256": digest(review_json),
            "supersedes_row_sha256": payload_sha256(candidate),
        },
    )
    receipt = {
        "status": "PROPOSED_FOR_REVIEW",
        "kg_declaration": {
            "revision": KG,
            "path": DECLARATION,
            "line": line,
            "sha256": digest(declaration),
        },
        "original_mim_import": {"revision": IMPORT, "path": RECORD, "sha256": digest(original)},
        "permanent_mim_owner": {"revision": OWNER, "path": RECORD, "sha256": digest(current)},
        "native_generation_sha256": digest(generated_bytes),
        "native_row_448_sha256": payload_sha256(generated[447]),
        "withheld_table_sha256": digest(held_bytes),
        "held_registry_row_429_sha256": HISTORICAL,
        "held_parent_row_428_sha256": PARENT,
        "earlier_selection_revision": EARLIER_SELECTION,
        "earlier_selection_path": SELECTION,
        "earlier_selection_file_sha256": digest(proposal),
        "earlier_proposed_row_sha256": payload_sha256(baseline),
        "changed_fields": sorted(field for field in fields if candidate[field] != baseline[field]),
        "candidate_row_sha256": payload_sha256(candidate),
        "candidate_tsv_sha256": digest(table),
    }
    return {
        "candidate-row.tsv": table,
        "proposal.json": review_json,
        "provenance.json": (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(),
        "mapping-review-row.tsv": corrected_table,
        "mapping-review-proposal.json": corrected_json,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mim_repo", "kg_repo", "native_generation", "withheld_table", "output_dir"):
        parser.add_argument(name, type=Path)
    parser.add_argument(
        "--check", action="store_true", help="Verify the retained files byte for byte"
    )
    args = parser.parse_args()
    products = prepare(args.mim_repo, args.kg_repo, args.native_generation, args.withheld_table)
    if not args.check:
        args.output_dir.mkdir(parents=True, exist_ok=True)
    for name, expected in products.items():
        path = args.output_dir / name
        if args.check:
            verified(path.read_bytes(), digest(expected), name)
        else:
            path.write_bytes(expected)


if __name__ == "__main__":
    main()
