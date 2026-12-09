#!/usr/bin/env python3
"""Trace the unscored Xanthine proposal independently for MIM #1922, 2026-12-09.

Inputs: pinned MIM JSON/TSV/owner, original generation/producer, KG source at
5adb47dc8, original and later packages, ontology nodes/edges and SSSOM schema.
Output: JSON evidence for the new assertion and exact delta from the historical
candidate. Derived from this reviewer's original helper at commit 3295f1939.
No primary-review contents or prospective decisions are read.
"""
import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
REV = "cc0a69bad16396ed5ad57b0c5be3cf687e320237"
PRIOR_REV = "8f57323607c98b8b5dc6b2e16cf5657e93489d80"
KG_REV = "5adb47dc8cd1f711c1c25d43c77affe19e4fe024"
OWNER = "data/ingredients/mapped/Xanthine.yaml"
PROPOSAL = "reports/xanthine_unscored_1921/xanthine-no-confidence.json"
PRIOR_PROPOSAL = "reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json"
SUBJECT = "MIM:0002647"
TARGETS = {"CHEBI:17712", "CHEBI:48517", "CHEBI:15318"}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def git_bytes(root, revision, path):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), "show", f"{revision}:{path}"])


def rows(raw):
    return list(csv.DictReader((s for s in io.StringIO(raw.decode()) if not s.startswith("#")), delimiter="\t"))


def one(items):
    assert len(items) == 1, len(items)
    return items[0]


