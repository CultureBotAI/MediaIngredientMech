"""Inspect the complete historical Xanthine candidate for primary review of MIM #1903.

Inputs: immutable candidate, owner, generated TSV, December archive, old KG package,
and three privately staged public ChEBI JSON captures. Output: reproducible JSON
provenance and chemical comparisons; no candidate edits or review decisions.
2026-12-09.
"""

import argparse
import csv
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PROPOSAL = "reports/successor_sssom_20261208/chemical-comment-proposals/xanthine.json"
OWNER = "data/ingredients/mapped/Xanthine.yaml"
FIELDS = ("subject_id subject_label predicate_id object_id object_label object_source "
          "mapping_justification source mapping_date confidence comment other validation_method").split()
ROW_SHA = "167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991"
KG_MANIFEST = "b02a92446e8a613fd0d96b0dd8147d439733fcf73e731b363a6388e95d616703"
KG_REV = "5adb47dc8cd1f711c1c25d43c77affe19e4fe024"
CLAW_REV = "54054de9b7b5cd60650dc65939a4f87edf542867"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_sha(row):
    return sha(json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode())


def require(test, reason):
    if not test:
        raise ValueError(reason)


def table(raw, expected_fields=None):
    text = raw.decode("utf-8")
    lines = [line for line in text.splitlines(keepends=True) if not line.startswith("#")]
    reader = csv.DictReader(io.StringIO("".join(lines)), delimiter="\t")
    if expected_fields:
        require(reader.fieldnames == expected_fields, "unexpected TSV header/order")
    rows = list(reader)
    require(all(None not in row and None not in row.values() for row in rows), "ragged TSV")
    return rows


def git_bytes(root, revision, path):
    return subprocess.check_output(["git", "-C", str(root), "show", f"{revision}:{path}"])


