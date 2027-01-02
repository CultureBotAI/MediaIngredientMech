"""Reconcile the complete archived and successor CultureMech occurrence tables (MIM #2020, 2026-12-11).

Print a technical source comparison, including every added, removed or changed coordinate.
The first run may restrict the coordinate comparison to the one JCM1503 recipe while
still hashing both complete files. This command does not generate or authorize membership.
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from mediaingredientmech.utils.wide_tsv import wide_tsv_reader  # noqa: E402

HISTORICAL_SHA = "e04bc9c22ee753e8456cd6aa7a972b7e6d3c2f114427c87aad44c09e38be236a"
ACCEPTED_V3_SHA = "13fb54900815c5e490ce77f79b2f4cbc9f5d441b5ef66083e7ab014ea129ac00"
RECIPE = "CultureMech:015920"
HELD = (RECIPE, "solutions/1/composition", 0)
HELD_SOURCE = "bacterial/JCM_J1503_AUTOTROPHIC_NITROBACTER_MEDIUM.yaml"
DESCRIPTOR_SHA = "370bd435a7b15e1b1a4316bf404cb65f5bd591d1dc116375f735838aa6be59cc"
LABEL = "MnSO4·xH2O"
COMMON = (
    "recipe_id",
    "recipe_label",
    "recipe_category",
    "source_path",
    "record_class",
    "component_field",
    "component_index",
    "preferred_term",
    "label_source",
    "resolved_identifier",
    "resolution_source",
    "local_identifier",
    "source_compound_id",
    "mim_preferred_term",
    "mim_matched_label",
    "mim_match_type",
    "mim_mapping_status",
    "mim_ambiguity",
    "mim_ontology_id_diagnostic",
    "grounding_reason",
    "concentration_value",
    "concentration_unit",
    "ingredient_json",
)
VARIANT = (
    "variant_index",
    "variant_name",
    "change_index",
    "change_action",
    "change_stage",
    "descriptor_role",
    "descriptor_path",
    "source_modification_index",
    "source_text",
    "evidence_json",
    "change_json",
)
KEY = ("recipe_id", "component_field", "component_index")
GROUNDING = ("resolved_identifier", "resolution_source", "grounding_reason")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def row_digest(row, fields):
    return sha(
        json.dumps(
            [row.get(k, "") for k in fields], separators=(",", ":"), ensure_ascii=False
        ).encode()
    )


def inventory(path, canary=False):
    digest = hashlib.sha256()
    rows = {}
    scopes = Counter()
    actions = Counter()
    selected = {}

    def lines(stream):
        for line in stream:
            digest.update(line)
            yield line.decode("utf-8")

    with path.open("rb") as stream:
        table = wide_tsv_reader(lines(stream), 1 << 30)
        fields = tuple(table.fieldnames or ())
        if fields not in (COMMON, COMMON + VARIANT):
            raise ValueError("Unexpected occurrence columns or order")
        for row in table:
            if None in row or None in row.values():
                raise ValueError("Occurrence does not match its declared column count")
            if canary and row["recipe_id"] != RECIPE:
                continue
            index = int(row["component_index"])
            key = (row["recipe_id"], row["component_field"], index)
            if not key[0] or not key[1] or not row["source_path"] or index < 0 or key in rows:
                raise ValueError(f"Missing or duplicate occurrence coordinate: {key}")
            variant = any(row.get(k) for k in VARIANT)
            scope = "variant" if variant else "base"
            if variant and not all(
                row.get(k)
                for k in (
                    "variant_index",
                    "change_index",
                    "descriptor_role",
                    "descriptor_path",
                    "change_action",
                    "change_stage",
                )
            ):
                raise ValueError(f"Incomplete variant coordinate: {key}")
            if not variant and row["component_field"].startswith("variants/"):
                raise ValueError(f"Missing variant context: {key}")
            scopes[scope] += 1
            if variant:
                actions[(row["change_action"], row["descriptor_role"])] += 1
            endpoint = row["resolved_identifier"]
            context = {}
            if variant:
                context = {
                    k: row[k]
                    for k in (
                        "variant_index",
                        "change_index",
                        "change_action",
                        "change_stage",
                        "descriptor_role",
                        "descriptor_path",
                    )
                }
                context["all_variant_fields_sha256"] = row_digest(row, VARIANT)
            rows[key] = (
                scope,
                endpoint,
                row_digest(row, GROUNDING),
                row_digest(row, (f for f in COMMON + VARIANT if f not in GROUNDING)),
                row["source_path"],
                context,
            )
            if row["preferred_term"] == LABEL or key == HELD:
                selected[key] = {
                    "label": row["preferred_term"],
                    "source_path": row["source_path"],
                    "endpoint": endpoint,
                    "resolution_source": row["resolution_source"],
                    "reason": row["grounding_reason"],
                    "descriptor_sha256": sha(row["ingredient_json"].encode()),
                }
    return {
        "sha256": digest.hexdigest(),
        "columns": len(fields),
        "rows": rows,
        "scopes": dict(scopes),
        "variant_actions": [
            {"action": a, "descriptor_role": r, "rows": c} for (a, r), c in sorted(actions.items())
        ],
        "selected": selected,
    }


def compare(before, after, canary=False):
    if (before["sha256"], before["columns"]) not in {
        (HISTORICAL_SHA, len(COMMON)),
        (ACCEPTED_V3_SHA, len(COMMON + VARIANT)),
    }:
        raise ValueError("Historical input differs from the archived v1 or accepted v3 TSV")
    old, new = before["rows"], after["rows"]
    changes = []
    for key in sorted(old.keys() | new.keys()):
        left, right = old.get(key), new.get(key)
        if left == right:
            continue
        if left is None:
            change = "coordinate_added"
        elif right is None:
            change = "coordinate_removed"
        elif left[1] != right[1]:
            change = "endpoint_changed"
        else:
            change = "other_fields_changed"
        changes.append(
            {
                "coordinate": key,
                "scope": (right or left)[0],
                "change": change,
                "old_endpoint": left[1] if left else None,
                "new_endpoint": right[1] if right else None,
                "grounding_only": bool(left and right and left[3] == right[3]),
                "old_source_path": left[4] if left else None,
                "new_source_path": right[4] if right else None,
                "old_variant_context": left[5] if left else None,
                "new_variant_context": right[5] if right else None,
            }
        )
    selected = sorted(before["selected"].keys() | after["selected"].keys())
    cohorts = [
        {
            "coordinate": key,
            "before": before["selected"].get(key),
            "after": after["selected"].get(key),
        }
        for key in selected
    ]
    original, corrected = before["selected"].get(HELD), after["selected"].get(HELD)
    held_verified = bool(
        original
        and corrected
        and original["endpoint"] == "CHEBI:86360"
        and original["source_path"] == corrected["source_path"] == HELD_SOURCE
        and original["descriptor_sha256"] == corrected["descriptor_sha256"] == DESCRIPTOR_SHA
        and corrected["endpoint"] == ""
        and corrected["resolution_source"] == "source_conflict"
        and original["label"] == corrected["label"] == LABEL
    )

    def summary(item):
        return {k: item[k] for k in ("sha256", "columns", "scopes", "variant_actions")}

    return {
        "scope": "JCM1503 single-recipe comparison" if canary else "complete coordinate comparison",
        "coordinate_fields": KEY,
        "before": summary(before),
        "after": summary(after),
        "held_coordinate_verified": held_verified,
        "changed_coordinates": len(changes),
        "changes": changes,
        "manganese_label_coordinates": cohorts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--canary", action="store_true")
    args = parser.parse_args()
    result = compare(
        inventory(args.before, args.canary), inventory(args.after, args.canary), args.canary
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
