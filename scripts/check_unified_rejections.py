#!/usr/bin/env python3
"""Reject reviewed bad identities in the unified export.

See docs/UNIFIED_MAPPING_REJECTIONS.md for identity and exact-label scopes.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "mappings/unified_mapping_rejections.tsv"
ARTIFACT = ROOT / "UNIFIED_INGREDIENT_MAPPING.tsv"
IDENTITY_COLUMNS = ("chebi_id", "culturemech_term_id", "mim_id", "kg_microbe_node_id", "cas_rn")
REJECTION_ID = re.compile(r"[A-Za-z][A-Za-z0-9.]*:[A-Za-z0-9][A-Za-z0-9._~-]*\Z")


def _label_key(name: str) -> str:
    return unicodedata.normalize("NFC", name).strip().casefold()


def _source_decisions(ledger, rejections):
    path = ledger.with_name("unified_source_owner_decisions.json")
    if not path.exists():
        return {}
    def unique(pairs):
        result = dict(pairs)
        if len(result) != len(pairs):
            raise ValueError("duplicate source decision key")
        return result

    sys.path.insert(0, str(ROOT / "src"))
    from mediaingredientmech.occurrence_coverage import _load_owner_document

    doc = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    if set(doc) != {"version", "decisions"} or doc["version"] != 1 or not doc["decisions"]:
        raise ValueError("invalid source-owner document")
    decisions = {}
    rows = {(r["ingredient_name"], r["rejected_id"], r["mim_id"]) for r in rejections}
    for decision in doc["decisions"]:
        name = decision["source_label"]
        owner = decision["permanent_owner"]
        relative = decision["owner_record"]
        if (name in decisions or decision["decision"] not in {"ABSTAIN", "PERMANENT_OWNER"}
                or not re.fullmatch(r"MIM:[0-9]{7}", owner)
                or type(decision["source_rows"]) is not int or decision["source_rows"] <= 0
                or not re.fullmatch(r"[a-f0-9]{64}", decision["cohort_sha256"])
                or not re.fullmatch(r"data/ingredients/(?:mapped|unmapped)/[^/\\]+\.yaml", relative)
                or (decision["ledger_label"], decision["rejected_id"], decision["legacy_owner_id"]) not in rows
                or (name != decision["ledger_label"] and (name, decision["rejected_id"], "") not in rows)):
            raise ValueError(f"{name}: invalid source scope or missing original rejection")
        root = ledger.resolve().parent.parent
        owner_path = root / relative
        if owner_path.resolve() != owner_path:
            raise ValueError(f"{name}: owner path is indirect")
        raw = owner_path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != decision["owner_sha256"]:
            raise ValueError(f"{name}: reviewed owner changed")
        record = _load_owner_document(raw)
        if (record.get("mim_id") != owner or record.get("identifier") != decision["scientific_id"]
                or decision["legacy_owner_id"] not in (record.get("legacy_identifiers") or [])
                or record.get("mapping_status") != "MAPPED"):
            raise ValueError(f"{name}: claimed IDs disagree with reviewed native owner")
        decisions[name] = decision
    for decision in decisions.values():
        parent = decisions.get(decision["ledger_label"])
        if not parent or any(parent[k] != decision[k] for k in (
                "legacy_owner_id", "scientific_id", "permanent_owner", "rejected_id", "owner_sha256")):
            raise ValueError("inconsistent source-owner migration")
    return decisions


def check(artifact: Path = ARTIFACT, ledger: Path = LEDGER) -> list[str]:
    """Verify rejections even when a stale producer regenerates and stamps a TSV."""
    problems = []
    try:
        with ledger.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            columns = ["ingredient_name", "rejected_id", "mim_id", "reason"]
            if reader.fieldnames != columns:
                return [f"{ledger}: invalid rejection-ledger columns"]
            raw_rejections = list(reader)
        rejections = []
        seen = set()
        for row in raw_rejections:
            if (
                None in row
                or any(row.get(c) is None for c in columns)
                or any(not row[c].strip() for c in columns if c != "mim_id")
            ):
                return [f"{ledger}: incomplete rejection"]
            row = {key: value.strip() for key, value in row.items()}
            key = (
                (row["mim_id"], row["rejected_id"])
                if row["mim_id"]
                else ("source_label", _label_key(row["ingredient_name"]), row["rejected_id"])
            )
            if key in seen or not REJECTION_ID.fullmatch(row["rejected_id"]) or row["mim_id"].startswith("UNMAPPED"):
                return [f"{ledger}: duplicate or invalid rejection"]
            if row["rejected_id"] == row["mim_id"]:
                return [f"{ledger}: rejected ID equals corrected identity"]
            seen.add(key)
            rejections.append(row)
        decisions = _source_decisions(ledger, rejections)
        observed = set()
        with artifact.open(encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle, delimiter="\t")
            if not {"ingredient_name", *IDENTITY_COLUMNS}.issubset(reader.fieldnames or []):
                return [f"{artifact}: missing identity columns"]
            if decisions and not {"occurrence_count", "synonyms", "mapping_status"}.issubset(reader.fieldnames):
                return [f"{artifact}: missing source-decision fields"]
            for line, row in enumerate(reader, 2):
                if None in row or any(row[c] is None for c in ("ingredient_name", *IDENTITY_COLUMNS)):
                    return [f"{artifact}:{line}: malformed export row"]
                name = row["ingredient_name"]
                decision = decisions.get(name)
                if decision:
                    abstain = decision["decision"] == "ABSTAIN"
                    if (name in observed or row["occurrence_count"] != str(decision["source_rows"])
                            or row["mapping_status"] != ("SOURCE_ABSTAIN" if abstain else "MIM_OWNER_ONLY")
                            or row["mim_id"] != ("" if abstain else decision["permanent_owner"])
                            or any(row[c] != "" for c in (*IDENTITY_COLUMNS, "synonyms") if c != "mim_id")):
                        problems.append(f"{artifact}:{line}: violates reviewed source decision for {name}")
                    observed.add(name)
                for rejected in rejections:
                    same_label = _label_key(row["ingredient_name"]) == _label_key(rejected["ingredient_name"])
                    same_identity = bool(rejected["mim_id"]) and row["mim_id"] == rejected["mim_id"]
                    migrated = decisions.get(rejected["ingredient_name"])
                    if migrated and rejected["mim_id"] == migrated["legacy_owner_id"]:
                        same_identity |= row["mim_id"] in (migrated["permanent_owner"], migrated["scientific_id"])
                    if not (same_label or same_identity):
                        continue
                    if same_label and rejected["mim_id"] and not same_identity and not decision:
                        problems.append(f"{artifact}:{line}: {row['ingredient_name']} lost its curated identity {rejected['mim_id']}")
                    for column in IDENTITY_COLUMNS:
                        if row[column] == rejected["rejected_id"]:
                            problems.append(f"{artifact}:{line}: {row['ingredient_name']} republishes rejected {row[column]} in {column}")
        for name in sorted(set(decisions) - observed):
            problems.append(f"{artifact}: missing reviewed source group {name}")
    except (OSError, UnicodeError, csv.Error, ValueError, KeyError, TypeError) as error:
        problems.append(str(error))
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", type=Path, default=ARTIFACT)
    parser.add_argument("--ledger", type=Path, default=LEDGER)
    args = parser.parse_args()
    problems = check(args.artifact, args.ledger)
    if problems:
        print("\n".join(problems))
        return 1
    print("Unified export respects reviewed identity rejections.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
