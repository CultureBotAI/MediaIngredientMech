"""Guards for the CultureMech membership edge list (#449).

MIM stored two aggregate counts and nothing else, so "which recipes use this
ingredient?" was unanswerable from this repo -- and when the counts were wrong
(39 records pinned at exactly 50 by a truncated example list) there was nothing
to check them against. These pin the artifact that closes that.
"""

import csv
import importlib.util
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

import pytest
import yaml

from mediaingredientmech.occurrence_coverage import default_coverage, occurrence_view
from mediaingredientmech.utils.culturemech_occurrences import (
    effective_occurrence_statistics,
    membership_counts,
    membership_key,
)
from scripts import reviewed_recipe_membership as reviewed
from scripts.check_membership_identifier_coverage import reviewed_groups

ROOT = Path(__file__).parent.parent
SCRIPT = ROOT / "scripts" / "build_culturemech_membership.py"
ARTIFACT = ROOT / "mappings" / "culturemech_recipe_membership.tsv"


@pytest.fixture(scope="module")
def mod():
    spec = importlib.util.spec_from_file_location("build_culturemech_membership", SCRIPT)
    m = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = m
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def edges() -> list[dict]:
    with ARTIFACT.open(newline="", encoding="utf-8") as fh:
        rows = [line for line in fh if not line.startswith("#")]
    return list(csv.DictReader(rows, delimiter="\t"))


@pytest.fixture(scope="module")
def records() -> list[dict]:
    data = yaml.safe_load(
        (ROOT / "data/curated/mapped_ingredients.yaml").read_text(encoding="utf-8")
    )
    return data["ingredients"]


def test_the_counts_are_reproducible_from_the_edges(edges, records):
    """The documented definition the issue asks for: counting a record's edges
    reproduces observed media and occurrence counts. The export publishes
    those counts for covered owners. For owners without stored coverage it
    preserves the documented nullable state and its provenance (#2026).

    REJECTED records are excluded because curation deliberately zeroes them and
    transfers their counts to the representative they were merged into, while
    CultureMech still resolves that identifier -- so the two disagree by design
    (48 of them do).
    """
    by_id = defaultdict(lambda: [0, 0])
    for row in edges:
        by_id[row["mim_identifier"]][0] += 1
        by_id[row["mim_identifier"]][1] += int(row["occurrences"])

    counts = membership_counts(ARTIFACT)
    disagree = []
    for record in records:
        identifier = membership_key(record, by_id)
        if identifier not in by_id or record.get("mapping_status") == "REJECTED":
            continue
        effective = effective_occurrence_statistics(record, counts)
        media, occurrences = by_id[identifier]
        if effective != (media, occurrences):
            disagree.append((record.get("preferred_term"), effective, media, occurrences))

    assert not disagree, f"{len(disagree)} active record(s) disagree: {disagree[:3]}"

    exported = json.loads(
        (ROOT / "docs/data/mapped_ingredients.json").read_text(encoding="utf-8")
    )
    exported_by_owner = {entry["mim_id"]: entry for entry in exported}
    assert len(exported_by_owner) == len(exported) == len(records)
    assert set(exported_by_owner) == {record["mim_id"] for record in records}
    coverage = default_coverage(ROOT)
    for record in records:
        identifier = membership_key(record, by_id)
        if identifier not in by_id or record.get("mapping_status") == "REJECTED":
            continue
        owner = record["mim_id"]
        entry = exported_by_owner[owner]
        assert entry["identifier"] == record["identifier"], owner
        view = occurrence_view(record, counts, coverage)
        assert {field: entry[field] for field in view} == view, owner
        assert entry.get("occurrence_statistics_provenance") == view.get(
            "occurrence_statistics_provenance"
        ), owner
        public_counts = (entry["media_count"], entry["total_occurrences"])
        if record.get("occurrence_statistics") is None:
            declared = coverage is not None and coverage.for_record(record) is not None
            state = "UNKNOWN" if declared else "MISSING"
            assert entry["occurrence_statistics_state"] == state, owner
            assert public_counts == (None, None), owner
        else:
            assert entry["occurrence_statistics_state"] == "MEMBERSHIP", owner
            assert all(type(value) is int for value in public_counts), owner
            assert public_counts == tuple(by_id[identifier]), owner


