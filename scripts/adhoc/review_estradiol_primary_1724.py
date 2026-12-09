"""Compare one complete historic assertion with a December native row projection.

Issue #1724, 2026-12-09. Inputs are the MIM tree, Claw producer, original KGM
candidate and scoped ontology archive, and two source records. Writes a review
attachment. Whole-source generation, historical compatibility selection, and
occurrence admission use their respective native workflows.
"""

import argparse
import csv
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from types import ModuleType

import yaml

from mediaingredientmech.export.reviewed_sssom import row_sha256

ROOT = Path(__file__).resolve().parents[2]
SUBJECT = "MIM:0002957"
TARGET = "CHEBI:16469"
OWNER = "data/ingredients/mapped/17beta-Estradiol.yaml"
REPORT = ROOT / "reports/successor_sssom_20261208/estradiol-primary"
CLAW = "5669421db46a6e6142479caecd761dc57928ac78"
UNIFIED_SHA = "da54d6dbc483f42594567f9d52e7a705ed8a87ca824e763bb03222709c24e8e7"
ARCHIVE_SHA = "429c206e4cc3f153025acceb717784c77bc5333fa23bcc38a3d27e17ac8ed26a"
OLD_ROW = "a3ec71b30c9c4db66534b3111f2e836727a68ac35b556ddc2e226757552a1b05"
CHEBI_SOURCE_SHA = "e3e0bbe5a6792d343410cb6a882b035ab5e28be7d09762ab6f440e14ca86418f"
NBRC_SOURCE_SHA = "2724a0074719e6a1ba3cb6b324fc3efb08557d978b430ab4a9f295af8fd57367"


def digest(content):
    return hashlib.sha256(content).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_rows(stream):
    return csv.DictReader((line for line in stream if not line.startswith("#")), delimiter="\t")


