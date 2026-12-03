"""KG acquisition conserves native-shaped source/provider/owner provenance (#1431)."""

import csv
import io
import json
import os
from copy import deepcopy
from pathlib import Path

import pytest

from mediaingredientmech import cohort_packet as p
from tests import test_cohort_packet as packet
from tests.test_cohort_acquisition import SyntheticHeldSource, tsv

reviewed_writer = packet.reviewed_writer


@pytest.fixture(autouse=True)
def _fresh_acquisition_csv_state():
    previous = csv.field_size_limit(131072)
    try:
        yield
    finally:
        csv.field_size_limit(previous)


@pytest.mark.parametrize("during_read", [False, True])
def test_kg_csv_state_remains_strict(tmp_path, monkeypatch, during_read):
    manifest, captured, _, _ = fixture(tmp_path)
    if during_read:
        original = p.kg_stream_rows

        def mutate_after_read(stream):
            yield from original(stream)
            csv.field_size_limit(131073)

        monkeypatch.setattr(p, "kg_stream_rows", mutate_after_read)
    else:
        csv.field_size_limit(131073)
    with pytest.raises(ValueError, match="CSV field limit changed"):
        acquire(tmp_path, manifest, captured)
    assert csv.field_size_limit() == 131073


def fixture(root, *, owners=1, origin=False, providers=1):
    previous, _ = packet.kg_synthetic(multiple=owners == 2)
    source = previous["selected"][0]
    candidates = source["owner_candidates"] if owners else []
    captured = {}

    def ref(name, raw):
        path = str(root / "inputs" / name)
        captured[path] = raw
        return {"path": path, "sha256": p.content_sha256(raw), "bytes": len(raw)}

    def obj(name, value):
        return ref(name, p.canonical_json(value))

    deltas, historical, current = [], [], []
    original_owners = []
    for i, candidate in enumerate(candidates):
        delta = deepcopy(candidate["owner_pair"])
        delta["pair_id"] = "pair-" + str(i)
        delta["historical_owner_path"] = f"data/owner-{i}.yaml"
        for label, side in (("historical", "before"), ("current", "after")):
            raw = candidate[label + "_owner_raw"].encode()
            path = root / (
                f"inputs/old-{i}.yaml" if side == "before" else f"authoritative/data/owner-{i}.yaml"
            )
            captured[str(path)] = raw
            pin = {"path": str(path), "sha256": p.content_sha256(raw), "bytes": len(raw)}
            delta[side] = pin
            (historical if side == "before" else current).append(pin)
        deltas.append(delta)
        original_owners.append(
            {"path": delta["historical_owner_path"], "sha256": delta["before"]["sha256"]}
        )
    provider = {
        "case_id": "original-case",
        "source_case_id": "kg:one",
        "source": "provider-a",
        "original_kg_entry": {"owners": original_owners},
        "full_negative": ["retained"],
    }
    provider_rows = [provider]
    if providers == 2:
        provider_rows.append(dict(provider, case_id="second-case", source="provider-b"))
    providers_ref = obj("providers.json", provider_rows)
    decision = {
        "case_id": "original-case",
        "case_input_sha256": "b" * 64,
        "disposition": "WITHHOLD",
        "reason": "Complete original scientific hold",
    }
    decisions = [dict(decision, case_id=x["case_id"]) for x in provider_rows]
    context = {
        "origin_cores": {"decisions": {"decisions": decisions}},
        "original_origin_accounting": [],
        "legacy_plan": {"records": [], "bindings": []},
    }
    origin_ids, origins, documents = [], {}, []
    if origin:
        oid = "w01::original-proposal"
        core = {
            "proposals": [{"proposal_id": "original-proposal", "complete": ["all", "evidence"]}]
        }
        doc = obj("declared-proposal-core.json", core)
        documents.append(doc)
        accounting = {"origin_id": oid, "operation_id": "operation", "status": "held"}
        context["original_origin_accounting"] = [accounting]
        context["legacy_plan"] = {
            "records": [
                {
                    "operation_id": "operation",
                    "origins": [
                        {
                            "proposal_id": "original-proposal",
                            "worker_slot": "worker-01",
                            "proposal_binding": "declared-binding",
                            "head_sha": "a" * 40,
                        }
                    ],
                }
            ],
            "bindings": [
                {
                    "binding_id": "declared-binding",
                    "role": "proposal",
                    "published_head": "a" * 40,
                    "sha256": doc["sha256"],
                }
            ],
        }
        context["origin_cores"]["declared-binding"] = core
        origins[oid] = {
            "original_origin_sha256": p.digest(accounting),
            "operation_id": "operation",
            "historical_status": "held",
        }
        origin_ids = [oid]
    context_ref = obj("context.json", context)
    node = {
        "source_id": "kg:one",
        "source_label": "Literal supplied material",
        "original_case_ids_json": json.dumps([x["case_id"] for x in provider_rows]),
        "providers_json": json.dumps([x["source"] for x in provider_rows]),
        "untouched_empty": "",
        "negative_evidence_json": '{"uncertain":true}',
    }
    nodes = [dict(node, source_id="other:" + str(n)) for n in range(1, 8)] + [node]
    nodes_ref = ref("nodes.tsv", tsv(nodes))
    occurrence = source["occurrences"][0]["whole_row"]
    occurrence_rows = [dict(occurrence, provider=x["source"]) for x in provider_rows]
    occurrences_ref = ref(
        "occurrences.tsv", tsv([dict(occurrence_rows[0], source_id="kg:other"), *occurrence_rows])
    )
    joins = [
        {
            "kind": "occurrences",
            "native_position": 9 + n,
            "original_position": n,
            "original_table": "original.tsv",
            "original_sha256": occurrences_ref["sha256"],
        }
        for n in range(1, providers + 2)
    ]
    readiness = dict(
        previous["roster"][0],
        family="kg",
        current_scientific_assessment=False,
        source_row_canonical_sha256=p.digest(node),
        source_table=nodes_ref,
        original_provider_case_ids=[x["case_id"] for x in provider_rows],
        providers=[x["source"] for x in provider_rows],
        occurrence_count=providers,
        native_occurrence_positions_sha256=p.digest(list(range(11, 11 + providers))),
        original_origin_obligations=origin_ids,
    )
    readiness["historical_KG_provider_context"] = [
        {
            "case_id": x["case_id"],
            "current_source_approval": False,
            "input": providers_ref,
            "pointer": f"/{i}",
            "provider": x["source"],
        }
        for i, x in enumerate(provider_rows)
    ]
    readiness["original_case_obligations"] = [
        {
            "case_id": x["case_id"],
            "original_sha256": "b" * 64,
            "full_original_decision_ref": dict(
                context_ref, json_pointer=f"/origin_cores/decisions/decisions/{i}"
            ),
        }
        for i, x in enumerate(provider_rows)
    ]
    readiness["historical_owner_candidates"] = [
        {
            "selected_current_owner": False,
            "original_case_id": x["case_id"],
            "historical_owner_path": d["historical_owner_path"],
            "historical_owner_sha256": d["before"]["sha256"],
            "current_owner": {"path": f"data/owner-{i}.yaml", "sha256": d["after"]["sha256"]},
            "historical_native_review_rows_ref": {
                "input": providers_ref,
                "pointer": f"/{j}/original_kg_entry/owners",
            },
        }
        for j, x in enumerate(provider_rows)
        for i, d in enumerate(deltas)
    ]
    inputs = {
        "provider_cases": providers_ref,
        "context": context_ref,
        "readiness": obj("readiness.json", [readiness]),
        "owner_deltas": obj("deltas.json", deltas),
        "origins": obj("origins.json", origins),
        "position_map": obj("positions.json", joins),
    }
    files = {
        name: {k: r[k] for k in ("sha256", "bytes")}
        for name, r in [
            ("source-nodes.tsv", nodes_ref),
            ("kg-provider-cases.json", providers_ref),
            ("combined-position-map.json", inputs["position_map"]),
        ]
    }
    inputs["source_manifest"] = obj("producer.json", {"files": files})
    inputs["review_coverage"] = obj("review-coverage.json", {"cases": []})
    expected = {
        "cases": 1,
        "occurrences": providers,
        "provider_cases": providers,
        "historical_decisions": providers,
        "origin_proposals": int(origin),
        "owner_pairs": owners,
        "owner_candidate_links": owners * providers,
    }
    spec = {
        "policy": p.KG_ACQUIRE_POLICY,
        "exclusions": {"root": str(root), "rosters": [], "acquired": []},
        "carriers": {"nodes": nodes_ref, "occurrences": occurrences_ref},
        "occurrence_table": "original.tsv",
        "historical_documents": documents,
        "historical_owners": historical,
    }
    manifest = {
        "positions": [8],
        "inputs": inputs,
        "acquisition": spec,
        "current_owners": current,
        "expected": expected,
        "freshness": {"git": {"root": str(root / "authoritative")}},
        "output": str(root / "current-cohort-acquisition-kg-test" / "packet"),
    }
    return manifest, captured, node, decision