def test_an_ingredient_in_more_than_fifty_recipes_is_represented(edges):
    """The explicit acceptance criterion, and the defect's signature: the old
    importer capped at 50 because CultureMech truncated its example list, so
    anything above 50 was exactly what could not be represented."""
    counts = defaultdict(int)
    for row in edges:
        counts[row["mim_identifier"]] += 1

    over = {k: v for k, v in counts.items() if v > 50}

    assert over, "no ingredient has more than 50 memberships"
    assert (
        max(over.values()) > 1000
    ), f"largest membership is {max(over.values())}; the corpus has one at 7695"


def test_edges_are_unique_so_a_rebuild_cannot_duplicate_them(edges):
    """`(mim_identifier, recipe_id)` is the key. A repeated listing inside one
    recipe belongs in `occurrences`, not in a second row."""
    keys = [(r["mim_identifier"], r["recipe_id"]) for r in edges]

    assert len(keys) == len(set(keys)), f"{len(keys) - len(set(keys))} duplicate edge(s)"


def test_the_artifact_is_sorted_so_rebuilds_diff_cleanly(edges):
    """Dict order would make every rebuild look like a full rewrite, which is
    how a real change gets lost in the noise."""
    keys = [(r["mim_identifier"], r["recipe_id"]) for r in edges]

    assert keys == sorted(keys)


def test_no_display_names_are_stored_on_either_side(edges):
    """Names are not identity. CultureMech has 2291 shared names, one naming 29
    recipes, and 4784 recipes with none -- #447 removed name-keyed linking, and
    an edge table is the easiest place to reintroduce it."""
    assert set(edges[0]) == {"mim_identifier", "recipe_id", "occurrences"}


def test_both_sides_are_stable_ids(edges):
    sample = edges[:2000]

    assert all(r["recipe_id"].startswith("CultureMech:") for r in sample)
    assert all(":" in r["mim_identifier"] for r in sample)


def test_every_published_identifier_is_held_by_active_record(edges, records):
    active = {
        str(record.get("identifier") or "")
        for record in records
        if record.get("mapping_status") != "REJECTED"
    } - {""}
    groups, _ = reviewed_groups(ROOT)
    if groups:
        reviewed.check_aggregate(ROOT, records)
        permanent = {item["endpoint"] for item in groups if item["endpoint"]}
        assert permanent == {"MIM:0001680"}
        selected = [row for row in edges if row["mim_identifier"] in permanent]
        assert len(selected) == sum(int(r["occurrences"]) for r in selected) == 36
        assert len({r["recipe_id"] for r in selected}) == 36
        owner = next(record for record in records if record["mim_id"] == "MIM:0001680")
        counts = occurrence_view(owner, membership_counts(ARTIFACT))
        assert (counts["media_count"], counts["total_occurrences"], counts["occurrence_statistics_state"]) == (
            36, 36, "MEMBERSHIP"
        )
        active.update(permanent)
    absent = sorted({row["mim_identifier"] for row in edges} - active)

    assert absent == []


def test_split_trace_solutions_are_not_published_under_ncit_parent(edges):
    by_identifier = defaultdict(list)
    for row in edges:
        if row["mim_identifier"] in {
            "NCIT:C896",
            "kgmicrobe.ingredient:trace_element_solution",
            "kgmicrobe.ingredient:zeikus_trace_element_solution",
        }:
            by_identifier[row["mim_identifier"]].append(row["recipe_id"])

    assert by_identifier["NCIT:C896"] == []
    assert by_identifier["kgmicrobe.ingredient:trace_element_solution"] == [
        "CultureMech:007674",
        "CultureMech:007686",
        "CultureMech:007748",
        "CultureMech:013208",
        "CultureMech:013463",
        "CultureMech:013693",
        "CultureMech:013905",
        "CultureMech:013964",
        "CultureMech:014176",
        "CultureMech:014194",
    ]
    assert by_identifier["kgmicrobe.ingredient:zeikus_trace_element_solution"] == [
        "CultureMech:013758",
    ]


