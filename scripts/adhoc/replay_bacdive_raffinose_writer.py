"""Replay complete original parents for raffinose, MIM #1946 / KG #2128, 2026-12-09.

Inputs: authenticated material pins, original raw JSON and native routing/code.
Outputs: aggregate source/writer counts and digests only. All graph rows and
individual source coordinates remain transient in memory; zero source bindings.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import platform
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from scripts.adhoc.inventory_bacdive_typed_materials_131 import (
    canonical,
    file_sha,
    require,
    sha,
    write,
)

KG_REV = "e98807d982bc0a5dfaaafe5097764d66935ebf8b"
ROUTING_SHA = "8ef8929f3f8d3ed61ba41f062548a3d4d2e058932c522b7ddb3a01d1e06cef63"


def run(args):
    source = json.loads(args.evidence.read_bytes())
    require(source["profile"] == "raffinose-original-writer-inputs/v1" and source["kg_revision"] == KG_REV, "Wrong evidence")
    fact = source["inventory_material"]
    require(fact["literal_material"] == "raffinose" and fact["native_chemical_id"] == "CHEBI:16634"
            and fact["proposed_mim_owner"] == "MIM:0002181", "Wrong material")
    for name, expected in source["native_input_sha256"].items():
        require(file_sha(args.kg / name) == expected, "Native code or registry changed")
    require(file_sha(args.raw) == source["original_source_sha256"], "Original source differs")
    routing = args.routing.read_bytes()
    require(sha(routing) == ROUTING_SHA, "Routing template differs")
    sys.path.insert(0, str(args.kg.resolve()))
    from kg_microbe.transform_utils.bacdive import material_occurrences as material
    from kg_microbe.transform_utils.bacdive.bacdive import BacDiveTransform
    from kg_microbe.transform_utils.bacdive.emission import StrainProvenanceWriter
    from kg_microbe.transform_utils.bacdive.ncit_category_claims import _native_records
    from kg_microbe.transform_utils.bacdive.references import reference_dois
    from kg_microbe.transform_utils.constants import UTILIZATION_ACTIVITY, UTILIZATION_TYPE_TESTED
    from kg_microbe.utils.graph_schema import CANONICAL_EDGE_HEADER, CANONICAL_NODE_HEADER
    from kg_microbe.utils.ingredient_bundle_contract import canonical_json, content_sha256
    from kg_microbe.utils.mapping_file_utils import load_metpo_metabolite_utilization_mappings
    from kg_microbe.utils.tsv_io import tsv_writer
    require(Path(material.__file__).resolve() == (args.kg / "kg_microbe/transform_utils/bacdive/material_occurrences.py").resolve(),
            "Different native material import")
    identity = material.Material(fact["literal_material"], fact["native_chemical_id"], fact["source_key"])
    binding = {"evidence_sha256": file_sha(args.evidence), "helper_sha256": file_sha(Path(__file__)),
               "utility_sha256": file_sha(Path(__file__).with_name("inventory_bacdive_typed_materials_131.py")),
               "launcher_sha256": file_sha(Path(__file__).with_name("run_bacdive_raffinose_writer.sh")),
               "kg_revision": KG_REV, "routing_sha256": ROUTING_SHA, "original_source_sha256": source["original_source_sha256"],
               "runtime": {"executable": sys.executable, "version": sys.version, "host": platform.node(),
                           "native_module": str(Path(material.__file__).resolve())},
               "output_directory": str(args.output.parent.resolve())}
    if args.mode == "plan":
        print(json.dumps({"status": "plan_passed", **binding}, indent=2))
        return
    canary = None
    if args.mode == "cohort":
        require(args.canary is not None, "Canary required before native writer")
        canary = json.loads(args.canary.read_bytes())
        require(canary["mode"] == "canary" and canary["status"] == "passed" and canary["binding"] == binding
                and canary["selected_source_fields"] == canary["selected_native_write_events"] == 1
                and canary["missing_selected_fields"] == 0, "Verified same-path writer canary required")
    transform = BacDiveTransform.__new__(BacDiveTransform)
    transform.knowledge_source = "infores:bacdive"
    transform.node_header = CANONICAL_NODE_HEADER
    transform.edge_header = [*CANONICAL_EDGE_HEADER, "value", "unit", "publications", "original_object"]
    transform.chemical_loader, transform.chebi_categories = None, {}
    transform.metpo_metabolite_utilization_mappings = load_metpo_metabolite_utilization_mappings(template_text=routing.decode())
    source_classes = Counter({"exact_material": 0, "literal_label_only": 0, "native_id_only": 0})
    expected, observed, without_predicate = [], [], set()
    control_source = control_written = None
    records = typed = parents = all_target_edges = all_target_nodes = 0
    with args.raw.open("rb") as stream:
        for index, (_, record) in enumerate(_native_records(stream)):
            records += 1
            block = record.get(material.SCOPE[0], {}).get(material.SCOPE[1])
            selected_items = []
            for field, item in material.material_items(block):
                typed += 1
                kind = material.match(item, identity)
                if kind in source_classes:
                    source_classes[kind] += 1
                if kind == "exact_material":
                    selected_items.append((field, item))
            if not selected_items or (args.mode == "canary" and parents):
                continue
            parent_sha = content_sha256(canonical_json(record))
            current = [(material.coordinate(parent_sha, field, item), item) for field, item in selected_items]
            selected_current = current if args.mode == "cohort" else current[:1]
            if control_source is None:
                control_source = current[0][0]
            for coordinate, item in selected_current:
                expected.append(coordinate)
                route = transform.metpo_metabolite_utilization_mappings.get(item.get(UTILIZATION_TYPE_TESTED), {})
                if not (route.get(item.get(UTILIZATION_ACTIVITY)) or {}).get("curie"):
                    without_predicate.add(coordinate["coordinate_sha256"])
            parent_observations = []
            with io.StringIO() as nodes, io.StringIO() as edges, io.StringIO() as diagnostics:
                edge_writer = StrainProvenanceWriter(tsv_writer(edges), knowledge_source=transform.knowledge_source,
                    ks_column_index=transform.edge_header.index("primary_knowledge_source"),
                    publications_column_index=transform.edge_header.index("publications"))
                # The original complete block and parent object reach the native writer unchanged.
                transform._emit_metabolite_utilization(block, "unused:subject", tsv_writer(nodes), edge_writer,
                    reference_dois(record), conflict_context={"record_id": record.get("General", {}).get("BacDive-ID", index),
                    "record_position": index + 1, "diagnostics": diagnostics},
                    material_context=(record, parent_observations), material_identity=identity)
                edges.seek(0)
                target_edges = sum(row[2] == identity.target for row in csv.reader(edges, delimiter="\t"))
                nodes.seek(0)
                target_nodes = sum(row[0] == identity.target for row in csv.reader(nodes, delimiter="\t"))
                require(target_edges == target_nodes == len(parent_observations), "Serialized target/event counts differ")
                all_target_edges += target_edges
                all_target_nodes += target_nodes
            parents += 1
            current_ids = {row[0]["coordinate_sha256"] for row in selected_current}
            observed.extend(row for row in parent_observations if row["coordinate_sha256"] in current_ids)
            for row in parent_observations:
                if row["coordinate_sha256"] == control_source["coordinate_sha256"]:
                    control_written = row
    require(records == 99392 and typed == 881958 and source_classes == {
        "exact_material": 17869, "literal_label_only": 0, "native_id_only": 0}, "Source material inventory differs")
    require(file_sha(args.raw) == source["original_source_sha256"] and args.routing.read_bytes() == routing, "Input changed during replay")
    expected_map = {row["coordinate_sha256"]: row for row in expected}
    require(len(expected_map) == len(expected), "Duplicate source coordinate requires separate review")
    report = material.writer_report(observed, identity)
    output = report["material_coordinates"]
    require(all(expected_map.get(row["coordinate_sha256"]) == row for row in output), "Writer field differs from original")
    missing = set(expected_map).difference(row["coordinate_sha256"] for row in output)
    require(missing == without_predicate, "Unexpected selected omission")
    control = {"source_aggregate_sha256": sha(canonical([control_source])),
               "written_aggregate_sha256": sha(canonical([control_written])) if control_written is not None else None}
    require(control["source_aggregate_sha256"] == control["written_aggregate_sha256"], "Canary field not serialized unchanged")
    if canary is not None:
        require(control == canary["control"], "Cohort control differs from persisted canary")
    result = {"profile": "raffinose-complete-parent-writer/v1", "mode": args.mode,
              "status": "passed" if not missing else "completed_with_routing_omissions",
              "accessed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "binding": binding,
              "source_key": identity.source_key, "native_chemical_id": identity.target, "proposed_mim_owner": fact["proposed_mim_owner"],
              "source_records_examined": records, "typed_items_examined": typed, "source_material_classes": dict(source_classes),
              "complete_parent_blocks_replayed": parents, "selected_source_fields": len(expected),
              "selected_native_write_events": len(output), "serialized_target_edges_in_complete_parents": all_target_edges,
              "serialized_target_nodes_in_complete_parents": all_target_nodes,
              "missing_selected_fields": len(missing), "fields_without_native_predicate": len(without_predicate),
              "unexpected_omissions": 0, "changed_material_fields": 0,
              "source_field_set_sha256": sha(canonical(sorted(expected, key=lambda r: r["coordinate_sha256"]))),
              "written_field_set_sha256": sha(canonical(output)), "control": control,
              "namespace_authority": source["namespace_authority"], "accepted_source_bindings": 0,
              "historical_graph_occurrences_verified": 0, "individual_coordinates_exported": 0, "graph_rows_persisted": 0,
              "canary_sha256": file_sha(args.canary) if canary is not None else None,
              "scope": "Actual native serialization and post-write observation for selected original fields within complete parents, before graph deduplication or admission.",
              "limitations": ["The proposed inventory source key has no resolved authority declaration.",
                              "This generic native writer receipt is not the acetone-specific authenticated MIM cohort report.",
                              "Neutral subjects and all biological/graph rows are transient and discarded; only material aggregate counts/digests persist.",
                              "No production graph, finalized source archive, source binding or new external mapping decision is created."]}
    write(args.output, result)
    print(json.dumps({"output": str(args.output), "sha256": file_sha(args.output), "status": result["status"],
                      "source_fields": len(expected), "write_events": len(output), "missing": len(missing)}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["plan", "canary", "cohort"])
    for name in ("evidence", "raw", "routing", "kg", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--canary", type=Path)
    run(parser.parse_args())
