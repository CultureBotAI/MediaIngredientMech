"""Join frozen KG-Microbe Rhea material keys to reviewed native MIM accessions, #1638, 2026-12-08.

Inputs are the material-only source vocabulary, a verified KGM material lookup,
their independently recorded SHA-256 digests, and the exact MIM Git commit.
Output lists every frozen source key and its native category evidence, if available.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

import yaml

CATEGORY = "BIOCHEMICAL_REACTION_SUBSTRATE"
FIELDS = (
    "source_key",
    "source_material_id",
    "mim_id",
    "kgm_id",
    "preferred_term",
    "mapping_status",
    "native_record_sha256",
    "source_evidence_sha256",
    "identity_evidence_sha256",
)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def table(path, expected):
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError(f"Input differs from its verification receipt: {path}")
    return csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t")


def source_keys(path, expected):
    return {
        row["source_id"]
        for row in table(path, expected)
        if (row["producer"], row["role"]) == ("Rhea", "reaction_input")
    }


def collect(args):
    keys = source_keys(args.vocabulary, args.vocabulary_sha256)
    selected = {args.only} if args.only else keys
    if not selected or not selected <= keys:
        raise ValueError("Expected the selected Rhea material keys in the frozen vocabulary")
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        raise ValueError("Select an immutable full MIM commit")
    owners, all_materials = {}, set()
    for row in table(args.materials, args.materials_sha256):
        digest = row["native_record_sha256"]
        if digest in all_materials:
            raise ValueError("Repeated native record in material lookup")
        all_materials.add(digest)
        if CATEGORY in row["inventory_categories"].split("|"):
            owners[digest] = row
    manifest = json.loads(args.materials.with_name("native-input-manifest.json").read_bytes())
    if args.revision != manifest["mim_commit"] or all_materials != set(
        manifest["native_owner_sha256"].values()
    ):
        raise ValueError("Verified material lookup belongs to a different native generation")
    links, observed = {}, set()
    with tempfile.TemporaryDirectory() as work:
        archive = Path(work) / "owners.tar"
        subprocess.run(
            [
                "git",
                "-C",
                str(args.mim_repo),
                "archive",
                "--format=tar",
                f"--output={archive}",
                args.revision,
                "--",
                "data/ingredients",
            ],
            check=True,
        )
        with tarfile.open(archive, "r:") as source:
            for item in source:
                if not item.isfile() or not re.fullmatch(
                    r"data/ingredients/(?:unmapped|mapped)/[^/]+\.yaml", item.name
                ):
                    continue
                raw = source.extractfile(item).read()
                digest = sha(raw)
                if digest in observed:
                    raise ValueError("Same source record at multiple native paths")
                observed.add(digest)
                if digest not in owners:
                    continue
                row = owners[digest]
                record = yaml.load(raw, Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))
                if any(
                    record[key] != row[key]
                    for key in ("mim_id", "preferred_term", "mapping_status")
                ):
                    raise ValueError("Registry lookup and native owner disagree")
                events = [
                    event["inventory_category_evidence"]
                    for event in record.get("curation_history", [])
                    if event.get("action") == "RECORDED_REACTION_INPUT_CATEGORY"
                ]
                if not events:
                    raise ValueError("Selected owner has no native category evidence")
                for event in events:
                    if (event["category"], event["source"], event["source_role"]) != (
                        CATEGORY,
                        "Rhea",
                        "reaction_input",
                    ):
                        raise ValueError("Unexpected native category event")
                    identifier = event["source_material_id"]
                    key = event.get("original_source_key", identifier)
                    if key not in keys:
                        raise ValueError(
                            "Native category evidence references a material outside the frozen source"
                        )
                    if key not in selected:
                        continue
                    link = {field: row[field] for field in FIELDS[2:7]}
                    link.update(
                        source_key=key,
                        source_material_id=identifier,
                        source_evidence_sha256=event["source_evidence_sha256"],
                        identity_evidence_sha256=event["identity_evidence_sha256"],
                    )
                    if key in links and links[key] != link:
                        raise ValueError(f"Multiple native material decisions for {key}")
                    links[key] = link
    if observed != all_materials:
        raise ValueError("Native material membership differs from the complete lookup")
    return selected, links


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("mim-repo", "materials", "vocabulary", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in ("revision", "materials-sha256", "vocabulary-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument(
        "--only", help="Restrict the output to a single original KGM vocabulary key"
    )
    args = parser.parse_args()
    if args.out.exists():
        raise FileExistsError(args.out)
    selected, links = collect(args)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as working:
        stage = Path(working) / "crosswalk"
        stage.mkdir()
        output = stage / "rhea-material-ids.tsv"
        with output.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS, delimiter="\t", lineterminator="\n")
            writer.writeheader()
            writer.writerows(links.get(key, {"source_key": key}) for key in sorted(selected))
        checksum = sha(output.read_bytes())
        saved = list(table(output, checksum))
        if {row["source_key"] for row in saved} != selected or len(saved) != len(selected):
            raise ValueError("Persisted source key coverage differs from the original vocabulary")
        if {row["source_key"]: row for row in saved if row["mim_id"]} != links:
            raise ValueError("Persisted material accessions differ from the native decisions")
        summary = {
            "mim_commit": args.revision,
            "vocabulary_sha256": args.vocabulary_sha256,
            "materials_sha256": args.materials_sha256,
            "crosswalk_sha256": checksum,
            "source_keys": len(selected),
            "with_native_category_evidence": len(links),
            "without_native_category_evidence": len(selected) - len(links),
            "native_accessions": len({row["mim_id"] for row in links.values()}),
            "linked_by_native_mapping_status": dict(
                Counter(row["mapping_status"] for row in links.values())
            ),
            "scope": "Material identity from native category evidence for draft build lookup",
        }
        (stage / "readback.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        stage.rename(args.out)


if __name__ == "__main__":
    main()
