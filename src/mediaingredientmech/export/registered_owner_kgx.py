"""Export native ingredient declarations alongside the exact reviewed successor SSSOM package."""

from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

import yaml

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export.kgx import EDGE_COLUMNS, NODE_COLUMNS, SOURCE
from mediaingredientmech.export.release_directory import staged_release
from mediaingredientmech.export.reviewed_sssom import DISPOSITION_FIELDS, row_sha256
from mediaingredientmech.export.sssom_release_package import ARCHIVE
from mediaingredientmech.export.sssom_release_package import archive as pack
from mediaingredientmech.export.supported_kgx import _json, _tsv
from mediaingredientmech.ingredient_bundle_contract import _base_table
from mediaingredientmech.inventory_categories import validate_inventory_categories
from mediaingredientmech.stable_ids import (
    LIFECYCLE_PATH,
    MIM_PREFIX,
    REGISTRY_PATH,
    parse_registry,
    resolver_url,
    validate_records,
)

# The package SHA was independently reproduced by the two native #1815 builds.
REVISION = "3d44f8229e58e9d35783473b71ba2435095e088a"
ARCHIVE_SHA = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
# Directory and ledger object identities independently read from the upstream source commit.
OWNER_TREES = {
    "mapped": "80014cb63883d568c1f66016987aa94fa2182733",
    "unmapped": "90b62aef90f0cd2408d9b68a254bf285e680d15c",
}
LEDGER_OBJECTS = {
    str(REGISTRY_PATH): "bf6956f03c00023b0ce21411b7a9b1a4a02acb84",
    str(LIFECYCLE_PATH): "3c4fd4fc9a39c1ae4c5d6e3891a9fed9f02fe7c9",
}
CANONICAL = "mappings/ingredient_mappings.sssom.tsv"
SUPPORTED = "ingredient_mappings.sssom.tsv"
WITHHELD = "withheld_mappings.sssom.tsv"
COMPANION = "mim-registered-owner-kgx.tar.gz"
INVENTORY_FIELD = "ingredient_inventory_categories"
REGISTRY_COLUMNS = (
    "mim_id",
    "resolver_uri",
    "registry_status",
    "replaced_by",
    "mapping_status",
    "ingredient_type",
    INVENTORY_FIELD,
    "ingredient_node",
    "source_record",
    "owner_sha256",
    "supported_sssom_rows",
    "withheld_sssom_rows",
)
ACTIVE_MATERIAL = {"MAPPED", "UNMAPPED", "AMBIGUOUS"}


def verify_blobs(blobs, objects):
    """Rehash each returned Git blob, including every owner with no SSSOM mapping."""
    for name, oid in objects.items():
        raw = blobs[name]
        hashed = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        ip.require(hashed == oid, "different selected Git blob: " + name)


def _corpus(repository):
    """Read the complete owner tree and its authority from the package's immutable Git commit."""
    objects = {}
    for group, tree in OWNER_TREES.items():
        listing = subprocess.check_output(
            ["git", "--no-replace-objects", "ls-tree", "-z", tree], cwd=repository, timeout=60
        )
        for entry in listing.rstrip(b"\0").split(b"\0"):
            metadata, filename = entry.split(b"\t", 1)
            mode, kind, oid = metadata.decode().split()
            leaf = filename.decode()
            ip.require(
                kind == "blob"
                and mode in {"100644", "100755"}
                and Path(leaf).name == leaf
                and leaf.endswith(".yaml"),
                "unexpected owner tree entry",
            )
            objects[f"data/ingredients/{group}/{leaf}"] = oid
    names = list(objects)
    registry, lifecycle = str(REGISTRY_PATH), str(LIFECYCLE_PATH)
    blobs = ip.revision_files(repository, REVISION, names + [registry, lifecycle, CANONICAL])
    verify_blobs(blobs, {**objects, **LEDGER_OBJECTS})
    records = {name: yaml.load(blobs[name], Loader=ip.UniqueRecordLoader) for name in names}
    ledgers = parse_registry(blobs[registry], blobs[lifecycle])
    return ledgers, records, blobs


