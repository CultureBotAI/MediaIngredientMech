"""Apply the frozen five-group source review to exact CultureMech occurrences (#1245)."""

import hashlib
import json
from collections import defaultdict

import yaml

from mediaingredientmech.stable_ids import load_registry
from mediaingredientmech.utils.culturemech_occurrences import mim_identifier_for_occurrence
from mediaingredientmech.utils.wide_tsv import wide_tsv_reader
from scripts.check_unified_freshness import inputs_digest

RECEIPT = "reports/successor_unified_20261208/reviewed-unified-source-owners.json"
RECEIPT_SHA = "4a7f5a744ba8c86b5c377f4e806a49764d30103e8b7b5b77d5f3da5ae0d520a0"
POLICY = "mappings/unified_source_owner_decisions.json"
CATALOG_DIGEST = "ab7108bf283e656799825c62185edcd2f154bb3bbb08ae736d7d35fcc9926d1d"
MAPPED_SHA = "8dabfd10d150f8979bc3a9c6a5aaa330d0def3b2256e39d1419109e233b56863"


def check(value, message):
    if not value:
        raise ValueError("Reviewed recipe membership: " + message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_scope(root):
    policy = root / POLICY
    if not policy.exists():
        comparison = root / "UNIFIED_INGREDIENT_MAPPING.provenance.json"
        if comparison.exists() and "source_owner_inputs_sha256" in json.loads(
            comparison.read_bytes()
        ):
            raise ValueError("Reviewed recipe membership: active source decisions went missing")
        for name in (
            "mappings/culturemech_recipe_membership.tsv",
            "reports/culturemech_membership_unknown_ids.tsv",
        ):
            existing = root / name
            if existing.exists():
                with existing.open("rb") as stream:
                    check(
                        b"reviewed_source_receipt_sha256=" not in stream.readline(),
                        "prior scoped product requires active source decisions",
                    )
        return None
    report = root / RECEIPT
    raw_report = report.read_bytes()
    check(hashlib.sha256(raw_report).hexdigest() == RECEIPT_SHA, "reviewed source receipt changed")
    receipt = json.loads(raw_report)
    check(
        inputs_digest(root / "data/ingredients") == (CATALOG_DIGEST, 9980),
        "native owner inventory differs from the reviewed source comparison",
    )
    registry = load_registry(root)
    check(
        registry.states.get("MIM:0001680") == ("active", ""),
        "permanent magnesium owner is absent or retired",
    )
    raw_decisions = policy.read_bytes()
    for name, expected in receipt["native_freshness_policy"].items():
        digest = (
            hashlib.sha256(raw_decisions).hexdigest()
            if name == policy.name
            else sha(root / "mappings" / name)
        )
        check(digest == expected, "source decision or rejection ledger changed")
    check(
        sha(root / "UNIFIED_INGREDIENT_MAPPING.tsv") == receipt["output_sha256"],
        "ordinary source comparison does not match its reviewed output",
    )
    decisions = json.loads(raw_decisions)["decisions"]
    for row in decisions:
        check(sha(root / row["owner_record"]) == row["owner_sha256"], "reviewed owner changed")
    return receipt


def check_aggregate(root, records):
    path = root / "data/ingredients/mapped/Mgso4_X_6_H2o.yaml"
    raw = path.read_bytes()
    check(
        hashlib.sha256(raw).hexdigest()
        == "ba049cf1a2c01bb624e101641e473c94927907d8b87a1aa8215b2e692d64691c",
        "reviewed magnesium record changed",
    )
    owner = yaml.safe_load(raw)
    selected = [r for r in records if r.get("mim_id") == "MIM:0001680"]
    check(
        selected == [owner] and owner.get("mapping_status") == "MAPPED",
        "the aggregate does not contain the unique active reviewed owner",
    )


def occurrences(path, scope=None):
    """Yield (source row, selected endpoint, explicitly reviewed) and verify before success."""
    checked = {group["source_label"]: group for group in scope["checked_groups"]} if scope else {}
    observed = defaultdict(list)
    source = hashlib.sha256()

    def decoded(stream):
        for line in stream:
            if scope:
                source.update(line)
            yield line.decode("utf-8")

    with path.open("rb") as stream:
        # A serialized component can exceed the ordinary CSV field limit.
        rows = wide_tsv_reader(decoded(stream), 1 << 30)
        for field in ("resolved_identifier", "recipe_id"):
            if field not in (rows.fieldnames or ()):
                raise SystemExit(
                    f"error: {path} has no {field!r} column; this needs the CultureMech#337 occurrence table."
                )
        for row in rows:
            name = row.get("preferred_term")
            decision = checked.get(name)
            if decision is None:
                endpoint = mim_identifier_for_occurrence(row)
                if checked:
                    check(
                        endpoint
                        not in {
                            "MIM:0001680",
                            "cas:17830-18-1",
                            "kgmicrobe.compound:mgso4_x_6_h2o",
                        },
                        "another source selected the reviewed owner outside its exact cohort",
                    )
                yield row, endpoint, False
                continue
            component = json.loads(row["ingredient_json"])
            check(component["preferred_term"] == name, "component differs from source name")
            descriptor = [
                row["source_path"],
                row["recipe_id"],
                row["component_field"],
                int(row["component_index"]),
                component,
            ]
            literal = json.dumps(
                descriptor,
                sort_keys=True,
                ensure_ascii=False,
                separators=(",", ":"),
                allow_nan=False,
            )
            observed[name].append(hashlib.sha256(literal.encode()).hexdigest())
            yield row, decision["endpoint"], True
    if scope:
        check(
            source.hexdigest() == scope["occurrences_sha256"], "original occurrence table changed"
        )
    for name, decision in checked.items():
        hashes = sorted(observed[name])
        digest = hashlib.sha256("".join(h + "\n" for h in hashes).encode()).hexdigest()
        check(
            len(hashes) == decision["source_rows"]
            and digest == decision["original_components_sha256"],
            f"source count, coordinates or original components changed for {name}",
        )
