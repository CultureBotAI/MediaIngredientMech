"""Check material-ID coverage for the revised December lookup (MIM #2034, 2026-12-11).

Read installed catalog/lookup files and the aggregate producer/consumer receipts
from MIM #2031. Return material-ID coverage only. No recipe outputs are built.
"""

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]
from mediaingredientmech.stable_ids import load_registry  # noqa: E402
from scripts import reviewed_recipe_membership as reviewed  # noqa: E402
from scripts.check_unified_freshness import inputs_digest  # noqa: E402

UNIFIED = "UNIFIED_INGREDIENT_MAPPING.tsv"
LEDGER = "mappings/unified_mapping_rejections.tsv"
REVISED_LEDGER = "4d70016301e636ccb4cd6b4887aaf04a231bff5bd15786f084c6024c18e0e12e"
REVISED_UNIFIED = "f3b612eb069d8088524cdb6c3d99ddec2467194923d5ab9b976bd003a928afcd"
# #2245: same hydrate output and policy, with the #2217 catalog digest.
REVISED_STAMP = "35c14725a8686437dea62f83ac5bad95668560bacb2d83792d198738ff0b097f"
SOURCE = "c3ffb80b39c67ae913eaa417210dcc9b05415909"
CONSUMER = "2c9d93869bfe6de6364d2154f189d0f5ac330549"
REGISTRY_INPUTS = {
    "mim_id_registry.tsv": "94e49af49d351825ac47cf2f42cf3104138a1bbcd9d21791b77dd3b1b359dee7",
    "mim_id_lifecycle.tsv": "58a6eea78d16f130cb66a8340970a314bfacee2ab7d2c7e05da38e41398aadb2",
}
RECEIPTS = {
    "canary": (
        "8b780e2766ee4aceb0fd791a6ad2754632364e75276e8e8a396d11a7943a4c10",
        "ddc130a80da53b2214d6b470428888003a8b7b608ec1925e07506210572e1c58",
    ),
    "full": (
        "964970b10c66afbe3b8b00bfa46b92bde4673606b36bdbba457f93b65a2dd575",
        "019d4720b775723b25bb6d0c7c27857fe9da132edb8508f1ba1162185dc7bffb",
    ),
}
HYDRATES = {
    "Na2SO3 x 5 H2O": ("MIM:0001827", "kgmicrobe.compound:sodium_sulfite_pentahydrate"),
    "Trisodium citrate x 3 H2O": ("MIM:0002928", "kgmicrobe.compound:trisodium_citrate_trihydrate"),
    "Trisodium citrate・3H2O": ("MIM:0002928", "kgmicrobe.compound:trisodium_citrate_trihydrate"),
}
WITHDRAWALS = "reports/culturemech_membership_2034/withdrawal-fingerprints.json"
WITHDRAWALS_SHA = "0cbb08a111da59e7da07c91a8dd5ba558bce7de47cc7cfd4bcc7cb2548a77d0c"


def checked_json(path, expected):
    data = path.read_bytes()
    reviewed.check(hashlib.sha256(data).hexdigest() == expected, f"digest changed for {path.name}")
    return json.loads(data)


def material_digest(identifiers, occurrences):
    """Canonical UTF-8 TSV of material ID, membership count and occurrence count."""
    digest = hashlib.sha256()
    for identifier in sorted(identifiers):
        digest.update(
            f"{identifier}\t{identifiers[identifier]}\t{occurrences[identifier]}\n".encode()
        )
    return digest.hexdigest()


def native_material_digest(root, fingerprints):
    """Reduce original bytes in one pass, verifying both end-to-end product digests."""
    result = checked_json(
        root / "reports/culturemech_membership_2029/membership-full.json", RECEIPTS["full"][1]
    )["mim"]
    expected = result["native_membership"]
    header = (
        f"# source=ingredient_occurrences.tsv culturemech_rev={result['producer_commit']} "
        f"edges={expected['rows']} recipes={result['recipes']} mim_records={result['mim_identifiers']} "
        f"reviewed_source_receipt_sha256={result['reviewed_source_receipt_sha256']} "
        f"producer_receipt_sha256={result['producer_receipt_sha256']} "
        f"base_occurrences_sha256={result['base_projection_sha256']}\n"
    ).encode()
    name = "mappings/culturemech_recipe_membership.tsv"
    native = hashlib.sha256(header)
    size = len(header)
    materials, counts = Counter(), Counter()
    remaining = set(fingerprints)
    with (root / name).open("rb") as stream:
        predecessor = hashlib.sha256(stream.readline())
        columns = stream.readline()
        predecessor.update(columns)
        native.update(columns)
        size += len(columns)
        for line in stream:
            predecessor.update(line)
            fingerprint = hashlib.sha256(line).hexdigest()
            if fingerprint in remaining:
                remaining.remove(fingerprint)
                continue
            native.update(line)
            size += len(line)
            identifier = line.partition(b"\t")[0].decode("utf-8")
            materials[identifier] += 1
            counts[identifier] += int(line.rsplit(b"\t", 1)[1])
    reviewed.check(
        not remaining
        and predecessor.hexdigest() == result["predecessor_products"][name]
        and native.hexdigest() == expected["sha256"]
        and size == expected["bytes"],
        "material projection does not match both original and native product bytes",
    )
    return material_digest(materials, counts)