def acquire(root, manifest, captured):
    streams = {
        r["path"]: SyntheticHeldSource(root / f"stream-{i}", captured[r["path"]])
        for i, r in enumerate(manifest["acquisition"]["carriers"].values())
    }
    try:
        return p.acquire_kg_selected(manifest, captured, streams)
    finally:
        for stream in streams.values():
            os.close(stream.fd)


@pytest.mark.parametrize("owners", [0, 1, 2])
@pytest.mark.parametrize("origin", [False, True])
@pytest.mark.parametrize("providers", [1, 2])
def test_complete_kg_acquisition_preserves_holds_candidates_and_declared_origins(
    tmp_path, owners, origin, providers
):
    manifest, captured, node, decision = fixture(
        tmp_path, owners=owners, origin=origin, providers=providers
    )
    result, conserved = acquire(tmp_path, manifest, captured)
    selected = result["selected"][0]
    assert selected["complete_source_node"] == node
    assert selected["original_decisions"][0]["payload"] == decision
    assert len(selected["owner_candidates"]) == owners * providers
    assert (
        len(selected["original_provider_cases"]) == len(selected["original_decisions"]) == providers
    )
    assert len(selected["occurrences"]) == providers
    assert selected["current_owner_selection"] is None
    assert (selected["owner_pair"] is None) == (owners != 1)
    assert len(selected["original_origins"]) == int(origin)
    assert conserved["counts"] == manifest["expected"]
    assert result["result"]["scientific_assessment"] is False
    assert result["result"]["native_call"] is False
    for role, result_role in (("selected", "selected"), ("extraction_inputs", "inputs")):
        raw = p.canonical_json(result[role]) + b"\n"
        assert result["result"]["outputs"][result_role]["sha256"] == p.content_sha256(raw)
    _, owner_payloads = p.assemble_kg(result, [8], manifest["expected"])
    assert len(owner_payloads) == owners


