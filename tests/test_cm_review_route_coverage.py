"""Complete captured-table coverage for opt-in CM review inputs (#1594)."""

from copy import deepcopy

import pytest

from mediaingredientmech import cohort_packet as p
from mediaingredientmech import cohort_review_input as ri
from tests import test_cohort_packet as legacy
from tests import test_cohort_review_input as f

reviewed_writer = f.reviewed_writer
csv_state = f.csv_state


def selected_fixture(root, *, mode="changed", empty=False):
    manifest, captured, *_ = f.cm_fixture(root, mode=mode, local_status="UNMAPPED")
    if empty:
        f.put(manifest, captured, "routes", {"rows": []})
    selected, conserved = f.acquire(root, manifest, captured)
    return manifest, captured, selected, conserved


def validate(selected, conserved):
    return p._assemble_selected(
        selected,
        [row["source_position"] for row in selected["roster"]],
        conserved["counts"],
        review=True,
    )


def prepare_fixture(root, *, empty=True):
    manifest, _, selected, conserved = selected_fixture(root, empty=empty)
    # Pure join tests carry identical synthetic boundaries; real held guards are
    # exercised separately by the existing writer end-to-end fixture below.
    boundary = f.pin(root / "synthetic-runtime-and-writer", b"synthetic boundary")
    manifest["freshness"].update(runtime={"physical": boundary}, writer=boundary, metadata=[])
    review_raw = p.private_json(ri.envelope("cm", selected, conserved["counts"]))
    original_raw = p.canonical_json(manifest)
    objects = {"review_inputs": review_raw, "acquisition_source_manifest": original_raw}
    roles = {"review_inputs": "review_inputs", "acquisition_source_manifest": "cohort_manifest"}
    refs = {
        key: f.pin(root / "acquired" / (p.content_sha256(raw) + ".blob"), raw)
        for key, raw in objects.items()
    }
    acquired = {
        "schema": "mim-cohort-packet-manifest/v2",
        **p.GATES,
        "private_object_encoding": {"review_inputs": p.PRIVATE_JSON_DOMAIN},
        "objects": {
            roles[key]: dict(ref, path=ref["sha256"] + ".blob") for key, ref in refs.items()
        },
    }
    objects["acquisition_manifest"] = p.canonical_json(acquired)
    refs["acquisition_manifest"] = f.pin(
        root / "acquired" / "MANIFEST.json", objects["acquisition_manifest"]
    )
    prepare = dict(
        manifest,
        contract=ri.CM_SELECTED,
        inputs=refs,
        expected=conserved["counts"],
        provenance=[f.pin(root / "audit.json", b"synthetic audit")],
    )
    return prepare, objects, conserved


def test_complete_table_and_duplicate_genuine_rows_are_preserved(tmp_path):
    manifest, captured, *_ = f.cm_fixture(tmp_path, mode="multi")
    table = f.read(manifest, captured, "routes")
    table["scope"] = "complete synthetic publication, including unselected rows"
    table["rows"][0]["original_predicate"] = "skos:relatedMatch"
    table["rows"].insert(1, deepcopy(table["rows"][0]))
    table["rows"].append(
        {"owner": {"path": "data/unselected.yaml", "sha256": "a" * 64}, "evidence": []}
    )
    f.put(manifest, captured, "routes", table)
    selected, conserved = f.acquire(tmp_path, manifest, captured)
    value = selected["publication_routes"]
    assert value["raw_utf8"].encode() == captured[manifest["inputs"]["routes"]["path"]]
    assert value["source"] == manifest["inputs"]["routes"]
    assert [r["pointer"] for r in value["coverage"][0]["routes"]] == ["/rows/0", "/rows/1"]
    assert value["coverage"][0]["routes"][0]["complete_row"] == table["rows"][0]
    assert [r["pointer"] for r in selected["routes"]] == ["/rows/0", "/rows/1", "/rows/2"]
    assert all(r["status"] == "PRESENT_IN_CAPTURED_ROUTE_TABLE" for r in value["coverage"])
    assert validate(selected, conserved) == conserved


@pytest.mark.parametrize(
    "mode,number", [("changed", 1), ("multi", 2), ("mixed", 1), ("zero", 0), ("unbound", 0)]
)
def test_absence_is_relative_to_exact_table_and_only_bound_candidates(tmp_path, mode, number):
    _, _, selected, conserved = selected_fixture(tmp_path, mode=mode, empty=True)
    value = selected["publication_routes"]
    assert len(value["coverage"]) == number
    assert selected["routes"] == []
    for entry in value["coverage"]:
        assert entry["status"] == "ABSENT_FROM_CAPTURED_ROUTE_TABLE"
        assert entry["routes"] == []
        assert entry["scope"] == "EXACT_CAPTURED_TABLE_ONLY"
        assert entry["scientific_support"] is False
        assert entry["current_owner_selection"] is None
    assert validate(selected, conserved) == conserved


