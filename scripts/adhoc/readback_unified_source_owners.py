"""Reopen the M5 native comparison and its hydrate source decisions, 2026-12-09.

Inputs are the candidate MIM/Claw checkouts and original CultureMech occurrence
inputs from #1245 and #873. Output contains counts and fingerprints only.
"""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from scripts import check_unified_freshness as freshness  # noqa: E402
from scripts import check_unified_rejections as gate  # noqa: E402
from scripts.adhoc.verify_successor_hydrate_source_rows import COHORTS, verify  # noqa: E402


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def readback(root, claw, culturemech, occurrences):
    policy = root / "mappings/unified_source_owner_decisions.json"
    artifact = root / "UNIFIED_INGREDIENT_MAPPING.tsv"
    provenance = root / "UNIFIED_INGREDIENT_MAPPING.provenance.json"
    ledger = root / "mappings/unified_mapping_rejections.tsv"
    sssom = root / "reports/successor_sssom_20261208/mapping-review.json"
    for issues in (gate.check(artifact, ledger), freshness.check(
        artifact, provenance, root / "data/ingredients", repo=root
    )):
        if issues:
            raise ValueError(issues)
    original = verify(occurrences, culturemech, list(COHORTS), original_digest=True)
    decisions = {d["source_label"]: d for d in json.loads(policy.read_text())["decisions"]}
    if set(decisions) != set(original["labels"]):
        raise ValueError("Incomplete original cohort")
    with artifact.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    groups = []
    for name, decision in decisions.items():
        source = original["labels"][name]
        selected = [r for r in rows if r["ingredient_name"] == name]
        if (len(selected) != 1 or source["source_rows"] != decision["source_rows"]
                or source["original_components_sha256"] != decision["cohort_sha256"]):
            raise ValueError("Mismatch between original source and output group")
        groups.append({"source_label": name, "source_rows": source["source_rows"],
                       "endpoint": selected[0]["mim_id"], "status": selected[0]["mapping_status"],
                       "original_components_sha256": decision["cohort_sha256"]})
    owners = {d["owner_record"] for d in decisions.values()}
    holds = [r for r in json.loads(sssom.read_text())["decisions"] if r["owner_record"] in owners]
    if sorted(r["source_position"] for r in holds) != [827, 828, 1176, 1177, 1886, 1887] or any(
        r["disposition"] != "WITHHOLD" for r in holds
    ):
        raise ValueError("External SSSOM holds differ")
    return {
        "source_revision": original["culturemech_revision"], "occurrences_sha256": digest(occurrences),
        "output_sha256": digest(artifact), "output_groups": len(rows),
        "native_freshness_policy": json.loads(provenance.read_text())["source_owner_inputs_sha256"],
        "producer_sha256": {p: digest(claw / p) for p in (
            "scripts/build_unified_ingredient_mapping.py", "scripts/unified_source_owners.py")},
        "checked_groups": groups,
        "external_sssom_rows_withheld": len(holds), "external_sssom_review_sha256": digest(sssom),
        "release_approval": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mim", "claw", "culturemech", "occurrences"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(readback(args.mim, args.claw, args.culturemech, args.occurrences),
                     ensure_ascii=False, indent=2, sort_keys=True))
