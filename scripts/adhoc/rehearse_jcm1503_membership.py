"""Rehearse MIM #2020 against a qualified CultureMech producer stream (2026-12-11).

Inputs are the producer qualification receipt and its exact ordered, 23-column
base occurrence projection. Read the latter once, so a private FIFO can replace
a copy of the original source. Emit an aggregate receipt after reading back
both newly serialized native products. The maintained outputs are untouched.
"""

import argparse
import csv
import hashlib
import io
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from mediaingredientmech.stable_ids import load_registry  # noqa: E402
from scripts import build_culturemech_membership as native  # noqa: E402
from scripts import reviewed_recipe_membership as reviewed  # noqa: E402


@dataclass(frozen=True)
class SourceProfile:
    producer: str
    canary_receipt: str
    full_receipt: str
    canary_recipe: str
    canary_scope: str
    excluded: tuple[tuple[str, str], ...]


JCM = SourceProfile(
    "fd895f2796a1f424f3bdedd546f6172576790e8d",
    "055c84fdea83b9fd907565f096ca462c2e0182b3a200dce97a6d780868bea674",
    "fb562dd547539d332369a06be8eeac48cbae2ef891ef6edfeb8aedeeaaeaebec",
    "CultureMech:015920",
    "single JCM1503 recipe",
    (("CHEBI:86360", "CultureMech:015920"),),
)
HYDRATES = SourceProfile(
    "c3ffb80b39c67ae913eaa417210dcc9b05415909",
    "8b780e2766ee4aceb0fd791a6ad2754632364e75276e8e8a396d11a7943a4c10",
    "964970b10c66afbe3b8b00bfa46b92bde4673606b36bdbba457f93b65a2dd575",
    "CultureMech:000812",
    "single sulfite-pentahydrate source",
    JCM.excluded
    + (
        ("CHEBI:86477", "CultureMech:000812"),
        ("CHEBI:86477", "CultureMech:012034"),
        ("CHEBI:53258", "CultureMech:002283"),
        ("CHEBI:53258", "CultureMech:007707"),
        ("CHEBI:53258", "CultureMech:007708"),
        ("CHEBI:53258", "CultureMech:014104"),
    ),
)
PREDECESSOR = {
    "mappings/culturemech_recipe_membership.tsv": "e17d1fe0e4b82e026cdbb08e193e0a425b312f1cfafe1e86e1655111def3308d",
    "reports/culturemech_membership_unknown_ids.tsv": "b1f716a3b8bd81b143dd6c0674cc32b2b733bddca68857f4d50df2d8ace77c86",
}
MIM_INPUTS = {
    "data/ingredients/mapped/manganese_sulfate_variable_hydrate.yaml": "614e0a5e83533fe59c1b9c2f9d3524088a1acf84441ab4f02991b3067074eebb",
    "data/ids/mim_id_registry.tsv": "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7",
    "data/ids/mim_id_lifecycle.tsv": "58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2",
    "reports/culturemech_intake_1453/final-native-verification-v3.json": "4e4770a0e30caf94c820a6f3ca6957949f0ec77ca0d6abe6a79c7b678beaf9f1",
    "reports/culturemech_intake_1453/final-accounting-v3.json": "980e6c022bcea13b4d5ac21aac621d6bfa30e685b566ea3938c02378dbf83380",
}
HYDRATE_INPUTS = {
    "data/ingredients/mapped/Na2so3_X_5_H2o.yaml": "8aa57c1674286e0af8af4923d18f08ee45913dc157eb97aed9e86e520c7a522d",
    "data/ingredients/mapped/Trisodium_Citrate_X_3_H2o.yaml": "47199941265807417214ff90532a2acc0d090c5b3105c6e09c68e069fa169548",
    "reports/culturemech_membership_2020/membership-full.json": "7b739323d8b34e0a896cde914158bde56a91e49e55a992c3494fffc54c2aa35c",
}
EDGE_COLUMNS = ("mim_identifier", "recipe_id", "occurrences")
UNKNOWN_COLUMNS = ("upstream_identifier", "recipes_it_would_have_contributed")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def checked_bytes(path, expected):
    raw = path.read_bytes()
    if digest(raw) != expected:
        raise ValueError(f"Unexpected SHA256 for {path.name}")
    return raw


def read_product(stream, columns, expected_header=None):
    provenance = stream.readline()
    if not provenance.startswith("# "):
        raise ValueError("Missing native product provenance")
    if expected_header is not None and provenance != f"# {expected_header}\n":
        raise ValueError("Native product provenance differs from the producer-bound header")
    reader = csv.reader(stream, delimiter="\t")
    if tuple(next(reader)) != columns:
        raise ValueError("Unexpected native product columns")
    result = {}
    previous = None
    for row in reader:
        key = tuple(row[:-1])
        if len(row) != len(columns) or not all(key) or key in result:
            raise ValueError("Invalid or duplicate native product key")
        if previous is not None and key < previous:
            raise ValueError("Native product keys are out of order")
        previous = key
        count = int(row[-1])
        if count < 1:
            raise ValueError("Invalid native occurrence count")
        result[key] = count
    return result


