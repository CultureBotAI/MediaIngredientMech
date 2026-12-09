"""Authenticate the existing Ardacin B full row for a primary review, 2026-12-09.

Inputs: MIM 116c30c8f candidate/owner, pinned pre-import KG declarations and
the retained CLAW builder. Outputs: private original captures, native inspector
targets and a material-only provenance receipt. No scientific vote or edits to
the candidate, owner, original archives or release dispositions are made.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
TARGET = "reports/successor_sssom_20261208/qualified-reviewed-comments/ardacin-canary.json"
OWNER = "data/ingredients/mapped/Ardacin_B.yaml"
KG_TABLE = "kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv"
KG_PIN = "08ac8a0c32542706ddfaedf0101b19c25bebfbd7"
KG_INTRO = "78a0234605a5315fb2926ec4fdc61b3cda0345e0"
KG_REIMPORT = "5383e08f5a491091f003de9aebec058df33a8022"
MIM_IMPORT = "64765dc94ef1e18cbae8042ea9209c5678b2b1c4"
CLAW_PIN = "54054de9b7b5cd60650dc65939a4f87edf542867"
ROW_SHA = "78029d1ae7e9721731107ef5f2b4cb4d6108e4a211c91b5e85a0373b4f0efa37"
FIELDS = ("subject_id subject_label predicate_id object_id object_label object_source "
          "mapping_justification source mapping_date confidence comment other validation_method").split()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(test, reason):
    if not test:
        raise ValueError(reason)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def write(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    require(path.read_bytes() == raw, "persisted evidence differs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kg-root", type=Path, required=True)
    parser.add_argument("--claw-root", type=Path, required=True)
    args = parser.parse_args()
    directory = ROOT / ".temp/ardacin-existing-primary/evidence"
    candidate_raw = (ROOT / TARGET).read_bytes()
    candidate = json.loads(candidate_raw)
    (entry,) = candidate["corrections"]
    row = entry["corrected_row"]
    digest = sha(json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode())
    require(set(row) == set(FIELDS) and len(row) == 13, "not the complete row")
    require(digest == entry["corrected_sha256"] == ROW_SHA, "different full-row bytes")
    require(entry["canonical_position"] == 429 and entry["release_disposition"] == "WITHHOLD", "changed historical scope")
    require(entry["historical_row"]["release_disposition"] == "WITHHOLD", "historical hold changed")
    owner_raw = (ROOT / OWNER).read_bytes()
    require(sha(owner_raw) == entry["owner_sha256"], "different maintained owner")
    owner = yaml.safe_load(owner_raw)
    require(row["subject_id"] == owner["mim_id"] == "MIM:0000376", "different permanent owner")
    require(row["object_id"] == owner["identifier"] == "kgmicrobe.compound:ardacin_b", "different registry identity")
    require(row["subject_label"] == row["object_label"] == owner["preferred_term"] == "Ardacin B", "different labels")
    require(row["predicate_id"] == "skos:exactMatch" and row["object_source"] == "kgm:compound", "different identity assertion")
    require(owner["ontology_mapping"]["ontology_id"] == "CHEBI:24396" and
            owner["ontology_mapping"]["mapping_quality"] == "NARROW_MATCH", "different asymmetric parent")
    require(row["other"] == row["validation_method"] == "", "unexpected alias or validation payload")
    require(row["confidence"] == "0.99" and row["mapping_justification"] == "semapv:ManualMappingCuration", "different method or score")
    captures = []
    for name, root, revision, path in (
        ("kg-declaration.tsv", args.kg_root, KG_PIN, KG_TABLE),
        ("kg-namespace-introduction.tsv", args.kg_root, KG_INTRO, KG_TABLE),
        ("original-mim-owner.yaml", ROOT, MIM_IMPORT, OWNER),
        ("retained-builder.py", args.claw_root, CLAW_PIN, "scripts/build_mim_ingredient_sssom.py"),
    ):
        raw = git(root, "show", f"{revision}:{path}")
        write(directory / name, raw)
        captures.append({"path": str((directory / name).relative_to(ROOT)), "sha256": sha(raw),
                         "source_revision": revision, "source_path": path})
    declarations = []
    for name in ("kg-declaration.tsv", "kg-namespace-introduction.tsv"):
        rows = list(csv.DictReader(io.StringIO((directory / name).read_text()), delimiter="\t"))
        selected = [(index + 2, item) for index, item in enumerate(rows)
                    if item["ontology_id"] == row["object_id"]]
        require(len(selected) == 1, "nonunique original registry declaration")
        line, native = selected[0]
        require(native["chemical_name"].casefold() == native["ontology_name"].casefold() == "ardacin b", "different declared material")
        declarations.append({"capture": name, "line": line,
                             "material_fields": {key: native[key] for key in
                                                 ("chemical_name", "ontology_id", "ontology_name", "category")}})
    original = yaml.safe_load((directory / "original-mim-owner.yaml").read_bytes())
    require(original["identifier"] == row["object_id"] and original["preferred_term"] == row["subject_label"], "imported identity differs")
    require(original["ontology_mapping"]["mapping_quality"] == "PLACEHOLDER", "different original import grade")
    chronology = {}
    for key, root, revision in (("kg_namespace", args.kg_root, KG_INTRO),
                                ("mim_import", ROOT, MIM_IMPORT),
                                ("kg_mim_reimport", args.kg_root, KG_REIMPORT)):
        chronology[key] = {"revision": revision,
                           "committed_at": git(root, "show", "-s", "--format=%cI", revision).decode().strip(),
                           "subject": git(root, "show", "-s", "--format=%s", revision).decode().strip()}
    require(chronology["kg_namespace"]["committed_at"] < chronology["mim_import"]["committed_at"] <
            chronology["kg_mim_reimport"]["committed_at"], "different local provenance chronology")
    builder = (directory / "retained-builder.py").read_text()
    require('"confidence": "0.99"' in builder and '"source": parent_row["source"]' in builder, "different registry emission rule")
    receipt = {"target_file_sha256": sha(candidate_raw), "full_row_sha256": digest,
               "field_count": 13, "canonical_position": 429, "owner_sha256": sha(owner_raw),
               "corrected_row": row, "source_tokens": row["source"].split("|"),
               "declarations": declarations, "chronology": chronology, "captures": captures,
               "confidence_origin": "Fixed native registry-row export grade; no measured probability established",
               "historical_disposition": "WITHHOLD", "dispositions_written": 0,
               "excluded_claims": ["organism association", "recipe", "production attribution", "graph admission"]}
    output = ROOT / "reports/ardacin_existing_primary_20261209/inspection.json"
    write(output, (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode())
    target = {"target_id": "ardacin-existing-full-row", "kind": "snapshot_row", "path": TARGET,
              "label": "Existing corrected Ardacin B registry row 429",
              "selector": "corrections[0].corrected_row; canonical_position=429; all 13 fields",
              "semantic_digest": {"algorithm": "sha256", "sha256": ROW_SHA,
                                  "description": "Complete row as sorted-key compact UTF-8 JSON with ensure_ascii=False"},
              "owner_paths": [{"repository": "CultureBotAI/MediaIngredientMech", "path": OWNER,
                               "role": "Maintained identity and provenance owner"},
                              {"repository": "CultureBotAI/culturebotai-claw", "path": "scripts/build_mim_ingredient_sssom.py",
                               "role": "SSSOM registry-row generator"}]}
    write(ROOT / ".temp/ardacin-existing-primary/targets.yaml", yaml.safe_dump({"targets": [target]}, sort_keys=False).encode())
    print(json.dumps({"output": str(output.relative_to(ROOT)), "sha256": sha(output.read_bytes()),
                      "full_row_sha256": digest, "captured_files": len(captures)}))


if __name__ == "__main__":
    main()