def rewrite(manifest, captured, role, mutation):
    path = manifest["inputs"][role]["path"]
    value = p.read_json(captured[path])
    mutation(value)
    captured[path] = p.canonical_json(value)


def deferred_fixture(root, *, supplemental=False, owners=1):
    """Native original-universe shape, without an invented legacy operation (#1578)."""
    manifest, captured, node, decision = fixture(root, origin=True, owners=owners)
    context = p.read_json(captured[manifest["inputs"]["context"]["path"]])
    oid = "w01::original-proposal"
    bid = "w01-gyps-proposals" if supplemental else "w01-proposals"
    core = context["origin_cores"].pop("declared-binding")
    context["origin_cores"][bid] = core
    accounting = {
        "origin_id": oid,
        "status": "deferred",
        "missing_requirement": "Preserve the unresolved original qualification",
        "evidence_refs": [{"path": "original/reconciliation.json", "sha256": "e" * 64}],
    }
    context["original_origin_accounting"] = [accounting]
    context["legacy_plan"]["records"] = []
    context["legacy_plan"]["intake_heads"] = {"worker-01": "a" * 40}
    context["legacy_plan"]["bindings"][0].update(
        binding_id=bid,
        path="original/proposals.json",
        published_path="original/proposals.json",
    )
    context["original_origin_proof"] = {
        "structurally_complete": True,
        "scientific_approval": False,
        "application_authorized": False,
        "evidence_sha256": {"original/reconciliation.json": "e" * 64},
    }
    obligation = {
        "original_origin_sha256": p.digest(accounting),
        "operation_id": None,
        "historical_status": "deferred",
        "historical_evidence_refs": deepcopy(accounting["evidence_refs"]),
        "historical_missing_requirement": accounting["missing_requirement"],
    }
    for role, value in (("context", context), ("origins", {oid: obligation})):
        pin = manifest["inputs"][role]
        captured[pin["path"]] = p.canonical_json(value)
        pin.update(sha256=p.content_sha256(captured[pin["path"]]), bytes=len(captured[pin["path"]]))
    readiness_pin = manifest["inputs"]["readiness"]
    readiness = p.read_json(captured[readiness_pin["path"]])
    for row in readiness:
        for original in row["original_case_obligations"]:
            original["full_original_decision_ref"].update(manifest["inputs"]["context"])
    captured[readiness_pin["path"]] = p.canonical_json(readiness)
    readiness_pin.update(
        sha256=p.content_sha256(captured[readiness_pin["path"]]),
        bytes=len(captured[readiness_pin["path"]]),
    )
    return manifest, captured, node, decision


@pytest.mark.parametrize("supplemental", [False, True])
@pytest.mark.parametrize("owners", [0, 1, 2])
def test_deferred_origin_preserves_complete_originals_without_acceptance(
    tmp_path, supplemental, owners
):
    manifest, captured, _, _ = deferred_fixture(tmp_path, supplemental=supplemental, owners=owners)
    context = p.read_json(captured[manifest["inputs"]["context"]["path"]])
    obligation = p.read_json(captured[manifest["inputs"]["origins"]["path"]])[
        "w01::original-proposal"
    ]
    result, conserved = acquire(tmp_path, manifest, captured)
    origin = result["selected"][0]["original_origins"][0]
    assert origin["original_accounting"] == context["original_origin_accounting"][0]
    assert "operation_id" not in origin["original_accounting"]
    assert origin["operation_id"] is None and origin["current_owner_selection"] is None
    assert all(origin[k] is value for k, value in p.GATES.items())
    assert origin["historical_obligation"] == obligation
    binding = context["legacy_plan"]["bindings"][0]
    assert origin["proposal_binding"] == binding
    assert origin["proposal"] == context["origin_cores"][binding["binding_id"]]["proposals"][0]
    assert origin["proposal_pointer"] == f'/origin_cores/{binding["binding_id"]}/proposals/0'
    assert conserved["counts"] == manifest["expected"]
    p.assemble_kg(result, [8], manifest["expected"])


