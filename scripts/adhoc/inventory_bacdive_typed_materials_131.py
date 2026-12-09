"""Count original typed material fields for 131 frozen BacDive proposals, 2026-12-09.

Inputs: frozen proposal/catalogue pins, original JSON, unchanged native material
locator. Outputs: aggregate material counts/digests only, never source bindings,
record coordinates, observations, conditions or biological associations.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import platform
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL_REV = "3c3eda8773483e50b539e39e3e1caf3246442006"
KG_REV = "42436b0c22edc3f5228f453d70ea84aceb00576a"
RAW_SHA = "57344e55e5683d168b735b6f186fd239d5637820d0c1559a210945bca883cea2"
CAT_SHA = "bcbbae81696b41691da740f78ec292204f6551675ba01e8d95217a62699e7205"
CONTROL = "bacdive.material-label:acetone"
CLASSES = ("label_and_id", "label_only", "native_id_only")
PINS = {
    "bacdive-final-source-bindings/proposed-bindings.tsv": "369b9406d439694a570c21cef8ad671ea3701fba6e906dad734d9ebd3d0249d7",
    "bacdive-final-source-bindings/outcomes.json": "76c38a823f6fe2449a93f3022df94ef6f1444ce475ebd553bb57db81f38d83b8",
    "bacdive.tsv": "4a745aa2baca91b298daa35360de746b218ddf591c56fb7f14aef2828923f969",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def file_sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "Persisted aggregate differs")


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])


def tsv(raw):
    return list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))


def prepare(args):
    for relative, expected in PINS.items():
        require(file_sha(args.inventory / relative) == expected, "Frozen proposal input differs")
    summary_raw = git(ROOT, "show", f"{PROPOSAL_REV}:reports/successor_sssom_20261208/bacdive-source-proposals/summary.json")
    summary = json.loads(summary_raw)
    require(sha(summary_raw) == "3c2b2870d82d92824cfe843276568e2a954f9a2d003ee5beb3e1abc82bac096f", "Proposal manifest changed")
    require(file_sha(args.catalogue) == CAT_SHA, "Catalogue differs")
    catalogue = json.loads(args.catalogue.read_bytes())["metabolites"]
    proposals = tsv((args.inventory / "bacdive-final-source-bindings/proposed-bindings.tsv").read_bytes())
    outcomes = {row["source_id"]: row for row in json.loads((args.inventory / "bacdive-final-source-bindings/outcomes.json").read_bytes())}
    vocab = defaultdict(list)
    for row in tsv((args.inventory / "bacdive.tsv").read_bytes()):
        vocab[row["source_id"]].append(row)
    require(len(proposals) == len({row["source_id"] for row in proposals}) == 131, "Different proposal selection")
    materials = []
    for row in proposals:
        original = outcomes[row["source_id"]]
        require(sha(canonical(original)) == row["evidence_sha256"], "Original proposal evidence differs")
        position = original["original_catalogue_position"]
        material = catalogue[position]
        identity = {key: material[key] for key in ("name", "chebi_id", "chebi_name", "pubchem_name", "pubchem_cid")}
        require(sha(canonical(identity)) == original["original_catalogue_identity_sha256"], "Catalogue material differs")
        require(unquote(row["source_id"].split(":", 1)[1]) == identity["name"], "Source label differs")
        require({str(v).removeprefix("CHEBI:") for v in identity["chebi_id"]} == {row["chebi_id"].removeprefix("CHEBI:")},
                "Catalogue identifier differs")
        require(sha(canonical(sorted(vocab[row["source_id"]], key=lambda r: tuple(r.values())))) == original["source_material_rows_sha256"],
                "Typed material inventory differs")
        materials.append({"source_key": row["source_id"], "literal_material": identity["name"],
                          "native_chemical_id": row["chebi_id"], "proposed_mim_owner": row["mim_id"],
                          "proposal_evidence_sha256": row["evidence_sha256"],
                          "catalogue_position_zero_based": position, "catalogue_identity_sha256": sha(canonical(identity))})
    require(git(args.kg, "rev-parse", "HEAD").decode().strip() == KG_REV, "Different native locator revision")
    native = {}
    for name in git(args.kg, "ls-tree", "-r", "--name-only", KG_REV, "--", "kg_microbe").decode().splitlines():
        if not name.endswith(".py"):
            continue
        raw = git(args.kg, "show", f"{KG_REV}:{name}")
        require((args.kg / name).read_bytes() == raw, "Changed native project input")
        native[name] = sha(raw)
    selection = {"profile": "frozen-bacdive-131-material-selection/v1", "proposal_revision": PROPOSAL_REV,
                 "proposal_manifest_sha256": sha(summary_raw), "proposal_owner_revisions": {key: summary[key] for key in ("original_revision", "current_revision")},
                 "proposal_input_sha256": PINS, "original_source_sha256": RAW_SHA, "catalogue_sha256": CAT_SHA,
                 "kg_revision": KG_REV, "native_python_sha256": native, "materials": materials,
                 "inventory_only": True, "accepted_source_bindings": 0}
    write(args.output, selection)
    print(json.dumps({"selection": str(args.output), "sha256": file_sha(args.output), "materials": len(materials)}))


def preflight(args):
    selection = json.loads(args.selection.read_bytes())
    require(selection["profile"] == "frozen-bacdive-131-material-selection/v1"
            and selection["original_source_sha256"] == RAW_SHA and selection["catalogue_sha256"] == CAT_SHA,
            "Different source selection")
    require(len(selection["materials"]) == 131 and selection["kg_revision"] == KG_REV, "Selection drift")
    for name, expected in selection["native_python_sha256"].items():
        require(file_sha(args.kg / name) == expected, "Native code differs")
    require(file_sha(args.catalogue) == CAT_SHA and file_sha(args.raw) == RAW_SHA, "Original bytes differ")
    sys.path.insert(0, str(args.kg.resolve()))
    from kg_microbe.transform_utils.bacdive import material_occurrences as locator
    from kg_microbe.transform_utils.bacdive.ncit_category_claims import _native_records
    from kg_microbe.transform_utils.constants import METABOLITE_CHEBI_KEY, METABOLITE_KEY
    require(Path(locator.__file__).resolve() == (args.kg / "kg_microbe/transform_utils/bacdive/material_occurrences.py").resolve(),
            "Wrong native locator import")
    runtime = {"executable": sys.executable, "python": sys.version, "host": platform.node(),
               "locator_module": str(Path(locator.__file__).resolve())}
    return selection, locator, _native_records, METABOLITE_KEY, METABOLITE_CHEBI_KEY, runtime


def scan(args):
    selection, locator, native_records, label_key, id_key, runtime = preflight(args)
    binding = {"selection_sha256": file_sha(args.selection), "helper_sha256": file_sha(Path(__file__)),
               "kg_revision": KG_REV, "original_source_sha256": RAW_SHA, "catalogue_sha256": CAT_SHA,
               "runtime": runtime, "output_directory": str(args.output.parent.resolve())}
    if args.mode == "plan":
        print(json.dumps({"status": "plan_passed", **binding, "original_bytes": args.raw.stat().st_size,
                          "free_bytes": shutil.disk_usage(args.output.parent).free}, indent=2))
        return
    # Validate the persisted same-path canary before opening the source for the cohort.
    canary = None
    if args.mode == "cohort":
        require(args.canary is not None, "Persisted canary required")
        canary = json.loads(args.canary.read_bytes())
        require(canary["status"] == "passed" and canary["mode"] == "canary"
                and canary["binding"] == binding and canary["selected_keys"] == [CONTROL]
                and canary["materials"][0]["counts"] == {"label_and_id": 10, "label_only": 0, "native_id_only": 0},
                "Verified same-path one-material canary required")
    full = selection["materials"]
    selected = [m for m in full if args.mode == "cohort" or m["source_key"] == CONTROL]
    require(len(selected) == (131 if args.mode == "cohort" else 1), "Wrong inventory unit")
    by_label, by_id = defaultdict(set), defaultdict(set)
    shared_labels, shared_ids = defaultdict(list), defaultdict(list)
    for material in full:
        shared_labels[material["literal_material"]].append(material["source_key"])
        shared_ids[material["native_chemical_id"]].append(material["source_key"])
    for i, material in enumerate(selected):
        by_label[material["literal_material"]].add(i)
        by_id[material["native_chemical_id"].removeprefix("CHEBI:")].add(i)
    counts = [Counter(dict.fromkeys(CLASSES, 0)) for _ in selected]
    mismatch = [Counter() for _ in selected]
    stream_digests = [{kind: hashlib.sha256() for kind in CLASSES} for _ in selected]
    labels_for_id, ids_for_label = [set() for _ in selected], [set() for _ in selected]
    records = typed = matched_items = 0
    before_free = shutil.disk_usage(args.output.parent).free
    with args.raw.open("rb") as stream:
        for _, record in native_records(stream):
            records += 1
            block = record.get(locator.SCOPE[0], {}).get(locator.SCOPE[1])
            for _, item in locator.material_items(block):
                typed += 1
                label, identifier = item.get(label_key), item.get(id_key)
                literal_matches = by_label.get(label, set()) if isinstance(label, str) else set()
                native_matches = by_id.get(str(identifier), set()) if type(identifier) in (int, str) else set()
                candidates = literal_matches | native_matches
                if not candidates:
                    continue
                matched_items += 1
                material_projection = canonical({"literal_material": label, "native_chebi_field": identifier}) + b"\n"
                for i in candidates:
                    kind = "label_and_id" if i in literal_matches and i in native_matches else "label_only" if i in literal_matches else "native_id_only"
                    counts[i][kind] += 1
                    stream_digests[i][kind].update(material_projection)
                    if i in native_matches:
                        labels_for_id[i].add(sha(canonical(label)))
                    if i in literal_matches:
                        ids_for_label[i].add(sha(canonical(identifier)))
                    if kind == "label_only":
                        reason = "native_id_missing_or_empty" if identifier is None or identifier == "" else "native_id_different" if type(identifier) in (int, str) else "native_id_unusable_type"
                        mismatch[i][reason] += 1
    require(file_sha(args.raw) == RAW_SHA, "Original changed during scan")
    results = []
    for i, material in enumerate(selected):
        results.append({**material, "counts": dict(counts[i]), "label_only_reasons": dict(mismatch[i]),
                        "material_projection_stream_sha256": {kind: digest.hexdigest() for kind, digest in stream_digests[i].items()},
                        "distinct_literal_values_for_native_id": len(labels_for_id[i]),
                        "literal_values_for_native_id_digest": sha(canonical(sorted(labels_for_id[i]))),
                        "distinct_native_id_values_for_literal": len(ids_for_label[i]),
                        "native_id_values_for_literal_digest": sha(canonical(sorted(ids_for_label[i]))),
                        "selected_keys_sharing_literal": shared_labels[material["literal_material"]],
                        "selected_keys_sharing_native_id": shared_ids[material["native_chemical_id"]],
                        "literal_unobserved": counts[i]["label_and_id"] + counts[i]["label_only"] == 0,
                        "native_id_unobserved": counts[i]["label_and_id"] + counts[i]["native_id_only"] == 0,
                        "exact_pair_unobserved": counts[i]["label_and_id"] == 0})
    if args.mode == "canary":
        require(results[0]["counts"] == {"label_and_id": 10, "label_only": 0, "native_id_only": 0}, "Acetone control differs")
    else:
        (control,) = [r for r in results if r["source_key"] == CONTROL]
        require(control == canary["materials"][0], "Cohort control disagrees with persisted canary")
    result = {"profile": "original-bacdive-typed-material-counts/v1", "mode": args.mode, "status": "passed",
              "accessed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "binding": binding,
              "selected_keys": [r["source_key"] for r in results], "source_records_examined": records,
              "typed_material_items_examined": typed, "unique_matching_typed_items": matched_items,
              "materials": results, "inventory_only": True, "accepted_source_bindings": 0,
              "source_coordinates_exported": 0, "graph_writes": 0, "private_fields_exported": 0,
              "free_bytes_before": before_free, "free_bytes_after": shutil.disk_usage(args.output.parent).free,
              "canary_sha256": file_sha(args.canary) if args.mode == "cohort" else None,
              "scope": "Native material_items locator over the original typed utilization block only; exact literal label and unnormalized int/string chemical ID comparisons.",
              "digest_definition": "SHA-256 over ordered newline-terminated compact JSON projections of the two material identity fields only; no record, item, result, condition or coordinate payload exported.",
              "limitations": ["Label or ID-only counts are evidence for individual review, never an inferred identity binding.",
                              "Shared IDs can count one typed item for multiple selected keys; per-key totals are not disjoint.",
                              "Unobserved means absent in this exact native field scope, not absent from all provider data.",
                              "Inventory namespace authority remains unresolved; previous material review and release holds are unchanged."]}
    write(args.output, result)
    print(json.dumps({"output": str(args.output), "sha256": file_sha(args.output), "selected_materials": len(results),
                      "typed_material_items": typed, "status": "passed"}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    prep = sub.add_parser("prepare")
    for name in ("inventory", "catalogue", "kg", "output"):
        prep.add_argument("--" + name, required=True, type=Path)
    for mode in ("plan", "canary", "cohort"):
        command = sub.add_parser(mode)
        for name in ("selection", "catalogue", "raw", "kg", "output"):
            command.add_argument("--" + name, required=True, type=Path)
        command.add_argument("--canary", type=Path)
    args = parser.parse_args()
    prepare(args) if args.mode == "prepare" else scan(args)