@pytest.mark.parametrize("mutation", ["stale_only", "exact_and_stale"])
def test_stale_matching_path_never_counts_as_absent(tmp_path, mutation):
    manifest, captured, *_ = f.cm_fixture(tmp_path)
    table = f.read(manifest, captured, "routes")
    stale = deepcopy(table["rows"][0])
    stale["owner"]["sha256"] = "a" * 64
    table["rows"] = [stale] if mutation == "stale_only" else table["rows"] + [stale]
    f.put(manifest, captured, "routes", table)
    with pytest.raises(ValueError, match="Stale captured publication route owner"):
        f.acquire(tmp_path, manifest, captured)


@pytest.mark.parametrize(
    "mutation",
    [
        "false_absence",
        "missing",
        "extra",
        "duplicate",
        "foreign",
        "owner_hash",
        "owner_path",
        "support",
        "selection",
        "scope",
        "extra_field",
        "schema",
        "raw",
        "source_hash",
        "source_bytes",
        "row_evidence",
        "row_field",
        "pointer",
        "missing_route",
        "extra_route",
        "route_evidence",
    ],
)
def test_coverage_is_reconstructed_not_trusted(tmp_path, mutation):
    _, _, selected, conserved = selected_fixture(tmp_path)
    value = selected["publication_routes"]
    entry = value["coverage"][0]
    if mutation == "false_absence":
        entry.update(status="ABSENT_FROM_CAPTURED_ROUTE_TABLE", routes=[])
    elif mutation == "missing":
        value["coverage"] = []
    elif mutation in {"extra", "duplicate"}:
        value["coverage"].append(deepcopy(entry))
        if mutation == "extra":
            value["coverage"][-1]["owner_path"] = "data/extra.yaml"
    elif mutation == "foreign":
        entry["owner_path"] = "data/foreign.yaml"
    elif mutation == "owner_hash":
        entry["owner"]["sha256"] = "a" * 64
    elif mutation == "owner_path":
        entry["owner"]["path"] = str(tmp_path / "wrong.yaml")
    elif mutation == "support":
        entry["scientific_support"] = True
    elif mutation == "selection":
        entry["current_owner_selection"] = entry["owner_path"]
    elif mutation == "scope":
        entry["scope"] = "NO_PUBLICATION_EVIDENCE_EXISTS"
    elif mutation == "extra_field":
        entry["source_approval"] = True
    elif mutation == "schema":
        value["schema"] = "another-domain"
    elif mutation == "raw":
        value["raw_utf8"] += " "
    elif mutation == "source_hash":
        value["source"]["sha256"] = "a" * 64
    elif mutation == "source_bytes":
        value["source"]["bytes"] += 1
    elif mutation == "row_evidence":
        entry["routes"][0]["complete_row"]["evidence"] = []
    elif mutation == "row_field":
        entry["routes"][0]["complete_row"]["invented"] = True
    elif mutation == "pointer":
        entry["routes"][0]["pointer"] = "/rows/1"
    elif mutation == "missing_route":
        selected["routes"] = []
    elif mutation == "extra_route":
        selected["routes"].append(deepcopy(selected["routes"][0]))
    else:
        selected["routes"][0]["evidence"] = []
    with pytest.raises(ValueError):
        validate(selected, conserved)


def test_original_table_pin_cannot_be_replaced_with_an_empty_table(tmp_path):
    prepare, objects, _ = prepare_fixture(tmp_path, empty=False)
    value = p.read_private_json(objects["review_inputs"])
    selected = value["selected"]
    empty = p.canonical_json({"rows": []})
    selected["publication_routes"] = ri.cm_publication_routes(
        f.pin(tmp_path / "forged-empty.json", empty),
        empty.decode(),
        [g["candidates"] for g in selected["review_candidates"]],
    )
    selected["routes"] = []
    value["counts"]["routes"] = 0
    prepare["expected"]["routes"] = 0
    objects["review_inputs"] = p.private_json(value)
    ref = f.pin(
        tmp_path / "acquired" / (p.content_sha256(objects["review_inputs"]) + ".blob"),
        objects["review_inputs"],
    )
    prepare["inputs"]["review_inputs"] = ref
    packet = p.read_json(objects["acquisition_manifest"])
    packet["objects"]["review_inputs"] = dict(ref, path=ref["sha256"] + ".blob")
    objects["acquisition_manifest"] = p.canonical_json(packet)
    prepare["inputs"]["acquisition_manifest"] = f.pin(
        tmp_path / "acquired" / "MANIFEST.json", objects["acquisition_manifest"]
    )
    captured = {prepare["inputs"][role]["path"]: raw for role, raw in objects.items()}
    with pytest.raises(ValueError, match="Original publication route source differs"):
        ri.prepare_inputs(prepare, captured)


