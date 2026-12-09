"""Verify retained aggregate nitrite canary/cohort evidence, MIM #1946/#1948, 2026-12-09.

Inputs: persisted native writer receipts and material pins. Output: reproducible
aggregate verification with exact hashes, without new native execution or admission.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scripts.adhoc.inventory_bacdive_typed_materials_131 import file_sha, require, write

FIELDS = {
    "profile", "mode", "status", "accessed_at", "binding", "source_key", "native_chemical_id", "proposed_mim_owner",
    "source_records_examined", "typed_items_examined", "source_material_classes", "complete_parent_blocks_replayed",
    "selected_source_fields", "selected_native_write_events", "serialized_target_edges_in_complete_parents",
    "serialized_target_nodes_in_complete_parents", "missing_selected_fields", "fields_without_native_predicate",
    "unexpected_omissions", "changed_material_fields", "source_field_set_sha256", "written_field_set_sha256", "control",
    "namespace_authority", "accepted_source_bindings", "historical_graph_occurrences_verified",
    "individual_coordinates_exported", "graph_rows_persisted", "canary_sha256", "scope", "limitations",
}


def main(args):
    source = json.loads((args.input / "material-inputs.json").read_bytes())
    canary, cohort = [json.loads((args.input / name).read_bytes()) for name in ("canary.json", "cohort.json")]
    require(set(canary) == set(cohort) == FIELDS, "Unexpected receipt field")
    require(canary["binding"] == cohort["binding"] and canary["control"] == cohort["control"], "Changed canary path or control")
    require(canary["mode"] == "canary" and cohort["mode"] == "cohort", "Wrong replay modes")
    require(cohort["canary_sha256"] == file_sha(args.input / "canary.json"), "Wrong persisted canary")
    require(cohort["binding"]["evidence_sha256"] == file_sha(args.input / "material-inputs.json"), "Different material evidence")
    for key, name in (("helper_sha256", "replay_bacdive_nitrite_writer.py"),
                      ("launcher_sha256", "run_bacdive_nitrite_writer.sh"),
                      ("utility_sha256", "inventory_bacdive_typed_materials_131.py")):
        require(cohort["binding"][key] == file_sha(Path(__file__).with_name(name)), "Different reproducer")
    for receipt, count, emitted, missing, status in (
        (canary, 1, 1, 0, "passed"),
        (cohort, 8302, 8301, 1, "completed_with_routing_omissions"),
    ):
        require(receipt["status"] == status and receipt["selected_source_fields"] == count
                and receipt["selected_native_write_events"] == emitted, "Different measured native endpoint replay")
        require(receipt["missing_selected_fields"] == receipt["fields_without_native_predicate"] == missing
                and emitted + missing == count, "Omissions do not reconcile")
        require((receipt["source_field_set_sha256"] == receipt["written_field_set_sha256"]) == (missing == 0),
                "Field-set equality contradicts the observed omissions")
        require(receipt["source_material_classes"] == {"exact_material": 8302, "literal_label_only": 0, "native_id_only": 0},
                "Wrong source identity comparison")
        require(receipt["source_records_examined"] == 99392 and receipt["typed_items_examined"] == 881958, "Wrong original source scope")
        require(receipt["source_key"] == "bacdive.material-label:nitrite" and receipt["native_chemical_id"] == "CHEBI:16301"
                and receipt["proposed_mim_owner"] == "MIM:0001904", "Material changed")
        require(all(receipt[key] == 0 for key in ("unexpected_omissions",
                    "changed_material_fields", "accepted_source_bindings", "historical_graph_occurrences_verified",
                    "individual_coordinates_exported", "graph_rows_persisted")), "Mismatch or scope expansion")
    require(canary["complete_parent_blocks_replayed"] == 1, "Canary was not one parent")
    require(cohort["serialized_target_edges_in_complete_parents"] == cohort["serialized_target_nodes_in_complete_parents"] == 8301,
            "Native endpoints disagree with selected fields")
    require(cohort["complete_parent_blocks_replayed"] == 7989, "Different complete-parent scope")
    result = {"status": "verified_partial_native_transport", "profile": "nitrite-aggregate-writer-verification/v1",
              "input_sha256": {name: file_sha(args.input / name) for name in ("material-inputs.json", "canary.json", "cohort.json")},
              "native_source_revision": cohort["binding"]["kg_revision"], "owner_revision": source["owner_revision"],
              "owner_sha256": source["owner_sha256"], "selected_source_fields": 8302,
              "native_post_write_events": 8301, "fields_without_native_predicate": 1, "full_native_writer_coverage": False,
              "complete_parent_blocks_replayed": cohort["complete_parent_blocks_replayed"],
              "source_field_set_sha256": cohort["source_field_set_sha256"],
              "written_field_set_sha256": cohort["written_field_set_sha256"],
              "unexpected_omissions": 0, "changed_material_fields": 0, "scope_whitelist_verified": True, "accepted_source_bindings": 0,
              "source_authority_disposition": "WITHHOLD: unresolved inventory namespace",
              "scope": "Actual material endpoint transport before graph deduplication; no scientific or source admission is granted."}
    write(args.input / "verification.json", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    main(parser.parse_args())
