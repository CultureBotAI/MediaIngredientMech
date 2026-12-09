"""Replay the reviewed primary method on the archived native build for MIM #1856.

2026-12-09. Read the pinned Claw-generated SSSOM and the current MIM source
inputs, apply the reviewed method to its selected row, and print an audit JSON.
"""

import argparse
import hashlib
import json
from pathlib import Path

from mediaingredientmech import primary_mapping_methods as methods
from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
from scripts.record_review import parse_review_bundle

ROOT = Path(__file__).resolve().parents[2]
INDEX = ROOT / "mappings/reviewed_primary_mapping_methods.json"
GENERATED = "a8928a885c5dd9f0cd3620c28bd502bdf41ae2e826e5aa83b0767f27f25de670"


def replay(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != GENERATED:
        raise ValueError("Expected the archived November native generation")
    _, _, rows = read_sssom(path, content=raw)
    index = INDEX.read_bytes()
    captured = {name: (ROOT / name).read_bytes() for name in methods.required_inputs(index)}
    entries = methods.load_reviewed(index, captured, parse_review_bundle=parse_review_bundle)
    entry = entries["MIM:0002144"]
    position = 2691
    original = rows[position - 1]
    updated = methods.apply_reviewed(entry, original, entry.owner_path)
    if row_sha256(updated) != "196848688d7a16bcf53dbfccbf45d39e55769891639f1628a2908096ad136a84":
        raise ValueError("Different complete scientific postimage")
    return {
        "generated_table_sha256": GENERATED,
        "source_row_position": position,
        "subject_id": original["subject_id"],
        "object_id": original["object_id"],
        "original_row_sha256": row_sha256(original),
        "reviewed_row_sha256": row_sha256(updated),
        "changes": {
            k: {"original": original[k], "reviewed": v}
            for k, v in updated.items()
            if original[k] != v
        },
        "release_decisions_added": 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archived_native_sssom", type=Path)
    print(json.dumps(replay(parser.parse_args().archived_native_sssom), indent=2, sort_keys=True))