def reconcile_withdrawals(identifiers, occurrences, withdrawals, expected):
    for identifier, count in withdrawals.items():
        reviewed.check(
            identifiers[identifier] > count and occurrences[identifier] > count,
            "withdrawal would remove a material ID",
        )
        identifiers[identifier] -= count
        occurrences[identifier] -= count
    actual = material_digest(identifiers, occurrences)
    reviewed.check(actual == expected, "per-material projection differs from native readback")
    return actual


def reviewed_groups(root, canary=False):
    """Return historical decisions and bounded ID evidence, never an occurrence-writer scope."""
    if reviewed.sha(root / LEDGER) != REVISED_LEDGER:
        reviewed.check(not canary, "the one-material canary requires the revised hydrate lookup")
        original = reviewed.load_scope(root)
        reviewed.check(original is not None, "missing historical source decisions")
        stamp = json.loads((root / "UNIFIED_INGREDIENT_MAPPING.provenance.json").read_bytes())
        prior = checked_json(
            root / "reports/successor_unified_20261208/reviewed-recipe-membership.json",
            "f8fe9dc04408d5804be4965d1ef0e0710a35c20fbe4ec2011eda20407d7c62ce",
        )
        reviewed.check(
            stamp["artifact_sha256"] == original["output_sha256"]
            and stamp["source_owner_inputs_sha256"] == original["native_freshness_policy"]
            and prior["source_decision_receipt_sha256"] == reviewed.RECEIPT_SHA
            and reviewed.sha(root / "mappings/culturemech_recipe_membership.tsv")
            == prior["membership_sha256"]
            and reviewed.sha(root / "reports/culturemech_membership_unknown_ids.tsv")
            == prior["unknown_report_sha256"]
            and reviewed.sha(root / "data/curated/mapped_ingredients.yaml") == reviewed.MAPPED_SHA,
            "historical products or policy differ from their recorded evidence",
        )
        return original["checked_groups"], {"catalog": "historical"}

    original = checked_json(root / reviewed.RECEIPT, reviewed.RECEIPT_SHA)
    stamp = checked_json(root / "UNIFIED_INGREDIENT_MAPPING.provenance.json", REVISED_STAMP)
    policy = root / reviewed.POLICY
    reviewed.check(
        reviewed.sha(policy) == original["native_freshness_policy"][policy.name]
        and stamp["source_owner_inputs_sha256"]
        == {
            policy.name: reviewed.sha(policy),
            Path(LEDGER).name: REVISED_LEDGER,
        }
        and reviewed.sha(root / UNIFIED) == stamp["artifact_sha256"] == REVISED_UNIFIED,
        "revised unified table or owner policy changed",
    )
    reviewed.check(
        (stamp["mim_inputs_digest"], stamp["mim_record_count"]) == (reviewed.CATALOG_DIGEST, 9980)
        and inputs_digest(root / "data/ingredients") == (reviewed.CATALOG_DIGEST, 9980)
        and reviewed.sha(root / "data/curated/mapped_ingredients.yaml") == reviewed.MAPPED_SHA,
        "reviewed owner inventory or aggregate changed",
    )
    for decision in json.loads(policy.read_bytes())["decisions"]:
        reviewed.check(
            reviewed.sha(root / decision["owner_record"]) == decision["owner_sha256"],
            "reviewed owner changed",
        )
    for name, expected in REGISTRY_INPUTS.items():
        reviewed.check(
            reviewed.sha(root / "data/ids" / name) == expected, "permanent registry changed"
        )

    mode = "canary" if canary else "full"
    source_sha, result_sha = RECEIPTS[mode]
    folder = root / "reports/culturemech_membership_2029"
    source = checked_json(folder / f"producer-{mode}.json", source_sha)
    result = checked_json(folder / f"membership-{mode}.json", result_sha)
    native = result["mim"]
    reviewed.check(
        result["consumer"] == CONSUMER
        and result["producer"] == source["producer_commit"] == SOURCE
        and native["producer_receipt_sha256"] == result["source_receipt_sha256"] == source_sha
        and native["reviewed_source_receipt_sha256"] == reviewed.RECEIPT_SHA
        and native["base_projection_sha256"] == source["projected_base_occurrence_tsv"]["sha256"]
        and result["stream"] == source["projected_base_occurrence_tsv"]
        and source["base_occurrences"] == result["rows"] == native["source_base_occurrences"]
        and native["release_approval"] is False,
        "source and native material readback disagree",
    )
    for name, expected in native["predecessor_products"].items():
        reviewed.check(
            reviewed.sha(root / name) == expected, "installed predecessor product changed"
        )
    return original["checked_groups"], {
        "catalog": "revised",
        "source_receipt_sha256": source_sha,
        "readback_sha256": result_sha,
        "source_positions": source["base_occurrences"],
        "native_identifiers": native["mim_identifiers"],
        "native_memberships": native["native_membership"]["rows"],
        "native_occurrences": native["membership_occurrences"],
        "unknown_ids": native["native_unknown_ids"]["rows"],
    }


