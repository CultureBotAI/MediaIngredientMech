"""Check draft MIM accessions with KG-Microbe's native registry reader, MIM #1638, 2026-12-07.

Inputs are two MIM Git commits, the KG-Microbe checkout, and native owner readbacks.
Output is an identity-only compatibility receipt for the proposed records.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import types
from collections import Counter
from pathlib import Path


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args])


def checksum(raw):
    return hashlib.sha256(raw).hexdigest()


def receipt_owners(document):
    """Support accession-keyed and source-keyed native writer receipts."""
    records = {}
    for key, row in document["owners"].items():
        owner = row.get("mim_id", key)
        if not re.fullmatch(r"MIM:[0-9]{7}", owner) or owner in records:
            raise ValueError("Invalid or repeated native accession in writer receipt")
        if key.startswith("MIM:") and key != owner:
            raise ValueError("Native writer receipt has conflicting accessions")
        if "label" not in row and not {"record_mapping_status", "kgm_id"} <= row.keys():
            raise ValueError("Native writer receipt has no label or typed graph identity")
        records[owner] = row
    return records


def read_category_projection(owners, generation, expected, expected_classes, package=None):
    """Roundtrip the normal KG-Microbe owner projector and canonical TSV reader on draft bytes."""
    from kg_microbe.transform_utils.mim_registry.graph import INVENTORY_FIELD, registry_owner_node
    from kg_microbe.utils.graph_schema import canonical_header, canonical_tsv_rows
    from kg_microbe.utils.tsv_io import tsv_dict_writer

    manifest = (json.dumps(generation, indent=2, sort_keys=True) + "\n").encode()
    rows = [registry_owner_node(owner, record, checksum(manifest)) for owner, record in sorted(owners.items())]
    stream = io.StringIO(newline="")
    fields = canonical_header({field for row in rows for field in row}, is_node=True)
    writer = tsv_dict_writer(stream, fields, quoting=csv.QUOTE_NONE, quotechar=None)
    writer.writeheader()
    writer.writerows(rows)
    raw = stream.getvalue().encode()
    stream.seek(0)
    found, classes = {}, set()
    for row in canonical_tsv_rows(stream, path="draft-registry-nodes.tsv", is_node=True):
        if row.get(INVENTORY_FIELD):
            found[row["id"]] = row[INVENTORY_FIELD].split("|")
        if row.get("ingredient_material_type") == "CHEMICAL_CLASS":
            classes.add(row["id"])
    if found != expected:
        raise ValueError("KG-Microbe category projection differs from native writer receipts")
    if classes != expected_classes:
        raise ValueError("KG-Microbe material classes differ from native writer receipts")
    result = {
        "nodes": len(rows),
        "registration_by_mapping_status": dict(Counter(r["mapping_status"] for r in owners.values())),
        "categorized": len(found),
        "categorized_by_mapping_status": dict(Counter(r["mapping_status"] for r in owners.values() if r.get("inventory_categories"))),
        "nodes_tsv_sha256": checksum(raw),
        "native_input_manifest_sha256": checksum(manifest),
    }
    if classes:
        result["chemical_classes"] = len(classes)
    if package is not None:
        if package.exists():
            raise FileExistsError(package)
        with tempfile.TemporaryDirectory(dir=package.parent) as working:
            stage = Path(working) / "materials"
            stage.mkdir()
            (stage / "native-input-manifest.json").write_bytes(manifest)
            (stage / "nodes.tsv").write_bytes(raw)
            with (stage / "registered-materials.tsv").open("x", encoding="utf-8", newline="") as saved:
                writer = csv.writer(saved, delimiter="\t", lineterminator="\n")
                writer.writerow(("mim_id", "kgm_id", "preferred_term", "mapping_status", "inventory_categories",
                                 "ingredient_material_type", "native_record_sha256"))
                for (owner, record), node in zip(sorted(owners.items()), rows, strict=True):
                    writer.writerow((owner, node["id"], record["label"], record["mapping_status"],
                                     node.get(INVENTORY_FIELD, ""), node.get("ingredient_material_type", ""), record["sha256"]))
            result["registered_materials_sha256"] = checksum((stage / "registered-materials.tsv").read_bytes())
            with (stage / "nodes.tsv").open(encoding="utf-8", newline="") as saved:
                count = sum(1 for _ in canonical_tsv_rows(saved, path="nodes.tsv", is_node=True))
            if count != len(rows) or checksum((stage / "nodes.tsv").read_bytes()) != result["nodes_tsv_sha256"]:
                raise ValueError("Persisted KGX material rows differ from their verified projection")
            (stage / "readback.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
            stage.rename(package)
    return result


def export_reader(repo, revision, directory):
    """Materialize the reader packages from Git before importing any KG-Microbe modules."""
    raw = git(repo, "archive", "--format=tar", revision, "--", "kg_microbe", "scripts")
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:") as archive:
        for member in archive:
            name = Path(member.name)
            if (
                name.is_absolute()
                or ".." in name.parts
                or name.parts[0] not in ("kg_microbe", "scripts")
            ):
                raise ValueError("Unexpected registry reader archive path")
            target = directory / name
            if member.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif member.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, target.open("xb") as out:
                    shutil.copyfileobj(source, out)
            else:
                raise ValueError("Expected an ordinary registry reader file")


def inspect(args, kgm_commit, directory):
    # KGM's scripts/ is a namespace package. Limit that namespace to the immutable tree.
    scripts = types.ModuleType("scripts")
    scripts.__path__ = [str(directory / "scripts")]
    sys.modules["scripts"] = scripts
    sys.path.insert(0, str(directory))
    from kg_microbe.transform_utils.mim_registry import registry
    from kg_microbe.utils import stable_ingredient_kgx

    for name, module in sys.modules.items():
        if (name.startswith(("kg_microbe.", "scripts.")) or name == "kg_microbe") and getattr(
            module, "__file__", None
        ):
            Path(module.__file__).resolve().relative_to(directory.resolve())
    with tempfile.TemporaryDirectory() as temporary:
        owners, authority, mint = {}, {}, {}
        for revision in (args.base, args.revision):
            if not re.fullmatch("[0-9a-f]{40}", revision):
                raise ValueError("Select the full native commit ID")
            archive = Path(temporary) / (revision + ".tar.gz")
            extra = []
            for field in ("NATIVE_CATEGORY_VALIDATOR", "NATIVE_SCHEMA"):
                member = getattr(registry, field, None)
                if member and git(args.mim_repo, "ls-tree", revision, "--", member):
                    extra.append(member)
            git(
                args.mim_repo,
                "archive",
                "--format=tar.gz",
                f"--output={archive}",
                f"--prefix=MediaIngredientMech-{revision}/",
                revision,
                "--",
                registry.REGISTRY,
                registry.LIFECYCLE,
                registry.NATIVE_VALIDATOR,
                *extra,
                "data/ingredients",
            )
            owners[revision], authority[revision] = registry.registry_records(archive, revision)
            mint[revision] = git(args.mim_repo, "show", f"{revision}:{registry.REGISTRY}")
    old, new = owners[args.base], owners[args.revision]
    if not mint[args.revision].startswith(mint[args.base]) or not old.keys() <= new.keys():
        raise ValueError("A prior registry accession changed or disappeared")
    for owner, previous in old.items():
        if any(
            new[owner][field] != previous[field] for field in ("path", "label", "mapping_status")
        ):
            raise ValueError(f"Existing owner identity changed at {owner}")
    added = new.keys() - old.keys()
    receipts, proposed = {}, {}
    for path in args.native_readback:
        raw = path.read_bytes()
        records = receipt_owners(json.loads(raw))
        if not records or not proposed.keys().isdisjoint(records):
            raise ValueError("An owner readback is empty or overlaps a previous readback")
        proposed.update(records)
        receipts[checksum(raw)] = len(records)
    if not added <= proposed.keys() or not proposed.keys() <= new.keys():
        raise ValueError("Native readbacks do not match the complete set of new registry records")
    amended = proposed.keys() - added
    if any(not proposed[k].get("inventory_categories") or old[k]["sha256"] == new[k]["sha256"] for k in amended):
        raise ValueError("Unexpected existing owner in native writer receipts")
    checked, expected, expected_classes = {}, {}, set()
    for owner in sorted(proposed):
        native = proposed[owner]
        fields = {"path": "owner_path", "sha256": "owner_sha256"}
        if "label" in native:
            fields["label"] = "label"
        if "record_mapping_status" in native:
            fields["mapping_status"] = "record_mapping_status"
        if any(new[owner][key] != native[field] for key, field in fields.items()):
            raise ValueError(f"KG-Microbe read a different native record for {owner}")
        graph_id = stable_ingredient_kgx.stable_graph_id(owner)
        if graph_id != "MIM.ingredient:" + owner.removeprefix("MIM:") or native.get("kgm_id", graph_id) != graph_id:
            raise ValueError(f"Unexpected KG-Microbe identifier for {owner}")
        checked[owner] = {
            "kgm_id": graph_id,
            "native_mapping_status": new[owner]["mapping_status"],
            "record_sha256": new[owner]["sha256"],
        }
        if native.get("inventory_categories"):
            expected[graph_id] = native["inventory_categories"]
            checked[owner]["inventory_categories"] = expected[graph_id]
        if native.get("ingredient_type") == "CHEMICAL_CLASS":
            expected_classes.add(graph_id)
            checked[owner]["ingredient_type"] = "CHEMICAL_CLASS"
    projection = {}
    if args.verify_categories:
        if not expected:
            raise ValueError("No native receipts containing inventory categories")
        for owner, record in old.items():
            if owner not in proposed and record.get("inventory_categories"):
                expected[stable_ingredient_kgx.stable_graph_id(owner)] = record["inventory_categories"]
            if owner not in proposed and record.get("ingredient_type") == "CHEMICAL_CLASS":
                expected_classes.add(stable_ingredient_kgx.stable_graph_id(owner))
        generation = {
            "scope": "Draft permanent material nodes for build-input verification",
            "kgm_commit": kgm_commit,
            "mim_commit": args.revision,
            "registry_authority": authority[args.revision],
            "production_authorized": False,
            "native_owner_sha256": {owner: record["sha256"] for owner, record in sorted(new.items())},
        }
        projection["category_projection"] = read_category_projection(
            new, generation, expected, expected_classes, args.material_package
        )
    elif expected:
        raise ValueError("Native writer used inventory categories; verify their graph projection")
    return {
        "kgm_revision": kgm_commit,
        "base_revision": args.base,
        "draft_revision": args.revision,
        "base_owner_count": len(old),
        "draft_owner_count": len(new),
        "added": {k: checked[k] for k in sorted(added)},
        **({"updated": {k: checked[k] for k in sorted(amended)}} if amended else {}),
        **projection,
        "registry_authority": authority,
        "native_readbacks": receipts,
        "scope": "Native registry reader and graph IDs. Release selection and source assertions require separate admission.",
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("mim-repo", "kgm-repo", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    for name in ("revision", "base"):
        ap.add_argument("--" + name, required=True)
    ap.add_argument("--native-readback", required=True, nargs="+", type=Path)
    ap.add_argument("--verify-categories", action="store_true")
    ap.add_argument("--material-package", type=Path, help="Save the verified draft nodes and native input manifest")
    args = ap.parse_args()
    if args.material_package is not None and not args.verify_categories:
        ap.error("--material-package requires --verify-categories")
    kgm_commit = git(args.kgm_repo, "rev-parse", "HEAD").decode().strip()
    with tempfile.TemporaryDirectory() as working:
        directory = Path(working)
        export_reader(args.kgm_repo, kgm_commit, directory)
        results = inspect(args, kgm_commit, directory)
    with args.out.open("x", encoding="utf-8") as stream:
        json.dump(results, stream, ensure_ascii=False, indent=2, sort_keys=True)
        stream.write("\n")
