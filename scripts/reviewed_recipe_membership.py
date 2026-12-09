"""Apply the frozen five-group source review to exact CultureMech occurrences (#1245)."""

import csv
import hashlib
import json
from collections import defaultdict

from mediaingredientmech.stable_ids import load_registry
from mediaingredientmech.utils.culturemech_occurrences import mim_identifier_for_occurrence
from scripts.check_unified_freshness import inputs_digest

RECEIPT = "reports/successor_unified_20261208/reviewed-unified-source-owners.json"
RECEIPT_SHA = "4a7f5a744ba8c86b5c377f4e806a49764d30103e8b7b5b77d5f3da5ae0d520a0"
POLICY = "mappings/unified_source_owner_decisions.json"
CATALOG_DIGEST = "ab7108bf283e656799825c62185edcd2f154bb3bbb08ae736d7d35fcc9926d1d"


def check(value, message):
    if not value:
        raise ValueError("Reviewed recipe membership: " + message)


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def load_scope(root):
    policy = root / POLICY
    if not policy.exists():
        return None
    report = root / RECEIPT
    check(sha(report) == RECEIPT_SHA, "reviewed source receipt changed")
    receipt = json.loads(report.read_bytes())
    check(
        inputs_digest(root / "data/ingredients") == (CATALOG_DIGEST, 9980),
        "native owner inventory differs from the reviewed source comparison",
    )
    registry = load_registry(root)
    check(
        registry.states.get("MIM:0001680") == ("active", ""),
        "permanent magnesium owner is absent or retired",
    )
    for name, expected in receipt["native_freshness_policy"].items():
        check(
            sha(root / "mappings" / name) == expected, "source decision or rejection ledger changed"
        )
    check(
        sha(root / "UNIFIED_INGREDIENT_MAPPING.tsv") == receipt["output_sha256"],
        "ordinary source comparison does not match its reviewed output",
    )
    decisions = json.loads(policy.read_bytes())["decisions"]
    for row in decisions:
        check(sha(root / row["owner_record"]) == row["owner_sha256"], "reviewed owner changed")
    return receipt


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
        rows = csv.DictReader(decoded(stream), delimiter="\t")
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
