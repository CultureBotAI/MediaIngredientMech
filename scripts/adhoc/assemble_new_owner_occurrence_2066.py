"""Assemble the 6,606 new-owner usage proposals for #2066 (2026-12-11).

Read the three pinned proposals from Git, resolve their evidence in those same
revisions and run the selected MIM checkout's validator and aggregate audit.
The complete output is confined to a fresh directory.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

import yaml  # type: ignore[import-untyped]

LEDGER = "reports/successor_sssom_20261208/corrected_new_rows.tsv"
LEDGER_SHA = "ed6ce4b32520f7b76068a9a58fc780dc29ab24c183c9f740e4776d0a606398ef"
MEMBERSHIP = "mappings/culturemech_recipe_membership.tsv"
CURRENT_INPUTS = {
    MEMBERSHIP: "e17d1fe0e4b82e026cdbb08e193e0a425b312f1cfafe1e86e1655111def3308d",
    "data/ingredients/mapped/CyclopentanolCO2.yaml": "66f5631ef534779a24f26e37e46a5c6f4b00370b74c6c4525e5228f6b32a9f2c",
    "reports/mediadive_owner_intake_20261208/native-readback.json": "2e6a9fa408eb15ebe8c78a633484cc39960ac4a21f9fd5da1fdde6b17548b75d",
}
KEY_WITNESS = "mappings/occurrence-evidence/rhea-2066/membership-keys.json"
KEY_WITNESS_SHA = "0d16aa37f242b6c21f7862682079ad09cdee6ef3d8ef551b40ffda745697e4a0"
PARTS = {
    "rhea": (
        "occurrence_coverage.proposed-rhea-2066.yaml",
        "84967bf66c01f5e6347d8ee367eb78589105e6ea6063d2f803ef59e8542153c8",
    ),
    "bacdive": (
        "occurrence_coverage.proposed-bacdive-2066.yaml",
        "5a9a4153d352bfb2f3ce0057ea5a9954718b153ca36e3f4d86d6bf6507018cb5",
    ),
    "madin_mediadive": (
        "occurrence_coverage.proposed-madin-mediadive-2066.yaml",
        "34032104776dd5fc3611949d820e2dc1d7c3a4543bc7fb06ea70fc7c6984d797",
    ),
}


def git(root, *args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", root, *args])


def checked(raw, digest, name):
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Wrong digest for {name}")
    return raw


def current_sources(source, witness):
    """Bind the source-dependent evidence to the actual checkout used by the audit."""
    current = {}
    for path, digest in CURRENT_INPUTS.items():
        current[path] = checked((source / path).read_bytes(), digest, path)
    lines = io.StringIO(current[MEMBERSHIP].decode())
    header = lines.readline().split()
    table = csv.DictReader(lines, delimiter="\t")
    keys = [row["mim_identifier"] for row in table]
    unique = sorted(set(keys))
    encoded = json.dumps(unique, ensure_ascii=False, separators=(",", ":")).encode()
    expected = {
        "source": MEMBERSHIP,
        "source_sha256": CURRENT_INPUTS[MEMBERSHIP],
        "column": "mim_identifier",
        "scanned_data_rows": len(keys),
        "distinct_material_keys": len(unique),
        "sorted_material_keys_sha256": hashlib.sha256(encoded).hexdigest(),
    }
    if (
        any(witness.get(k) != v for k, v in expected.items())
        or f"culturemech_rev={witness.get('declared_culturemech_revision')}" not in header
    ):
        raise ValueError("Selected membership table disagrees with the Rhea key witness")


def run(args):
    source = args.source.resolve(strict=True)
    head = git(source, "rev-parse", "HEAD").decode().strip()
    git(
        source,
        "diff",
        "--quiet",
        head,
        "--",
        LEDGER,
        *CURRENT_INPUTS,
        "data/ingredients",
        "data/curated/mapped_ingredients.yaml",
        "scripts/audit_occurrence_stats.py",
        "src/mediaingredientmech",
    )
    ledger = checked((source / LEDGER).read_bytes(), LEDGER_SHA, LEDGER)
    rows = list(csv.DictReader(io.StringIO(ledger.decode()), delimiter="\t"))
    expected = {r["subject_id"]: r["owner_record_sha256"] for r in rows}
    if len(expected) != len(rows) or len(rows) != 6606:
        raise ValueError("Expected one corrected assertion for each new owner")

    sys.dont_write_bytecode = True
    sys.path[:0] = [str(source / "src"), str(source / "scripts")]
    from audit_occurrence_stats import find_issues, record_address

    from mediaingredientmech.occurrence_coverage import (
        default_coverage,
        load_coverage,
        occurrence_view,
    )

    declarations, revisions, dates = {}, {}, []
    for group, (name, digest) in PARTS.items():
        rev = getattr(args, group)
        if not re.fullmatch("[0-9a-f]{40}", rev):
            raise ValueError("Each proposal requires a full commit SHA")
        raw = checked(git(source, "show", f"{rev}:mappings/{name}"), digest, name)
        doc = yaml.load(raw, Loader=yaml.CSafeLoader)
        dates.append(doc["created_at"])
        for item in doc["declarations"]:
            key = item["mim_id"]
            if key in declarations or item["owner_sha256"] != expected.get(key):
                raise ValueError(f"Duplicate or unreviewed owner: {key}")
            declarations[key] = item
            revisions[key] = rev
    if declarations.keys() != expected.keys():
        raise ValueError("The proposals do not cover the complete corrected-assertion roster")

    witness = checked(
        git(source, "show", f"{args.rhea}:{KEY_WITNESS}"), KEY_WITNESS_SHA, KEY_WITNESS
    )
    current_sources(source, json.loads(witness))
    selected = [args.only] if args.only else sorted(declarations)
    args.output.mkdir(parents=True, exist_ok=False)
    paths: dict[PurePosixPath, str] = {}
    verified: set[str] = set()
    for key in selected:
        for ev in declarations[key]["evidence"]:
            path = PurePosixPath(ev["path"])
            if path.is_absolute() or ".." in path.parts or str(path) != ev["path"]:
                raise ValueError("Expected a relative evidence path")
            digest = ev["sha256"]
            if paths.setdefault(path, digest) != digest:
                raise ValueError(f"Evidence collision at {path}")
            ref = f"{revisions[key]}:mappings/{path}"
            if ref not in verified:
                raw = checked(git(source, "show", ref), digest, ref)
                target = args.output / path
                if not target.exists():
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(raw)
                verified.add(ref)

    # Preserve the latest original declaration date as the compound document date.
    document = {
        "contract": "mim-occurrence-coverage-v1",
        "created_at": max(dates),
        "declarations": [declarations[k] for k in selected],
    }
    out = args.output / "occurrence_coverage.yaml"
    out.write_text(
        yaml.dump(document, Dumper=yaml.CSafeDumper, sort_keys=False, allow_unicode=True)
    )
    coverage = load_coverage(out, source / "data/ingredients")
    aggregate = source / "data/curated/mapped_ingredients.yaml"
    records = yaml.load(aggregate.read_bytes(), Loader=yaml.CSafeLoader)["ingredients"]
    baseline = find_issues(records, default_coverage(source))
    observed = find_issues(records, coverage)
    by_id = {r["mim_id"]: r for r in records}
    addresses = set()
    for key in selected:
        record = by_id[key]
        view = occurrence_view(record, coverage=coverage)
        if (
            view["occurrence_statistics_state"],
            view["media_count"],
            view["total_occurrences"],
        ) != ("UNKNOWN", None, None) or coverage.declarations[key].get("observations"):
            raise ValueError(f"Unexpected usage claim for {key}")
        addresses.add(record_address(record))
    before = len(baseline["missing"])
    baseline["missing"] = [a for a in baseline["missing"] if a not in addresses]
    if baseline != observed or before - len(observed["missing"]) != len(selected):
        raise ValueError("The native audit changed outside the declared owners")
    missing = set(observed["missing"])
    remaining = sorted(r["mim_id"] for r in records if record_address(r) in missing)
    if len(remaining) != len(observed["missing"]) or len(set(remaining)) != len(remaining):
        raise ValueError("A missing address does not identify one aggregate owner")
    result = {
        "audited_revision": head,
        "audited_input_sha256": CURRENT_INPUTS,
        "parts": {g: getattr(args, g) for g in PARTS},
        "selected_owners": len(selected),
        "companion_sha256": coverage.sha256,
        "mapped_collection_records": len(records),
        "missing_before": before,
        "missing_after": len(remaining),
        "remaining_ids_sha256": hashlib.sha256(("\n".join(remaining) + "\n").encode()).hexdigest(),
        "owner_numeric_observations": 0,
        "remaining_audit_categories": {k: len(v) for k, v in observed.items()},
    }
    (args.output / "readback.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        type=Path,
        required=True,
        help="MIM checkout to audit with the three exact proposal commits available",
    )
    for group in PARTS:
        parser.add_argument("--" + group.replace("_", "-"), required=True)
    parser.add_argument("--only", help="Select one permanent ID for a same-path canary")
    parser.add_argument("--output", type=Path, required=True, help="Fresh output directory")
    run(parser.parse_args())
