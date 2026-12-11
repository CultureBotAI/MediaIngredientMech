"""Prepare an unselected Rhea material-usage declaration for #2066 (2026-12-11).

Read the pinned KG-Microbe material vocabulary and the candidate's reviewed material
identities. Write chemical-identity and membership-key evidence, a proposed
companion and the ordinary validator/audit readback to a fresh output directory.
"""

import argparse
import csv
import io
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts/adhoc")]

import review_successor_new_rows as native  # noqa: E402
from audit_occurrence_stats import find_issues, record_address  # noqa: E402

from mediaingredientmech.occurrence_coverage import (  # noqa: E402
    content_sha256,
    load_coverage,
    occurrence_view,
)

LEDGER = "reports/successor_sssom_20261208/corrected_new_rows.tsv"
PROOFS = "reports/reviewed_rhea_classes_20261208/full-review/positive-proofs.jsonl"
TABLE = "mappings/culturemech_recipe_membership.tsv"
REGISTRY = "data/ids/mim_id_registry.tsv"
AGGREGATE = "data/curated/mapped_ingredients.yaml"
OTHER = "other.tsv"
PINS = {
    OTHER: "30cc4aba1a99e3ca4f0cefcf554643271053afef9c6ddfc7b9da4e689693681e",
    LEDGER: "ed6ce4b32520f7b76068a9a58fc780dc29ab24c183c9f740e4776d0a606398ef",
    native.FIRST: "5fee79550f9de5539e8608fff8b7023535f517273ca5831513226258f53ab8be",
    native.MOLECULES: "90ba1ce48d88a4d005ddcadb8000438ba999b1ea80f4eb1b0270d4beb739012b",
    native.MOLECULE_READBACK: "7944bfc8230a841670c02ea0716b3a906158c07c155025ad72235a2a8edbbcd7",
    native.CLASSES: "fd01ad2a5c71fcbda326a4f0c3757df73424e4dfb5e4788debb92c2d5fc2bff6",
    PROOFS: "65e28241e8f3ff08e3e83668b542d9595f5d0dd9e132a696083fb5c401e6efc5",
    TABLE: "e17d1fe0e4b82e026cdbb08e193e0a425b312f1cfafe1e86e1655111def3308d",
    REGISTRY: "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7",
    AGGREGATE: "8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863",
}
GROUPS = {native.FIRST: "structure", native.MOLECULES: "declared-molecule", native.CLASSES: "class"}
TIMESTAMP = "2026-12-11T15:50:03Z"
PROPOSAL = "occurrence_coverage.proposed-rhea-2066.yaml"


def capture(path, expected):
    raw = path.read_bytes()
    native.require(native.digest(raw) == expected, f"Physical input changed: {path}")
    return raw


def fingerprint(value):
    return native.digest(native.compact(value).encode())


