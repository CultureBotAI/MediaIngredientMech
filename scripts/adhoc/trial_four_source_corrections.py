"""Try the four authenticated #1766 proposals against the entire December inventory (2026-12-09).

The native owner files, original proposals and the ten-owner M5 ledger are
read-only. Output is a JSON report on the projected registry and component checks.
"""

import argparse
import json
from pathlib import Path

from project_successor_rejected_aliases import checked_bytes, require

from mediaingredientmech.curate import stable_id_adoption as native
from mediaingredientmech.stable_ids import (
    LIFECYCLE_PATH,
    REGISTRY_PATH,
    build_record_index,
    parse_registry,
    validate_records,
)
from mediaingredientmech.validation.component_partonomy import validate_component_partonomy
from mediaingredientmech.validation.write_validated import validate_ingredient

TEN_SHA = "0140152a2a8210f7544773012b50c8fa201cd16e193a41bb8efea47e465bf91e"
BASE = "783620bbf7b891aca8e849891b40f255c98f6e98"
INVENTORY = "ed8e04991f92a133f3008eca134918be44e6f40bb25fbb0809aa43740fc7c73b"
MINTS = "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7"
LIFECYCLE = "58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2"


def trial(root, historical, evidence, only):
    ledger = json.loads(checked_bytes(evidence, TEN_SHA))
    selected = [row for row in ledger["rows"] if row["previously_applied_source_operation"]]
    require(len(selected) == 4, "Original four-owner scope differs")
    if only:
        selected = [row for row in selected if row["mim_id"] == only]
        require(len(selected) == 1, "Canary is outside the four approved historical operations")
    owners = native.inventory(root)
    before = native.hashes(owners)
    require(
        len(before) == 9980
        and before == native.baseline_inventory(root, BASE)
        and native.digest(before) == INVENTORY,
        "Wrong complete current native inventory",
    )
    registry = parse_registry(
        checked_bytes(root / REGISTRY_PATH, MINTS), checked_bytes(root / LIFECYCLE_PATH, LIFECYCLE)
    )
    records = {path: native.load_yaml(f.content) for path, f in owners.items()}
    validate_records(registry, records)
    existing = build_record_index(records)
    projected = dict(before)
    changes = []
    for row in selected:
        mid, path = row["mim_id"], row["owner_path"]
        op = row["previously_applied_source_operation"]
        require(
            before[path] == op["input_sha256"]
            and existing.stable_ids[mid] == path
            and records[path]["identifier"] == row["current_primary"],
            "Selected beforeimage differs",
        )
        proposed = native.load_yaml(
            checked_bytes(historical / op["proposal_path"], op["proposal_sha256"])
        )
        require(
            proposed["mim_id"] == mid
            and proposed["identifier"] == row["old_primary"]
            and not validate_ingredient(proposed),
            "Schema or primary identity changed",
        )
        primary = proposed["identifier"]
        others = [n for n, rec in records.items() if n != path and rec["identifier"] == primary]
        require(
            not others and all(n == path for n in existing.aliases.get(primary, ())),
            "The corrected primary belongs to a different current owner",
        )
        require(
            set(records[path].get("legacy_identifiers", []))
            - set(proposed.get("legacy_identifiers", []))
            == set(op["rejected_identifiers"]),
            "Original alias rejection differs",
        )
        records[path] = proposed
        projected[path] = op["proposal_sha256"]
        changes.append(
            {
                "mim_id": mid,
                "before_sha256": before[path],
                "proposed_sha256": projected[path],
                "proposed_primary": primary,
                "rejected_owner_aliases": op["rejected_identifiers"],
            }
        )
    validate_records(registry, records)
    after = build_record_index(records)
    require(existing.stable_ids == after.stable_ids, "Permanent owner set changed")
    errors = validate_component_partonomy(records.values())
    require(not errors, f"Projected component validation failed: {errors[:1]}")
    for change in changes:
        path = after.stable_ids[change["mim_id"]]
        require(
            all(path not in after.aliases.get(a, ()) for a in change["rejected_owner_aliases"]),
            "Rejected identifier still resolves to the material",
        )
    return {
        "scope": "Read-only proposal trial on complete source. The guarded native source application and ordinary mapping review remain required.",
        "source_revision": BASE,
        "owner_count": len(owners),
        "proposal_count": len(changes),
        "unchanged_owner_files": sum(before[path] == pin for path, pin in projected.items()),
        "original_owner_inventory_sha256": native.digest(before),
        "projected_owner_inventory_sha256": native.digest(projected),
        "mint_ledger_sha256": MINTS,
        "lifecycle_ledger_sha256": LIFECYCLE,
        "original_evidence_sha256": TEN_SHA,
        "native_checks": [
            "complete registry before and after",
            "permanent ID and path membership",
            "proposed record schema",
            "replacement-primary ownership",
            "selected resolving-alias rejections",
            "complete projected component partonomy",
        ],
        "source_applications": 0,
        "release_decisions": 0,
        "proposals": changes,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("current", "historical-owners", "evidence"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--only-owner")
    args = parser.parse_args()
    print(
        json.dumps(
            trial(args.current.resolve(), args.historical_owners, args.evidence, args.only_owner),
            indent=2,
            sort_keys=True,
        )
    )
