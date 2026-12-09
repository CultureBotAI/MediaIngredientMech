"""Reopen one BacDive acetone proposal and replay its original fields, 2026-12-09.

Inputs: frozen 131-proposal inventory, original provider files, MIM Git owners,
and unchanged KG #2042 native writer. Outputs: material-only hashed receipts.
No source binding, namespace expansion, biological assertion, or graph is saved.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
BASE = "783620bbf7b891aca8e849891b40f255c98f6e98"
OLD = "865c13d8e6be03144d555babcc4e916ba98eef68"
PROPOSAL_REV = "3c3eda8773483e50b539e39e3e1caf3246442006"
KG_REV = "42436b0c22edc3f5228f453d70ea84aceb00576a"
LABEL, TARGET, MIM = "acetone", "CHEBI:15347", "MIM:0000256"
KEY = "bacdive.material-label:acetone"
OWNER = "data/ingredients/mapped/Acetone.yaml"
RAW_SHA = "57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2"
ROUTING_SHA = "8ef8929f3f8d3ed61ba41f062548a3d4d2e058932c522b7ddb3a01d1e06cef63"
INPUTS = {
    "bacdive.tsv": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
    "bacdive-final-source-bindings/outcomes.json": "76c38a823f6fe2449a93f3022df94ef6f1444ce475ebd553bb57db81f38d83b8",
    "bacdive-final-source-bindings/proposed-bindings.tsv": "369b9406d439694a570c21cef8ad671ea3701fba6e906dad734d9ebd3d0249d7",
    "common-producer-m1-2009/data/raw/assay_kits_simple.json": "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205",
    "common-producer-m1-2009/data/raw/bacdive_strains.json": RAW_SHA,
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def tsv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")
    require(json.loads(path.read_text()) == value, "Persisted receipt differs")


def identity(top):
    pins = {}
    for name, expected in INPUTS.items():
        path = top / name
        require(file_sha(path) == expected, f"Changed original input {name}")
        pins[str(path)] = expected
    summary_raw = git(ROOT, "show", f"{PROPOSAL_REV}:reports/successor_sssom_20261208/bacdive-source-proposals/summary.json")
    summary = json.loads(summary_raw)
    require(summary["original_revision"] == OLD and summary["current_revision"] == BASE,
            "Different historical/current proposal owner revisions")
    proposals = tsv((top / "bacdive-final-source-bindings/proposed-bindings.tsv").read_bytes())
    require(len(proposals) == 131 and len({r["source_id"] for r in proposals}) == 131, "Proposal cohort drift")
    (proposal,) = [r for r in proposals if r["source_id"] == KEY]
    (original,) = [r for r in json.loads((top / "bacdive-final-source-bindings/outcomes.json").read_bytes())
                   if r["source_id"] == KEY]
    require(sha(canonical(original)) == proposal["evidence_sha256"], "Original proposal evidence drift")
    require(proposal["mim_id"] == MIM and proposal["chebi_id"] == TARGET, "Different owner proposal")
    catalog = json.loads((top / "common-producer-m1-2009/data/raw/assay_kits_simple.json").read_bytes())
    material = catalog["metabolites"][original["original_catalogue_position"]]
    chemical = {name: material[name] for name in ("name", "chebi_id", "chebi_name", "pubchem_name", "pubchem_cid")}
    require(sha(canonical(chemical)) == original["original_catalogue_identity_sha256"], "Different catalogue material")
    require(material["name"] == LABEL and {str(v).removeprefix("CHEBI:") for v in material["chebi_id"]} == {"15347"},
            "Catalogue identity differs")
    vocab = [r for r in tsv((top / "bacdive.tsv").read_bytes()) if r["source_id"] == KEY]
    require(sha(canonical(sorted(vocab, key=lambda r: tuple(r.values())))) == original["source_material_rows_sha256"],
            "Typed source evidence differs")
    native = [r for r in vocab if r["role"].startswith("native_tested_")]
    require(native and {r["label"] for r in native} == {LABEL} and {r["target_id"] for r in native} == {TARGET},
            "Original typed material label/ID disagree")
    old_raw = git(ROOT, "show", f"{OLD}:{OWNER}")
    current_raw = git(ROOT, "show", f"{BASE}:{OWNER}")
    require((ROOT / OWNER).read_bytes() == current_raw, "Prospective current owner drift")
    require(sha(old_raw) == original["owner_digests"][OLD], "Historical owner drift")
    previous, current = yaml.safe_load(old_raw), yaml.safe_load(current_raw)
    require(current["mim_id"] == MIM and current["identifier"] == TARGET
            and current["preferred_term"] == LABEL and current["ingredient_type"] == "SINGLE_INGREDIENT",
            "Current material owner differs")
    properties = current["chemical_properties"]
    require(properties["cas_rn"] == "67-64-1" and properties["molecular_formula"] == "C3H6O"
            and properties["smiles"] == "CC(C)=O"
            and properties["inchi"] == "InChI=1S/C3H6O/c1-3(2)4/h1-2H3", "Different owner structure")
    changed = sorted(k for k in previous.keys() | current.keys() if previous.get(k) != current.get(k))
    require(changed == ["curation_history", "inventory_categories"], "Additional owner delta requires review")
    require(current["curation_history"][:-1] == previous["curation_history"], "Historical history edited")
    mint = [r for r in tsv((ROOT / "data/ids/mim_id_registry.tsv").read_bytes()) if r["mim_id"] == MIM]
    require(len(mint) == 1 and mint[0]["status"] == "active", "Owner is not active")
    mappings = git(ROOT, "show", f"{BASE}:mappings/ingredient_mappings.sssom.tsv")
    review = json.loads(git(ROOT, "show", f"{BASE}:reports/successor_sssom_20261208/mapping-review.json"))
    require(sha(mappings) == review["source_sha256"], "Different mapping review")
    rows = tsv(b"\n".join(line for line in mappings.splitlines() if not line.startswith(b"#")))
    exact = [(i, row) for i, row in enumerate(rows, 1) if row["subject_id"] == MIM
             and row["object_id"] == TARGET and row["predicate_id"] == "skos:exactMatch"]
    require(len(exact) == 1, "Mapping row ambiguous")
    pos, mapping = exact[0]
    decision = review["decisions"][pos - 1]
    require(decision["source_position"] == pos and decision["disposition"] == "SUPPORTED"
            and decision["owner_record"] == OWNER and review["record_inputs"][OWNER] == sha(current_raw),
            "Prospective exact assertion/owner binding differs")
    return {
        "source_key": KEY, "source_key_authority": "unresolved_inventory_namespace",
        "literal_material": LABEL, "native_chemical_id": TARGET, "candidate_mim_owner": MIM,
        "historical_owner_revision": OLD, "historical_owner_sha256": sha(old_raw),
        "prospective_owner_revision": BASE, "prospective_owner_sha256": sha(current_raw),
        "changed_owner_fields": changed, "proposal_revision": PROPOSAL_REV,
        "proposal_manifest_sha256": sha(summary_raw), "proposal_evidence_sha256": proposal["evidence_sha256"],
        "catalogue_position_zero_based": original["original_catalogue_position"],
        "catalogue_material": chemical, "catalogue_identity_sha256": sha(canonical(chemical)),
        "owner_chemical_properties": {k: properties[k] for k in ("cas_rn", "molecular_formula", "inchi", "smiles")},
        "current_exact_position": pos, "current_exact_disposition": decision["disposition"],
        "current_exact_row_sha256": decision["row_sha256"], "current_mapping_file_sha256": sha(mappings),
        "input_sha256": pins,
    }


def run(args):
    kg = args.kg.resolve()
    require(git(kg, "rev-parse", "HEAD").decode().strip() == KG_REV, "Different native writer revision")
    sys.path.insert(0, str(kg))
    from kg_microbe.transform_utils.bacdive import material_occurrences as observer
    from kg_microbe.transform_utils.bacdive.bacdive import BacDiveTransform
    from kg_microbe.transform_utils.bacdive.emission import StrainProvenanceWriter
    from kg_microbe.transform_utils.bacdive.ncit_category_claims import _native_records
    from kg_microbe.transform_utils.bacdive.references import reference_dois
    from kg_microbe.transform_utils.constants import METABOLITE_CHEBI_KEY, METABOLITE_KEY
    from kg_microbe.utils.graph_schema import CANONICAL_EDGE_HEADER, CANONICAL_NODE_HEADER
    from kg_microbe.utils.mapping_file_utils import load_metpo_metabolite_utilization_mappings
    from kg_microbe.utils.tsv_io import tsv_writer

    source = identity(args.inventory.resolve())
    code_pins = {}
    for module in list(sys.modules.values()):
        path = getattr(module, "__file__", None)
        if not path or not getattr(module, "__name__", "").startswith("kg_microbe"):
            continue
        resolved = Path(path).resolve()
        require(resolved.is_relative_to(kg), "Foreign KG import")
        relative = str(resolved.relative_to(kg))
        require(resolved.read_bytes() == git(kg, "show", f"{KG_REV}:{relative}"), "Uncommitted KG module")
        code_pins[relative] = file_sha(resolved)
    routing = args.routing.read_bytes()
    require(sha(routing) == ROUTING_SHA, "Changed frozen routing table")
    transform = BacDiveTransform.__new__(BacDiveTransform)
    transform.knowledge_source = "infores:bacdive"
    transform.node_header = CANONICAL_NODE_HEADER
    transform.edge_header = [*CANONICAL_EDGE_HEADER, "value", "unit", "publications", "original_object"]
    transform.chemical_loader = None
    transform.chebi_categories = {}
    transform.metpo_metabolite_utilization_mappings = load_metpo_metabolite_utilization_mappings(template_text=routing.decode())
    require(observer.LABEL == "(-)-quinic acid" and observer.TARGET == "CHEBI:17521", "Observer scope changed; reassess capability")
    raw = args.inventory / "common-producer-m1-2009/data/raw/bacdive_strains.json"
    observations, classes, records, typed = [], Counter(), 0, 0
    with raw.open("rb") as stream:
        for _, record in _native_records(stream):
            records += 1
            block = record.get(observer.SCOPE[0], {}).get(observer.SCOPE[1])
            for field, item in observer.material_items(block):
                typed += 1
                label = item.get(METABOLITE_KEY) == LABEL
                native_id = item.get(METABOLITE_CHEBI_KEY)
                target = type(native_id) in (int, str) and str(native_id) == "15347"
                if not label and not target:
                    continue
                kind = "label_and_id" if label and target else "label_only" if label else "native_id_only"
                classes[kind] += 1
                require(kind == "label_and_id", "Material identity disagreement requires bounded review")
                coordinate = observer.coordinate(sha(canonical(record)), field, item)
                if args.mode == "canary" and observations:
                    continue
                # Pass the untouched original field to the ordinary dict-capable writer.
                # A neutral subject and all transient graph rows are discarded in memory.
                native_observations = []
                with io.StringIO() as nodes, io.StringIO() as edges, io.StringIO() as diagnostics:
                    edge_writer = StrainProvenanceWriter(
                        tsv_writer(edges), knowledge_source=transform.knowledge_source,
                        ks_column_index=transform.edge_header.index("primary_knowledge_source"),
                        publications_column_index=transform.edge_header.index("publications"))
                    transform._emit_metabolite_utilization(
                        item, "unused:subject", tsv_writer(nodes), edge_writer, reference_dois(record),
                        conflict_context={"record_id": "unused:record", "diagnostics": diagnostics},
                        material_context=(record, native_observations))
                    edges.seek(0)
                    endpoints = [row[2] for row in csv.reader(edges, delimiter="\t")]
                    nodes.seek(0)
                    node_ids = [row[0] for row in csv.reader(nodes, delimiter="\t")]
                    require(endpoints in ([], [TARGET]) and node_ids == endpoints, "Unexpected serialized material")
                    require(not diagnostics.getvalue(), "Native chemical conflict requires review")
                require(not native_observations, "Acetone observer capability changed")
                observations.append({**coordinate, "serialized_native_chemical_ids": endpoints,
                                     "native_material_coordinate_events": len(native_observations)})
    require(classes["label_and_id"] and observations, "No original acetone field")
    require(file_sha(raw) == RAW_SHA and args.routing.read_bytes() == routing, "Original changed during replay")
    require(len({r["coordinate_sha256"] for r in observations}) == len(observations), "Repeated opaque coordinate")
    if args.mode == "canary":
        require(len(observations) == 1 and observations[0]["serialized_native_chemical_ids"] == [TARGET], "Canary emitted no endpoint")
    else:
        canary = json.loads(args.canary.read_bytes())
        require(canary["mode"] == "canary" and canary["status"] == "passed"
                and canary["helper_sha256"] == file_sha(Path(__file__))
                and canary["runtime"] == {"executable": sys.executable, "version": sys.version}
                and canary["native_code_sha256"] == code_pins
                and canary["selected"][0] == observations[0], "Verified same-path canary required")
    result = {
        "profile": "single-material-native-replay-evidence/v1", "mode": args.mode, "status": "passed",
        "accessed_at": datetime.now(timezone.utc).isoformat(), "material": source,
        "scope": "original_material_fields_and_in_memory_native_writer_only",
        "helper_sha256": file_sha(Path(__file__)), "kg_revision": KG_REV,
        "runtime": {"executable": sys.executable, "version": sys.version},
        "native_code_sha256": code_pins, "routing_template_sha256": ROUTING_SHA,
        "source_records_examined": records, "typed_items_examined": typed,
        "original_material_field_classes": dict(classes), "selected_source_fields": len(observations),
        "serialized_material_endpoints": sum(len(r["serialized_native_chemical_ids"]) for r in observations),
        "native_coordinate_observer_enrolled_label": observer.LABEL,
        "native_coordinate_observer_enrolled_id": observer.TARGET,
        "native_material_coordinate_events": 0, "historical_graph_occurrences_verified": 0,
        "accepted_source_bindings": 0, "production_authorized": False, "selected": observations,
        "limitations": ["Inventory namespace authority is unresolved (KG #2002).",
                        "The ordinary material coordinate observer enrolls only quinic acid (KG #2007, PR #2042).",
                        "Single-field replay is chemical endpoint transport evidence before graph deduplication.",
                        "No biological claim, preparation, condition, or graph association is retained."],
    }
    write(args.output, result)
    print(json.dumps({"output": str(args.output), "sha256": file_sha(args.output),
                      "mode": args.mode, "selected_source_fields": len(observations),
                      "serialized_material_endpoints": result["serialized_material_endpoints"]}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["canary", "cohort"])
    parser.add_argument("--inventory", type=Path, required=True)
    parser.add_argument("--kg", type=Path, required=True)
    parser.add_argument("--routing", type=Path, required=True)
    parser.add_argument("--canary", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args())