def _counts(package, blobs, records):
    """Reconcile all ordered original claims with the physical supported and withheld partitions."""
    ip.require(ip.sha(package) == ARCHIVE_SHA, "different reviewed SSSOM package")
    with tarfile.open(fileobj=io.BytesIO(package), mode="r:gz") as archive:
        members = archive.getmembers()
        ip.require(
            len(members) == len({m.name for m in members}) and all(m.isfile() for m in members),
            "invalid archive",
        )
        manifest = ip.document(archive.extractfile("manifest.json").read())
        tables = {
            name: archive.extractfile(name).read()
            for name in (SUPPORTED, WITHHELD, "mapping-dispositions.tsv")
        }
    ip.require(
        manifest["files"] == {key: ip.sha(raw) for key, raw in tables.items()}
        and manifest["source_sha256"] == ip.sha(blobs[CANONICAL]),
        "source or package member differs",
    )
    _, fields, canonical = _base_table(blobs[CANONICAL])
    partitions = {}
    for disposition, name in (("SUPPORTED", SUPPORTED), ("WITHHOLD", WITHHELD)):
        _, columns, rows = _base_table(tables[name])
        ip.require(columns == fields, "SSSOM partition columns differ")
        partitions[disposition] = iter(rows)
    ledger = csv.DictReader(
        io.StringIO(tables["mapping-dispositions.tsv"].decode(), newline=""),
        delimiter="\t",
        strict=True,
    )
    ip.require(
        tuple(ledger.fieldnames or ()) == DISPOSITION_FIELDS, "unexpected disposition header"
    )
    counts = collections.defaultdict(collections.Counter)
    for position, (original, decision) in enumerate(zip(canonical, ledger, strict=True), 1):
        disposition = decision["disposition"]
        owner = decision["owner_record"]
        ip.require(
            disposition in partitions
            and str(position) == decision["source_position"]
            and row_sha256(original) == decision["row_sha256"]
            and all(original[k] == decision[k] for k in ("subject_id", "predicate_id", "object_id"))
            and next(partitions[disposition], None) == original,
            "source disposition differs",
        )
        ip.require(
            owner in records and records[owner]["mim_id"] == original["subject_id"],
            "wrong registered owner",
        )
        if disposition == "SUPPORTED":
            ip.require(
                ip.sha(blobs[owner]) == decision["owner_record_sha256"]
                and records[owner]["mapping_status"] in ACTIVE_MATERIAL,
                "unsupported owner for selected claim",
            )
        counts[original["subject_id"]][disposition] += 1
    ip.require(
        all(next(stream, None) is None for stream in partitions.values()), "unused selected rows"
    )
    totals = sum(counts.values(), collections.Counter())
    ip.require(
        manifest["counts"]
        == {
            "source": len(canonical),
            "supported": totals["SUPPORTED"],
            "withhold": totals["WITHHOLD"],
        },
        "release disposition counts differ",
    )
    return counts, manifest


def owner_declarations(registry, records, blobs, counts, owner=None):
    """Declare material nodes from native labels and retain rejected and terminal identities in the registry table."""
    validate_records(registry, records)
    sources = {record["mim_id"]: (name, record) for name, record in records.items()}
    states = registry.states
    ip.require(owner is None or owner in states, "unknown selected registry identity")
    nodes, rows = [], []
    for identifier in [owner] if owner else sorted(states):
        state, replacement = states[identifier]
        values = counts.get(identifier, {})
        row = {
            "mim_id": identifier,
            "resolver_uri": resolver_url(identifier),
            "registry_status": state,
            "replaced_by": replacement,
            "ingredient_node": "false",
            "supported_sssom_rows": values.get("SUPPORTED", 0),
            "withheld_sssom_rows": values.get("WITHHOLD", 0),
        }
        if state == "active":
            name, record = sources[identifier]
            status = record["mapping_status"]
            ip.require(status in ACTIVE_MATERIAL | {"REJECTED"}, "unknown native mapping status")
            validate_inventory_categories(record)
            categories = "|".join(record.get("inventory_categories", []))
            material_type = record.get("ingredient_type") or ""
            row.update(
                mapping_status=status,
                source_record=name,
                owner_sha256=ip.sha(blobs[name]),
                ingredient_type=material_type,
            )
            row[INVENTORY_FIELD] = categories
            if status != "REJECTED":
                label = record["preferred_term"]
                ip.require(isinstance(label, str) and label.strip(), "empty native preferred label")
                nodes.append(
                    {
                        "id": identifier,
                        "name": label,
                        "category": "biolink:NamedThing",
                        "provided_by": SOURCE,
                        "node_kind": "ingredient",
                        "ingredient_type": material_type,
                        INVENTORY_FIELD: categories,
                        "source_record": name,
                    }
                )
                row["ingredient_node"] = "true"
        rows.append(row)
    return nodes, rows


