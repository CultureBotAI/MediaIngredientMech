"""CultureMech #687, 2026-12-31. Exercise the historical comparison on synthetic inputs."""

import sys

import pytest

from scripts.adhoc import trace_culturemech_binding_history as trace


def case():
    context = {"preferred_term": "Material", "resolved_identifier": "TEST:1"}
    key = trace.payload_sha256(context)
    return key, {
        "context": context,
        "positive_occurrences": 1,
        "context_only_mentions": 0,
        "held_source_mentions": 0,
        "source_mentions": [{}],
    }


def inputs(status="WITHHOLD", owner=""):
    key, _ = case()
    decision = {
        "case_id": key,
        "evidence_key": key,
        "row_sha256": "row",
        "owner_record": "earlier.yaml",
        "disposition": status,
    }
    digest = trace.payload_sha256(decision)
    queue = {
        "case_id": key,
        "combined_source_id": "source",
        "binding_row_sha256": "binding",
        "binding_decision_sha256": digest,
        "old_disposition": status,
        "historical_owner": "earlier.yaml",
        "old_owner_sha256": "old",
        "occurrences": "1",
    }
    source = {
        "producer": "CultureMech",
        "source_id": "source",
        "cm_decision_sha256": digest,
        "cm_binding_row_sha256": "binding",
        "cm_historical_decision": status,
        "cm_historical_owner_mim_id": owner,
        "cm_original_owner_sha256": "old",
        "cm_reviewed_owner_sha256": "reviewed",
        "cm_owner_comparison": "historical",
    }
    proof = dict(decision, owner_record_sha256="old", review_coverage={})
    return [queue], [source], [decision], {key: proof}


@pytest.mark.parametrize("status,owner", [("WITHHOLD", ""), ("SUPPORTED", "MIM:0000001")])
def test_history_never_assigns_even_with_continuity(status, owner):
    key, current = case()
    prior = trace.history(*inputs(status, owner))
    rows = list(trace.compare({key: current}, prior, True))
    assert rows[0]["earlier_continuity_id"] == owner
    assert rows[0]["assignment_authorized"] == "false"
    counts = trace.totals(rows)[status + "/authored"]
    assert counts["cases_with_earlier_id"] == bool(owner)
    assert counts["positive_occurrences"] == 1


def test_source_membership_and_digest():
    queue, sources, decisions, proofs = inputs()
    with pytest.raises(ValueError, match="Duplicate"):
        trace.history(queue, sources * 2, decisions, proofs)
    with pytest.raises(ValueError, match="Unaccounted"):
        trace.history(queue, sources + [dict(sources[0], source_id="extra")], decisions, proofs)
    with pytest.raises(ValueError, match="Unexpected continuity"):
        trace.history(*inputs(owner="MIM:0000001"))
    sources[0]["cm_decision_sha256"] = "different"
    with pytest.raises(ValueError, match="Different historical evidence"):
        trace.history(queue, sources, decisions, proofs)


def test_no_cross_owner_transfer():
    queue, sources, decisions, proofs = inputs("SUPPORTED", "MIM:0000001")
    sources[0]["cm_original_owner_sha256"] = "changed"
    with pytest.raises(ValueError, match="Unexpected continuity"):
        trace.history(queue, sources, decisions, proofs)


def test_scope_multiplicity_and_context():
    key, current = case()
    prior = trace.history(*inputs())
    prior["missing"] = prior[key]
    assert len(list(trace.compare({key: current}, prior, False))) == 1
    with pytest.raises(ValueError, match="Missing cases"):
        list(trace.compare({key: current}, prior, True))
    del prior["missing"]
    current.update(source_mentions=[{}, {}], positive_occurrences=2)
    with pytest.raises(ValueError, match="Changed case size"):
        list(trace.compare({key: current}, prior, True))
    current["context"]["preferred_term"] = "Different"
    with pytest.raises(ValueError, match="Changed mention context"):
        list(trace.compare({key: current}, prior, False))


def test_held_is_never_presence():
    key, current = case()
    prior = trace.history(*inputs())
    current.update(positive_occurrences=0, held_source_mentions=1)
    counts = trace.totals(trace.compare({key: current}, prior, True))["WITHHOLD/authored"]
    assert counts["positive_occurrences"] == 0
    assert counts["held_source_mentions"] == 1
    current.update(source_mentions=[{}, {}], positive_occurrences=1)
    with pytest.raises(ValueError, match="Held mention"):
        list(trace.compare({key: current}, prior, False))


