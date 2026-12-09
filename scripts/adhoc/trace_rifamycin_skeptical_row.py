#!/usr/bin/env python3
"""Independently trace the no-confidence Rifamycin row; MIM #1910, 2026-12-09.

Inputs: immutable MIM candidate, original generation/manifest/producer, KG input,
paired package, MicrobeDecoder archive and local ontology graph. Output: compact
JSON evidence only. No review is read, and no scientific/release vote is emitted.
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REV = "661541cea3a7ffe5cb9cd409be1683a20fdc0a8b"
KG_REV = "f10fb3909ed32898a54176ca77e509a950d16b84"
SUBJECT = "MIM:0002202"
OWNER = "data/ingredients/mapped/Rifamycin.yaml"
CANDIDATE = "reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin-no-confidence.json"
FIELDS = "subject_id subject_label predicate_id object_id object_label object_source mapping_justification source mapping_date confidence comment other validation_method".split()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(row):
    return digest(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def git_bytes(root, revision, path):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), "show", f"{revision}:{path}"])


def rows(raw):
    return list(csv.DictReader((line for line in io.StringIO(raw.decode()) if not line.startswith("#")), delimiter="\t"))


def only(items):
    assert len(items) == 1, f"expected one item, got {len(items)}"
    return items[0]


def trace(args):
    raw_candidate = git_bytes(ROOT, REV, CANDIDATE)
    proposal = json.loads(raw_candidate)
    candidate = proposal["proposed_row"]
    raw_tsv = git_bytes(ROOT, REV, CANDIDATE.replace(".json", ".tsv"))
    assert only(rows(raw_tsv)) == candidate
    assert set(candidate) == set(FIELDS) and len(candidate) == 13
    assert canonical(candidate) == proposal["proposed_row_sha256"] == "cb170bb7f7d8a05961315039a968188f0cc66ffb89338dc0d5e6a5beaddf81fb"
    assert digest(raw_tsv) == proposal["proposed_tsv_sha256"]
    owner_bytes = git_bytes(ROOT, REV, OWNER)
    assert digest(owner_bytes) == proposal["owner_sha256"]
    owner = yaml.safe_load(owner_bytes)
    assert owner["mim_id"] == SUBJECT
    aggregate = yaml.load(git_bytes(ROOT, REV, "data/curated/mapped_ingredients.yaml"), Loader=yaml.CSafeLoader)
    assert only([r for r in aggregate["ingredients"] if r.get("mim_id") == SUBJECT]) == owner
    registry = only([r for r in rows(git_bytes(ROOT, REV, "data/ids/mim_id_registry.tsv")) if SUBJECT in r.values()])
    lifecycle = [r for r in rows(git_bytes(ROOT, REV, "data/ids/mim_id_lifecycle.tsv")) if SUBJECT in r.values()]

    manifest_bytes = (args.generation / "candidate.sssom.tsv.manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    pins = {p["path"]: p["sha256"] for p in manifest["source_inputs"]}

    def pin(path, suffix):
        expected = only([v for k, v in pins.items() if k.endswith("/" + suffix)])
        actual = digest(path.read_bytes())
        assert actual == expected, f"pin mismatch: {path}"
        return actual

    producer_sha = pin(args.producer, "scripts/build_mim_ingredient_sssom.py")
    source_index_sha = pin(args.producer.with_name("kgm_unified_mappings.py"), "scripts/kgm_unified_mappings.py")
    assert producer_sha == "5ffb658e85089d90fe5108385e755b1722a6a4b23d85266ed7193795bfa545c0"
    generated_bytes = (args.generation / "candidate.sssom.tsv").read_bytes()
    assert digest(generated_bytes) == proposal["historical_generation_sha256"]
    generated = rows(generated_bytes)[proposal["historical_generation_position"] - 1]
    assert canonical(generated) == proposal["historical_replacement_sha256"]
    assert [k for k in FIELDS if generated[k] != candidate[k]] == ["confidence", "comment"]
    assert generated["confidence"] == "0.9" and candidate["confidence"] == ""
    assert candidate["mapping_date"] == max(str(e["timestamp"])[:10] for e in owner["curation_history"])
    assert candidate["mapping_justification"] == "semapv:ManualMappingCuration"
    assert owner["ontology_mapping"]["mapping_quality"] == "MANUAL_CURATION"
    assert candidate["other"] == candidate["validation_method"] == ""

    kg_path = args.kg / "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz"
    kg_sha = pin(kg_path, "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz")
    kg_rows = [r for r in rows(gzip.decompress(kg_path.read_bytes())) if r["object_id"] == "CHEBI:26580"]
    tokens = [f"MIM:{e['source']}" for e in owner["ontology_mapping"]["evidence"]]
    tokens.append("MIM:curator=" + owner["curation_history"][-1]["curator"])
    tokens.extend("kgm:" + token for token in sorted({t for r in kg_rows for t in r["source"].split("|")}))
    assert tokens == candidate["source"].split("|") and len(tokens) == 6
    dictionary_bytes = git_bytes(args.kg, KG_REV, "kg_microbe/transform_utils/bacdive/metabolite_mapping.json")
    dictionary = json.loads(dictionary_bytes)
    original_path = args.historical_mim / "mappings/ingredient_mappings.sssom.tsv"
    pin(original_path, "mappings/ingredient_mappings.sssom.tsv")
    original_bytes = original_path.read_bytes()
    original = only([r for r in rows(original_bytes) if r["subject_id"] == SUBJECT])

    with tarfile.open(args.archive) as archive:
        archived_manifest = archive.extractfile("manifest.json").read()
        archived_rows = rows(archive.extractfile("withheld_mappings.sssom.tsv").read())
        archived_row = only([r for r in archived_rows if r["subject_id"] == SUBJECT])
        supported_rows = rows(archive.extractfile("ingredient_mappings.sssom.tsv").read())
        assert not [r for r in supported_rows if r["subject_id"] == SUBJECT]
    assert digest(args.archive.read_bytes()) == proposal["reviewed_archive_sha256"]
    assert digest(archived_manifest) == "9948440dff7f71e883689d5521186b0cf021de36b53755fff745effbeb00c86a"
    assert canonical(archived_row) == proposal["withheld_canonical_sha256"]
    historical_pin_bytes = git_bytes(args.kg, KG_REV, "mappings/mim_reviewed_release.json")
    historical_pin = json.loads(historical_pin_bytes)
    assert historical_pin["manifest_sha256"] == "b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703"
    historical_manifest = (args.historical_package / "manifest.json").read_bytes()
    assert digest(historical_manifest) == historical_pin["manifest_sha256"]
    for name, expected_sha in historical_pin["files"].items():
        assert digest((args.historical_package / name).read_bytes()) == expected_sha
    historical_row = only([r for r in rows((args.historical_package / "ingredient_mappings.sssom.tsv").read_bytes()) if r["subject_id"] == "MIM:Rifamycin"])
    assert historical_row["object_id"] == "CHEBI:26580"
    assert historical_row["predicate_id"] == "skos:exactMatch"
    assert {k: v for k, v in historical_row.items() if k != "subject_id"} == {k: v for k, v in original.items() if k != "subject_id"}

    node_rows = rows(args.nodes.read_bytes())
    nodes = [r for r in node_rows if r["id"] in {"CHEBI:26580", "CHEBI:29673"}]
    assert len(nodes) == 2
    edges = [r for r in rows(args.edges.read_bytes()) if r["subject"] == "CHEBI:29673" and r["object"] == "CHEBI:26580"]
    assert any(r["predicate"] == "biolink:subclass_of" for r in edges)
    assert only([r for r in nodes if r["id"] == "CHEBI:26580"])["name"] == "rifamycins"

    with zipfile.ZipFile(args.microbedecoder) as archive:
        raw_database = archive.read("database.csv")
    database = list(csv.DictReader(io.StringIO(raw_database.decode("latin-1"))))
    saved = json.loads(git_bytes(ROOT, REV, "reports/sssom_completion_20260921/mapping_review/rifamycin-source-occurrences.json"))
    fields = ("BacDive_Metabolite_production", "BacDive_Antibiotic_resistance")
    observations = []
    for record in database:
        selected = [f for f in fields if "rifamycin" in record.get(f, "").split(";")]
        if selected:
            observations.append({"source_id": record["BacDive_ID"], "fields": selected, "matched_token": "rifamycin"})
    expected = [{"source_id": r["source"]["BacDive_ID"], "fields": list(r["claims"]), "matched_token": "rifamycin"} for r in saved["occurrences"]]
    assert sorted(observations, key=str) == sorted(expected, key=str)
    assert len(observations) == 3
    schema_bytes = args.sssom_schema.read_bytes()
    schema = yaml.safe_load(schema_bytes)
    confidence = schema["slots"]["confidence"]
    assert confidence.get("required", False) is False

    return {
        "candidate_revision": REV, "candidate_sha256": digest(raw_candidate),
        "candidate_tsv_sha256": digest(raw_tsv), "row_sha256": canonical(candidate),
        "full_row": candidate, "field_count": len(candidate),
        "owner_path": OWNER, "owner_sha256": digest(owner_bytes),
        "aggregate_agrees": True, "registry": registry, "lifecycle": lifecycle,
        "generation_sha256": digest(generated_bytes), "generation_position": proposal["historical_generation_position"],
        "manifest_sha256": digest(manifest_bytes), "source_revisions": manifest["source_revisions"],
        "producer_sha256": producer_sha, "source_index_sha256": source_index_sha, "changed_fields": ["confidence", "comment"],
        "generated_row_sha256": canonical(generated), "generated_confidence": generated["confidence"],
        "kg_input_sha256": kg_sha, "kg_rows": kg_rows, "source_tokens": tokens,
        "metabolite_dictionary_sha256": digest(dictionary_bytes),
        "metabolite_dictionary": {key: dictionary[key] for key in ("CHEBI:26580", "CHEBI:29673")},
        "original_sssom_sha256": digest(original_bytes), "original_row": original,
        "reviewed_archive_sha256": digest(args.archive.read_bytes()),
        "reviewed_manifest_sha256": digest(archived_manifest), "archive_withheld_row": archived_row,
        "historical_import_pin_sha256": digest(historical_pin_bytes), "historical_import_pin": historical_pin,
        "historical_manifest_verified": True, "historical_package_row": historical_row,
        "historical_package_row_sha256": canonical(historical_row),
        "archive_withheld_row_sha256": canonical(archived_row), "archive_supported_subject_present": False,
        "nodes_sha256": digest(args.nodes.read_bytes()), "edges_sha256": digest(args.edges.read_bytes()),
        "ontology_nodes": [{k: r[k] for k in ("id", "name", "xref", "provided_by")} for r in nodes],
        "ontology_edge": edges, "microbedecoder_archive_sha256": digest(args.microbedecoder.read_bytes()),
        "microbedecoder_csv_sha256": digest(raw_database), "bare_source_token_occurrences": observations,
        "sssom_schema_sha256": digest(schema_bytes), "confidence_slot": confidence,
        "scope": "Chemical identity and metadata provenance only; no organism conclusions, source-identity permission, or release disposition."
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("generation", "historical-mim", "historical-package", "producer", "kg", "archive", "nodes", "edges", "microbedecoder", "sssom-schema"):
        parser.add_argument("--" + option, type=Path, required=True)
    print(json.dumps(trace(parser.parse_args()), sort_keys=True, indent=2))