@pytest.mark.parametrize(
    "change",
    [
        "accounting-hash",
        "accounting-status",
        "obligation-status",
        "operation-false",
        "operation-empty",
        "operation-string",
        "accounting-operation-null",
        "accounting-operation-false",
        "accounting-operation-string",
        "evidence-empty",
        "evidence-changed",
        "evidence-missing",
        "evidence-null",
        "evidence-invalid-hash",
        "proof-incomplete",
        "proof-science",
        "proof-application",
        "binding-role",
        "binding-head",
        "head-missing",
        "worker-missing",
        "binding-missing",
        "binding-duplicate",
        "foreign-worker",
        "invalid-binding-name",
        "proposal-missing",
        "proposal-repeated",
        "ambiguous-core",
        "operation-claimed",
        "document-missing",
        "document-hash",
        "captured-bytes",
        "context-core",
    ],
)
def test_deferred_origin_refuses_changed_or_unqualified_lineage(tmp_path, change):
    manifest, captured, _, _ = deferred_fixture(tmp_path)
    context = p.read_json(captured[manifest["inputs"]["context"]["path"]])
    oid = "w01::original-proposal"
    obligation = p.read_json(captured[manifest["inputs"]["origins"]["path"]])[oid]
    accounting = context["original_origin_accounting"][0]
    plan = context["legacy_plan"]
    binding = plan["bindings"][0]
    core = context["origin_cores"]["w01-proposals"]
    proof = context["original_origin_proof"]
    documents = {x["sha256"]: x for x in manifest["acquisition"]["historical_documents"]}
    if change == "accounting-hash":
        obligation["original_origin_sha256"] = "0" * 64
    elif change == "accounting-status":
        accounting["status"] = "apply"
    elif change == "obligation-status":
        obligation["historical_status"] = "retired"
    elif change.startswith("operation-") and change != "operation-claimed":
        obligation["operation_id"] = {
            "operation-false": False,
            "operation-empty": "",
            "operation-string": "op",
        }[change]
    elif change.startswith("accounting-operation-"):
        accounting["operation_id"] = {
            "accounting-operation-null": None,
            "accounting-operation-false": False,
            "accounting-operation-string": "op",
        }[change]
    elif change == "evidence-empty":
        accounting["evidence_refs"] = []
    elif change == "evidence-changed":
        accounting["evidence_refs"][0]["sha256"] = "d" * 64
    elif change == "evidence-missing":
        proof["evidence_sha256"] = {}
    elif change in {"evidence-null", "evidence-invalid-hash"}:
        value = None if change == "evidence-null" else "invalid"
        accounting["evidence_refs"][0]["sha256"] = value
        proof["evidence_sha256"]["original/reconciliation.json"] = value
    elif change.startswith("proof-"):
        key = {
            "proof-incomplete": "structurally_complete",
            "proof-science": "scientific_approval",
            "proof-application": "application_authorized",
        }[change]
        proof[key] = not proof[key]
    elif change == "binding-role":
        binding["role"] = "review"
    elif change == "binding-head":
        binding["published_head"] = "b" * 40
    elif change == "head-missing":
        binding["published_head"] = None
    elif change == "worker-missing":
        plan["intake_heads"] = {}
    elif change == "binding-missing":
        plan["bindings"] = []
    elif change == "binding-duplicate":
        plan["bindings"].append(deepcopy(binding))
    elif change in {"foreign-worker", "invalid-binding-name"}:
        bid = "w02-proposals" if change == "foreign-worker" else "w01-guess-proposals"
        binding["binding_id"] = bid
        context["origin_cores"][bid] = core
    elif change == "proposal-missing":
        core["proposals"] = []
    elif change == "proposal-repeated":
        core["proposals"].append(deepcopy(core["proposals"][0]))
    elif change == "ambiguous-core":
        plan["bindings"].append(dict(binding, binding_id="w01-gyps-proposals"))
        context["origin_cores"]["w01-gyps-proposals"] = deepcopy(core)
    elif change == "operation-claimed":
        plan["records"] = [
            {
                "operation_id": "undeclared",
                "origins": [{"worker_slot": "worker-01", "proposal_id": "original-proposal"}],
            }
        ]
    elif change == "document-missing":
        documents.clear()
    elif change == "document-hash":
        binding["sha256"] = "0" * 64
    elif change == "captured-bytes":
        captured[next(iter(documents.values()))["path"]] += b" "
    else:
        core["proposals"][0]["complete"] = ["changed"]
    if change != "accounting-hash":
        # Re-pin only to isolate structural guards, rather than merely testing SHA drift.
        obligation["original_origin_sha256"] = p.digest(accounting)
    with pytest.raises((ValueError, KeyError, TypeError)):
        p.kg_origin(oid, obligation, context, documents, captured)


