"""Rebind three diagnostic KG-local retirements for MIM #1726, 2026-12-09.

Inputs are the original Claw generation, current integrated MIM checkout and
pinned native Claw. Output is a candidate-only proposal for those full rows.
"""

import argparse
import json
import sys
from pathlib import Path

import prepare_five_held_cas_diagnostics as five
from prepare_seven_current_cas_diagnostics import (
    FINAL_REVIEW,
    FINAL_SHA,
    GENERATION_HEAD,
    final_votes,
    require_final_hold,
    write_once,
)

GENERATION_SHA = "98039a72d330009ce2de60b2562720d0f4d70b06c28dcf99426e15f4c5f05963"
PRIOR_PROPOSAL_SHA = "80ab90b0ff326768ffe62d16989d92a1b9eab633981119f97b2e4095402697dc"
OUT = "reports/successor_sssom_20261208/three-local-final-review-diagnostic-proposal.json"
MATERIALS = {
    1413: ("MIM:0001264", "UNDEFINED_MIXTURE", "kgmicrobe.ingredient:halomicin"),
    1487: ("MIM:0001333", "UNDEFINED_MIXTURE", "kgmicrobe.ingredient:indochrome"),
    2604: (
        "MIM:0002332",
        "STOCK_SOLUTION",
        "kgmicrobe.ingredient:sodium_nitrate_~28070_m_stock~29",
    ),
}


def build(root, claw_root, historic, positions):
    five.expect(
        five.git(root, "rev-parse", "HEAD").decode().strip() == GENERATION_HEAD,
        "wrong generation commit",
    )
    five.expect(
        five.git(claw_root, "rev-parse", "HEAD").decode().strip() == five.CLAW, "wrong Claw commit"
    )
    tool = "src/kg_microbe_utils/stable_mim.py"
    five.expect(
        (claw_root / tool).read_bytes() == five.git(claw_root, "show", f"{five.CLAW}:{tool}"),
        "uncommitted Claw selector",
    )
    sys.path.insert(0, str(claw_root / "src"))
    from kg_microbe_utils import stable_mim as claw

    five.expect(Path(claw.__file__).resolve() == (claw_root / tool).resolve(), "wrong Claw module")
    raw = historic.read_bytes()
    five.expect(five.sha(raw) == GENERATION_SHA, "wrong original Claw generation")
    old = json.loads(raw)["registry_retirement_proposal"]
    five.expect(old["sha256"] == PRIOR_PROPOSAL_SHA, "different historical three-case proposal")
    entries = old["content"]["entries"]
    previous = {entry["row_position"]: entry for entry in entries}
    five.expect(len(entries) == 3 and previous.keys() == MATERIALS.keys(), "selection changed")
    evidence, retained = {}, []

    def committed(name):
        data = (root / name).read_bytes()
        five.expect(data == five.git(root, "show", f"{GENERATION_HEAD}:{name}"), "changed " + name)
        return data

    canonical = {"path": five.CANONICAL, "sha256": five.sha(committed(five.CANONICAL))}
    evidence[five.DECISIONS] = five.sha(committed(five.DECISIONS))
    final = final_votes(root, GENERATION_HEAD)
    evidence[FINAL_REVIEW] = FINAL_SHA
    rows = five.tables(root / five.CANONICAL)
    decisions = {int(d["source_position"]): d for d in five.tables(root / five.DECISIONS)}
    for position in positions:
        item, row, decision = previous[position], rows[position - 1], decisions[position]
        mid, form, primary = MATERIALS[position]
        five.expect(
            row == item["row"]
            and row["subject_id"] == mid
            and row["predicate_id"] == "skos:exactMatch"
            and row["object_id"].startswith("kgmicrobe.compound:"),
            "historical compatibility row differs",
        )
        owner = item["owner"]
        require_final_hold(final, position, claw._cas_digest(row), owner["path"])
        source = decision["review_evidence"]
        owner_bytes = committed(owner["path"])
        historical_evidence = committed(source)
        recorded = json.loads(historical_evidence)["entries"][str(position)]
        five.expect(
            owner["mim_id"] == mid
            and five.sha(owner_bytes) == owner["sha256"]
            and decision["row_sha256"] == claw._cas_digest(row)
            and decision["owner_record"] == owner["path"]
            and (decision["subject_id"], decision["object_id"], decision["evidence_key"])
            == (mid, row["object_id"], str(position))
            and all(
                decision[k] == recorded[k]
                for k in ("owner_record", "owner_record_sha256", "row_sha256", "disposition")
            )
            and decision["disposition"] == "WITHHOLD",
            "original holding decision or current owner differs",
        )
        record = claw.load_owner_record(owner_bytes)
        five.expect(
            (record["mim_id"], record["ingredient_type"], record["identifier"])
            == (mid, form, primary),
            "current whole-material identity changed",
        )
        evidence.update({owner["path"]: owner["sha256"], source: five.sha(historical_evidence)})
        retained.append(
            {
                "owner": owner,
                "row": row,
                "row_position": position,
                "reason": f"Propose omitting the historical compound handle from diagnostic generation. The permanent {form} record carries the ingredient primary {primary}. Preserve the full prior assertion and WITHHOLD history for canonical review.",
                "evidence": [owner["path"], five.DECISIONS, source, FINAL_REVIEW],
            }
        )
    proposal = {
        "schema_version": 1,
        "capability": "stable-registry-retirement-proposal-v1",
        "scope": "diagnostic_candidate_only",
        "scientific_approval": False,
        "author": "December MIM review of historical local material handles",
        "canonical": canonical,
        "evidence_inputs": evidence,
        "entries": retained,
    }
    output = five.json_bytes(proposal)
    path = root / OUT
    pin = five.sha(output)
    paths, _ = claw.registry_retirement_inputs(root, path, output, pin)
    snapshot = {p: output if p == path else p.read_bytes() for p in paths}
    proof = claw.registry_retirement_evidence(root, path, output, pin, snapshot)
    five.expect(
        proof["content"] == proposal and proof["scientific_approval_added"] is False,
        "native proposal readback changed diagnostic scope",
    )
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--claw", required=True, type=Path)
    parser.add_argument("--historical-generation", required=True, type=Path)
    parser.add_argument("--position", type=int, choices=MATERIALS)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    root, claw_root = args.root.resolve(), args.claw.resolve()
    raw = build(
        root, claw_root, args.historical_generation, [args.position] if args.position else MATERIALS
    )
    if args.write:
        if args.position:
            parser.error("persist only the complete three-case selection")
        write_once(root / OUT, raw)
    print(f"{len(json.loads(raw)['entries'])} diagnostic proposals, SHA-256 {five.sha(raw)}")


if __name__ == "__main__":
    main()