def products(repository, package, owner=None):
    """Create a native identity companion with zero graph edge assertions."""
    ip.require(ip.sha(package) == ARCHIVE_SHA, "different reviewed SSSOM package")
    registry, records, blobs = _corpus(repository)
    counts, release = _counts(package, blobs, records)
    nodes, rows = owner_declarations(registry, records, blobs, counts, owner)
    files = {
        "mim_nodes.tsv": _tsv((*NODE_COLUMNS, INVENTORY_FIELD), nodes),
        "mim_edges.tsv": _tsv(EDGE_COLUMNS, []),
        "registered-identities.tsv": _tsv(REGISTRY_COLUMNS, rows),
    }
    coverage = collections.Counter()
    for entry in rows:
        support, withheld = entry["supported_sssom_rows"], entry["withheld_sssom_rows"]
        group = (
            "both"
            if support and withheld
            else "supported_only"
            if support
            else "withheld_only"
            if withheld
            else "neither"
        )
        coverage[group] += 1
    report = {
        "profile": "mim-registered-owner-declarations/v1",
        "scope": "one_registered_identity" if owner else "complete_registry",
        "curie_map": {"MIM": MIM_PREFIX, "biolink": "https://w3id.org/biolink/vocab/"},
        "selected_owner": owner,
        "source_revision": REVISION,
        "owner_trees": OWNER_TREES,
        "sssom_package_sha256": ARCHIVE_SHA,
        "sssom_review_sha256": release["review_sha256"],
        "canonical_sha256": release["source_sha256"],
        "source_sssom_counts": release["counts"],
        "registry_sha256": ip.sha(blobs[str(REGISTRY_PATH)]),
        "lifecycle_sha256": ip.sha(blobs[str(LIFECYCLE_PATH)]),
        "registered_identities": len(rows),
        "inventory_categories_by_owner": dict(
            sorted(
                collections.Counter(
                    category
                    for entry in rows
                    for category in (entry.get(INVENTORY_FIELD) or "").split("|")
                    if category
                ).items()
            )
        ),
        "ingredient_nodes": len(nodes),
        "ingredient_nodes_without_supported_sssom": sum(
            row["ingredient_node"] == "true" and row["supported_sssom_rows"] == 0 for row in rows
        ),
        "graph_edges": 0,
        "sssom_coverage_by_owner": dict(sorted(coverage.items())),
        "native_mapping_status": dict(
            sorted(
                collections.Counter(
                    r.get("mapping_status") or "no_current_record" for r in rows
                ).items()
            )
        ),
        "semantic_graph_review": "separate_current_review_required",
        "files": {k: ip.sha(v) for k, v in files.items()},
    }
    files["manifest.json"] = _json(report)
    files[ARCHIVE] = package
    archive_name = COMPANION if owner is None else "mim-registered-owner-canary.tar.gz"
    files[archive_name] = pack(files)
    files[archive_name + ".sha256"] = f"{ip.sha(files[archive_name])}  {archive_name}\n".encode()
    return files, report


def readback(directory, files):
    """Verify exact output membership and all bytes against their native reconstruction."""
    ip.require(
        directory.is_dir()
        and not directory.is_symlink()
        and {p.name for p in directory.iterdir()} == set(files),
        "different registry companion members",
    )
    for key, raw in files.items():
        path = directory / key
        ip.require(
            path.is_file() and not path.is_symlink() and path.read_bytes() == raw,
            "different registry companion member: " + key,
        )


def main():
    """Build or independently verify a selected registry companion."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path("."))
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument(
        "--owner", help="verify the complete source then return one registered identity"
    )
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    files, report = products(args.repository, args.package.read_bytes(), args.owner)
    if args.validate_only:
        readback(args.output, files)
    else:
        with staged_release(args.output, files) as stage:
            readback(stage, files)
        readback(args.output, files)
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
