"""Audit the original BacDive inventory's label keys for KG-Microbe #2002, 2026-12-09.

Read the frozen material-only TSV and the 131-key typed-source ledger. Emit
aggregate spelling counts only. No namespace choice or source mapping is made.
"""

import argparse
import csv
import hashlib
import io
import json
import unicodedata
from collections import defaultdict
from pathlib import Path
from urllib.parse import quote, unquote_to_bytes

INVENTORY = "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969"
LEDGER = "f0b867c70528c9d4c8fb65e0b5ca822e2046a4d20c7c8c2ce25fa5b20798b9f3"
PREFIX = "bacdive.material-label:"


def pinned_rows(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Different frozen input: {path.name}")
    return csv.DictReader(io.StringIO(data.decode("utf-8"), newline=""), delimiter="\t")


def collisions(labels, normalize):
    grouped = defaultdict(set)
    for label in labels:
        grouped[normalize(label)].add(label)
    sizes = [len(group) for group in grouped.values() if len(group) > 1]
    return {"groups": len(sizes), "distinct_source_spellings": sum(sizes)}


def audit(inventory, ledger, one):
    spellings = {}
    inventory_rows = 0
    for row in pinned_rows(inventory, INVENTORY):
        key, literal = row["source_id"], row["label"]
        if one is not None and key != one:
            continue
        if row["producer"] != "bacdive" or not literal:
            raise ValueError("Wrong producer or missing original spelling")
        suffix = quote(literal, safe="", encoding="utf-8", errors="strict")
        if key != PREFIX + suffix or unquote_to_bytes(suffix) != literal.encode("utf-8"):
            raise ValueError("Source key fails the original exact-spelling round trip")
        if spellings.setdefault(key, literal) != literal:
            raise ValueError("One source key represents multiple original spellings")
        inventory_rows += 1
    if not spellings or len(set(spellings.values())) != len(spellings):
        raise ValueError("Empty selection or more than one key for a spelling")

    selected = {}
    owners = set()
    targets = set()
    positions = 0
    for row in pinned_rows(ledger, LEDGER):
        key = row["source_key"]
        if one is not None and key != one:
            continue
        if key in selected or spellings.get(key) != row["literal_material"]:
            raise ValueError("Repeated proposal or original spelling mismatch")
        selected[key] = row["literal_material"]
        owners.add(row["proposed_mim_owner"])
        targets.add(row["native_chemical_id"])
        positions += int(row["label_and_id"])
    if one is None and (len(spellings), len(selected), len(owners), len(targets), positions) != (
        1118,
        131,
        130,
        130,
        75440,
    ):
        raise ValueError("Different inventory or typed-source selection")
    return {
        "inventory_sha256": INVENTORY,
        "reviewed_proposal_ledger_sha256": LEDGER,
        "selection": one or "complete",
        "original_rows": inventory_rows,
        "distinct_source_keys": len(spellings),
        "non_ascii_keys_by_decoded_spelling": sum(
            not label.isascii() for label in spellings.values()
        ),
        "keys_requiring_percent_encoding": sum(
            key != PREFIX + literal for key, literal in spellings.items()
        ),
        "collisions_if_casefolded": collisions(spellings.values(), str.casefold),
        "collisions_if_nfc_normalized": collisions(
            spellings.values(), lambda label: unicodedata.normalize("NFC", label)
        ),
        "crosschecked_proposal_keys": len(selected),
        "distinct_proposed_mim_owners": len(owners),
        "distinct_native_targets": len(targets),
        "original_exact_pair_positions_in_proposals": positions,
        "new_source_bindings": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inventory", type=Path)
    parser.add_argument("ledger", type=Path)
    parser.add_argument("--source-key", help="Limit the check to one original inventory key")
    args = parser.parse_args()
    print(json.dumps(audit(args.inventory, args.ledger, args.source_key), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