def projection(root, claw, kgm, label):
    entry = claw / "scripts/build_mim_ingredient_sssom.py"
    revision = subprocess.check_output(["git", "-C", claw, "rev-parse", "HEAD"], text=True).strip()
    require(revision == CLAW, "Claw revision changed")
    os.environ["MEDIAINGREDIENTMECH_ROOT"] = str(root)
    entry_bytes = subprocess.check_output(["git", "-C", claw, "show", f"{CLAW}:{entry.relative_to(claw)}"])
    native = ModuleType("estradiol_native_producer")
    native.__file__ = str(entry)
    sys.modules[native.__name__] = native
    exec(compile(entry_bytes, str(entry), "exec", dont_inherit=True), native.__dict__)
    native._check_producer_bindings()
    for path, captured in native._IMPORTED_PRODUCER_BYTES.items():
        blob = subprocess.check_output(["git", "-C", claw, "show", f"{CLAW}:{path.relative_to(claw)}"])
        require(captured == blob, f"Producer differs from commit: {path.name}")
    records = {}
    directories = [root / "data/ingredients" / subdir for subdir in ["mapped", "unmapped"]]
    owner_bytes = native.capture_beforeimages(p for directory in directories for p in directory.glob("*.yaml"))
    for directory in directories:
        records.update(native._read_mapped_records(directory, owner_bytes, strict_identity=True))
    require(set(owner_bytes) == set(records), "Owner paths changed during capture")
    contract = root / "src/mediaingredientmech/stable_ids.py"
    contract_bytes = contract.read_bytes()
    subjects, _, _ = native._STABLE_PRODUCER.identity_snapshot(
        root, records, (root / "data/ids/mim_id_registry.tsv").read_bytes(),
        (root / "data/ids/mim_id_lifecycle.tsv").read_bytes(), contract_bytes, contract, digest(contract_bytes)
    )
    owners = native.build_owner_index({subjects[path]: record for path, record in records.items()})
    primary = sorted(subjects[p] for p, r in records.items() if r.get("identifier") == TARGET)
    require(primary == [SUBJECT] and subjects[root / OWNER] == SUBJECT, "Primary owner ambiguity")
    other_claimants = sorted({
        subjects[p] for p, r in records.items() for mapping in
        [r.get("ontology_mapping") or {}, *(r.get("additional_ontology_mappings") or [])]
        if mapping.get("ontology_id") == TARGET and subjects[p] != SUBJECT
    })
    residual_bytes = native.RESIDUAL_JSON.read_bytes()
    decisions = {r["source_file"]: r for r in json.loads(residual_bytes)["decisions"]}
    record = records[root / OWNER]
    aggregate_bytes = (root / "data/curated/mapped_ingredients.yaml").read_bytes()
    aggregate = yaml.load(aggregate_bytes, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
    aggregate_owner, = (r for r in aggregate["ingredients"] if r.get("mim_id") == SUBJECT)
    require(aggregate_owner == record, "Aggregate and individual owner disagree")
    require(record["identifier"] == record["ontology_mapping"]["ontology_id"] == TARGET and
            not record.get("additional_ontology_mappings"), "Review scope changed")
    source = native.load_kgm_source_index(kgm)
    labels = native.load_kgm_labels(kgm)
    rows = native._row_from_yaml(root / OWNER, decisions, source, labels, {TARGET: label},
                                 record=record, owners=owners, stable_subject=SUBJECT)
    require(len(rows) == 1 and rows[0]["object_id"] == TARGET, "Unexpected projection")
    return rows[0], {
        "producer_commit": revision, "entrypoint_sha256": digest(entry_bytes),
        "residual_sha256": digest(residual_bytes), "targeted_residual": decisions.get(Path(OWNER).name),
        "owner_sha256": digest(owner_bytes[root / OWNER]), "aggregate_sha256": digest(aggregate_bytes),
        "aggregate_owner_matches": True, "registry_validated_owners": len(subjects),
        "primary_owners": primary, "other_declared_grounding_owners": other_claimants,
        "unified_sources": source[TARGET], "unified_names": labels[TARGET],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mim-root", type=Path, default=ROOT, help="Frozen candidate checkout")
    for key in ["claw", "kgm", "ontology-archive", "chebi-json", "nbrc-html", "output"]:
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    root = args.mim_root.resolve()
    unified_bytes = args.kgm.read_bytes()
    archive_bytes = args.ontology_archive.read_bytes()
    require(digest(unified_bytes) == UNIFIED_SHA and digest(archive_bytes) == ARCHIVE_SHA,
            "Frozen KGM input digest changed")
    with (REPORT / "historical-row.tsv").open() as stream:
        historical, = read_rows(stream)
    require(row_sha256(historical) == OLD_ROW, "Historical payload changed")
    with tarfile.open(fileobj=io.BytesIO(archive_bytes), mode="r:gz") as archive:
        stream = archive.extractfile("merged-kg_nodes.tsv")
        node, = (row for row in read_rows(io.TextIOWrapper(stream)) if row["id"] == TARGET)
    chebi_bytes = args.chebi_json.read_bytes()
    nbrc_bytes = args.nbrc_html.read_bytes()
    require(digest(chebi_bytes) == CHEBI_SOURCE_SHA and digest(nbrc_bytes) == NBRC_SOURCE_SHA,
            "Public source snapshot changed; reassess the new version")
    authority = json.loads(chebi_bytes)
    require(authority["chebi_accession"] == TARGET and authority["is_released"] and
            authority["ascii_name"] == node["name"], "ChEBI source and finalized target disagree")
    parents = [r for r in authority["ontology_relations"]["outgoing_relations"]
               if r["relation_type"] == "is a" and r["final_id"] == 23965]
    require(len(parents) == 1 and node["category"] == "biolink:ChemicalEntity" and
            node["deprecated"].lower() in ("", "false"), "Frozen target or parent changed")
    source_html = html.unescape(nbrc_bytes.decode("utf-8"))
    section = re.search(r'<td[^>]+id="medium-comp"[^>]*>(.*?</table>)', source_html, flags=re.S | re.I)
    medium = re.search(r'Medium No\.</div>\s*</th>\s*<td[^>]*>\s*(\d+)\s*</td>', source_html)
    require(section and re.search(r'>\s*17β-Estradiol\s*<', section[1], flags=re.I) and
            medium and medium[1] == "1181", "NBRC ingredient row differs")
    with tempfile.TemporaryDirectory() as temporary:
        frozen_kgm = Path(temporary) / "unified.tsv.gz"
        frozen_kgm.write_bytes(unified_bytes)
        row, evidence = projection(root, args.claw.resolve(), frozen_kgm, node["name"])
    require(set(historical) == set(row), "Row schema changed")
    aliases = {name[field].casefold() for group in authority["names"].values() for name in group
               for field in ["ascii_name", "name"] if name.get(field)}
    canonical_bytes = (root / "mappings/ingredient_mappings.sssom.tsv").read_bytes()
    with io.TextIOWrapper(io.BytesIO(canonical_bytes), encoding="utf-8") as stream:
        matches = [r for r in read_rows(stream) if r["subject_id"] == SUBJECT or r["object_id"] == TARGET]
    review = {
        "scope": "One native row constructor on the validated owner inventory; no compatibility selection, release, occurrence binding or whole-source generation",
        **evidence, "historical_row_sha256": OLD_ROW, "projected_row_sha256": row_sha256(row),
        "projected_row": row, "changed_columns": [key for key in historical if historical[key] != row[key]],
        "canonical_sha256": digest(canonical_bytes), "canonical_subject_or_target_rows": matches,
        "kgm_input_sha256": UNIFIED_SHA, "scoped_archive_sha256": ARCHIVE_SHA,
        "target_node": {k: node[k] for k in ("id", "name", "category", "deprecated")},
        "nbrc_source_sha256": digest(nbrc_bytes), "chebi_source_sha256": digest(chebi_bytes),
        "chebi": {"name": authority["name"], "accession": TARGET, "stars": authority["stars"],
                  "broader_estradiol": "CHEBI:23965",
                  "formula": authority["chemical_data"]["formula"],
                  "inchi_key": authority["default_structure"]["standard_inchi_key"]},
        "chebi_alias_check": {name: name.casefold() in aliases for name in row["other"].split("|") if name},
    }
    with args.output.open("x") as output:
        json.dump(review, output, indent=2, ensure_ascii=False)
        output.write("\n")


if __name__ == "__main__":
    main()
