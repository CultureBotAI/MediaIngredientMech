"""A source-scoped stable endpoint survives native edges, refresh and count readback."""

import csv
import hashlib
import json

import pytest

from mediaingredientmech.occurrence_coverage import occurrence_view
from mediaingredientmech.utils.culturemech_occurrences import membership_key
from scripts import build_culturemech_membership as build
from scripts import refresh_occurrence_statistics as refresh
from scripts.reviewed_recipe_membership import check_aggregate, load_scope, occurrences


def terms(tmp_path, *, component_padding=0):
    fields = (
        "preferred_term",
        "resolved_identifier",
        "recipe_id",
        "source_path",
        "component_field",
        "component_index",
        "ingredient_json",
    )
    groups = []
    data = tmp_path / "occurrences.tsv"
    with data.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fields, delimiter="\t")
        writer.writeheader()
        for i, (label, owner) in enumerate(
            (("Bound", "MIM:0001680"), ("Abstained", ""), ("Ordinary", None))
        ):
            component = {"preferred_term": label, "term": {"id": "CHEBI:1"}}
            if component_padding:
                component["source_note"] = "x" * component_padding
            row = [
                label,
                "CHEBI:1",
                "CM:1",
                "source/a.yaml",
                "ingredients",
                str(i),
                json.dumps(component),
            ]
            writer.writerow(dict(zip(fields, row, strict=True)))
            if owner is not None:
                packed = json.dumps(
                    [row[3], row[2], row[4], i, component],
                    sort_keys=True,
                    ensure_ascii=False,
                    separators=(",", ":"),
                )
                single = hashlib.sha256(packed.encode()).hexdigest() + "\n"
                groups.append(
                    {
                        "source_label": label,
                        "endpoint": owner,
                        "source_rows": 1,
                        "original_components_sha256": hashlib.sha256(single.encode()).hexdigest(),
                    }
                )
    scope = {
        "checked_groups": groups,
        "occurrences_sha256": hashlib.sha256(data.read_bytes()).hexdigest(),
    }
    return data, scope


def test_wide_component_keeps_caller_limit_and_reviewed_scope(tmp_path):
    previous = csv.field_size_limit(1024)
    try:
        data, scope = terms(tmp_path, component_padding=2048)
        selected = list(occurrences(data, scope))
        assert [endpoint for _, endpoint, _ in selected] == ["MIM:0001680", "", "CHEBI:1"]
        assert csv.field_size_limit() == 1024
    finally:
        csv.field_size_limit(previous)


def test_ordinary_catalog_lookup_and_count_views_respect_scoped_permanent_route(tmp_path):
    raw, scope = terms(tmp_path)
    assert build.collect(raw, {"CHEBI:1"}) == ({("CHEBI:1", "CM:1"): 3}, {})
    assert build.collect(raw, {"CHEBI:1"}, scope) == (
        {("MIM:0001680", "CM:1"): 1, ("CHEBI:1", "CM:1"): 1},
        {},
    )
    fresh, _, _ = refresh.read_occurrences(raw, scope)
    owner = {
        "identifier": "cas:17830-18-1",
        "mim_id": "MIM:0001680",
        "mapping_status": "MAPPED",
        "occurrence_statistics": {"media_count": 2, "total_occurrences": 2},
    }
    assert refresh.plan([owner], fresh)[0] == [(owner, (2, 2), (1, 1))]
    assert occurrence_view(owner, fresh)["occurrence_statistics_state"] == "MEMBERSHIP"
    assert occurrence_view(owner, fresh)["total_occurrences"] == 1
    with pytest.raises(ValueError, match="two endpoint keys"):
        membership_key(owner, fresh | {"cas:17830-18-1": (1, 1)})


@pytest.mark.parametrize(
    "change", ["source", "coordinate", "whole_table", "count", "unreviewed_endpoint"]
)
def test_no_partial_or_expanded_source_scope(tmp_path, change):
    raw, scope = terms(tmp_path)
    if change == "count":
        scope["checked_groups"][0]["source_rows"] += 1
    elif change == "whole_table":
        raw.write_bytes(raw.read_bytes().replace(b"Ordinary", b"Otherzzz"))
    else:
        contents = raw.read_bytes()
        if change == "source":
            contents = contents.replace(b"CHEBI:1", b"CHEBI:9")
        elif change == "coordinate":
            contents = contents.replace(b"source/a.yaml", b"source/b.yaml")
        else:
            contents = contents.replace(b"Ordinary\tCHEBI:1", b"Ordinary\tMIM:0001680")
        raw.write_bytes(contents)
        scope["occurrences_sha256"] = hashlib.sha256(contents).hexdigest()
    with pytest.raises(ValueError):
        list(occurrences(raw, scope))


def test_missing_scope_cannot_downgrade_a_previously_scoped_product(tmp_path):
    assert load_scope(tmp_path) is None
    stored = tmp_path / "mappings/culturemech_recipe_membership.tsv"
    stored.parent.mkdir()
    stored.write_text("# reviewed_source_receipt_sha256=earlier\n")
    with pytest.raises(ValueError, match="prior scoped product"):
        load_scope(tmp_path)
    stored.unlink()
    (tmp_path / "UNIFIED_INGREDIENT_MAPPING.provenance.json").write_text(
        '{"source_owner_inputs_sha256": {}}'
    )
    with pytest.raises(ValueError, match="active source decisions went missing"):
        load_scope(tmp_path)


def test_mismatched_refresh_aggregate_and_unrelated_permanent_count(tmp_path):
    import shutil

    path = "data/ingredients/mapped/Mgso4_X_6_H2o.yaml"
    (tmp_path / path).parent.mkdir(parents=True)
    shutil.copyfile(build.REPO_ROOT / path, tmp_path / path)
    with pytest.raises(ValueError, match="unique active reviewed owner"):
        check_aggregate(tmp_path, [{"mim_id": "MIM:0001680", "identifier": "unreviewed"}])
    other = {"mim_id": "MIM:0001111", "identifier": "CHEBI:1234"}
    assert membership_key(other, {"MIM:0001111": (2, 2)}) == "CHEBI:1234"