def test_the_artifact_carries_provenance():
    """Recipe ids are stable but the SET of recipes is not, so an edge list read
    later cannot be checked against the tree that produced it (#486)."""
    first = ARTIFACT.read_text(encoding="utf-8").splitlines()[0]

    assert first.startswith("# ")
    assert "culturemech_rev=" in first and "edges=" in first


def test_an_identifier_mim_does_not_hold_is_reported_not_published(mod, tmp_path):
    """CultureMech resolves 28 identifiers MIM has no record for. Publishing
    them would put edges in the artifact that no record can answer to; dropping
    them silently would hide a real gap between the two repos."""
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier"])
        w.writerow(["CultureMech:000001", "CHEBI:known"])
        w.writerow(["CultureMech:000002", "CHEBI:absent"])

    collected, unknown = mod.collect(source, {"CHEBI:known"})

    assert list(collected) == [("CHEBI:known", "CultureMech:000001")]
    assert unknown == {"CHEBI:absent": 1}, (
        "the absent identifier and the recipes it would have contributed must "
        "both survive -- a bare count cannot be worked by a curator (#498)"
    )


def test_rejected_identifiers_are_not_known_membership_targets(mod, tmp_path, monkeypatch):
    mapped = tmp_path / "mapped.yaml"
    mapped.write_text(
        yaml.safe_dump(
            {
                "ingredients": [
                    {"identifier": "CHEBI:active", "mapping_status": "MAPPED"},
                    {"identifier": "CHEBI:rejected", "mapping_status": "REJECTED"},
                ],
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(mod, "CURATED", mapped)

    assert mod.mim_identifiers() == {"CHEBI:active"}


def test_repeated_listings_in_one_recipe_become_a_count_not_a_row(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier"])
        w.writerow(["CultureMech:000001", "CHEBI:x"])
        w.writerow(["CultureMech:000001", "CHEBI:x"])

    collected, _ = mod.collect(source, {"CHEBI:x"})

    assert collected == {("CHEBI:x", "CultureMech:000001"): 2}


def test_source_label_override_splits_air_dried_garden_soil(mod, tmp_path):
    """MIM narrowed only the air-dried source label; Garden soil remains ENVO."""
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "ENVO:00002263", "air-dried garden soil"])
        w.writerow(["CultureMech:000002", "ENVO:00002263", "Garden soil"])
        w.writerow(["CultureMech:000003", "ENVO:00002263", "air--dried garden soil"])

    collected, unknown = mod.collect(
        source,
        {"ENVO:00002263", "kgmicrobe.ingredient:air-dried_garden_soil"},
    )

    assert collected == {
        ("kgmicrobe.ingredient:air-dried_garden_soil", "CultureMech:000001"): 1,
        ("ENVO:00002263", "CultureMech:000002"): 1,
        ("kgmicrobe.ingredient:air-dried_garden_soil", "CultureMech:000003"): 1,
    }
    assert unknown == {}


def test_source_label_override_routes_promoted_hydrate(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(
            [
                "CultureMech:000001",
                "kgmicrobe.compound:betaine_x_h2o",
                "Betaine x H2O",
            ]
        )

    collected, unknown = mod.collect(source, {"CHEBI:91242"})

    assert collected == {("CHEBI:91242", "CultureMech:000001"): 1}
    assert unknown == {}


def test_source_label_override_routes_salt_ion_splits(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(
            [
                "CultureMech:000001",
                "CHEBI:61326",
                "1-ethyl-3-methylimidazolium lysine",
            ]
        )
        w.writerow(["CultureMech:000002", "CHEBI:35899", "Na-crotonate"])
        w.writerow(["CultureMech:000003", "UNMAPPED_0524", "Sodium crotonate"])
        w.writerow(
            [
                "CultureMech:000004",
                "CHEBI:16810",
                "Na2 alpha-ketoglutarate",
            ]
        )
        w.writerow(["CultureMech:000005", "CHEBI:16810", "Na2 α-ketoglutarate"])
        w.writerow(["CultureMech:000006", "CHEBI:46020", "Tetramethyl ammonium"])

    collected, unknown = mod.collect(
        source,
        {
            "kgmicrobe.compound:1-ethyl-3-methylimidazolium_lysine",
            "kgmicrobe.compound:na-crotonate",
            "kgmicrobe.compound:na2_alpha-ketoglutarate",
            "kgmicrobe.compound:tetramethyl_ammonium",
        },
    )

    assert collected == {
        (
            "kgmicrobe.compound:1-ethyl-3-methylimidazolium_lysine",
            "CultureMech:000001",
        ): 1,
        ("kgmicrobe.compound:na-crotonate", "CultureMech:000002"): 1,
        ("kgmicrobe.compound:na-crotonate", "CultureMech:000003"): 1,
        ("kgmicrobe.compound:na2_alpha-ketoglutarate", "CultureMech:000004"): 1,
        ("kgmicrobe.compound:na2_alpha-ketoglutarate", "CultureMech:000005"): 1,
        ("kgmicrobe.compound:tetramethyl_ammonium", "CultureMech:000006"): 1,
    }
    assert unknown == {}


def test_source_label_override_routes_malformed_sulfate_hydrates(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "CHEBI:31346", "CaSO4"])
        w.writerow(["CultureMech:000002", "CHEBI:31346", "CaSO4 x 7 H2O"])
        w.writerow(["CultureMech:000003", "CHEBI:32036", "K2SO4"])
        w.writerow(["CultureMech:000004", "CHEBI:32036", "K2SO4 x 7 H2O"])
        w.writerow(["CultureMech:000005", "CHEBI:32036", "K2SO4・7H2O"])

    collected, unknown = mod.collect(
        source,
        {
            "CHEBI:31346",
            "CHEBI:32036",
            "kgmicrobe.compound:caso4_x_7_h2o",
            "kgmicrobe.compound:k2so4_x_7_h2o",
        },
    )

    assert collected == {
        ("CHEBI:31346", "CultureMech:000001"): 1,
        ("kgmicrobe.compound:caso4_x_7_h2o", "CultureMech:000002"): 1,
        ("CHEBI:32036", "CultureMech:000003"): 1,
        ("kgmicrobe.compound:k2so4_x_7_h2o", "CultureMech:000004"): 1,
        ("kgmicrobe.compound:k2so4_x_7_h2o", "CultureMech:000005"): 1,
    }
    assert unknown == {}


def test_source_label_override_routes_magnesium_sulfate_hydrates(mod, tmp_path):
    """#893/#899: each monohydrate spelling reaches cas:14168-73-1 whatever
    CultureMech resolved it to (the heptahydrate, the anhydrous salt, or nothing),
    and the subscript-damaged heptahydrate leaves the anhydrous salt. Plain
    MgSO4 and MgSO4 x 7 H2O keep CultureMech's answer."""
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "CHEBI:31795", "MgSO4·H2O"])
        w.writerow(["CultureMech:000002", "", "MgSO4 x H2O"])
        w.writerow(["CultureMech:000003", "", "MgSO4 . H2O"])
        w.writerow(["CultureMech:000004", "CHEBI:32599", "MgSO4・H2O"])
        w.writerow(["CultureMech:000005", "CHEBI:32599", "MgSO .7H O"])
        w.writerow(["CultureMech:000006", "CHEBI:32599", "MgSO4"])
        w.writerow(["CultureMech:000007", "CHEBI:31795", "MgSO4 x 7 H2O"])

    collected, unknown = mod.collect(
        source, {"CHEBI:31795", "CHEBI:32599", "cas:14168-73-1"}
    )

    assert collected == {
        ("cas:14168-73-1", "CultureMech:000001"): 1,
        ("cas:14168-73-1", "CultureMech:000002"): 1,
        ("cas:14168-73-1", "CultureMech:000003"): 1,
        ("cas:14168-73-1", "CultureMech:000004"): 1,
        ("CHEBI:31795", "CultureMech:000005"): 1,
        ("CHEBI:32599", "CultureMech:000006"): 1,
        ("CHEBI:31795", "CultureMech:000007"): 1,
    }
    assert unknown == {}


def test_source_label_override_routes_reviewed_hydrate_local_identities(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "CHEBI:30769", "Citric acid"])
        w.writerow(["CultureMech:000002", "CHEBI:30769", "Citric Acid•H2O"])
        w.writerow(["CultureMech:000003", "CHEBI:75832", "FeSO4 x 5 H2O"])
        w.writerow(["CultureMech:000004", "CHEBI:75832", "FeSO4 x 6 H2O"])
        w.writerow(["CultureMech:000005", "CHEBI:75832", "FeSO4·6H2O"])
        w.writerow(["CultureMech:000006", "CHEBI:32599", "MgSO4 x 6 H2O"])
        w.writerow(["CultureMech:000007", "CHEBI:32599", "MgSO4·6H2O"])
        w.writerow(["CultureMech:000008", "CHEBI:32599", "MgSO .7H O"])
        w.writerow(["CultureMech:000009", "CHEBI:32599", "MgSO4 x H2O"])
        w.writerow(["CultureMech:000010", "CHEBI:86360", "MnSO4 x 7 H2O"])
        w.writerow(["CultureMech:000011", "CHEBI:86360", "MnSO4·7H2O"])
        w.writerow(["CultureMech:000012", "CHEBI:86360", "MnSO4 x n H2O"])

    collected, unknown = mod.collect(
        source,
        {
            "CHEBI:30769",
            "CHEBI:31404",
            "CHEBI:31795",
            "CHEBI:32599",
            "CHEBI:75832",
            "CHEBI:86360",
            "cas:14168-73-1",
            "kgmicrobe.compound:feso4_x_5_h2o",
            "kgmicrobe.compound:feso4_x_6_h2o",
            "kgmicrobe.compound:mgso4_x_6_h2o",
            "kgmicrobe.compound:mnso4_x_7_h2o",
        },
    )

    # MgSO .7H O and MgSO4 x H2O kept CultureMech's anhydrous answer here until
    # #899 and #893 routed them to the heptahydrate and the monohydrate.
    assert collected == {
        ("CHEBI:30769", "CultureMech:000001"): 1,
        ("CHEBI:31404", "CultureMech:000002"): 1,
        ("kgmicrobe.compound:feso4_x_5_h2o", "CultureMech:000003"): 1,
        ("kgmicrobe.compound:feso4_x_6_h2o", "CultureMech:000004"): 1,
        ("kgmicrobe.compound:feso4_x_6_h2o", "CultureMech:000005"): 1,
        ("kgmicrobe.compound:mgso4_x_6_h2o", "CultureMech:000006"): 1,
        ("kgmicrobe.compound:mgso4_x_6_h2o", "CultureMech:000007"): 1,
        ("CHEBI:31795", "CultureMech:000008"): 1,
        ("cas:14168-73-1", "CultureMech:000009"): 1,
        ("kgmicrobe.compound:mnso4_x_7_h2o", "CultureMech:000010"): 1,
        ("kgmicrobe.compound:mnso4_x_7_h2o", "CultureMech:000011"): 1,
        ("CHEBI:86360", "CultureMech:000012"): 1,
    }
    assert unknown == {}