def verify(root, canary=False):
    groups, evidence = reviewed_groups(root, canary)
    permanent = {group["endpoint"] for group in groups if group["endpoint"]}
    registry = load_registry(root)
    for owner in permanent:
        reviewed.check(
            registry.states.get(owner) == ("active", ""), "reviewed permanent owner retired"
        )

    report = {"scope": "material identifier coverage", "recipe_products_built": False, **evidence}
    active = defaultdict(set)
    for row in _catalog(root):
        owner = row["mim_id"]
        if row["mapping_status"] != "REJECTED" and registry.states.get(owner) == ("active", ""):
            active[row["identifier"]].add(owner)
    if evidence["catalog"] == "revised":
        owners = dict(list(HYDRATES.items())[:1]) if canary else HYDRATES
        selected = {}
        with (root / UNIFIED).open(encoding="utf-8", newline="") as fh:
            for row in csv.DictReader(fh, delimiter="\t"):
                name = row["ingredient_name"]
                if name not in owners:
                    continue
                owner, local = owners[name]
                reviewed.check(
                    registry.states.get(owner) == ("active", "")
                    and name not in selected
                    and (row["mim_id"], row["mapping_status"]) == (local, "MAPPED")
                    and row["chebi_id"] == row["culturemech_term_id"] == "",
                    "revised hydrate identity or hold differs",
                )
                selected[name] = owner
        reviewed.check(selected.keys() == owners.keys(), "reviewed hydrate spelling missing")
        for label, owner in selected.items():
            reviewed.check(
                active.get(owners[label][1]) == {owner},
                "hydrate identifier lacks a unique active registered owner",
            )
        report["reviewed_hydrate_ids"] = sorted(set(selected.values()))
        if canary:
            return report

    identifiers, occurrences = Counter(), Counter()
    with (root / "mappings/culturemech_recipe_membership.tsv").open(
        encoding="utf-8", newline=""
    ) as fh:
        fh.readline()
        for row in csv.DictReader(fh, delimiter="\t"):
            identifier = row["mim_identifier"]
            identifiers[identifier] += 1
            occurrences[identifier] += int(row["occurrences"])
    if evidence["catalog"] == "revised":
        archive = checked_json(root / WITHDRAWALS, WITHDRAWALS_SHA)
        report["predecessor_material_projection_sha256"] = material_digest(identifiers, occurrences)
        report["material_projection_sha256"] = reconcile_withdrawals(
            identifiers,
            occurrences,
            archive["withdrawals_per_material"],
            native_material_digest(root, archive["withdrawn_row_sha256"]),
        )
        reviewed.check(
            (len(identifiers), sum(identifiers.values()), sum(occurrences.values()))
            == (
                evidence["native_identifiers"],
                evidence["native_memberships"],
                evidence["native_occurrences"],
            ),
            "native material counts disagree with the aggregate readback",
        )
    missing = identifiers.keys() - active.keys() - permanent
    reviewed.check(
        not missing, f"published material identifiers lack an active owner: {sorted(missing)}"
    )
    report.update(published_material_ids=len(identifiers), missing_active_owners=0)
    return report


def _catalog(root):
    # The catalog digest is independently authenticated from the curated aggregate.
    return yaml.load(
        (root / "data/curated/mapped_ingredients.yaml").read_bytes(),
        Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader),
    )["ingredients"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="MIM input checkout to verify.")
    parser.add_argument("--canary", action="store_true", help="Check one revised hydrate material.")
    args = parser.parse_args()
    print(json.dumps(verify(args.root.resolve(), args.canary), indent=2, sort_keys=True))
