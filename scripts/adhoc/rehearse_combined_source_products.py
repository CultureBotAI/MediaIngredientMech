"""Read the reviewed M5 inputs and compare the combined source products (2026-12-09).

Produce a bounded CultureMech canary input or compare the full unified and membership
outputs from the ordinary commands. All reference files stay untouched.
"""

import argparse
import csv
import hashlib
import json
import subprocess
from pathlib import Path

CULTUREMECH = "13c710defa9eddf17dab531f40b915e449f68663"
OCCURRENCES = "e04bc9c22ee753e8456cd6aa7a972b7e6d3c2f114427c87aad44c09e38be236a"
UNIFIED = "UNIFIED_INGREDIENT_MAPPING.tsv"
MEMBERSHIP = "culturemech_recipe_membership.tsv"
UNKNOWN = "culturemech_membership_unknown_ids.tsv"
PINS = {
    UNIFIED: "d09b801e0765db54c67246caeadab620ed2c4df92ef8d2decb9de095b2ac8857",
    MEMBERSHIP: "e17d1fe0e4b82e026cdbb08e193e0a425b312f1cfafe1e86e1655111def3308d",
    UNKNOWN: "b1f716a3b8bd81b143dd6c0674cc32b2b733bddca68857f4d50df2d8ace77c86",
}


def require(value, message):
    if not value:
        raise ValueError(message)


def checksum(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def prepare_canary(args):
    source = args.inputs / "ingredient_occurrences.tsv"
    policy = json.loads((args.mim / "mappings/unified_source_owner_decisions.json").read_bytes())
    groups = {d["source_label"]: d["source_rows"] for d in policy["decisions"]}
    coordinates = {label: [] for label in groups}
    with source.open(encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            if row["preferred_term"] in groups:
                coordinates[row["preferred_term"]].append(row["source_path"])
    require({key: len(value) for key, value in coordinates.items()} == groups, "Incomplete canary")
    paths = sorted({p for values in coordinates.values() for p in values})
    require(not args.canary.exists(), "Canary output already exists")
    for rel in paths:
        name = Path("data/normalized_yaml") / rel
        raw = subprocess.check_output(
            ["git", "-C", args.culturemech, "show", f"{CULTUREMECH}:{name}"]
        )
        dest = args.canary / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
    return {
        "original_records": len(paths),
        "reviewed_groups": len(groups),
        "source_positions": sum(groups.values()),
    }


def compare(args):
    products = {}
    for name, path in {
        UNIFIED: args.mim / UNIFIED,
        MEMBERSHIP: args.mim / "mappings" / MEMBERSHIP,
        UNKNOWN: args.mim / "reports" / UNKNOWN,
    }.items():
        original = args.inputs / name
        require(checksum(original) == PINS[name], f"Different M5 reference for {name}")
        with (
            original.open(encoding="utf-8", newline="") as prior,
            path.open(encoding="utf-8", newline="") as generated,
        ):
            if name in {MEMBERSHIP, UNKNOWN}:
                source_header = prior.readline()
                require(
                    source_header.startswith("# ") and generated.readline() == source_header,
                    f"Source provenance differs for {name}",
                )
            expected = csv.reader(prior, delimiter="\t", strict=True)
            actual = csv.reader(generated, delimiter="\t", strict=True)
            require(next(expected) == next(actual), f"Header differs for {name}")
            count = 0
            for count, (a, b) in enumerate(zip(expected, actual, strict=True), 1):
                require(a == b, f"Different {name} data row {count}")
        products[name] = {
            "rows": count,
            "reference_sha256": PINS[name],
            "actual_sha256": checksum(path),
        }
        require(products[name]["actual_sha256"] == PINS[name], f"Physical bytes differ for {name}")
        require(
            count == {UNIFIED: 4170, MEMBERSHIP: 201486, UNKNOWN: 56}[name],
            f"Different {name} count",
        )
    return {
        "culturemech_revision": CULTUREMECH,
        "occurrences_sha256": OCCURRENCES,
        "products": products,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("mim", "inputs", "culturemech"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument(
        "--canary", type=Path, help="Prepare the real source subset for the ordinary comparison"
    )
    args = p.parse_args()
    revision = subprocess.check_output(
        ["git", "-C", args.culturemech, "rev-parse", "HEAD"], text=True
    ).strip()
    require(revision == CULTUREMECH, "Different CultureMech revision")
    require(
        checksum(args.inputs / "ingredient_occurrences.tsv") == OCCURRENCES,
        "Different M5 occurrences",
    )
    print(
        json.dumps(prepare_canary(args) if args.canary else compare(args), sort_keys=True, indent=2)
    )