@pytest.mark.parametrize(
    "change,error",
    [
        ("missing", "Missing KG occurrence join"),
        ("duplicate", "Duplicate KG original occurrence"),
        ("foreign", "Foreign KG occurrence join"),
        ("wrong-pin", "KG occurrence carrier pin differs"),
        ("native-duplicate", "Duplicate global combined occurrence"),
        ("foreign-table-collision", "Duplicate global combined occurrence"),
    ],
)
def test_occurrence_join_refusals(tmp_path, change, error):
    manifest, captured, _, _ = fixture(tmp_path)

    def mutate(rows):
        if change == "missing":
            rows.pop()
        elif change == "duplicate":
            rows.append(dict(rows[0], native_position=25))
        elif change == "foreign":
            rows.append(dict(rows[0], original_position=9, native_position=19))
        elif change == "wrong-pin":
            rows[0]["original_sha256"] = "0" * 64
        elif change == "foreign-table-collision":
            rows.append(dict(rows[0], original_table="foreign.tsv"))
        else:
            rows[1]["native_position"] = rows[0]["native_position"]

    rewrite(manifest, captured, "position_map", mutate)
    with pytest.raises(ValueError, match=error):
        acquire(tmp_path, manifest, captured)


@pytest.mark.parametrize(
    "change,error",
    [
        ("provider-missing", "KG provider omitted/repeated"),
        ("provider-source", "KG provider source/position differs"),
        ("provider-pin", "KG provider input binding differs"),
        ("owner-missing", "KG original owner candidate coverage differs"),
        ("owner-foreign-pointer", "KG owner/provider pointer lineage differs"),
        ("decision-missing", "KG historical decision coverage differs"),
        ("decision-pin", "KG historical decision input differs"),
        ("decision-payload", "KG whole historical decision differs"),
        ("current-approved", "KG readiness includes another family or current approval"),
    ],
)
def test_provider_owner_decision_and_approval_refusals(tmp_path, change, error):
    manifest, captured, _, _ = fixture(tmp_path)

    def mutate(rows):
        row = rows[0]
        if change == "provider-missing":
            row["historical_KG_provider_context"] = []
        elif change == "provider-source":
            row["historical_KG_provider_context"][0]["provider"] = "other"
        elif change == "provider-pin":
            row["historical_KG_provider_context"][0]["input"]["sha256"] = "0" * 64
        elif change == "owner-missing":
            row["historical_owner_candidates"] = []
        elif change == "owner-foreign-pointer":
            row["historical_owner_candidates"][0]["historical_native_review_rows_ref"][
                "pointer"
            ] = "/elsewhere"
        elif change == "decision-missing":
            row["original_case_obligations"] = []
        elif change == "decision-pin":
            row["original_case_obligations"][0]["full_original_decision_ref"]["sha256"] = "0" * 64
        elif change == "decision-payload":
            row["original_case_obligations"][0]["original_sha256"] = "0" * 64
        else:
            row["current_owner_selection"] = "invented"

    rewrite(manifest, captured, "readiness", mutate)
    with pytest.raises(ValueError, match=error):
        acquire(tmp_path, manifest, captured)


@pytest.mark.parametrize(
    "change", ["binding-role", "binding-head", "operation", "core", "owner-bytes"]
)
def test_original_origin_and_owner_content_refusals(tmp_path, change):
    manifest, captured, _, _ = fixture(tmp_path, origin=True)
    if change == "owner-bytes":
        captured[manifest["current_owners"][0]["path"]] += b"# drift\n"
    else:

        def mutate(value):
            if change == "binding-role":
                value["legacy_plan"]["bindings"][0]["role"] = "not-proposal"
            elif change == "binding-head":
                value["legacy_plan"]["bindings"][0]["published_head"] = "b" * 40
            elif change == "operation":
                value["original_origin_accounting"][0]["operation_id"] = "other"
            else:
                value["origin_cores"]["declared-binding"]["proposals"][0]["complete"] = []

        rewrite(manifest, captured, "context", mutate)
    with pytest.raises(ValueError, match="KG (original|proposal|owner)"):
        acquire(tmp_path, manifest, captured)


