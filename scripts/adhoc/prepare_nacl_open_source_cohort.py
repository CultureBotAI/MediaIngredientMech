"""Prepare bounded, unreviewed NaCl source candidates; 2026-12-09.

Inputs: pinned original source request, source files and prior coordinate packet.
Outputs: private staged originals and material-only plans/native inspection targets.
Serves MIM issue #1932; grants no review or publication authority.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from mediaingredientmech.export import source_bindings, source_coordinates
from mediaingredientmech.review_claims import payload_sha256

ROOT = Path(__file__).resolve().parents[2]
BASE = "reports/successor_sssom_20261208/mediadive-nacl-native/proposed-request.json"
BASE_SHA = "34a93b9780c89faab2ebb5c30ec0edbaba9181c58655558d23671237dbdab79a"
CATALOGUE = ".temp/mediadive-release-inputs/mediadive-catalog-download.json"
CATALOGUE_SHA = "2ca4c18937c5b9fc51d0a1651ed85ed75337a4776147e2e8f5f33d85893b3cbb"
PRIOR_SHA = "16e93d0c27ca8e52ae13e44678153ee037351e8230861f22f8c6c5a4421c749d"
CONTROL = "mediadive.solution:171#recipe/3"
CANARY = "mediadive.solution:1004#recipe/8"
OUT = Path("reports/nacl_open_source_cohort_20261209")
FIELDS = {
    "amount",
    "compound",
    "compound_id",
    "g_l",
    "mmol_l",
    "optional",
    "recipe_order",
    "unit",
    "attribute",
    "condition",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def verified(path, expected):
    require(not path.is_symlink(), f"Symlink refused: {path}")
    raw = path.read_bytes()
    require(digest(raw) == expected, f"Changed input: {path}")
    return raw


def write(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, f"Readback failed: {path}")
    return digest(raw)


def base():
    return json.loads(verified(ROOT / BASE, BASE_SHA))


def stage(source_root):
    refs = {ref["path"]: ref["sha256"] for ref in base()["sources"].values()}
    refs[CATALOGUE] = CATALOGUE_SHA
    for name, expected in refs.items():
        target = ROOT / name
        if target.exists():
            verified(target, expected)
            continue
        raw = verified(source_root / name, expected)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(raw)
        verified(target, expected)
    return {"status": "originals_verified", "inputs": refs}


def plan(prior):
    request = base()
    refs = request["sources"]
    raw = {key: verified(ROOT / ref["path"], ref["sha256"]) for key, ref in refs.items()}
    prior_doc = json.loads(verified(prior, PRIOR_SHA))
    require(prior_doc["source_id"] == request["source_id"], "Different prior source")
    selected_before = {r["coordinate"] for r in prior_doc["coverage"] if r["scope"] == "SELECTED"}
    require(selected_before == {CONTROL}, "Different previous review scope")
    catalogue = json.loads(verified(ROOT / CATALOGUE, CATALOGUE_SHA))
    (item,) = (r for r in catalogue["data"] if r["id"] == 43)
    require(
        (item["name"], item["ChEBI"], item["CAS-RN"]) == ("NaCl", 26710, "7647-14-5"),
        "Different provider chemical identity",
    )
    _, inventory = source_coordinates.occurrence_inventory(raw, 43)
    solutions = json.loads(raw["solutions"])
    embedded_equal = {}
    for medium in json.loads(raw["media_detailed"]).values():
        for embedded in medium.get("solutions", []):
            key = str(embedded["id"])
            if key in solutions:
                same = payload_sha256(embedded) == payload_sha256(solutions[key])
                embedded_equal[key] = embedded_equal.get(key, True) and same
    prior_rows = {r["coordinate"]: r for r in prior_doc["coverage"]}
    rows = []
    for entry in inventory:
        key = entry["coordinate"]
        parent, index = key.removeprefix("mediadive.solution:").split("#recipe/")
        row = solutions[parent]["recipe"][int(index) - 1]
        require(
            all(prior_rows[key][field] == entry[field] for field in entry), "Prior source differs"
        )
        reasons = []
        checks = {
            "already_reviewed_control": key in selected_before,
            "name_not_exact_nacl": row.get("compound") != "NaCl",
            "attribute_present": bool(row.get("attribute")),
            "condition_present": bool(row.get("condition")),
            "optional_or_missing_status": row.get("optional") != 0,
            "unit_requires_form_review": row.get("unit") != "g",
            "unexpected_row_fields": bool(set(row) - FIELDS),
            "embedded_parent_differs": not embedded_equal.get(parent, False),
        }
        reasons.extend(name for name, present in checks.items() if present)
        rows.append({**entry, "candidate": not reasons, "exclusion_reasons": reasons})
    counts = Counter(reason for row in rows for reason in row["exclusion_reasons"])
    return {
        "status": "UNREVIEWED_PROPOSAL_PLAN",
        "source_id": request["source_id"],
        "owner_id": request["owner_id"],
        "prior_packet_sha256": PRIOR_SHA,
        "catalogue_sha256": CATALOGUE_SHA,
        "base_request_sha256": BASE_SHA,
        "counts": {
            "total": len(rows),
            "qualifying_open": sum(r["candidate"] for r in rows),
            "excluded": sum(not r["candidate"] for r in rows),
        },
        "exclusion_reason_counts": dict(sorted(counts.items())),
        "coordinates": rows,
        "review_decisions_added": 0,
        "production_changes": 0,
    }


def prepare(mode, prior, output):
    proposal = plan(prior)
    selected = sorted(r["coordinate"] for r in proposal["coordinates"] if r["candidate"])
    require(CANARY in selected, "The proposed canary is excluded")
    if mode == "canary":
        selected = [CANARY]
    else:
        receipt = json.loads((ROOT / output / "canary-summary.json").read_bytes())
        require(
            receipt["selected_coordinates"] == [CANARY]
            and receipt["prior_packet_sha256"] == PRIOR_SHA,
            "Missing successful same-input canary",
        )
        verified(ROOT / output / "canary-request.json", receipt["request_sha256"])
        inspected = json.loads(
            verified(ROOT / output / "canary-inspection.json", receipt["inspection_sha256"])
        )
        require(
            inspected["status"] == "inspection_only"
            and inspected["targets"] == [receipt["target"]],
            "Canary inspection differs",
        )
        (control,) = (r for r in proposal["coordinates"] if r["coordinate"] == CONTROL)
        require(
            control["exclusion_reasons"] == ["already_reviewed_control"],
            "The previous control fails the identical material evidence filter",
        )
        selected = sorted([*selected, CONTROL])
    request = base()
    request.update(selected_coordinates=selected, primary=None, skeptic=None)
    request_path = output / f"{mode}-request.json"
    request_sha = write(ROOT / request_path, request)
    native = source_bindings.inspect_candidates(ROOT, request_path)
    require(native["status"] == "inspection_only", "Unexpected native decision")
    inspection_sha = write(ROOT / output / f"{mode}-inspection.json", native)
    target = native["targets"][0]
    held = native["payloads"][0]["final_mapping"]["owner_assertions"]
    require(len(held) == 1 and held[0]["disposition"] == "WITHHOLD", "External hold changed")
    return {
        "status": "UNREVIEWED_NATIVE_CANDIDATE",
        "request_sha256": request_sha,
        "inspection_sha256": inspection_sha,
        "target": target,
        "selected_coordinates": selected,
        "selected_count": len(selected),
        **(
            {"previously_accepted_count": 1, "proposed_additions": len(selected) - 1}
            if mode == "successor"
            else {}
        ),
        "open_remainder_count": proposal["counts"]["total"] - len(selected),
        "prior_packet_sha256": PRIOR_SHA,
        "held_external_assertions": held,
        "review_decisions_added": 0,
        "production_changes": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("stage", "plan", "canary", "successor"))
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--prior", type=Path)
    parser.add_argument("--output-directory", type=Path, default=OUT)
    args = parser.parse_args()
    require(
        not args.output_directory.is_absolute() and ".." not in args.output_directory.parts,
        "Output must be repository-relative",
    )
    if args.mode == "stage":
        result = stage(args.source_root)
    elif args.mode == "plan":
        result = plan(args.prior)
    else:
        result = prepare(args.mode, args.prior, args.output_directory)
    target = ROOT / args.output_directory / f"{args.mode}-summary.json"
    print(
        json.dumps(
            {
                "path": str(target.relative_to(ROOT)),
                "sha256": write(target, result),
                "counts": result.get("counts"),
                "selected_count": result.get("selected_count"),
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