def test_compare_positions_preserves_conflicting_slots_and_missing_evidence():
    parent = "mediadive.solution:123"
    first = {
        "culturemech_parent": "CultureMech:000001",
        "coordinate": parent + "#recipe/1",
        "parent_path": "data/normalized_yaml/file",
        "parent_source": parent,
        "parent_sha256": "sha",
        "source_id": "mediadive.ingredient:71",
        "historical_endpoint": "TEST:1",
    }
    positions = [dict(first, coordinate=parent + f"#recipe/{i}") for i in range(1, 5)]
    slot = {
        "recipe_id": first["culturemech_parent"],
        "source_path": "file",
        "component_index": "0",
        "component_field": "composition",
        "record_class": "SolutionRecipe",
        "source_product": "ingredient_occurrences.tsv",
        "counts_as_presence": "true",
        "variant_index": "",
        "source_compound_id": "mediadive.compound:71",
        "source_row": "1",
        "case_id": "source",
    }
    mentions = [
        slot,
        dict(slot, component_index="1", source_compound_id="mediadive.compound:12"),
        dict(slot, component_index="2", source_compound_id="", local_identifier="TEST:1"),
        dict(slot, component_index="3", variant_index="0"),
        dict(slot, component_index="3", counts_as_presence="false"),
    ]
    cases = {"source": {"historical_decision": "SUPPORTED"}}
    manifest = {"inputs": {"file": {"sha256": "sha"}}, "scope": "full_catalog_direct_ingredients"}
    rows = list(trace.compare_positions(positions, mentions, cases, manifest))
    assert [row["comparison"] for row in rows] == [
        "same_provider_number",
        "different_provider_number",
        "endpoint_only",
        "no_component",
    ]
    assert rows[-1]["slot_historical_decision"] == ""
    assert all(row["assignment_authorized"] == "false" for row in rows)
    assert rows[1]["slot_source_compound_id"] == "mediadive.compound:12"
    assert rows[1]["provider_component_indices"] == "0"
    assert rows[1]["provider_occurrences_in_parent"] == 1
    missing = dict(first, historical_endpoint="")
    unnumbered = dict(slot, source_compound_id="", local_identifier="")
    blank = list(trace.compare_positions([missing], [unnumbered], cases, manifest))
    assert blank[0]["comparison"] == "no_provider_number"
    extra = dict(slot, component_index="5", source_row="6")
    repeated = list(trace.compare_positions(positions, [*mentions, extra], cases, manifest))
    assert repeated[0]["provider_component_indices"] == "0|5"
    assert repeated[0]["provider_occurrence_rows"] == "1|6"
    assert repeated[0]["provider_case_ids"] == "source|source"
    assert repeated[0]["provider_occurrences_in_parent"] == 2
    assert repeated[0]["assignment_authorized"] == "false"
    with pytest.raises(ValueError, match="Duplicate component"):
        list(trace.compare_positions(positions, mentions * 2, cases, manifest))
    positions[0]["parent_sha256"] = "bad"
    with pytest.raises(ValueError, match="Changed parent evidence"):
        list(trace.compare_positions(positions, mentions, cases, manifest))


def test_scope_producer_and_bytes_are_bound(tmp_path):
    manifest = {
        "contract": "culturemech-direct-ingredients-v3",
        "scope": "subset",
        "status": "CANDIDATE",
        "integrated_release": False,
        "git": {"dirty": False, "commit": trace.PRODUCER},
        "mim_label_index": {"sha256": trace.LABEL_INDEX},
        "counts": {"errors": 0, "scanned_records": 1},
        "inputs": {
            "bacterial/mediadive_3636_Main_sol_J15.yaml": {
                "bytes": 4520,
                "sha256": "b90ee898b16bb82edc8099c0a10f7ccda80973ae37d86dfc451bc014accfb91f",
            }
        },
        "products": {k: {"sha256": v, "bytes": 1} for k, v in trace.PILOT.items()},
    }
    trace.check_manifest(manifest, trace.PILOT, False)
    inputs = manifest["inputs"]
    manifest["inputs"] = {key: dict(value, sha256="0" * 64) for key, value in inputs.items()}
    with pytest.raises(ValueError, match="source ledger"):
        trace.check_manifest(manifest, trace.PILOT, False)
    manifest["inputs"] = inputs
    with pytest.raises(ValueError, match="Wrong scope"):
        trace.check_manifest(manifest, trace.PRODUCTS, True)
    manifest["git"]["dirty"] = True
    with pytest.raises(ValueError, match="Wrong scope"):
        trace.check_manifest(manifest, trace.PILOT, False)
    manifest["git"]["dirty"] = False
    (tmp_path / next(iter(trace.PILOT))).write_text("x")
    destination = tmp_path / "output"
    with pytest.raises(ValueError, match="Different ingredient"):
        with trace.native.staging(destination) as stage:
            trace.collect(tmp_path, manifest, stage, False)
    assert not destination.exists()


def test_pinned_source_must_be_an_ordinary_file(tmp_path):
    original = tmp_path / "original"
    original.write_bytes(b"expected")
    redirected = tmp_path / "redirected"
    redirected.symlink_to(original)
    pin = trace.native.fingerprint(original)["sha256"]
    assert trace.read_pinned(original, pin) == "expected"
    with pytest.raises(ValueError, match="Nonregular"):
        trace.read_pinned(redirected, pin)


def test_cli_does_not_publish_on_changed_input_or_overlap(tmp_path, monkeypatch):
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    (bundle / "manifest.json").write_text("{}")
    argv = [
        "trace",
        "--bundle",
        str(bundle),
        "--manifest-sha256",
        "unverified",
        "--queue",
        "queue",
        "--inventory",
        "inventory",
        "--output",
    ]
    for destination, error in (
        (tmp_path / "report", "Input changed"),
        (bundle / "bad", "overlaps"),
    ):
        monkeypatch.setattr(sys, "argv", [*argv, str(destination)])
        with pytest.raises(ValueError, match=error):
            trace.main()
        assert not destination.exists()
    destination = tmp_path / "pending"
    positions = destination / "positions.tsv"
    monkeypatch.setattr(sys, "argv", [*argv, str(destination), "--positions", str(positions)])
    with pytest.raises(ValueError, match="overlaps"):
        trace.main()
    assert not destination.exists()