def test_kg_prior_rosters_are_ignored_inclusive_and_repeated_case_is_refused(tmp_path):
    manifest, captured, _, _ = fixture(tmp_path)
    parent = tmp_path / "current-kg-prior"
    parent.mkdir()
    (parent / ".gitignore").write_text("ROSTER.json\n")
    path = parent / "ROSTER.json"
    raw = p.canonical_json([{"source_position": 8}])
    path.write_bytes(raw)
    pin = {"path": str(path), "sha256": p.content_sha256(raw), "bytes": len(raw)}
    manifest["acquisition"]["exclusions"]["rosters"] = [pin]
    captured[str(path)] = raw
    p.check_acquisition_namespace(manifest["acquisition"], Path(manifest["output"]))
    with pytest.raises(ValueError, match="KG case already reserved"):
        acquire(tmp_path, manifest, captured)
    hidden = parent / ".hidden"
    hidden.mkdir()
    (hidden / "ROSTER.json").write_text("[]")
    p.check_acquisition_namespace(manifest["acquisition"], Path(manifest["output"]))
    unlisted = tmp_path / "current-kg-other-assignment"
    unlisted.mkdir()
    (unlisted / "ROSTER.json").write_text("[]")
    with pytest.raises(ValueError, match="namespace"):
        p.check_acquisition_namespace(manifest["acquisition"], Path(manifest["output"]))


def add_prior_roster(manifest, captured, root, kind, position):
    """Bind a complete prior reservation without normalizing its coordinate (#1576)."""
    raw = p.canonical_json([{"source_position": position}])
    digest = p.content_sha256(raw)
    if kind == "legacy":
        path = root / "current-kg-prior" / "ROSTER.json"
    else:
        path = root / "current-cohort-acquisition-kg-prior" / "packet" / (digest + ".blob")
    pin = {"path": str(path), "sha256": digest, "bytes": len(raw)}
    captured[str(path)] = raw
    if kind == "legacy":
        manifest["acquisition"]["exclusions"]["rosters"] = [pin]
    else:
        prior = {
            "schema": "mim-cohort-packet-manifest/v2",
            **p.GATES,
            "objects": {"roster": dict(pin, path=path.name)},
        }
        prior_path = path.parent / "MANIFEST.json"
        prior_raw = p.canonical_json(prior)
        captured[str(prior_path)] = prior_raw
        manifest["acquisition"]["exclusions"]["acquired"] = [
            {
                "manifest": {
                    "path": str(prior_path),
                    "sha256": p.content_sha256(prior_raw),
                    "bytes": len(prior_raw),
                },
                "roster": pin,
            }
        ]


@pytest.mark.parametrize("kind", ["legacy", "acquired"])
@pytest.mark.parametrize("position", ["8", 8.0, True, False, 0, -1, None, [], {}])
def test_malformed_prior_coordinates_refuse_without_coercion(tmp_path, kind, position):
    manifest, captured, _, _ = fixture(tmp_path)
    add_prior_roster(manifest, captured, tmp_path, kind, position)
    with pytest.raises(ValueError, match="KG prior position: invalid integer"):
        acquire(tmp_path, manifest, captured)
    assert not Path(manifest["output"]).exists()


@pytest.mark.parametrize("kind", ["legacy", "acquired"])
def test_valid_prior_reservations_preserve_the_selected_boundary(tmp_path, kind):
    manifest, captured, _, _ = fixture(tmp_path)
    add_prior_roster(manifest, captured, tmp_path, kind, 8)
    with pytest.raises(ValueError, match="KG case already reserved"):
        acquire(tmp_path, manifest, captured)
    add_prior_roster(manifest, captured, tmp_path, kind, 9)
    data, _ = acquire(tmp_path, manifest, captured)
    assert [row["source_position"] for row in data["selected"]] == [8]


def test_repeated_origin_obligation_refuses_even_with_adjusted_expected_count(tmp_path):
    manifest, captured, _, _ = fixture(tmp_path, origin=True)
    rewrite(
        manifest,
        captured,
        "readiness",
        lambda rows: rows[0]["original_origin_obligations"].append(
            rows[0]["original_origin_obligations"][0]
        ),
    )
    pin = manifest["inputs"]["readiness"]
    pin.update(sha256=p.content_sha256(captured[pin["path"]]), bytes=len(captured[pin["path"]]))
    manifest["expected"]["origin_proposals"] = 2
    with pytest.raises(ValueError, match="Duplicate KG origin obligation"):
        acquire(tmp_path, manifest, captured)
    assert not Path(manifest["output"]).exists()


