"""Join #1946 material keys to the actual paired release partitions, 2026-12-09.

Inputs: frozen 131-key ledger/cohort and original paired archives. Outputs:
aggregate counts and material-only assertion locators. One real key precedes
the cohort. This audit creates no admission, mapping or scientific decision.
"""

import argparse
import csv
import hashlib
import io
import json
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256

ROOT = Path(__file__).resolve().parents[2]
LEDGER = "f0b867c70528c9d4c8fb65e0b5ca822e2046a4d20c7c8c2ce25fa5b20798b9f3"
COHORT = "bf515ff8ba64791723f6683b4eed5798682f29a21527d1a9f3bcd36690203c78"
SSSOM = "1e5357160774064ae652e6494dbc20cc3906a70117019b8be526053847c16ea9"
OWNERS = "a34f256f107a92147cbc081a5dcd2239b514b66be5e8f3541f39aefd1459144c"


def require(value, message):
    if not value:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pinned(path, digest):
    raw = path.read_bytes()
    require(sha(raw) == digest, f"Different input {path.name}")
    return raw


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"), newline=""), delimiter="\t"))


def archive(path, digest):
    raw = pinned(path, digest)
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as bundle:
        names = bundle.getnames()
        require(len(names) == len(set(names)), "Duplicate archive member")
        contents = {
            member.name: bundle.extractfile(member).read() for member in bundle if member.isfile()
        }
    manifest = json.loads(contents["manifest.json"])
    for name, expected in manifest["files"].items():
        require(sha(contents[name]) == expected, f"Changed physical archive member {name}")
    return contents, manifest