def test_source_label_override_routes_sulfur_family(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "CHEBI:26833", "Sulfur"])
        w.writerow(["CultureMech:000002", "CHEBI:17909", "Sulphur"])
        w.writerow(
            [
                "CultureMech:000003",
                "kgmicrobe.compound:sulfur_powder",
                "Sulfur (powder)",
            ]
        )
        w.writerow(["CultureMech:000004", "CHEBI:17909", "Sulfur, powder"])
        w.writerow(["CultureMech:000005", "CHEBI:17909", "Sulfur, powdered"])

    collected, unknown = mod.collect(source, {"CHEBI:33403"})

    assert collected == {
        ("CHEBI:33403", "CultureMech:000001"): 1,
        ("CHEBI:33403", "CultureMech:000002"): 1,
        ("CHEBI:33403", "CultureMech:000003"): 1,
        ("CHEBI:33403", "CultureMech:000004"): 1,
        ("CHEBI:33403", "CultureMech:000005"): 1,
    }
    assert unknown == {}


def test_source_label_override_routes_lipoic_family(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "CHEBI:30314", "Thioctic acid"])
        w.writerow(["CultureMech:000002", "CHEBI:30314", "Thioctic Acid"])
        w.writerow(["CultureMech:000003", "CHEBI:43796", "α-lipoic acid"])
        w.writerow(["CultureMech:000004", "CHEBI:43796", "α--Lipoic acid"])
        w.writerow(["CultureMech:000005", "CHEBI:43796", "D,L-6,8-Thioctic Acid"])

    collected, unknown = mod.collect(source, {"CHEBI:16494"})

    assert collected == {
        ("CHEBI:16494", "CultureMech:000001"): 1,
        ("CHEBI:16494", "CultureMech:000002"): 1,
        ("CHEBI:16494", "CultureMech:000003"): 1,
        ("CHEBI:16494", "CultureMech:000004"): 1,
        ("CHEBI:16494", "CultureMech:000005"): 1,
    }
    assert unknown == {}