def one(rows, **selector):
    matched = [row for row in rows if all(row.get(k) == v for k, v in selector.items())]
    require(len(matched) == 1, f"nonunique selection: {selector}")
    return matched[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("generated", "archive", "old_kg", "kg_root", "claw_root", "chebi_dir", "output"):
        parser.add_argument("--" + name.replace("_", "-"), type=Path, required=True)
    args = parser.parse_args()
    proposal_raw = (ROOT / PROPOSAL).read_bytes()
    proposal = json.loads(proposal_raw)
    row = proposal["proposed_row"]
    require(set(row) == set(FIELDS) and len(row) == 13, "not a full 13-field row")
    require(row_sha(row) == proposal["proposed_row_sha256"] == ROW_SHA, "wrong candidate")
    tsv = (ROOT / PROPOSAL).with_suffix(".tsv").read_bytes()
    require(sha(tsv) == proposal["proposed_tsv_sha256"], "candidate TSV changed")
    require(table(tsv, FIELDS) == [row] and tsv.endswith(b"\t\n"), "candidate physical TSV differs")
    owner_raw = (ROOT / OWNER).read_bytes()
    require(sha(owner_raw) == proposal["owner_sha256"], "owner bytes changed")
    owner = yaml.safe_load(owner_raw)
    require(owner["mim_id"] == row["subject_id"] == "MIM:0002647", "wrong permanent owner")
    require(owner["identifier"] == owner["ontology_mapping"]["ontology_id"] == row["object_id"], "owner target differs")
    aggregate = yaml.safe_load((ROOT / "data/curated/mapped_ingredients.yaml").read_text())
    records = aggregate if isinstance(aggregate, list) else aggregate["ingredients"]
    require(one(records, mim_id=owner["mim_id"]) == owner, "aggregate owner differs")
    generated_raw = args.generated.read_bytes()
    require(sha(generated_raw) == proposal["historical_generation_sha256"], "historical generation changed")
    generated = table(generated_raw, FIELDS)[proposal["historical_generation_position"] - 1]
    require(generated == proposal["historical_generated_row"], "historical generated row differs")
    require(row_sha(generated) == proposal["historical_replacement_sha256"], "wrong historical full-row hash")
    changes = [field for field in FIELDS if generated[field] != row[field]]
    require(changes == ["comment"], "candidate changes more than comment")
    archive_raw = args.archive.read_bytes()
    require(sha(archive_raw) == proposal["reviewed_archive_sha256"], "December archive differs")
    with tarfile.open(fileobj=io.BytesIO(archive_raw), mode="r:gz") as archive:
        def member(name):
            matches = [m for m in archive.getmembers() if m.name == name and m.isfile()]
            require(len(matches) == 1, f"archive member not unique: {name}")
            return archive.extractfile(matches[0]).read()
        manifest_raw = member("manifest.json")
        manifest = json.loads(manifest_raw)
        members = {name: member(name) for name in manifest["files"]}
        require(all(sha(members[name]) == expected for name, expected in manifest["files"].items()), "December member hash differs")
    selector = {"subject_id": row["subject_id"], "object_id": row["object_id"], "predicate_id": row["predicate_id"]}
    held = one(table(members["withheld_mappings.sssom.tsv"]), **selector)
    require(row_sha(held) == proposal["withheld_canonical_sha256"], "wrong held row")
    decision = one(table(members["mapping-dispositions.tsv"]), **selector)
    require(decision["disposition"] == "WITHHOLD" and decision["row_sha256"] == row_sha(held), "original hold differs")
    old_manifest_raw = (args.old_kg / "manifest.json").read_bytes()
    require(sha(old_manifest_raw) == KG_MANIFEST, "wrong KG manifest")
    old_manifest = json.loads(old_manifest_raw)
    old_members = {name: (args.old_kg / name).read_bytes() for name in old_manifest["files"]}
    require(all(sha(old_members[name]) == expected for name, expected in old_manifest["files"].items()), "old KG member differs")
    old_row = one(table(old_members["ingredient_mappings.sssom.tsv"]), subject_id="MIM:Xanthine", object_id="CHEBI:17712", predicate_id="skos:exactMatch")
    require(old_row["other"] == row["other"], "old KG aliases differ")
    chebi = {}
    for ident in (17712, 48517, 15318):
        raw = (args.chebi_dir / f"chebi-{ident}.json").read_bytes()
        data = json.loads(raw)
        require(data["id"] == ident and data["is_released"] and data["stars"] == 3, "wrong or unreviewed ChEBI capture")
        chebi[ident] = data
    nine, seven, parent = (chebi[k] for k in (17712, 48517, 15318))
    require(nine["ascii_name"] == row["object_label"], "object label differs from ChEBI")
    require(nine["chemical_data"]["formula"] == seven["chemical_data"]["formula"] == owner["chemical_properties"]["molecular_formula"] == "C5H4N4O2", "formula mismatch")
    require(nine["chemical_data"]["charge"] == seven["chemical_data"]["charge"] == 0, "charge mismatch")
    require(nine["default_structure"]["standard_inchi"] == seven["default_structure"]["standard_inchi"] == owner["chemical_properties"]["inchi"], "shared Standard InChI differs")
    require(nine["default_structure"]["standard_inchi_key"] == seven["default_structure"]["standard_inchi_key"], "shared InChIKey differs")
    require(parent["default_structure"] is None, "generic parent unexpectedly has a default structure")
    for ident, data in ((17712, nine), (48517, seven)):
        require(any(x["final_id"] == 15318 and x["relation_type"] == "is a" for x in data["ontology_relations"]["outgoing_relations"]), "missing generic parent")
        require(any(x["final_id"] == (48517 if ident == 17712 else 17712) and x["relation_type"] == "is tautomer of" for x in data["ontology_relations"]["outgoing_relations"]), "missing tautomer relation")
        require("69-89-6" in {x["accession_number"] for x in data["database_accessions"]["CAS"]}, "CAS sharing not established")
    names = {x["ascii_name"]: {"type": kind, "source": x["source"]}
             for kind, entries in nine["names"].items() for x in entries}
    aliases = row["other"].split("|")
    require(len(aliases) == 7 and aliases[-1] == "CAS:69-89-6", "unexpected alias payload")
    require(all(alias in names for alias in aliases[:-1]), "alias absent from primary ChEBI record")
    require(owner["ontology_mapping"]["mapping_quality"] == "MANUAL_CURATION", "method owner changed")
    require(row["mapping_justification"] == "semapv:ManualMappingCuration" and row["confidence"] == "0.9", "candidate method/grade differs")
    require(row["mapping_date"] == owner["curation_history"][-1]["timestamp"][:10], "mapping date is not latest administrative history")
    require(row["validation_method"] == "", "unexpected inherited validation stamp")
    code_inputs = [(args.kg_root, KG_REV, "kg_microbe/utils/ingredient_identity.py"),
                   (args.kg_root, KG_REV, "mappings/ingredient_name_scopes.tsv"),
                   (args.kg_root, KG_REV, "tests/test_chemical_scope_contract.py"),
                   (args.claw_root, CLAW_REV, "scripts/build_mim_ingredient_sssom.py")]
    report = {
        "review_scope": "One complete historical candidate; chemical identity, aliases, grading and provenance only",
        "proposal_sha256": sha(proposal_raw), "proposed_row_sha256": ROW_SHA,
        "proposed_tsv_sha256": sha(tsv), "field_count": len(row), "owner_sha256": sha(owner_raw),
        "aggregate_owner_equal": True, "changed_fields": changes,
        "historical_generation_sha256": sha(generated_raw), "generated_position": proposal["historical_generation_position"],
        "generated_row_sha256": row_sha(generated), "december_archive_sha256": sha(archive_raw),
        "december_manifest_sha256": sha(manifest_raw), "december_held_row": held, "december_decision": decision,
        "old_kg_manifest_sha256": sha(old_manifest_raw), "old_kg_row": old_row,
        "old_kg_row_sha256": row_sha(old_row), "old_kg_confidence": old_row["confidence"],
        "candidate_confidence": row["confidence"], "confidence_origin": "MANUAL_CURATION deterministic native fallback grade; not a measured probability",
        "source_tokens": row["source"].split("|"),
        "alias_checks": [{"token": name, **names[name]} for name in aliases[:-1]] + [{"token": aliases[-1], "type": "shared display registry annotation", "source": "ChEBI 17712 and 48517 CAS cross-references"}],
        "chemistry": {"formula": nine["chemical_data"]["formula"], "charge": 0,
                      "standard_inchi": nine["default_structure"]["standard_inchi"],
                      "standard_inchi_key": nine["default_structure"]["standard_inchi_key"],
                      "standard_inchi_shared_by_both_tautomers": True,
                      "cas_shared_by_both_tautomers": True, "generic_parent": "CHEBI:15318"},
        "chebi_captures": [{"id": f"CHEBI:{ident}", "sha256": sha((args.chebi_dir / f"chebi-{ident}.json").read_bytes()),
                            "url": f"https://www.ebi.ac.uk/chebi/backend/api/public/compound/{ident}/", "stars": data["stars"]}
                           for ident, data in chebi.items()],
        "code_inputs": [{"revision": revision, "path": path, "sha256": sha(git_bytes(root, revision, path))}
                        for root, revision, path in code_inputs],
        "scientific_or_release_dispositions_written": 0,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as handle:
        json.dump(report, handle, indent=2, sort_keys=True)
        handle.write("\n")
    require(json.loads(args.output.read_text()) == report, "persisted report differs")
    print(json.dumps({"output": str(args.output), "sha256": sha(args.output.read_bytes()), "row_sha256": ROW_SHA, "fields": len(row)}))


if __name__ == "__main__":
    main()
