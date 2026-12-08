"""Package the reviewed December release and the draft permanent material lookup, #1638, 2026-12-08.

The M5 legacy-registry verification receipt and candidate lookup SHA-256 are
independent inputs. Output is a portable ZIP with source-preserving tables,
the verified released registry graph, and a status comparison by permanent ID.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import tarfile
import tempfile
import zipfile
from collections import Counter
from pathlib import Path

import yaml

DECEMBER_COVERAGE_SHA256 = "2003f01cf322a82dbed1c4f14a7556056812925c02681cdae19984737bc38f78"


def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def verified(path, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(f"Verification receipt differs from {path.name}")
    return raw


def add_member(archive, name, raw):
    info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    archive.writestr(info, raw, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)


def released_statuses(archive):
    owners = {}
    with tarfile.open(fileobj=archive, mode="r|gz") as source:
        for member in source:
            if not re.fullmatch(
                r"MediaIngredientMech-[0-9a-f]{40}/data/ingredients/(?:unmapped|mapped)/[^/]+\.yaml",
                member.name,
            ):
                continue
            if not member.isfile():
                raise ValueError("Expected a regular native ingredient record")
            record = yaml.load(
                source.extractfile(member).read(),
                Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader),
            )
            identifier = record["mim_id"]
            if identifier in owners:
                raise ValueError("Repeated native accession in release")
            owners[identifier] = record["mapping_status"]
    return owners


def comparison(prior, current):
    changes = Counter(
        (status, current.get(owner, "NO_ACTIVE_OWNER")) for owner, status in prior.items()
    )
    new = Counter(status for owner, status in current.items() if owner not in prior)
    return {
        "released_registry": dict(Counter(prior.values())),
        "candidate_registry": dict(Counter(current.values())),
        "new_accessions_by_mapping_status": dict(new),
        "released_accessions_by_candidate_status": [
            {"release": before, "candidate": after, "accessions": count}
            for (before, after), count in sorted(changes.items())
        ],
    }


def compare_released_mapping_owners(dispositions, native_digests):
    """Check whether the candidate still carries the exact owner of each published decision."""
    stream = io.StringIO(newline="")
    columns = (
        "source_position",
        "row_sha256",
        "subject_id",
        "predicate_id",
        "object_id",
        "release_disposition",
        "release_owner_sha256",
        "candidate_owner_sha256",
        "owner_record_comparison",
    )
    writer = csv.writer(stream, delimiter="\t", lineterminator="\n")
    writer.writerow(columns)
    counts = {}
    for row in csv.DictReader(io.StringIO(dispositions.decode(), newline=""), delimiter="\t"):
        candidate = native_digests.get(row["subject_id"], "")
        old = row["owner_record_sha256"]
        same = "unchanged" if candidate == old else "changed" if candidate else "absent"
        counts.setdefault(row["disposition"], Counter())[same] += 1
        writer.writerow([*(row[k] for k in columns[:5]), row["disposition"], old, candidate, same])
    return stream.getvalue().encode(), counts


def source_membership(raw):
    keys = set()
    for row in csv.DictReader(io.StringIO(raw.decode(), newline=""), delimiter="\t"):
        key = row["producer"], row["source_id"]
        if not all(key) or key in keys:
            raise ValueError("Incomplete or repeated producer/source key")
        keys.add(key)
    return keys


def all_source_members(directory, receipt_sha256, revision, required_pins, coverage):
    receipt = verified(directory / "aggregate.json", receipt_sha256)
    census = json.loads(receipt)
    if census["native_revision"] != revision or any(
        census["input_sha256"][name] != pin for name, pin in required_pins.items()
    ):
        raise ValueError("All-source inventory belongs to a different build input selection")
    raw = verified(directory / "material-source-status.tsv", census["source_table_sha256"])
    keys = source_membership(raw)
    if len(keys) != census["source_keys"] or keys != source_membership(coverage):
        raise ValueError("All-source census differs from its verified membership")
    return {
        "candidate/material-source-status.tsv": raw,
        "candidate/all-source-readback.json": receipt,
    }, len(keys)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "legacy-readback",
        "legacy-graph",
        "release-selection",
        "materials",
        "crosswalk",
        "out",
    ):
        parser.add_argument("--" + name, type=Path, required=True)
    for name in (
        "legacy-readback-sha256",
        "materials-sha256",
        "crosswalk-sha256",
        "materials-readback-sha256",
        "crosswalk-readback-sha256",
    ):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--all-source-inventory", type=Path)
    parser.add_argument("--all-source-readback-sha256")
    parser.add_argument("--source-coverage", type=Path)
    args = parser.parse_args()
    all_source = (args.all_source_inventory, args.all_source_readback_sha256, args.source_coverage)
    if any(all_source) and not all(all_source):
        parser.error(
            "Supply the all-source directory, its independent aggregate SHA-256 and the frozen source coverage"
        )
    if args.out.exists():
        raise FileExistsError(args.out)
    legacy_receipt = verified(args.legacy_readback, args.legacy_readback_sha256)
    legacy = json.loads(legacy_receipt)
    selection = json.loads(verified(args.release_selection, legacy["selector_sha256"]))
    released = Path(selection["release"])
    release_manifest = verified(released / "manifest.json", legacy["release_sha256"])
    members = {
        "release/manifest.json": release_manifest,
        "release/mim-reviewed-registry.tar.gz": verified(
            args.legacy_graph, legacy["archive_sha256"]
        ),
        "release/kgm-readback.json": legacy_receipt,
    }
    for name, checksum in json.loads(release_manifest)["files"].items():
        if Path(name).name != name:
            raise ValueError("Expected a released table filename")
        members[f"release/{name}"] = verified(released / name, checksum)
    with tempfile.TemporaryFile() as archive:
        with Path(selection["archive"]).open("rb") as source:
            shutil.copyfileobj(source, archive)
        archive.seek(0)
        if digest(archive) != legacy["release_source_archive_sha256"]:
            raise ValueError(
                "Historical source archive differs from the independently verified release"
            )
        archive.seek(0)
        previous = released_statuses(archive)
    if dict(Counter(previous.values())) != legacy["counts"]["registered_owner_mapping_status"]:
        raise ValueError("Original native statuses differ from the ordinary KGM transform")
    registered = verified(args.materials / "registered-materials.tsv", args.materials_sha256)
    native_receipt = verified(args.materials / "readback.json", args.materials_readback_sha256)
    native = json.loads(native_receipt)
    manifest_raw = verified(
        args.materials / "native-input-manifest.json", native["native_input_manifest_sha256"]
    )
    manifest = json.loads(manifest_raw)
    members.update(
        {
            "candidate/registered-materials.tsv": registered,
            "candidate/nodes.tsv": verified(
                args.materials / "nodes.tsv", native["nodes_tsv_sha256"]
            ),
            "candidate/native-input-manifest.json": manifest_raw,
            "candidate/material-readback.json": native_receipt,
        }
    )
    with io.StringIO(registered.decode("utf-8"), newline="") as stream:
        current = {}
        for row in csv.DictReader(stream, delimiter="\t"):
            owner = row["mim_id"]
            if (
                owner in current
                or row["native_record_sha256"] != manifest["native_owner_sha256"][owner]
            ):
                raise ValueError("Candidate accessions disagree with native manifest")
            current[owner] = row["mapping_status"]
    if (
        native["registered_materials_sha256"] != args.materials_sha256
        or set(current) != set(manifest["native_owner_sha256"])
        or dict(Counter(current.values())) != native["registration_by_mapping_status"]
    ):
        raise ValueError("Candidate lookup and registered population disagree")
    cross_receipt = verified(args.crosswalk / "readback.json", args.crosswalk_readback_sha256)
    cross = json.loads(cross_receipt)
    if (cross["mim_commit"], cross["materials_sha256"], cross["crosswalk_sha256"]) != (
        manifest["mim_commit"],
        args.materials_sha256,
        args.crosswalk_sha256,
    ):
        raise ValueError("Crosswalk and material lookup belong to different generations")
    members["candidate/rhea-material-ids.tsv"] = verified(
        args.crosswalk / "rhea-material-ids.tsv", args.crosswalk_sha256
    )
    members["candidate/crosswalk-readback.json"] = cross_receipt
    continuity, continuity_counts = compare_released_mapping_owners(
        members["release/mapping-dispositions.tsv"], manifest["native_owner_sha256"]
    )
    members["comparison/released-mapping-owners.tsv"] = continuity
    report = {
        "mim_candidate_commit": manifest["mim_commit"],
        "release_manifest_sha256": legacy["release_sha256"],
        "release_row_counts": json.loads(release_manifest)["counts"],
        "rhea_source_keys": cross["source_keys"],
        "rhea_keys_with_native_material_id": cross["with_native_category_evidence"],
        "rhea_keys_without_native_material_id": cross["without_native_category_evidence"],
        "native_chemical_classes": native.get("chemical_classes", 0),
        "released_mapping_rows_by_native_owner_comparison": continuity_counts,
        **comparison(previous, current),
        "scope": "Published release mappings and graph; draft material lookup for the next build",
        "production_selected": False,
    }
    if args.all_source_inventory:
        additional, count = all_source_members(
            args.all_source_inventory,
            args.all_source_readback_sha256,
            manifest["mim_commit"],
            {
                "coverage": DECEMBER_COVERAGE_SHA256,
                "registered_materials": args.materials_sha256,
                "material_readback": args.materials_readback_sha256,
                "rhea_crosswalk": args.crosswalk_sha256,
                "rhea_readback": args.crosswalk_readback_sha256,
            },
            verified(args.source_coverage, DECEMBER_COVERAGE_SHA256),
        )
        members.update(additional)
        report["all_source_producer_keys"] = count
    with tempfile.TemporaryDirectory(dir=args.out.parent) as working:
        temp = Path(working) / "candidate.zip"
        with zipfile.ZipFile(temp, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as out:
            hashes = {}
            for name, raw in sorted(members.items()):
                hashes[name] = hashlib.sha256(raw).hexdigest()
                add_member(out, name, raw)
            add_member(
                out,
                "status.json",
                json.dumps({**report, "files": hashes}, indent=2, sort_keys=True) + "\n",
            )
        with zipfile.ZipFile(temp) as saved:
            status = json.loads(saved.read("status.json"))
            if set(saved.namelist()) != set(members) | {"status.json"}:
                raise ValueError("Unexpected ZIP membership")
            for name, checksum in status["files"].items():
                with saved.open(name) as item:
                    if digest(item) != checksum:
                        raise ValueError(f"Changed ZIP member {name}")
        args.out.hardlink_to(temp)


if __name__ == "__main__":
    main()
