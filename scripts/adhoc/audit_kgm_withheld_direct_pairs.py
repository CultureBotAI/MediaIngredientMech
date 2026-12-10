"""Compare MIM release holds with the two actual KG-Microbe mapping products.

Inputs are the unpacked b477 release, an immutable candidate, and its historical
quarantine. Outputs are direct-pair, direction and predicate counts. This
read-only acceptance check is for MIM #1999 and KG-Microbe #1985, 2026-12-10.
"""

import argparse
import csv
import gzip
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

PERMANENT_ID = re.compile(
    r"(?:MIM:|MIM\.ingredient:|https://culturebotai\.github\.io/MediaIngredientMech/ingredient/MIM_)([0-9]{7})\Z"
)

PINNED_INPUTS = {
    "subject-id-migration.tsv": (
        233092,
        "176456535a350e72617d5223ce05d6f3338a19844f5269d49d364cc696b90ca9",
    ),
    "withheld_mappings.sssom.tsv": (
        848405,
        "7e10084d3bc7bf6df85afe34da7a89a9de778ccfaa0d2fb723765064ef99154e",
    ),
    "candidate.sssom.tsv.gz": (
        13514661,
        "da54d6dbc483f42594567f9d52e7a705ed8a87ca824e763bb03222709c24e8e7",
    ),
    "quarantine.sssom.tsv.gz": (
        859292,
        "48660b1b065283edd65ef32e930ca038154bf5090a81cb8ecbf4588457d95c0f",
    ),
}


def rows(path):
    size, sha256 = PINNED_INPUTS[path.name]
    with path.open("rb") as source:
        raw = source.read(size + 1)
    if len(raw) != size or hashlib.sha256(raw).hexdigest() != sha256:
        raise ValueError(f"Unexpected release input: {path.name}")
    with io.BytesIO(raw) as captured:
        binary = gzip.GzipFile(fileobj=captured, mode="rb") if path.suffix == ".gz" else captured
        with io.TextIOWrapper(binary, encoding="utf-8", newline="") as stream:
            yield from csv.DictReader(
                (line for line in stream if not line.startswith("#")), delimiter="\t"
            )


def permanent_id(identifier, migrations):
    if identifier in migrations:
        return migrations[identifier]
    match = PERMANENT_ID.fullmatch(identifier)
    return "MIM:" + match.group(1) if match else identifier


def compare(path, holds, migrations):
    pairs = {(s, o) for s, _, o in holds}
    counts = Counter()
    same_direction = set()
    reverse_direction = set()
    exact = set()
    predicates = Counter()
    reasons = Counter()
    for row in rows(path):
        raw_sub, pred, raw_obj = row["subject_id"], row["predicate_id"], row["object_id"]
        counts["product_rows"] += 1
        if (raw_sub, pred, raw_obj) in holds:
            counts["literal_triple_rows"] += 1
        subject = permanent_id(raw_sub, migrations)
        obj = permanent_id(raw_obj, migrations)
        if (subject, obj) in pairs:
            counts["same_direction_rows"] += 1
            same_direction.add((subject, obj))
            predicates[pred] += 1
            if "quarantine_reason" in row:
                reasons[row["quarantine_reason"]] += 1
        if (obj, subject) in pairs:
            counts["reverse_direction_rows"] += 1
            reverse_direction.add((obj, subject))
        if (subject, pred, obj) in holds:
            counts["normalized_triple_rows"] += 1
            exact.add((subject, pred, obj))
    return {
        **{
            key: counts[key]
            for key in (
                "product_rows",
                "literal_triple_rows",
                "same_direction_rows",
                "reverse_direction_rows",
                "normalized_triple_rows",
            )
        },
        "distinct_same_direction_pairs": len(same_direction),
        "distinct_reverse_direction_pairs": len(reverse_direction),
        "distinct_normalized_triples": len(exact),
        "matched_owners": len({s for s, _ in same_direction | reverse_direction}),
        "matched_predicates": dict(predicates),
        "quarantine_reasons": dict(reasons),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("package", "products"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--owner", help="Select one held MIM owner as a real-input canary")
    args = parser.parse_args()
    migration_path = args.package / "subject-id-migration.tsv"
    held_path = args.package / "withheld_mappings.sssom.tsv"
    products = {key: args.products / (key + ".sssom.tsv.gz") for key in ("candidate", "quarantine")}
    migrations = {r["old_subject_id"]: r["new_subject_id"] for r in rows(migration_path)}
    holds = {(r["subject_id"], r["predicate_id"], r["object_id"]) for r in rows(held_path)}
    if len(migrations) != 2956 or len(holds) != 1308:
        raise ValueError("Unexpected release inventory")
    if args.owner:
        holds = {triple for triple in holds if triple[0] == args.owner}
        if not holds:
            raise ValueError("Requested owner has no held claim")
    results = {key: compare(path, holds, migrations) for key, path in products.items()}
    print(
        json.dumps(
            {
                "schema_version": 1,
                "mim_source_commit": "b477a726ad5a190290484da543be465c08a75387",
                "kg_microbe_source_commit": "a91475679b95cfaf73927b28279b761a078320b8",
                "observed_script_file_sha256": hashlib.sha256(
                    Path(__file__).read_bytes()
                ).hexdigest(),
                "inputs": {
                    name: {"bytes": size, "sha256": sha}
                    for name, (size, sha) in PINNED_INPUTS.items()
                },
                "comparison_scope": (
                    "Direct pairs in both directions. Compare exact legacy CURIE migrations "
                    "and permanent ID spellings. Preserve external CURIE spelling."
                ),
                "held_triples": len(holds),
                "distinct_directed_pairs": len({(s, o) for s, _, o in holds}),
                "held_owners": len({s for s, _, _ in holds}),
                "selected_owner": args.owner,
                "products": results,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
