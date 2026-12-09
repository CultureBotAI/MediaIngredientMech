"""Verify and summarize 131-key M5 material inventory receipts, 2026-12-09.

Inputs: frozen selection and persisted canary/cohort. Outputs: chemical-only
aggregate summary and per-key TSV; no source records or automatic dispositions.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
from collections import Counter, defaultdict
from pathlib import Path

from scripts.adhoc.inventory_bacdive_typed_materials_131 import (
    CLASSES,
    CONTROL,
    canonical,
    file_sha,
    require,
    sha,
    write,
)

MATERIAL_FIELDS = {
    "source_key", "literal_material", "native_chemical_id", "proposed_mim_owner", "proposal_evidence_sha256",
    "catalogue_position_zero_based", "catalogue_identity_sha256", "counts", "label_only_reasons",
    "material_projection_stream_sha256", "distinct_literal_values_for_native_id", "literal_values_for_native_id_digest",
    "distinct_native_id_values_for_literal", "native_id_values_for_literal_digest", "selected_keys_sharing_literal",
    "selected_keys_sharing_native_id", "literal_unobserved", "native_id_unobserved", "exact_pair_unobserved",
}
COHORT_FIELDS = {
    "profile", "mode", "status", "accessed_at", "binding", "selected_keys", "source_records_examined",
    "typed_material_items_examined", "unique_matching_typed_items", "materials", "inventory_only",
    "accepted_source_bindings", "source_coordinates_exported", "graph_writes", "private_fields_exported",
    "free_bytes_before", "free_bytes_after", "canary_sha256", "scope", "digest_definition", "limitations",
}
OBSERVATION_CLASSES = (
    "exact_pair_observed", "exact_only_observed", "label_only_present", "native_id_only_present",
    "literal_unobserved", "native_id_unobserved", "exact_pair_unobserved", "neither_literal_nor_id_observed",
    "multiple_literal_values_for_id", "multiple_raw_id_values_for_literal",
)


def main(args):
    selection = json.loads((args.input / "selection.json").read_bytes())
    canary = json.loads((args.input / "canary.json").read_bytes())
    cohort = json.loads((args.input / "cohort.json").read_bytes())
    require(set(cohort) == set(canary) == COHORT_FIELDS, "Unexpected exported field")
    require(cohort["canary_sha256"] == file_sha(args.input / "canary.json"), "Canary receipt mismatch")
    require(cohort["binding"] == canary["binding"] and cohort["binding"]["selection_sha256"] == file_sha(args.input / "selection.json"),
            "Same-path input binding changed")
    require(cohort["binding"]["helper_sha256"] == file_sha(Path(__file__).with_name("inventory_bacdive_typed_materials_131.py")),
            "Reproducer differs")
    require(cohort["status"] == canary["status"] == "passed" and cohort["mode"] == "cohort" and canary["mode"] == "canary",
            "Incomplete persisted inventory")
    require(cohort["source_records_examined"] == canary["source_records_examined"] == 99392
            and cohort["typed_material_items_examined"] == canary["typed_material_items_examined"] == 881958,
            "Different full source scope")
    require(cohort["inventory_only"] is True and all(cohort[key] == 0 for key in (
        "accepted_source_bindings", "source_coordinates_exported", "graph_writes", "private_fields_exported")), "Scope changed")
    selection_by_key = {r["source_key"]: r for r in selection["materials"]}
    rows = cohort["materials"]
    require(len(rows) == 131 and len({r["source_key"] for r in rows}) == 131
            and set(cohort["selected_keys"]) == set(selection_by_key), "Incomplete or duplicate cohort")
    (control,) = [r for r in rows if r["source_key"] == CONTROL]
    require(control == canary["materials"][0] and control["counts"] == {"label_and_id": 10, "label_only": 0, "native_id_only": 0},
            "Control differs")
    shared_ids, shared_labels = defaultdict(list), defaultdict(list)
    for material in selection["materials"]:
        shared_ids[material["native_chemical_id"]].append(material["source_key"])
        shared_labels[material["literal_material"]].append(material["source_key"])
    totals = Counter()
    keys = {name: [] for name in OBSERVATION_CLASSES}
    for row in rows:
        require(set(row) == MATERIAL_FIELDS, "Unexpected per-material output field")
        require(all(row[key] == value for key, value in selection_by_key[row["source_key"]].items()), "Material selection drift")
        counts = row["counts"]
        require(set(counts) == set(CLASSES) and all(type(v) is int and v >= 0 for v in counts.values()), "Invalid material counters")
        require(sum(row["label_only_reasons"].values()) == counts["label_only"], "Label-only counts do not reconcile")
        require(row["selected_keys_sharing_literal"] == shared_labels[row["literal_material"]]
                and row["selected_keys_sharing_native_id"] == shared_ids[row["native_chemical_id"]], "Shared identity indexes disagree")
        totals.update(counts)
        conditions = {
            "exact_pair_observed": counts["label_and_id"] > 0,
            "exact_only_observed": counts["label_and_id"] > 0 and not counts["label_only"] and not counts["native_id_only"],
            "label_only_present": counts["label_only"] > 0,
            "native_id_only_present": counts["native_id_only"] > 0,
            "literal_unobserved": counts["label_and_id"] + counts["label_only"] == 0,
            "native_id_unobserved": counts["label_and_id"] + counts["native_id_only"] == 0,
            "exact_pair_unobserved": counts["label_and_id"] == 0,
            "neither_literal_nor_id_observed": sum(counts.values()) == 0,
            "multiple_literal_values_for_id": row["distinct_literal_values_for_native_id"] > 1,
            "multiple_raw_id_values_for_literal": row["distinct_native_id_values_for_literal"] > 1,
        }
        require(all(row[name] == conditions[name] for name in ("literal_unobserved", "native_id_unobserved", "exact_pair_unobserved")),
                "Unobserved classification differs")
        for name, matched in conditions.items():
            if matched:
                keys[name].append(row["source_key"])
    summary = {
        "profile": "bacdive-131-material-inventory-verification/v1", "status": "passed", "inventory_only": True,
        "source_records_examined": cohort["source_records_examined"], "typed_material_items_examined": cohort["typed_material_items_examined"],
        "selected_proposals": len(rows), "distinct_selected_labels": len(shared_labels), "distinct_selected_native_ids": len(shared_ids),
        "unique_matching_typed_items": cohort["unique_matching_typed_items"], "per_key_count_totals_non_disjoint": dict(totals),
        "unique_items_with_id_but_no_selected_literal": cohort["unique_matching_typed_items"] - totals["label_and_id"] - totals["label_only"],
        "keys_by_observation_class": dict(keys), "key_counts_by_observation_class": {key: len(value) for key, value in keys.items()},
        "shared_selected_native_ids": {key: value for key, value in shared_ids.items() if len(value) > 1},
        "shared_selected_literals": {key: value for key, value in shared_labels.items() if len(value) > 1},
        "input_sha256": {name: file_sha(args.input / name) for name in ("selection.json", "canary.json", "cohort.json")},
        "all_material_results_sha256": sha(canonical(rows)), "output_field_whitelist_verified": True,
        "accepted_source_bindings": 0, "source_coordinates_exported": 0, "graph_writes": 0,
        "m5_free_bytes_at_canary_start": canary["free_bytes_before"], "m5_free_bytes_after_cohort": cohort["free_bytes_after"],
        "limitations": cohort["limitations"],
    }
    require(len(shared_labels) == len(rows), "Unique-label derived count requires distinct selected literals")
    require(sum(totals.values()) >= cohort["unique_matching_typed_items"], "Invalid overlapping material counts")
    write(args.input / "summary.json", summary)
    fields = ["source_key", "literal_material", "native_chemical_id", "proposed_mim_owner", *CLASSES,
              "literal_unobserved", "native_id_unobserved", "exact_pair_unobserved", "distinct_literal_values_for_native_id",
              "distinct_native_id_values_for_literal", "selected_keys_sharing_native_id"]
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, delimiter="\t", lineterminator="\n")
    writer.writeheader()
    for row in rows:
        flat = {field: row[field] for field in fields if field not in CLASSES}
        flat["selected_keys_sharing_native_id"] = "|".join(flat["selected_keys_sharing_native_id"])
        writer.writerow({**flat, **row["counts"]})
    path = args.input / "material-counts.tsv"
    with path.open("x", newline="") as stream:
        stream.write(output.getvalue())
    require(path.read_text() == output.getvalue(), "Material table persistence differs")
    print(json.dumps({key: summary[key] for key in ("selected_proposals", "distinct_selected_native_ids", "unique_matching_typed_items",
                     "per_key_count_totals_non_disjoint", "key_counts_by_observation_class", "shared_selected_native_ids")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    main(parser.parse_args())