def expected_products(profile, canary_source_rows=None):
    products = []
    for (name, expected), columns in zip(
        PREDECESSOR.items(), (EDGE_COLUMNS, UNKNOWN_COLUMNS), strict=True
    ):
        raw = checked_bytes(ROOT / name, expected)
        products.append(read_product(io.StringIO(raw.decode()), columns))
    edges, unknown = products
    exclusions = profile.excluded
    if canary_source_rows is not None:
        # All original rows in these two canaries had membership. This equality
        # proves that the original source recipe contributed no unknown ID.
        edges = {k: n for k, n in edges.items() if k[1] == profile.canary_recipe}
        if sum(edges.values()) != canary_source_rows:
            raise ValueError("Unexpected predecessor recipe occurrence count")
        exclusions = [key for key in exclusions if key[1] == profile.canary_recipe]
        unknown = {}
    for key in exclusions:
        if edges.pop(key, None) != 1:
            raise ValueError(f"Unexpected native predecessor membership for {key}")
    return edges, unknown


def readback(write, product, header, columns, expected):
    with io.StringIO(newline="") as output:
        write(output, product, header)
        encoded = output.getvalue().encode()
        output.seek(0)
        actual = read_product(output, columns, header)
    if actual != expected:
        raise ValueError("Native product differs from the qualified predecessor delta")
    return {"sha256": digest(encoded), "bytes": len(encoded), "rows": len(actual)}


def rehearse(source, receipt_path, canary, profile=JCM):
    if profile is not JCM and profile is not HYDRATES:
        raise ValueError("Unknown reviewed membership source profile")
    pin = profile.canary_receipt if canary else profile.full_receipt
    receipt = json.loads(checked_bytes(receipt_path, pin))
    if receipt["producer_commit"] != profile.producer or receipt["corpus"] != (
        "subset" if canary else "full"
    ):
        raise ValueError("Wrong producer or qualification scope")
    inputs = MIM_INPUTS | HYDRATE_INPUTS if profile is HYDRATES else MIM_INPUTS
    for name, expected in inputs.items():
        checked_bytes(ROOT / name, expected)
    registry = load_registry(ROOT)
    owners = (
        ("MIM:0003292", "MIM:0001827", "MIM:0002928") if profile is HYDRATES else ("MIM:0003292",)
    )
    for owner in owners:
        if registry.states.get(owner) != ("active", ""):
            raise ValueError(f"The reviewed owner {owner} changed lifecycle state")
    scope = reviewed.load_scope(ROOT)
    if not scope:
        raise ValueError("Missing reviewed native owner policy")
    known = native.mim_identifiers(scope)
    expected_edges, expected_unknown = expected_products(
        profile, receipt["base_occurrences"] if canary else None
    )
    base_sha = receipt["projected_base_occurrence_tsv"]["sha256"]
    # Existing decisions are authenticated by load_scope. The full producer
    # qualification compares every projected base cell against the historical
    # corpus. The one-recipe canary contains none of the five reviewed groups.
    scope = dict(scope, occurrences_sha256=base_sha)
    if canary:
        scope["checked_groups"] = []
    edges, unknown = native.collect(source, known, scope)
    records = len({owner for owner, _ in edges})
    recipes = len({recipe for _, recipe in edges})
    header = (
        f"source=ingredient_occurrences.tsv culturemech_rev={profile.producer} "
        f"edges={len(edges)} recipes={recipes} mim_records={records} "
        f"reviewed_source_receipt_sha256={reviewed.RECEIPT_SHA} "
        f"producer_receipt_sha256={pin} base_occurrences_sha256={base_sha}"
    )
    membership = readback(native.write_edges_stream, edges, header, EDGE_COLUMNS, expected_edges)
    unknown_product = readback(
        native.write_unknown_stream, unknown, header, UNKNOWN_COLUMNS, expected_unknown
    )
    return {
        "status": "VERIFIED_NATIVE_CANDIDATE_READBACK",
        "scope": profile.canary_scope if canary else "complete base recipe membership",
        "producer_commit": profile.producer,
        "producer_receipt_sha256": pin,
        "native_v3_occurrence_sha256": receipt["native_occurrence_tsv"]["sha256"],
        "base_projection_sha256": base_sha,
        "source_base_occurrences": receipt["base_occurrences"],
        "variant_context_occurrences": receipt["unchanged_positive_variant_rows"],
        "predecessor_products": PREDECESSOR,
        "reviewed_source_receipt_sha256": reviewed.RECEIPT_SHA,
        "native_membership": membership,
        "native_unknown_ids": unknown_product,
        "membership_occurrences": sum(edges.values()),
        "mim_identifiers": records,
        "recipes": recipes,
        "release_approval": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--occurrences", type=Path, required=True)
    parser.add_argument("--producer-receipt", type=Path, required=True)
    parser.add_argument("--canary", action="store_true")
    parser.add_argument(
        "--include-hydrate-parents",
        action="store_true",
        help="Select the six-position #2029 successor.",
    )
    args = parser.parse_args()
    print(
        json.dumps(
            rehearse(
                args.occurrences,
                args.producer_receipt,
                args.canary,
                HYDRATES if args.include_hydrate_parents else JCM,
            ),
            indent=2,
        )
    )