def test_same_original_proposal_can_remain_linked_to_distinct_sources(tmp_path):
    manifest, captured, _, _ = fixture(tmp_path, owners=0, origin=True)
    pins = manifest["inputs"]
    carriers = manifest["acquisition"]["carriers"]

    def update(pin, raw):
        captured[pin["path"]] = raw
        pin.update(sha256=p.content_sha256(raw), bytes=len(raw))

    def read(pin):
        return p.read_json(captured[pin["path"]])

    providers = read(pins["provider_cases"])
    providers.append(dict(providers[0], case_id="second-source-case", source_case_id="kg:two"))
    update(pins["provider_cases"], p.canonical_json(providers))
    context = read(pins["context"])
    decisions = context["origin_cores"]["decisions"]["decisions"]
    decisions.append(dict(decisions[0], case_id="second-source-case"))
    update(pins["context"], p.canonical_json(context))
    nodes = list(
        csv.DictReader(io.StringIO(captured[carriers["nodes"]["path"]].decode()), delimiter="\t")
    )
    nodes.append(
        dict(nodes[-1], source_id="kg:two", original_case_ids_json='["second-source-case"]')
    )
    update(carriers["nodes"], tsv(nodes))
    occurrences = list(
        csv.DictReader(
            io.StringIO(captured[carriers["occurrences"]["path"]].decode()), delimiter="\t"
        )
    )
    occurrences.append(dict(occurrences[-1], source_id="kg:two"))
    update(carriers["occurrences"], tsv(occurrences))
    joins = read(pins["position_map"])
    joins.append(dict(joins[-1], original_position=3, native_position=12))
    for join in joins:
        join["original_sha256"] = carriers["occurrences"]["sha256"]
    update(pins["position_map"], p.canonical_json(joins))
    roster = read(pins["readiness"])
    roster.append(deepcopy(roster[0]))
    for i, row in enumerate(roster):
        case_id = providers[i]["case_id"]
        row.update(
            source_position=8 + i,
            source_id=providers[i]["source_case_id"],
            source_table=carriers["nodes"],
            source_row_canonical_sha256=p.digest(nodes[7 + i]),
            original_provider_case_ids=[case_id],
            native_occurrence_positions_sha256=p.digest([11 + i]),
        )
        row["historical_KG_provider_context"][0].update(
            case_id=case_id, input=pins["provider_cases"], pointer=f"/{i}"
        )
        row["original_case_obligations"][0].update(
            case_id=case_id,
            full_original_decision_ref=dict(
                pins["context"], json_pointer=f"/origin_cores/decisions/decisions/{i}"
            ),
        )
    update(pins["readiness"], p.canonical_json(roster))
    producer = read(pins["source_manifest"])
    for role, filename in (
        ("provider_cases", "kg-provider-cases.json"),
        ("position_map", "combined-position-map.json"),
    ):
        producer["files"][filename] = {k: pins[role][k] for k in ("sha256", "bytes")}
    producer["files"]["source-nodes.tsv"] = {k: carriers["nodes"][k] for k in ("sha256", "bytes")}
    update(pins["source_manifest"], p.canonical_json(producer))
    manifest["positions"] = [8, 9]
    manifest["expected"].update(
        cases=2, occurrences=2, provider_cases=2, historical_decisions=2, origin_proposals=2
    )
    data, _ = acquire(tmp_path, manifest, captured)
    assert [x["source_id"] for x in data["selected"]] == ["kg:one", "kg:two"]
    assert [x["original_origins"][0]["origin_id"] for x in data["selected"]] == [
        "w01::original-proposal"
    ] * 2
    assert all(
        len(x["original_origins"]) == 1 and x["current_owner_selection"] is None
        for x in data["selected"]
    )
    assert data["result"]["origin_proposals"] == 2


@pytest.mark.parametrize(
    "mode,error",
    [
        ("reserved", "KG case already has a recorded review"),
        ("foreign", "Prior review source/position differs"),
        ("duplicate", "Duplicate prior KG review case"),
    ],
)
def test_actual_cross_family_review_coverage_prevents_duplicate_assignment(tmp_path, mode, error):
    manifest, captured, _, _ = fixture(tmp_path)
    previous = {"family": "kg", "source_position": 8, "source_id": "kg:one"}
    if mode == "foreign":
        previous["source_id"] = "kg:other"
    cases = [previous, deepcopy(previous)] if mode == "duplicate" else [previous]
    rewrite(manifest, captured, "review_coverage", lambda value: value.update(cases=cases))
    with pytest.raises(ValueError, match=error):
        acquire(tmp_path, manifest, captured)


def test_substantive_owner_change_still_requires_separate_contract(tmp_path):
    manifest, captured, _, _ = fixture(tmp_path)
    pin = manifest["current_owners"][0]
    raw = captured[pin["path"]] + b"\nscientific_identity_note: different supplied form\n"
    captured[pin["path"]] = raw
    pin.update(sha256=p.content_sha256(raw), bytes=len(raw))
    rewrite(manifest, captured, "owner_deltas", lambda rows: rows[0]["after"].update(pin))
    rewrite(
        manifest,
        captured,
        "readiness",
        lambda rows: rows[0]["historical_owner_candidates"][0]["current_owner"].update(
            sha256=pin["sha256"]
        ),
    )
    with pytest.raises(
        ValueError, match="Selected owner contract excludes substantive owner edits"
    ):
        acquire(tmp_path, manifest, captured)


@pytest.mark.parametrize("field", ["original_provider_case_ids", "providers"])
def test_duplicate_readiness_inventory_is_not_collapsed(tmp_path, field):
    manifest, captured, _, _ = fixture(tmp_path, providers=2)

    def duplicate(rows):
        rows[0][field].append(rows[0][field][0])

    rewrite(manifest, captured, "readiness", duplicate)
    with pytest.raises(ValueError, match="KG node/readiness inventory is not unique"):
        acquire(tmp_path, manifest, captured)