def run(args):
    proposal_bytes = git_bytes(ROOT, REV, PROPOSAL)
    proposal = json.loads(proposal_bytes)
    candidate = proposal["proposed_row"]
    tsv_bytes = git_bytes(ROOT, REV, PROPOSAL.replace(".json", ".tsv"))
    assert one(rows(tsv_bytes)) == candidate
    assert len(candidate) == 13
    assert row_sha(candidate) == proposal["proposed_row_sha256"] == "bda9eea2e93d1fb35f7ee83500a79145a86883bdaa89c912c833837739cf56be"
    assert sha(tsv_bytes) == proposal["proposed_tsv_sha256"]
    owner_bytes = git_bytes(ROOT, REV, OWNER)
    assert sha(owner_bytes) == proposal["owner_sha256"]
    prior_bytes = git_bytes(ROOT, PRIOR_REV, PRIOR_PROPOSAL)
    prior = json.loads(prior_bytes)
    assert row_sha(prior["proposed_row"]) == "167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991"
    assert sha(prior_bytes) == proposal["previous_proposal"]["sha256"]
    assert [key for key in candidate if candidate[key] != prior["proposed_row"][key]] == ["confidence"]
    assert prior["proposed_row"]["confidence"] == "0.9" and candidate["confidence"] == ""
    assert owner_bytes == git_bytes(ROOT, PRIOR_REV, OWNER)
    owner = yaml.safe_load(owner_bytes)
    aggregate = yaml.load(git_bytes(ROOT, REV, "data/curated/mapped_ingredients.yaml"), Loader=yaml.CSafeLoader)
    assert one([x for x in aggregate["ingredients"] if x.get("mim_id") == SUBJECT]) == owner
    registry = one([x for x in rows(git_bytes(ROOT, REV, "data/ids/mim_id_registry.tsv")) if SUBJECT in x.values()])
    assert registry["status"] == "active"

    manifest_bytes = (args.generation / "candidate.sssom.tsv.manifest.json").read_bytes()
    manifest = json.loads(manifest_bytes)
    pins = {x["path"]: x["sha256"] for x in manifest["source_inputs"]}

    def verify(path, suffix):
        expected = one([v for k, v in pins.items() if k.endswith("/" + suffix)])
        raw = path.read_bytes()
        assert sha(raw) == expected, path
        return raw

    producer = verify(args.producer, "scripts/build_mim_ingredient_sssom.py")
    source_index = verify(args.producer.with_name("kgm_unified_mappings.py"), "scripts/kgm_unified_mappings.py")
    generation = (args.generation / "candidate.sssom.tsv").read_bytes()
    assert sha(generation) == proposal["historical_generation_sha256"]
    generated = rows(generation)[proposal["historical_generation_position"] - 1]
    assert generated == proposal["historical_generated_row"]
    assert row_sha(generated) == proposal["historical_replacement_sha256"]
    assert sorted(key for key in generated if generated[key] != candidate[key]) == ["comment", "confidence"]
    assert candidate["confidence"] == ""
    assert 'confidence = "0.99" if quality in EXACT_QUALITIES else "0.9"' in producer.decode()
    assert owner["ontology_mapping"]["mapping_quality"] == "MANUAL_CURATION"
    assert candidate["mapping_justification"] == "semapv:ManualMappingCuration"
    assert candidate["mapping_date"] == max(str(x["timestamp"])[:10] for x in owner["curation_history"])
    kg_raw = verify(args.kg / "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz", "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz")
    kg_rows = [r for r in rows(gzip.decompress(kg_raw)) if r["object_id"] == "CHEBI:17712"]
    tokens = ["MIM:" + e["source"] for e in owner["ontology_mapping"]["evidence"]]
    tokens.append("MIM:curator=" + owner["curation_history"][-1]["curator"])
    tokens.extend("kgm:" + s for s in sorted({s for r in kg_rows for s in r["source"].split("|")}))
    assert candidate["source"].split("|") == tokens and len(tokens) == 6
    original = verify(args.historical_mim / "mappings/ingredient_mappings.sssom.tsv", "mappings/ingredient_mappings.sssom.tsv")
    original_row = one([r for r in rows(original) if r["subject_id"] == SUBJECT])

    historical_pin_bytes = git_bytes(args.kg, "f10fb3909ed32898a54176ca77e509a950d16b84", "mappings/mim_reviewed_release.json")
    historical_pin = json.loads(historical_pin_bytes)
    historical_manifest = (args.historical_package / "manifest.json").read_bytes()
    assert sha(historical_manifest) == historical_pin["manifest_sha256"]
    for name, digest in historical_pin["files"].items():
        assert sha((args.historical_package / name).read_bytes()) == digest
    historical_row = one([r for r in rows((args.historical_package / "ingredient_mappings.sssom.tsv").read_bytes()) if r["subject_id"] == "MIM:Xanthine"])
    assert {k: v for k, v in historical_row.items() if k != "subject_id"} == {k: v for k, v in original_row.items() if k != "subject_id"}
    assert sha(args.archive.read_bytes()) == proposal["reviewed_archive_sha256"]
    with tarfile.open(args.archive) as archive:
        withheld = one([r for r in rows(archive.extractfile("withheld_mappings.sssom.tsv").read()) if r["subject_id"] == SUBJECT])
        assert not [r for r in rows(archive.extractfile("ingredient_mappings.sssom.tsv").read()) if r["subject_id"] == SUBJECT]
    assert row_sha(withheld) == proposal["withheld_canonical_sha256"]

    nodes = [r for r in rows(args.nodes.read_bytes()) if r["id"] in TARGETS]
    edges = [r for r in rows(args.edges.read_bytes()) if r["subject"] in TARGETS and r["object"] in TARGETS]
    assert len(nodes) == 3
    for child in ("CHEBI:17712", "CHEBI:48517"):
        assert any(r["subject"] == child and r["object"] == "CHEBI:15318" and r["predicate"] == "biolink:subclass_of" for r in edges)
    node9 = one([r for r in nodes if r["id"] == "CHEBI:17712"])
    node7 = one([r for r in nodes if r["id"] == "CHEBI:48517"])
    assert "cas:69-89-6" in node9["xref"].split("|") and "cas:69-89-6" in node7["xref"].split("|")
    aliases = candidate["other"].split("|")
    alias_checks = {name: (name == "CAS:69-89-6" or name in node9["synonym"].split("|")) for name in aliases}
    assert all(alias_checks.values()) and len(aliases) == 7
    code_paths = ("scripts/consolidate_chemical_mappings.py", "kg_microbe/utils/ingredient_identity.py", "kg_microbe/utils/chemical_mapping_utils.py", "mappings/ingredient_name_scopes.tsv", "mappings/ingredient_identity_exclusions.tsv")
    code = {path: git_bytes(args.kg, KG_REV, path) for path in code_paths}
    policies = [r for r in rows(code["mappings/ingredient_name_scopes.tsv"]) if r["target_id"] in TARGETS]
    assert any(r["query"] == "Xanthine" and r["target_id"] == "CHEBI:15318" for r in policies)
    assert any(r["query"] == "cas:69-89-6" and r["target_id"] == "CHEBI:17712" for r in policies)
    assert 'if subject_label and ingredient_mapping_allowed(subject_label, object_id)' in code["scripts/consolidate_chemical_mappings.py"].decode()
    schema_bytes = args.sssom_schema.read_bytes()
    confidence_slot = yaml.safe_load(schema_bytes)["slots"]["confidence"]
    return dict(candidate_revision=REV, row_sha256=row_sha(candidate), full_row=candidate,
                proposal_sha256=sha(proposal_bytes), tsv_sha256=sha(tsv_bytes), owner_sha256=sha(owner_bytes),
                owner_quality=owner["ontology_mapping"]["mapping_quality"], aggregate_agrees=True, registry=registry,
                generation_sha256=sha(generation), manifest_sha256=sha(manifest_bytes), producer_sha256=sha(producer),
                source_index_sha256=sha(source_index), generated_row_sha256=row_sha(generated), changed_fields=["comment", "confidence"],
                prior_revision=PRIOR_REV, prior_proposal_sha256=sha(prior_bytes), prior_row_sha256=row_sha(prior["proposed_row"]),
                changed_fields_from_prior=["confidence"], owner_unchanged=True,
                confidence_generator_expression='"0.99" if quality in EXACT_QUALITIES else "0.9"',
                kg_input_sha256=sha(kg_raw), kg_rows=kg_rows, source_tokens=tokens,
                original_sssom_sha256=sha(original), original_row=original_row, historical_manifest_sha256=sha(historical_manifest),
                historical_row=historical_row, historical_import_pin_sha256=sha(historical_pin_bytes),
                archive_sha256=sha(args.archive.read_bytes()), withheld_row_sha256=row_sha(withheld),
                nodes_sha256=sha(args.nodes.read_bytes()), edges_sha256=sha(args.edges.read_bytes()),
                ontology_nodes=nodes, ontology_edges=edges, alias_ontology_annotation_checks=alias_checks,
                consumer_revision=KG_REV, consumer_code_sha256={p: sha(b) for p, b in code.items()},
                consumer_policies=policies, confidence_slot=confidence_slot, sssom_schema_sha256=sha(schema_bytes))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("generation", "historical-mim", "historical-package", "producer", "kg", "archive", "nodes", "edges", "sssom-schema"):
        parser.add_argument("--" + name, type=Path, required=True)
    print(json.dumps(run(parser.parse_args()), sort_keys=True, indent=2))
