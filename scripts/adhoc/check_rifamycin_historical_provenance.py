"""Reopen the chemical identifier and six source credits in MIM #1903/#1910, 2026-12-09.

Inputs are the original Claw program/manifest/SSSOM, the historical KG checkout
and the installed SSSOM schema. Output is a compact trace for one row, with no
producer edits, scientific votes or original observation payloads.
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]
KG_REVISION = "f10fb3909ed32898a54176ca77e509a950d16b84"
KG_INPUT = "mappings/kgmicrobe_unified_entity_mappings.sssom.tsv.gz"
METABOLITES = "kg_microbe/transform_utils/bacdive/metabolite_mapping.json"
OWNER = "data/ingredients/mapped/Rifamycin.yaml"
TARGET = "reports/successor_sssom_20261208/chemical-comment-proposals/rifamycin.json"


def checked(raw, expected):
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"input differs from {expected}")
    return raw


def rows(stream):
    return csv.DictReader(
        (line for line in stream if not line.startswith("#")), delimiter="\t"
    )


def trace(args):
    manifest = json.loads(
        checked(
            args.manifest.read_bytes(),
            "98039a72d330009ce2de60b2562720d0f4d70b06c28dcf99426e15f4c5f05963",
        )
    )
    if manifest["source_revisions"]["kg_microbe"] != KG_REVISION:
        raise ValueError("historical KG revision differs")
    pins = {item["path"]: item["sha256"] for item in manifest["source_inputs"]}

    def source_pin(tail):
        (digest,) = [value for key, value in pins.items() if key.endswith("/" + tail)]
        return digest

    checked(
        args.producer.read_bytes(), source_pin("scripts/build_mim_ingredient_sssom.py")
    )
    (product,) = [row for row in manifest["artifacts"] if row["role"] == "sssom"]
    generation = checked(args.generation.read_bytes(), product["sha256"])
    proposal = json.loads(
        checked(
            (ROOT / TARGET).read_bytes(),
            "76d4bb5332d24ba96bd6c92f88ef880b98fa1225f0a4546b7b1e7c6a484e9fb4",
        )
    )
    generated = next(
        row
        for i, row in enumerate(rows(io.StringIO(generation.decode())), 1)
        if i == 2769
    )
    proposed = proposal["proposed_row"]
    for row, digest_key in (
        (generated, "historical_replacement_sha256"),
        (proposed, "proposed_row_sha256"),
    ):
        encoded = json.dumps(
            row, ensure_ascii=False, sort_keys=True, separators=(",", ":")
        ).encode()
        checked(encoded, proposal[digest_key])
    tsv = (ROOT / TARGET).with_suffix(".tsv")
    (persisted,) = rows(
        io.StringIO(checked(tsv.read_bytes(), proposal["proposed_tsv_sha256"]).decode())
    )
    if generated != proposal["historical_generated_row"] or proposed != persisted:
        raise ValueError("physical source or candidate fields differ")
    if [key for key in generated if proposed[key] != generated[key]] != ["comment"]:
        raise ValueError("change exceeds the proposed chemical comment")
    owner = yaml.safe_load(
        checked((ROOT / OWNER).read_bytes(), proposal["owner_sha256"])
    )
    provenance = [f"MIM:{ev['source']}" for ev in owner["ontology_mapping"]["evidence"]]
    provenance.append("MIM:curator=" + owner["curation_history"][-1]["curator"])

    kg_bytes = checked((args.kg / KG_INPUT).read_bytes(), source_pin(KG_INPUT))
    with gzip.open(io.BytesIO(kg_bytes), "rt", encoding="utf-8", newline="") as stream:
        kg_rows = [
            (row["subject_id"], row["predicate_id"], row["source"])
            for row in rows(stream)
            if row["object_id"] == "CHEBI:26580"
        ]
    for token in sorted(
        {token for _, _, source in kg_rows for token in source.split("|")}
    ):
        provenance.append(f"kgm:{token}")
    if proposed["source"].split("|") != provenance:
        raise ValueError(
            "source credits differ from current owner and original unified table"
        )
    raw_json = subprocess.check_output(
        [
            "git",
            "--no-replace-objects",
            "-C",
            str(args.kg),
            "show",
            f"{KG_REVISION}:{METABOLITES}",
        ]
    )
    names = json.loads(
        checked(
            raw_json, "8eba07ebf75c6b4019992df77c5a40842dbfe710d8e1e68b7ea7e838cd61bc10"
        )
    )
    schema = yaml.safe_load(
        checked(
            args.sssom_schema.read_bytes(),
            "dde9bd0aa706715859999685d58634cf26893f499523326f7e28fb3e11252ae1",
        )
    )
    return {
        "proposed_row_sha256": proposal["proposed_row_sha256"],
        "generation_position": 2769,
        "changed_fields": ["comment"],
        "complete_fields": len(proposed),
        "kg_object_source_rows": kg_rows,
        "complete_source_tokens": provenance,
        "original_metabolite_dictionary": {
            key: names[key] for key in ("CHEBI:26580", "CHEBI:29673")
        },
        "owner_quality": owner["ontology_mapping"]["mapping_quality"],
        "generated_justification": proposed["mapping_justification"],
        "generated_confidence": proposed["confidence"],
        "sssom_confidence_definition": schema["slots"]["confidence"]["description"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("manifest", "producer", "generation", "kg", "sssom-schema"):
        parser.add_argument("--" + name, type=Path, required=True)
    print(json.dumps(trace(parser.parse_args()), sort_keys=True, indent=2))
