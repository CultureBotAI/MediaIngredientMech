"""Find literal preferred-name leads for MediaDive targets absent from both SSSOM tables.

KG-Microbe #1985, 2026-12-09. Inputs are the frozen outstanding census ranking
and paired MIM registry download. Output is a JSON review queue, including the
existing release decisions for each eligible name lead. No source decisions are made.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

from prioritize_withheld_mediadive_endpoints import capture, mapping_rows

PINS = {
    "ranking": "bfc6fcfafb4c8430b136d67358818377ec8129697c3c0e4a2b9b34c239554331",
    "companion": "a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c",
    "sssom": "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9",
}


def inspect(ranking, companion, source_id):
    rows = csv.DictReader(io.StringIO(capture(ranking, "ranking", PINS).decode()), delimiter="\t")
    selected = [r for r in rows if r["target_status"] == "absent_from_both_partitions"
                and (source_id is None or r["source_id"] == source_id)]
    if not selected:
        raise ValueError("Selection contains no outstanding target absent from the release")
    with tarfile.open(fileobj=io.BytesIO(capture(companion, "companion", PINS)), mode="r:gz") as archive:
        nodes = mapping_rows(archive, "mim_nodes.tsv")
        registry = {r["mim_id"]: r for r in mapping_rows(archive, "registered-identities.tsv")}
        sssom = archive.extractfile("mim-reviewed-sssom.tar.gz").read()
    if hashlib.sha256(sssom).hexdigest() != PINS["sssom"]:
        raise ValueError("The embedded mapping release differs from the ranked release")
    with tarfile.open(fileobj=io.BytesIO(sssom), mode="r:gz") as archive:
        decisions = mapping_rows(archive, "mapping-dispositions.tsv")

    targets = {r["object_id"] for r in decisions}
    by_owner = defaultdict(list)
    for row in decisions:
        by_owner[row["subject_id"]].append({
            "source_position": int(row["source_position"]), "predicate": row["predicate_id"],
            "target": row["object_id"], "disposition": row["disposition"],
        })
    by_name = defaultdict(list)
    for node in nodes:
        owner = registry[node["id"]]
        if owner["ingredient_node"] != "true" or owner["source_record"] != node["source_record"]:
            raise ValueError(f"Unreconciled registry node {node['id']}")
        by_name[node["name"]].append({
            "mim_id": node["id"], "material_type": owner["ingredient_type"],
            "owner_record": owner["source_record"], "owner_sha256": owner["owner_sha256"],
            "release_assertions": by_owner[node["id"]],
        })

    results = []
    totals = Counter()
    for row in selected:
        label, target = row["source_labels"], row["emitted_target"]
        if not label or " | " in label or target in targets:
            raise ValueError(f"Unexpected label grouping or release target for {row['source_id']}")
        leads = by_name[label]
        group = "one_literal_lead" if len(leads) == 1 else "multiple_literal_leads" if leads else "no_literal_lead"
        count = int(row["original_positions"])
        totals[group, "source_ids"] += 1
        totals[group, "positions"] += count
        results.append({
            "source_id": row["source_id"], "source_label": label, "emitted_target": target,
            "positions": count, "source_identity_status": row["source_identity_status"],
            "literal_preferred_name_leads": leads,
        })
    return {
        "input_sha256": PINS, "comparison": "case-sensitive complete source label equals eligible MIM preferred name",
        "source_decisions_added": 0, "groups": {
            group: {k: totals[group, k] for k in ("source_ids", "positions")}
            for group in ("one_literal_lead", "multiple_literal_leads", "no_literal_lead")
        }, "rows": results,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranking", type=Path, required=True)
    parser.add_argument("--companion", type=Path, required=True)
    parser.add_argument("--source-id", help="Restrict the review queue to one original source key")
    args = parser.parse_args()
    print(json.dumps(inspect(args.ranking, args.companion, args.source_id), indent=2, ensure_ascii=False))