@pytest.mark.parametrize("mutation", ["none", "input_bytes", "conservation"])
def test_pair_reconstructs_prepared_input_bytes_and_conservation(tmp_path, mutation):
    prepare, objects, conserved = prepare_fixture(tmp_path)
    if mutation == "input_bytes":
        objects["review_inputs"] += b" "
    elif mutation == "conservation":
        conserved["cases"][0]["source_id"] = "invented"
    if mutation == "none":
        ri.validate_cm_prepared_packet(prepare, objects, conserved)
    else:
        with pytest.raises(ValueError, match="Prepared CM .* differ"):
            ri.validate_cm_prepared_packet(prepare, objects, conserved)


def test_legacy_positive_contract_still_refuses_missing_routes():
    selected, expected = legacy.synthetic()
    selected["routes"] = []
    with pytest.raises(ValueError, match="Current owner route coverage differs"):
        p.assemble_selected(selected, [7], expected)


@pytest.mark.parametrize("status", ["UNMAPPED", "PENDING_REVIEW"])
@pytest.mark.parametrize("mapping", ["null", "absent"])
def test_real_writer_empty_table_local_owner_acquire_prepare_pair(
    tmp_path, monkeypatch, reviewed_writer, status, mapping
):
    original = f.cm_fixture

    def empty_routes(*args, **kwargs):
        manifest, captured, *rest = original(*args, **kwargs)
        f.put(manifest, captured, "routes", {"rows": []})
        return manifest, captured, *rest

    monkeypatch.setattr(f, "cm_fixture", empty_routes)
    f.test_real_writer_new_acquire_prepare_pair_end_to_end(
        tmp_path, monkeypatch, reviewed_writer, "cm", "changed", status, mapping
    )
    parent = tmp_path / "current-cohort-acquisition-review-synthetic"
    objects, _ = p.packet_objects(f.disk_ref(parent / "prepared" / "MANIFEST.json"))
    selected = p.read_private_json(objects["review_inputs"])["selected"]
    assert selected["routes"] == []
    assert len(selected["publication_routes"]["coverage"]) == 1
    entry = selected["publication_routes"]["coverage"][0]
    assert entry["status"] == "ABSENT_FROM_CAPTURED_ROUTE_TABLE"
    assert (
        entry["owner"]["sha256"]
        == selected["review_candidates"][0]["candidates"][0]["current_owner_ref"]["sha256"]
    )
    assert p.read_json(selected["publication_routes"]["raw_utf8"].encode()) == {"rows": []}


@pytest.mark.parametrize("role", ["conservation", "review_inputs"])
def test_real_pair_refuses_readdressed_forged_packet_before_output(
    tmp_path, monkeypatch, reviewed_writer, role
):
    f.test_real_writer_new_acquire_prepare_pair_end_to_end(
        tmp_path, monkeypatch, reviewed_writer, "cm", "changed", "UNMAPPED", "null"
    )
    parent = tmp_path / "current-cohort-acquisition-review-synthetic"
    original = parent / "prepared"
    packet = p.read_json((original / "MANIFEST.json").read_bytes())
    objects, _ = p.packet_objects(f.disk_ref(original / "MANIFEST.json"))
    value = p.read_private_json(objects[role])
    if role == "conservation":
        value["cases"][0]["source_id"] = "invented source"
    else:
        entry = value["selected"]["publication_routes"]["coverage"][0]
        entry.update(status="ABSENT_FROM_CAPTURED_ROUTE_TABLE", routes=[])
    objects[role] = p.private_json(value)
    # A synthetic adversary readdresses the complete packet consistently. The
    # original prepare manifest, acquisition and current inputs stay unchanged.
    forged = parent / "forged"
    forged.mkdir(mode=0o700)
    for name, raw in objects.items():
        path = forged / (p.content_sha256(raw) + ".blob")
        path.write_bytes(raw)
        packet["objects"][name] = dict(f.disk_ref(path), path=path.name)
    (forged / "COMMAND.json").write_bytes((original / "COMMAND.json").read_bytes())
    (forged / "MANIFEST.json").write_bytes(p.canonical_json(packet))
    # The forged packet passes its own content addressing; provenance still
    # prevents it from becoming a paired review of different captured inputs.
    p.packet_objects(f.disk_ref(forged / "MANIFEST.json"))
    output = parent / "forged-paired"
    with pytest.raises(ValueError, match="Prepared CM .* differ"):
        p.run_pair(
            f.disk_ref(forged / "MANIFEST.json"),
            f.disk_ref(tmp_path / "primary.json"),
            f.disk_ref(tmp_path / "skeptic.json"),
            output,
        )
    assert not output.exists()