def test_source_label_override_splits_trace_element_solutions(mod, tmp_path):
    source = tmp_path / "occ.tsv"
    with source.open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["recipe_id", "resolved_identifier", "preferred_term"])
        w.writerow(["CultureMech:000001", "NCIT:C896", "Trace element solution"])
        w.writerow(["CultureMech:000002", "NCIT:C896", "Trace element solution SL-10"])
        w.writerow(["CultureMech:000003", "NCIT:C896", "Zeikus trace element solution"])
        w.writerow(
            [
                "CultureMech:000004",
                "NCIT:C896",
                "Trace element solution (see Medium No. 187",
            ]
        )

    collected, unknown = mod.collect(
        source,
        {
            "NCIT:C896",
            "kgmicrobe.ingredient:trace_element_solution",
            "kgmicrobe.ingredient:trace_element_solution_sl-10",
            "kgmicrobe.ingredient:zeikus_trace_element_solution",
        },
    )

    assert collected == {
        ("kgmicrobe.ingredient:trace_element_solution", "CultureMech:000001"): 1,
        ("kgmicrobe.ingredient:trace_element_solution_sl-10", "CultureMech:000002"): 1,
        ("kgmicrobe.ingredient:zeikus_trace_element_solution", "CultureMech:000003"): 1,
        ("NCIT:C896", "CultureMech:000004"): 1,
    }
    assert unknown == {}