def store(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        require(path.read_bytes() == raw, "Refusing to change an existing audit")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    require(path.read_bytes() == raw, "Persisted receipt differs")


def table(path, values):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(values[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(values)
    store(path, output.getvalue().encode())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--paired", type=Path, required=True)
    parser.add_argument("--mode", choices=("canary", "cohort"), required=True)
    args = parser.parse_args()
    source = ROOT / "reports/bacdive_typed_inventory_131"
    proposal = rows(pinned(source / "material-counts.tsv", LEDGER))
    cohort = json.loads(pinned(source / "cohort.json", COHORT))
    observed = {row["source_key"]: row for row in cohort["materials"]}
    require(
        len(proposal) == len(observed) == len({row["source_key"] for row in proposal}) == 131,
        "Incomplete source-key selection",
    )
    require(
        len({row["literal_material"] for row in proposal}) == 131, "Overlapping literal selections"
    )
    for row in proposal:
        item = observed[row["source_key"]]
        require(
            all(
                item[key] == row[key]
                for key in ("literal_material", "native_chemical_id", "proposed_mim_owner")
            )
            and item["counts"]["label_and_id"] == int(row["label_and_id"]),
            "Original #1946 count differs",
        )
    require(
        sum(int(row["label_and_id"]) for row in proposal) == 75440
        and len({row["proposed_mim_owner"] for row in proposal}) == 130,
        "Different #1946 denominator",
    )
    mapping, manifest = archive(args.paired / "mim-reviewed-sssom.tar.gz", SSSOM)
    companion, owner_manifest = archive(args.paired / "mim-registered-owner-kgx.tar.gz", OWNERS)
    require(
        companion["mim-reviewed-sssom.tar.gz"]
        == (args.paired / "mim-reviewed-sssom.tar.gz").read_bytes(),
        "Companion embeds another mapping package",
    )
    require(
        owner_manifest["sssom_package_sha256"] == SSSOM
        and owner_manifest["sssom_review_sha256"] == manifest["review_sha256"]
        and owner_manifest["source_sssom_counts"] == manifest["counts"],
        "Unpaired release manifests",
    )
    decisions = rows(mapping["mapping-dispositions.tsv"])
    require(
        [int(row["source_position"]) for row in decisions] == list(range(1, 9621)),
        "Incomplete ordered decision ledger",
    )
    require(
        Counter(row["disposition"] for row in decisions) == {"SUPPORTED": 8312, "WITHHOLD": 1308},
        "Different release partitions",
    )
    physical = {}
    for disposition, name in (
        ("SUPPORTED", "ingredient_mappings.sssom.tsv"),
        ("WITHHOLD", "withheld_mappings.sssom.tsv"),
    ):
        _, fields, partition = read_sssom(Path(name), content=mapping[name])
        require(len(fields) == 13, "Unexpected full-row field contract")
        require(
            Counter(row_sha256(row) for row in partition)
            == Counter(row["row_sha256"] for row in decisions if row["disposition"] == disposition),
            "Physical full-row partition differs from the decision ledger",
        )
        for row in partition:
            physical[row_sha256(row)] = row
    registry_rows = rows(companion["registered-identities.tsv"])
    registry = {row["mim_id"]: row for row in registry_rows}
    require(len(registry) == len(registry_rows) == 9980, "Incomplete paired owner registry")
    by_owner = defaultdict(list)
    for decision in decisions:
        original = physical[decision["row_sha256"]]
        require(
            all(
                original[key] == decision[key]
                for key in ("subject_id", "predicate_id", "object_id")
            ),
            "Row identity does not match its ledger locator",
        )
        owner = registry[decision["subject_id"]]
        require(
            owner["source_record"] == decision["owner_record"]
            and owner["owner_sha256"] == decision["owner_record_sha256"],
            "Decision owner differs from companion",
        )
        by_owner[decision["subject_id"]].append(decision)
    for owner_id, registered in registry.items():
        counts = Counter(row["disposition"] for row in by_owner[owner_id])
        require(
            counts["SUPPORTED"] == int(registered["supported_sssom_rows"])
            and counts["WITHHOLD"] == int(registered["withheld_sssom_rows"]),
            "Physical assertion counts differ from the paired owner registry",
        )
    held = {row["source_position"]: row for row in decisions if row["disposition"] == "WITHHOLD"}
    # Keep a genuine fixed source key; a valid result may have zero held rows.
    canary_key = "bacdive.material-label:%28-%29-quinic%20acid"
    require(any(row["source_key"] == canary_key for row in proposal), "Original canary key missing")
    pins = {
        "proposal_ledger": LEDGER,
        "original_count_receipt": COHORT,
        "mapping_package": SSSOM,
        "owner_package": OWNERS,
        "mapping_members": manifest["files"],
        "registered_identities": owner_manifest["files"]["registered-identities.tsv"],
    }
    output = ROOT / "reports/bacdive_withheld_overlap_20261209"
    if args.mode == "cohort":
        prior = json.loads((output / "canary.json").read_bytes())
        require(
            prior["input_sha256"] == pins
            and prior["selected_source_keys"] == [canary_key]
            and prior["source_keys"] == 1,
            "Same-path physical canary required",
        )
    selected = (
        proposal
        if args.mode == "cohort"
        else [row for row in proposal if row["source_key"] == canary_key]
    )
    joined = []
    other_positions, competing_positions = set(), set()
    for row in selected:
        owner_id, target = row["proposed_mim_owner"], row["native_chemical_id"]
        owner = registry[owner_id]
        require(
            owner["registry_status"] == "active" and owner["ingredient_node"] == "true",
            "Inactive candidate owner",
        )
        owner_rows = by_owner[owner_id]
        exact = [
            item
            for item in owner_rows
            if item["disposition"] == "SUPPORTED"
            and item["object_id"] == target
            and item["predicate_id"] == "skos:exactMatch"
        ]
        competing = [
            item
            for item in owner_rows
            if item["disposition"] == "WITHHOLD" and item["object_id"] == target
        ]
        other = [
            item
            for item in owner_rows
            if item["disposition"] == "WITHHOLD" and item["object_id"] != target
        ]
        competing_positions.update(item["source_position"] for item in competing)
        other_positions.update(item["source_position"] for item in other)
        joined.append(
            {
                "source_key": row["source_key"],
                "proposed_mim_owner": owner_id,
                "native_chemical_id": target,
                "typed_field_occurrences": int(row["label_and_id"]),
                "owner_sha256": owner["owner_sha256"],
                "supported_exact_positions": "|".join(item["source_position"] for item in exact),
                "same_target_held_positions": "|".join(
                    item["source_position"] for item in competing
                ),
                "other_target_held_positions": "|".join(item["source_position"] for item in other),
            }
        )
    table(output / (args.mode + "-keys.tsv"), joined)
    affected = [row for row in joined if row["other_target_held_positions"]]
    conflicts = [row for row in joined if row["same_target_held_positions"]]
    overlap = sorted(other_positions | competing_positions, key=int)
    assertion_rows = [
        {
            key: held[position][key]
            for key in (
                "source_position",
                "row_sha256",
                "subject_id",
                "predicate_id",
                "object_id",
                "owner_record_sha256",
            )
        }
        for position in overlap
    ]
    if assertion_rows:
        table(output / (args.mode + "-held-assertions.tsv"), assertion_rows)
    receipt = {
        "mode": args.mode,
        "input_sha256": pins,
        "full_release_source_rows": len(decisions),
        "full_withheld_rows": len(held),
        "full_supported_rows": 8312,
        "selected_source_keys": [row["source_key"] for row in selected],
        "source_keys": len(selected),
        "candidate_owners": len({row["proposed_mim_owner"] for row in joined}),
        "typed_field_occurrences": sum(row["typed_field_occurrences"] for row in joined),
        "keys_with_other_target_holds": len(affected),
        "owners_with_other_target_holds": len({row["proposed_mim_owner"] for row in affected}),
        "positions_for_keys_with_other_target_holds": sum(
            row["typed_field_occurrences"] for row in affected
        ),
        "distinct_other_target_held_rows": len(other_positions),
        "keys_with_competing_same_owner_target_holds": len(conflicts),
        "owners_with_competing_same_owner_target_holds": len(
            {row["proposed_mim_owner"] for row in conflicts}
        ),
        "positions_for_keys_with_competing_same_owner_target_holds": sum(
            row["typed_field_occurrences"] for row in conflicts
        ),
        "distinct_competing_same_owner_target_held_rows": len(competing_positions),
        "keys_with_supported_exact_native_target": sum(
            bool(row["supported_exact_positions"]) for row in joined
        ),
        "distinct_overlapping_held_rows": len(overlap),
        "assertion_fields_verified": 13,
        "physical_partition_rows_verified": len(decisions),
        "new_source_bindings": 0,
        "new_release_decisions": 0,
        "scope": "Mapping-assertion overlap only; original BacDive material counts are retained, not recounted from biological fields.",
        "limits": [
            "Other-target holds do not become holds on a different exact target.",
            "A supported exact mapping alone does not admit an original source occurrence.",
            "Owners and withheld rows are deduplicated separately from original source keys and typed fields.",
        ],
    }
    store(
        output / (args.mode + ".json"),
        (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(),
    )
    print(
        json.dumps(
            {
                key: value
                for key, value in receipt.items()
                if key not in {"input_sha256", "selected_source_keys"}
            },
            indent=2,
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