@pytest.mark.parametrize("origin_kind", ["declared", "deferred"])
@pytest.mark.parametrize(
    "mode",
    [
        "complete",
        "late-input",
        "late-output",
        "bad-legacy-reservation",
        "bad-acquired-reservation",
        "repeated-origin",
    ],
)
def test_kg_uses_real_held_publication_guards(
    tmp_path, monkeypatch, reviewed_writer, mode, origin_kind
):  # noqa: F811
    manifest, captured, _, _ = (
        deferred_fixture(tmp_path) if origin_kind == "deferred" else fixture(tmp_path, origin=True)
    )
    if mode in {"bad-legacy-reservation", "bad-acquired-reservation"}:
        add_prior_roster(manifest, captured, tmp_path, mode.split("-")[1], "8")
    elif mode == "repeated-origin":
        rewrite(
            manifest,
            captured,
            "readiness",
            lambda rows: rows[0]["original_origin_obligations"].append(
                rows[0]["original_origin_obligations"][0]
            ),
        )
        pin = manifest["inputs"]["readiness"]
        pin.update(sha256=p.content_sha256(captured[pin["path"]]), bytes=len(captured[pin["path"]]))
        manifest["expected"]["origin_proposals"] = 2
    for name, raw in captured.items():
        path = Path(name)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.write_bytes(raw)
    output = Path(manifest["output"])
    output.parent.mkdir(mode=0o700)

    def ref(path):
        raw = path.read_bytes()
        return {"path": str(path), "sha256": p.content_sha256(raw), "bytes": len(raw)}

    writer = ref(Path(os.environ["MIM_PACKET_TEST_WRITER"]))
    code = [
        ref(Path(m.__file__).absolute())
        for name, m in p.sys.modules.copy().items()
        if name.startswith("mediaingredientmech") and getattr(m, "__file__", None)
    ]
    manifest.update(
        schema=p.SCHEMA,
        contract=p.KG_ACQUIRE_CONTRACT,
        cohort_id="KG-SYNTHETIC",
        authority={"declarations": [], "documents": [], "tables": []},
        provenance=[],
        code=code,
        output_parent=packet.parent_binding(output.parent, reviewed_writer),
    )
    refs = (
        p.all_content_refs(manifest) + [writer] + list(manifest["acquisition"]["carriers"].values())
    )
    metadata = [
        {
            "path": r["path"],
            "sha256": r["sha256"],
            "state": reviewed_writer.state(Path(r["path"]).lstat()),
            "ancestors": packet.parent_binding(Path(r["path"]), reviewed_writer)["ancestors"],
        }
        for r in {r["path"]: r for r in refs}.values()
    ]
    manifest["freshness"] = {
        "writer": writer,
        "metadata": metadata,
        "git": {"root": str(tmp_path / "authoritative"), "index": writer, "installed": None},
        "runtime": {"physical": writer},
    }
    monkeypatch.setattr(p, "check_git", lambda _: None)
    monkeypatch.setattr(p, "check_runtime", lambda *_: None)
    monkeypatch.setattr(p, "check_runtime_links", lambda *_: None)
    original = p.check_acquisition_namespace
    calls = []

    def tail(spec, target):
        original(spec, target)
        calls.append(1)
        if len(calls) == 4:
            if mode == "late-input":
                Path(manifest["inputs"]["context"]["path"]).write_bytes(b"{}")
            elif mode == "late-output":
                (output / "unexpected").write_bytes(b"retain competing output")

    monkeypatch.setattr(p, "check_acquisition_namespace", tail)
    path = tmp_path / "manifest.json"
    raw = p.canonical_json(manifest)
    path.write_bytes(raw)
    if mode == "complete":
        result = p.run_acquire(path, p.content_sha256(raw))
        assert result["scientific_approval"] is False
        packet_manifest = p.read_json((output / "MANIFEST.json").read_bytes())
        assert set(packet_manifest["objects"]) >= p.KG_INPUTS
        for name in ("selected", "extraction_inputs"):
            blob = packet_manifest["objects"][name]
            assert p.content_sha256((output / blob["path"]).read_bytes()) == blob["sha256"]
    elif mode.startswith("bad-") or mode == "repeated-origin":
        error = (
            "Duplicate KG origin obligation"
            if mode == "repeated-origin"
            else "KG prior position: invalid integer"
        )
        with pytest.raises(ValueError, match=error):
            p.run_acquire(path, p.content_sha256(raw))
        assert not output.exists()
    else:
        with pytest.raises((ValueError, RuntimeError)) as failure:
            p.run_acquire(path, p.content_sha256(raw))
        assert (
            "source state changed" if mode == "late-input" else "Final output membership changed"
        ) in str(failure.value)
        assert len(calls) >= 4
        if mode == "late-output":
            assert (output / "unexpected").read_bytes() == b"retain competing output"