def test_a_pre_337_table_is_refused(mod, tmp_path):
    source = tmp_path / "old.tsv"
    source.write_text("preferred_term\tmedium_name\nNaCl\tR2A\n", encoding="utf-8")

    with pytest.raises(SystemExit, match="resolved_identifier|recipe_id"):
        mod.collect(source, set())


def test_the_artifact_is_tracked_not_a_local_leftover():
    """It is a published artifact, not a report -- the point is that a consumer
    can read it without a CultureMech checkout."""
    tracked = subprocess.run(
        ["git", "-C", str(ROOT), "ls-files", "--error-unmatch", str(ARTIFACT.relative_to(ROOT))],
        capture_output=True,
        text=True,
    )

    assert tracked.returncode == 0, f"{ARTIFACT.name} is not tracked by git"


def test_the_absent_identifiers_are_persisted_not_only_counted(mod, tmp_path, monkeypatch):
    """The edges are in the artifact and the counts are in the records, but an
    identifier CultureMech grounded that MIM has no record for exists nowhere
    else -- printing it to stdout loses it (#498)."""
    report = tmp_path / "reports" / "unknown.tsv"
    monkeypatch.setattr(mod, "UNKNOWN_REPORT", report)

    mod.write_unknown({"CHEBI:absent": 26, "CHEBI:other": 2}, "prov=x")

    lines = report.read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("# prov=x")
    assert lines[1] == "upstream_identifier\trecipes_it_would_have_contributed"
    assert lines[2:] == ["CHEBI:absent\t26", "CHEBI:other\t2"]