def emit_json(path, obj):
    raw = (json.dumps(obj, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
    return native.digest(raw)


class ChemicalEvidence(native.Evidence):
    """Use the existing reviewed identity check with the three pinned Rhea inputs."""

    def __init__(self, source):
        self.first = native.indexed(native.rows(source[native.FIRST]), "source_id")
        self.classes = native.indexed(native.rows(source[native.CLASSES]), "source_id")
        self.molecules = native.indexed(json.loads(source[native.MOLECULES])["cases"], "source_id")
        self.molecular_readback = json.loads(source[native.MOLECULE_READBACK])["owners"]
        self.class_proofs = native.indexed(
            [json.loads(line) for line in source[PROOFS].splitlines()], "source_id"
        )


def lookup(inputs):
    role_rows = defaultdict(list)
    for row in native.rows(inputs[OTHER]):
        if row["producer"] == "Rhea" and row["role"] == "reaction_input":
            role_rows[row["source_id"]].append(
                (row["role"], row["source_id"], row["label"], row["target_id"])
            )
    stream = io.StringIO(inputs[TABLE].decode())
    native.require("culturemech_rev=13c710defa " in stream.readline(), "Wrong membership revision")
    reader = csv.DictReader(stream, delimiter="\t")
    native.require(
        reader.fieldnames == ["mim_identifier", "recipe_id", "occurrences"], "Wrong table"
    )
    keys = Counter(row["mim_identifier"] for row in reader)
    return role_rows, keys


def chemical_binding(row, record, proofs, role_rows):
    owner, target = row["subject_id"], row["object_id"]
    chemical = record["ontology_mapping"]
    (event,) = [
        item for item in record["curation_history"] if item.get("inventory_category_evidence")
    ]
    role = event["inventory_category_evidence"]
    native.require(
        record["mim_id"] == owner
        and record["identifier"] == chemical["ontology_id"] == target
        and record["mapping_status"] == "MAPPED"
        and chemical["mapping_quality"] == "EXACT_MATCH"
        and row["predicate_id"] == "skos:exactMatch"
        and row["disposition"] == "SUPPORTED"
        and role["source"] == "Rhea"
        and target in role_rows
        and fingerprint(sorted(role_rows[target])) == role["source_evidence_sha256"],
        f"Chemical identity/source join differs for {owner}",
    )
    good, ref, proof, _ = proofs.identity(record, row["owner_record_sha256"], chemical, event)
    native.require(
        good and row["evidence"] == f"{ref}#{target};{proof}", f"Review differs for {owner}"
    )
    if ref == native.CLASSES:
        native.require(
            fingerprint(proofs.class_proofs[target]["proof"]) == proof, f"Class proof: {owner}"
        )
    return ref


def declare(owner, record, row, group, artifacts, rows_scanned):
    identity, membership = artifacts[group], artifacts["membership"]
    evidence = [
        {"path": path, "sha256": sha, "description": description}
        for (path, sha), description in [
            (identity, "Pinned Rhea material identity sources and reviewed assertion ledger."),
            (membership, "Pinned CultureMech material-key scan."),
        ]
    ]
    target = row["object_id"]
    sources = [
        (
            "Rhea material identity",
            PINS[group],
            1,
            f"{target} under its reviewed chemical scope, one selected material.",
        ),
        (
            "CultureMech material-key scan",
            PINS[TABLE],
            rows_scanned,
            f"Checked {owner} and {target} in mim_identifier.",
        ),
    ]
    return {
        "mim_id": owner,
        "owner_sha256": row["owner_record_sha256"],
        "owner_content_sha256": content_sha256(record),
        "state": "UNKNOWN",
        "reason_code": "INCOMPLETE_SOURCE_COVERAGE",
        "reason": "Rhea identifies the chemical material. The retained membership table has no row under either current key. Complete media usage is unknown.",
        "evidence": evidence,
        "source_coverage": [
            {
                "source": name,
                "revision": rev,
                "evidence_path": ev["path"],
                "source_sha256": ev["sha256"],
                "scanned_at": TIMESTAMP,
                "row_count": count,
                "scope": scope,
            }
            for ev, (name, rev, count, scope) in zip(evidence, sources, strict=True)
        ],
        "observations": [],
    }


def make_evidence(output, groups, keys):
    refs = {}
    supplements = {
        native.FIRST: [],
        native.MOLECULES: [native.MOLECULE_READBACK],
        native.CLASSES: [PROOFS],
    }
    for group in sorted(groups):
        path = f"occurrence-evidence/rhea-2066/{GROUPS[group]}.json"
        refs[group] = (
            path,
            emit_json(
                output / path,
                {
                    "inputs_sha256": {
                        name: PINS[name] for name in [OTHER, LEDGER, group, *supplements[group]]
                    },
                    "source_fields": ["producer", "role", "source_id", "label", "target_id"],
                    "assertion_keys": [
                        "subject_id",
                        "object_id",
                        "owner_record",
                        "owner_record_sha256",
                        "evidence",
                    ],
                    "scope": "One material per selected reviewed identity. The source projection supplies chemical identities and roles. It has no media identifier or complete usage measurement.",
                },
            ),
        )
    path = "occurrence-evidence/rhea-2066/membership-keys.json"
    refs["membership"] = (
        path,
        emit_json(
            output / path,
            {
                "source": TABLE,
                "source_sha256": PINS[TABLE],
                "declared_culturemech_revision": "13c710defa",
                "column": "mim_identifier",
                "scanned_data_rows": keys.total(),
                "distinct_material_keys": len(keys),
                "sorted_material_keys_sha256": fingerprint(sorted(keys)),
                "scope": "Exact current permanent ID and individual record identifier in this fixed table. An absent key does not establish zero or completeness.",
            },
        ),
    )
    return refs


def prepare(materials, output, only):
    inputs = {
        name: capture(materials if name == OTHER else ROOT / name, sha)
        for name, sha in PINS.items()
    }
    proofs = ChemicalEvidence(inputs)
    roles, keys = lookup(inputs)
    registry = native.indexed(native.rows(inputs[REGISTRY]), "mim_id")
    rows = native.rows(inputs[LEDGER])
    selection = {r["subject_id"]: r for r in rows if r["evidence"].partition("#")[0] in GROUPS}
    native.require(
        len(selection) == 6532
        and len({r["object_id"] for r in selection.values()}) == len(selection),
        "Changed Rhea roster",
    )
    selected = [only] if only else sorted(selection)
    output.mkdir(parents=True, exist_ok=False)
    groups = {selection[owner]["evidence"].partition("#")[0] for owner in selected}
    artifacts = make_evidence(output, groups, keys)
    declarations = []
    counts = Counter()
    for owner in selected:
        row = selection[owner]
        raw = capture(ROOT / row["owner_record"], row["owner_record_sha256"])
        record = yaml.load(raw, Loader=yaml.CSafeLoader)
        group = chemical_binding(row, record, proofs, roles)
        native.require(
            registry[owner]["status"] == "active" and not registry[owner]["replaced_by"],
            f"Inactive {owner}",
        )
        native.require("occurrence_statistics" not in record, f"Current usage exists: {owner}")
        native.require(
            owner not in keys and record["identifier"] not in keys,
            f"Membership needs review: {owner}",
        )
        declarations.append(declare(owner, record, row, group, artifacts, keys.total()))
        counts[GROUPS[group]] += 1
    raw = yaml.dump(
        {
            "contract": "mim-occurrence-coverage-v1",
            "created_at": TIMESTAMP,
            "declarations": declarations,
        },
        Dumper=yaml.CSafeDumper,
        sort_keys=False,
        allow_unicode=True,
    ).encode()
    path = output / PROPOSAL
    with path.open("xb") as stream:
        stream.write(raw)
    coverage = load_coverage(path, ROOT / "data/ingredients")
    records = yaml.load(inputs[AGGREGATE], Loader=yaml.CSafeLoader)["ingredients"]
    by_id = native.indexed(records, "mim_id")
    baseline = find_issues(records)
    missing = Counter(baseline["missing"])
    expected = set()
    for owner in selected:
        record = by_id[owner]
        view = occurrence_view(record, coverage=coverage)
        native.require(
            view["occurrence_statistics_state"] == "UNKNOWN"
            and view["media_count"] is None
            and view["total_occurrences"] is None,
            f"Unexpected native counts: {owner}",
        )
        address = record_address(record)
        native.require(
            missing[address] == 1 and address not in expected, f"Missing-address binding: {owner}"
        )
        expected.add(address)
    revised = find_issues(records, coverage)
    before = len(baseline["missing"])
    baseline["missing"] = [a for a in baseline["missing"] if a not in expected]
    native.require(baseline == revised, "Unexpected changes elsewhere in the native audit")
    emit_json(
        output / "native-readback.json",
        {
            "candidate": "55f29309edbf171d7c8c47bb3bb63c5689473a36",
            "only": only,
            "proposal_sha256": coverage.sha256,
            "declarations": len(coverage.declarations),
            "cohorts": counts,
            "mapped_rows": len(records),
            "missing_before": before,
            "missing_after": len(revised["missing"]),
            "checked_null_count_pairs": len(expected),
            "observations": 0,
            "selected_for_release": False,
            "selected_owner_ids_sha256": fingerprint(
                sorted(expected_owner for expected_owner in selected)
            ),
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--materials", required=True, type=Path, help="Original KG-Microbe material-only other.tsv"
    )
    parser.add_argument("--output", required=True, type=Path, help="New directory")
    parser.add_argument("--only", help="One permanent MIM owner for the same-path canary")
    args = parser.parse_args()
    prepare(args.materials, args.output, args.only)
