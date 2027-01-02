"""Test the MIM #2020 source comparison without constructing a release receipt."""

import csv

import pytest

from scripts.adhoc import compare_jcm1503_membership_sources as audit


def table(path, rows, variant=False):
    fields = audit.COMMON + (audit.VARIANT if variant else ())
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return audit.inventory(path)


def base(**updates):
    row = {
        "recipe_id": audit.RECIPE,
        "source_path": audit.HELD_SOURCE,
        "component_field": "solutions/1/composition",
        "component_index": "0",
        "preferred_term": audit.LABEL,
        "resolved_identifier": "CHEBI:86360",
        "ingredient_json": "{}",
    }
    row.update(updates)
    return row


def test_join_separates_scope_endpoint_removal_and_unchanged_extra_columns(tmp_path, monkeypatch):
    unchanged = base(component_field="ingredients")
    old = table(tmp_path / "old.tsv", [base(), unchanged])
    monkeypatch.setattr(audit, "HISTORICAL_SHA", old["sha256"])
    monkeypatch.setattr(audit, "DESCRIPTOR_SHA", audit.sha(b"{}"))
    added = base(
        component_field="variants/0/ingredient_changes",
        variant_index="0",
        change_index="0",
        descriptor_role="ingredient",
        descriptor_path="/variants/0/ingredient_changes/0/ingredient",
        change_action="ADD",
        change_stage="PREPARATION",
    )
    new = table(
        tmp_path / "new.tsv",
        [unchanged, added, base(resolved_identifier="", resolution_source="source_conflict")],
        variant=True,
    )
    result = audit.compare(old, new)
    assert result["held_coordinate_verified"]
    assert result["after"]["scopes"] == {"base": 2, "variant": 1}
    assert result["changed_coordinates"] == 2
    held, variant = result["changes"]
    assert held["change"] == "endpoint_changed" and held["grounding_only"]
    assert held["new_endpoint"] == "" and held["old_endpoint"] == "CHEBI:86360"
    assert (
        variant["change"] == "coordinate_added"
        and variant["new_variant_context"]["change_action"] == "ADD"
    )


def test_duplicate_native_coordinate_fails_even_across_source_paths(tmp_path):
    with pytest.raises(ValueError, match="duplicate occurrence coordinate"):
        table(tmp_path / "duplicate.tsv", [base(), base(source_path="other.yaml")])


def test_variant_context_and_original_binding(tmp_path):
    with pytest.raises(ValueError, match="Incomplete variant coordinate"):
        table(tmp_path / "incomplete.tsv", [base(variant_index="0")], variant=True)
    old = table(tmp_path / "other.tsv", [base()])
    with pytest.raises(ValueError, match="Historical input differs"):
        audit.compare(old, old)
