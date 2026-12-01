"""Review-only changed/unbound source inputs; synthetic producer-shaped conservation."""

import csv
import os
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mediaingredientmech import cohort_packet as p
from mediaingredientmech import cohort_review_input as ri
from tests import test_cohort_acquisition as cm
from tests import test_cohort_packet as packet
from tests import test_kg_cohort_acquisition as kg

reviewed_writer = packet.reviewed_writer


@pytest.fixture(autouse=True)
def csv_state():
    old = csv.field_size_limit(131072)
    try:
        yield
    finally:
        csv.field_size_limit(old)


def put(manifest, captured, role, value, *, table=False):
    ref = manifest["inputs"][role]
    raw = cm.tsv(value) if table else p.canonical_json(value)
    captured[ref["path"]] = raw
    ref.update(sha256=p.content_sha256(raw), bytes=len(raw))


def read(manifest, captured, role):
    return p.read_json(captured[manifest["inputs"][role]["path"]])


def pin(path, raw):
    return {"path": str(path), "sha256": p.content_sha256(raw), "bytes": len(raw)}


def additional_assertion(status, target="CHEBI:42", predicate="skos:broadMatch"):
    """A fully retained synthetic claim, never actual scientific approval (#1589)."""
    return {
        "subject_id": "MIM:0000042",
        "ontology_id": target,
        "ontology_label": "Synthetic external target",
        "ontology_source": target.split(":")[0],
        "predicate_id": predicate,
        "review_status": status,
        "reviewed_by": "synthetic-reviewer",
        "reviewed_at": "2026-01-01T00:00:00+00:00",
        "review_note": "Recorded synthetic assertion; not a scientific approval.",
        "llm_assisted": False,
        "mapping_justification": "semapv:ManualMappingCuration",
        "evidence": [
            {
                "source": "https://example.invalid/synthetic",
                "supports": True,
                "explanation": "Synthetic scoped evidence retained for complete review.",
            }
        ],
    }


def cm_fixture(
    root,
    kind="base",
    mode="changed",
    status="WITHHOLD",
    local_status=None,
    local_mapping="null",
    additional_status=None,
):
    manifest, captured, selected, _ = cm.fixture(kind, root)
    case = deepcopy(selected["cases"][0])
    original = deepcopy(selected["decisions"][0]["complete_original_decision"])
    readiness = read(manifest, captured, "readiness")[0]
    original_delta = read(manifest, captured, "owner_deltas")[0]
    old_raw = captured[original_delta["before"]["path"]]
    before = p.yaml_value(old_raw)
    after = p.yaml_value(captured[original_delta["after"]["path"]])
    after["synonyms"] = [{"synonym_text": "new exact source form"}]
    after["curation_history"] = [{"action": "different historical text retained for review"}]
    if local_status is not None:
        after.update(identifier="UNMAPPED_0042", mim_id="MIM:0000042", mapping_status=local_status)
        after.pop("ontology_mapping", None)
        if local_mapping == "null":
            after["ontology_mapping"] = None
        elif local_mapping in {"registry_ingredient", "registry_compound"}:
            after["identifier"] = (
                "kgmicrobe." + local_mapping.removeprefix("registry_") + ":fixture"
            )
            after["ontology_mapping"] = {"ontology_id": after["identifier"]}
    if additional_status is not None:
        after["additional_ontology_mappings"] = [additional_assertion(additional_status)]
    deltas, references, history, current, routes, route_bindings = [], [], [], [], [], []
    number = 0 if mode == "zero" else 2 if mode in {"multi", "mixed"} else 1
    for index in range(number):
        relative = f"data/owner-{index}.yaml"
        old_value = dict(before, preferred_term=f"old exact form {index}")
        new_value = dict(after, preferred_term=f"new exact form {index}")
        old, new = [yaml.safe_dump(v, sort_keys=False).encode() for v in (old_value, new_value)]
        oldref = pin(root / "inputs" / f"before-{index}.yaml", old)
        newref = pin(root / "authoritative" / relative, new)
        captured[oldref["path"]], captured[newref["path"]] = old, new
        bound = mode != "unbound" and not (mode == "mixed" and index == 1)
        ref = {
            "historical_owner_path": relative,
            "historical_owner_sha256": oldref["sha256"],
            "current_owner": {"path": relative, "sha256": newref["sha256"]} if bound else None,
            "selected_current_owner": False,
            "reference_scope": "historical candidate only",
        }
        references.append(ref)
        history.append(oldref)
        route_bindings.append(
            {
                "historical_owner_path": relative,
                "historical_owner_sha256": oldref["sha256"],
                "source": oldref,
            }
        )
        if bound:
            current.append(newref)
            deltas.append(
                {
                    "pair_id": f"pair-{index}",
                    "historical_owner_path": relative,
                    "before": oldref,
                    "after": newref,
                }
            )
            routes.append(
                {
                    "owner": {"path": relative, "sha256": newref["sha256"]},
                    "evidence": [{"locator": "captured exact document"}],
                }
            )
    candidate = {
        "owners": [r["historical_owner_path"] for r in references],
        "rejected_owners": [],
        "supported_canonical_rows": [],
    }
    candidate["classification"] = (
        "NO_ACTIVE_OWNER"
        if not number
        else "AMBIGUOUS_OWNER" if number > 1 else "KNOWN_UNMAPPED_OWNER"
    )
    if number == 1:
        candidate.update(
            owner_record=references[0]["historical_owner_path"],
            owner_record_sha256=references[0]["historical_owner_sha256"],
        )
    case["candidate"] = candidate
    original.update(
        disposition=status,
        row_sha256=p.digest(case),
        owner_record=candidate.get("owner_record", "source/bundle/manifest.json"),
    )
    h = manifest["acquisition"]["historical_documents"][0]
    raw = p.canonical_json([original])
    captured[h["path"]] = raw
    h.update(sha256=p.content_sha256(raw), bytes=len(raw))
    readiness.update(
        historical_owner_candidates=references,
        current_R=None,
        current_owner_selection=None,
        current_scientific_assessment=False,
        accepted_case_sha256=p.digest(case),
        historical_CM_decision={"input": deepcopy(h), "pointer": "/0", "decision": original},
    )
    # Synthetic legacy fields are not part of the new readiness projection.
    readiness.pop("eligible_same_path_pairs")
    put(manifest, captured, "readiness", [readiness])
    put(manifest, captured, "case_packet", {"cases": [case]})
    put(manifest, captured, "owner_deltas", deltas)
    put(manifest, captured, "routes", {"rows": routes})
    coverage = read(manifest, captured, "coverage")
    coverage[0]["full_case_sha256"] = p.digest(case)
    put(manifest, captured, "coverage", coverage)
    historical = deepcopy(selected["historical_bindings"]["rows"][0]["binding_row"])
    historical.update(
        payload_sha256=p.digest(case),
        disposition=status,
        owner_record=original["owner_record"],
        owner_record_sha256=candidate.get("owner_record_sha256", "e" * 64),
    )
    historical = {key: historical[key] for key in p.BINDING_COLUMNS}
    other = dict(
        historical,
        case_id="other-original-case",
        disposition="WITHHOLD" if status == "SUPPORTED" else "SUPPORTED",
    )
    tables = {
        "dispositions": [historical, other],
        "supported": [r for r in [historical, other] if r["disposition"] == "SUPPORTED"],
        "withheld": [r for r in [historical, other] if r["disposition"] == "WITHHOLD"],
    }
    for role, rows in tables.items():
        put(manifest, captured, role, rows, table=True)
    files = {
        name: {
            "sha256": manifest["inputs"][role]["sha256"],
            "bytes": manifest["inputs"][role]["bytes"],
        }
        for role, name in (
            ("dispositions", "binding-dispositions.tsv"),
            ("supported", "supported-bindings.tsv"),
            ("withheld", "withheld-bindings.tsv"),
        )
    }
    put(
        manifest,
        captured,
        "binding_manifest",
        {"files": files, "counts": {"SUPPORTED": 1, "WITHHOLD": 1}},
    )
    put(
        manifest,
        captured,
        "binding_package",
        {
            "files": {"consumer/reviewed/" + name: ref for name, ref in files.items()},
            "reviewed_path": "reviewed",
            "reviewed_sha256": manifest["inputs"]["binding_manifest"]["sha256"],
        },
    )
    raw = p.canonical_json({"cases": []})
    manifest["inputs"]["review_coverage"] = pin(root / "inputs" / "review-coverage.json", raw)
    captured[manifest["inputs"]["review_coverage"]["path"]] = raw
    spec = manifest["acquisition"]
    spec.pop("lower_bound_exclusive")
    spec.update(
        policy=ri.POLICY, family="cm", historical_owners=history, owner_routes=route_bindings
    )
    manifest.update(
        contract=ri.CM_ACQUIRE,
        current_owners=current,
        freshness={"git": {"root": str(root / "authoritative")}},
    )
    return manifest, captured, case, original


def acquire(root, manifest, captured):
    sources = {}
    try:
        for i, ref in enumerate(manifest["acquisition"]["carriers"].values()):
            if ref is not None:
                sources[ref["path"]] = cm.SyntheticHeldSource(
                    root / f"stream-{i}", captured[ref["path"]]
                )
        method = (
            p._acquire_selected if manifest["contract"] == ri.CM_ACQUIRE else p._acquire_kg_selected
        )
        return method(manifest, captured, sources, review=True)
    finally:
        for source in sources.values():
            os.close(source.fd)


@pytest.mark.parametrize("kind", ["base", "context", "held", "variant"])
@pytest.mark.parametrize("mode", ["changed", "zero", "unbound", "multi", "mixed"])
@pytest.mark.parametrize("status", ["SUPPORTED", "WITHHOLD"])
def test_full_cm_source_review_conservation(tmp_path, kind, mode, status):
    manifest, captured, case, decision = cm_fixture(tmp_path, kind, mode, status)
    selected, conserved = acquire(tmp_path, manifest, captured)
    assert selected["cases"] == [case]
    assert selected["decisions"][0]["complete_original_decision"] == decision
    assert selected["historical_bindings"]["rows"][0]["partition"] == status
    assert (
        conserved["contexts"][0]["full_occurrence"]["original_row_sha256"]
        == case["source_mentions"][0]["row_sha256"]
    )
    candidates = selected["review_candidates"][0]["candidates"]
    assert len(candidates) == (0 if mode == "zero" else 2 if mode in {"multi", "mixed"} else 1)
    assert conserved["counts"]["unbound_candidates"] == int(mode in {"mixed", "unbound"})
    for c in candidates:
        assert c["current_owner_selection"] is None and c["historical_approval_inherited"] is False
        assert c["current_verdict"] is None and c["requires_current_review"] is True
        if c["kind"] == "BOUND_CURRENT_OWNER":
            assert "synonyms" in c["typed_delta"]["changed_fields"]
    assert conserved["cases"][0]["current_owner_sha256"] is None if mode != "changed" else True
    with pytest.raises((ValueError, KeyError)):
        p.assemble_selected(selected, manifest["positions"], conserved["counts"])


@pytest.mark.parametrize(
    ("coordinate", "valid"),
    [
        pytest.param(1, True, id="valid-int"),
        pytest.param(1.0, False, id="integral-float"),
        pytest.param(True, False, id="bool-true"),
        pytest.param(False, False, id="bool-false"),
        pytest.param(0, False, id="zero"),
        pytest.param(-1, False, id="negative"),
        pytest.param("1", False, id="string"),
        pytest.param(None, False, id="null"),
    ],
)
def test_cm_candidate_group_positive_integer_coordinate(tmp_path, coordinate, valid):
    manifest, captured, *_ = cm_fixture(tmp_path)
    readiness = read(manifest, captured, "readiness")
    readiness[0]["source_position"] = 1
    put(manifest, captured, "readiness", readiness)
    manifest["positions"] = [1]
    selected, conserved = acquire(tmp_path, manifest, captured)
    assert selected["review_candidates"][0]["source_position"] == 1
    selected["review_candidates"][0]["source_position"] = coordinate
    if valid:
        assert p.same(
            p._assemble_selected(selected, [1], conserved["counts"], review=True), conserved
        )
    else:
        with pytest.raises(ValueError, match="review candidate source position"):
            p._assemble_selected(selected, [1], conserved["counts"], review=True)


def kg_fixture(
    root,
    mode="changed",
    origin=True,
    providers=1,
    local_status=None,
    local_mapping="null",
    additional_status=None,
):
    number = 0 if mode == "zero" else 2 if mode in {"multi", "mixed"} else 1
    manifest, captured, node, decision = kg.fixture(
        root, owners=number, origin=origin, providers=providers
    )
    roster = read(manifest, captured, "readiness")
    deltas = read(manifest, captured, "owner_deltas")
    for i, delta in enumerate(deltas):
        ref = delta["after"]
        obj = p.yaml_value(captured[ref["path"]])
        obj["synonyms"] = [{"synonym_text": f"changed form {i}"}]
        if local_status is not None:
            obj.update(
                identifier="UNMAPPED_0042", mim_id="MIM:0000042", mapping_status=local_status
            )
            obj.pop("ontology_mapping", None)
            if local_mapping == "null":
                obj["ontology_mapping"] = None
            elif local_mapping in {"registry_ingredient", "registry_compound"}:
                obj["identifier"] = (
                    "kgmicrobe." + local_mapping.removeprefix("registry_") + ":fixture"
                )
                obj["ontology_mapping"] = {"ontology_id": obj["identifier"]}
        if additional_status is not None:
            obj["additional_ontology_mappings"] = [additional_assertion(additional_status)]
        raw = yaml.safe_dump(obj).encode()
        captured[ref["path"]] = raw
        ref.update(sha256=p.content_sha256(raw), bytes=len(raw))
        manifest["current_owners"][i] = deepcopy(ref)
    unbound = {0} if mode == "unbound" else {1} if mode == "mixed" else set()
    for r in roster:
        for ref in r["historical_owner_candidates"]:
            i = int(Path(ref["historical_owner_path"]).stem.split("-")[-1])
            ref["current_owner"] = (
                None
                if i in unbound
                else {"path": ref["historical_owner_path"], "sha256": deltas[i]["after"]["sha256"]}
            )
    manifest["current_owners"] = [
        r for i, r in enumerate(manifest["current_owners"]) if i not in unbound
    ]
    put(manifest, captured, "readiness", roster)
    put(manifest, captured, "owner_deltas", [d for i, d in enumerate(deltas) if i not in unbound])
    manifest["contract"] = ri.KG_ACQUIRE
    manifest["acquisition"].update(
        family="kg",
        policy=ri.POLICY,
        owner_routes=[
            {
                "historical_owner_path": d["historical_owner_path"],
                "historical_owner_sha256": d["before"]["sha256"],
                "source": d["before"],
            }
            for d in deltas
        ],
    )
    manifest["expected"].update(
        owner_pairs=number - len(unbound),
        historical_records=number,
        bound_owner_pairs=number - len(unbound),
        current_records=number - len(unbound),
        unbound_candidates=len(unbound) * providers,
        zero_candidate_cases=int(number == 0),
    )
    return manifest, captured, node, decision


@pytest.mark.parametrize("mode", ["changed", "zero", "unbound", "multi", "mixed"])
@pytest.mark.parametrize("providers", [1, 2])
@pytest.mark.parametrize("origin", [False, True])
def test_full_kg_source_review_conservation(tmp_path, mode, providers, origin):
    manifest, captured, node, decision = kg_fixture(tmp_path, mode, origin, providers)
    selected, conserved = acquire(tmp_path, manifest, captured)
    source = selected["selected"][0]
    assert source["complete_source_node"] == node
    assert source["original_decisions"][0]["payload"] == decision
    assert source["owner_pair"] is None and source["current_owner_selection"] is None
    assert conserved["counts"] == manifest["expected"]
    assert source["original_origins"] == [] if not origin else len(source["original_origins"]) == 1
    assert selected["result"]["owner_payload_schema_version"] == 3
    with pytest.raises((ValueError, KeyError)):
        p.assemble_kg(selected, manifest["positions"], conserved["counts"])


@pytest.mark.parametrize("family", ["cm", "kg"])
@pytest.mark.parametrize(
    "mutation",
    [
        "missing_candidate",
        "extra_candidate",
        "candidate_order",
        "index_bool",
        "kind",
        "selected",
        "approval",
        "verdict",
        "review_required",
        "delta",
        "raw_before",
        "raw_after",
        "current_pin",
        "pair_pin",
        "false_null",
    ],
)
def test_candidate_mutations_refuse(tmp_path, family, mutation):
    fixture = cm_fixture if family == "cm" else kg_fixture
    manifest, captured, *_ = fixture(tmp_path, mode="mixed")
    selected, conserved = acquire(tmp_path, manifest, captured)
    group = selected["review_candidates"][0] if family == "cm" else selected["selected"][0]
    key = "candidates" if family == "cm" else "owner_candidates"
    candidates = group[key]
    c = candidates[0]
    if mutation == "missing_candidate":
        candidates.pop()
    elif mutation == "extra_candidate":
        candidates.append(deepcopy(c))
    elif mutation == "candidate_order":
        candidates.reverse()
    elif mutation == "index_bool":
        c["candidate_index"] = False
    elif mutation == "kind":
        c["kind"] = "BOUND_UNCHECKED"
    elif mutation == "selected":
        c["current_owner_selection"] = False
    elif mutation == "approval":
        c["historical_approval_inherited"] = True
    elif mutation == "verdict":
        c["current_verdict"] = "WITHDRAWN"
    elif mutation == "review_required":
        c["requires_current_review"] = 1
    elif mutation == "delta":
        c["typed_delta"]["changed_fields"] = []
    elif mutation == "raw_before":
        c["historical_owner_raw"] += "x: wrong\n"
    elif mutation == "raw_after":
        c["current_owner_raw"] += "x: wrong\n"
    elif mutation == "current_pin":
        c["current_owner_ref"]["sha256"] = "0" * 64
    elif mutation == "pair_pin":
        c["owner_pair"]["before"]["path"] = "/unbound"
    else:
        candidates[1]["current_owner_ref"] = False
    method = p._assemble_selected if family == "cm" else p._assemble_kg
    with pytest.raises((ValueError, KeyError, TypeError)):
        method(selected, manifest["positions"], conserved["counts"], review=True)


@pytest.mark.parametrize("family", ["cm", "kg"])
@pytest.mark.parametrize(
    "mutation",
    [
        "position",
        "position_bool",
        "family",
        "coverage",
        "reservation",
        "route",
        "route_extra",
        "route_missing",
        "current_route",
        "historical_scope",
        "no_bytes",
        "csv",
    ],
)
def test_acquisition_review_boundaries(tmp_path, family, mutation):
    manifest, captured, *_ = (cm_fixture if family == "cm" else kg_fixture)(tmp_path)
    if mutation == "position":
        manifest["positions"] = [99]
    elif mutation == "position_bool":
        manifest["positions"] = [True]
    elif mutation == "family":
        manifest["acquisition"]["family"] = "kg" if family == "cm" else "cm"
    elif mutation == "coverage":
        r = read(manifest, captured, "readiness")[0]
        put(
            manifest,
            captured,
            "review_coverage",
            {"cases": [{k: r[k] for k in ("family", "source_position", "source_id")}]},
        )
    elif mutation == "reservation":
        r = manifest["acquisition"]["exclusions"]
        ref = pin(
            tmp_path / "prior-extra.json",
            p.canonical_json([{"source_position": manifest["positions"][0]}]),
        )
        captured[ref["path"]] = p.canonical_json([{"source_position": manifest["positions"][0]}])
        r["rosters"].append(ref)
    elif mutation == "route":
        manifest["acquisition"]["owner_routes"][0]["historical_owner_path"] = "data/wrong.yaml"
    elif mutation == "route_extra":
        manifest["acquisition"]["owner_routes"].append(
            deepcopy(manifest["acquisition"]["owner_routes"][0])
        )
    elif mutation == "route_missing":
        manifest["acquisition"]["owner_routes"].clear()
    elif mutation == "current_route":
        r = read(manifest, captured, "readiness")
        r[0]["historical_owner_candidates"][0]["current_owner"]["path"] = "data/changed.yaml"
        put(manifest, captured, "readiness", r)
    elif mutation == "historical_scope":
        r = read(manifest, captured, "readiness")
        r[0]["historical_owner_candidates"].clear()
        put(manifest, captured, "readiness", r)
    elif mutation == "no_bytes":
        captured[manifest["acquisition"]["historical_owners"][0]["path"]] = b""
    else:
        csv.field_size_limit(131073)
    with pytest.raises((ValueError, KeyError, TypeError)):
        acquire(tmp_path, manifest, captured)


def decisions(case, disposition):
    item = {
        key: case[key]
        for key in (
            "case_id",
            "case_sha256",
            "case_digest_domain",
            "family",
            "candidate_sha256",
            "candidate_digest_domain",
        )
    }
    item.update(
        owner_sha256=case["current_owner_sha256"],
        disposition=disposition,
        reason="Full independent current source review",
        scope="Exact supplied form",
        limits=["No native approval"],
        evidence=["synthetic original source"],
    )

    def document(role):
        return {
            "schema": "mim-source-review-decisions/v1",
            "packet_sha256": "f" * 64,
            "reviewer": role,
            "role": role,
            "opposing_reasons_read_before_freeze": False,
            "decisions": [deepcopy(item)],
        }

    return document("primary"), document("skeptic")


@pytest.mark.parametrize("mode", ["zero", "unbound", "mixed", "multi"])
def test_unresolved_cannot_become_limited(tmp_path, mode):
    manifest, captured, *_ = cm_fixture(tmp_path, mode=mode)
    _, conserved = acquire(tmp_path, manifest, captured)
    docs = decisions(conserved["cases"][0], "LIMITED_PREPARATION")
    with pytest.raises(ValueError, match="Unresolved owner"):
        ri.pair_reviews("f" * 64, conserved["cases"], *docs)


@pytest.mark.parametrize("kind", ["context", "held"])
def test_nonpositive_lanes_cannot_become_limited(tmp_path, kind):
    manifest, captured, *_ = cm_fixture(tmp_path, kind)
    _, conserved = acquire(tmp_path, manifest, captured)
    with pytest.raises(ValueError, match="Context/held"):
        ri.pair_reviews(
            "f" * 64, conserved["cases"], *decisions(conserved["cases"][0], "LIMITED_PREPARATION")
        )


@pytest.mark.parametrize("family", ["cm", "kg"])
def test_pair_binds_all_candidates_and_preserves_disagreement(tmp_path, family):
    manifest, captured, *_ = (cm_fixture if family == "cm" else kg_fixture)(tmp_path)
    _, conserved = acquire(tmp_path, manifest, captured)
    docs = decisions(conserved["cases"][0], "WITHHOLD")
    paired = ri.pair_reviews("f" * 64, conserved["cases"], *docs)
    assert paired["schema"] == "mim-paired-source-review/v1"
    assert paired["primary"] == docs[0] and paired["skeptic"] == docs[1]
    assert paired["source_approval"] is False and paired["native_R"] is None
    docs[1]["decisions"][0]["scope"] = "Different independent scope"
    assert ri.pair_reviews("f" * 64, conserved["cases"], *docs)["pairs"][0]["disagreement"]
    docs[1]["decisions"][0]["candidate_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="candidate/family"):
        ri.pair_reviews("f" * 64, conserved["cases"], *docs)
    with pytest.raises(ValueError, match="Review packet"):
        p.pair_decisions("f" * 64, conserved["cases"], *docs)


@pytest.mark.parametrize(
    "before,after",
    [
        ({"x": None}, {}),
        ({"x": 0}, {"x": False}),
        ({"x": 1}, {"x": 1.0}),
        ({"x": ["a", "b"]}, {"x": ["b", "a"]}),
        ({"x": "\ud800"}, {"x": "\ud801"}),
        ({"x": "\ud83d\ude00"}, {"x": "\U0001f600"}),
        ({"x": "é"}, {"x": "e\u0301"}),
    ],
)
def test_typed_delta_and_private_domain_are_lossless(before, after):
    delta = ri.owner_delta(before, after)
    assert delta["changed_fields"] == ["x"]
    assert delta["before"] == p.typed(before)
    assert delta["after"] == p.typed(after)
    assert p.read_private_json(p.private_json(delta)) == delta


def test_duplicate_yaml_key_refuses():
    with pytest.raises(ValueError):
        p.yaml_value(b"identifier: CHEBI:1\nidentifier: CHEBI:2\n")


def test_typed_timestamp_owner_remains_reviewable(tmp_path):
    manifest, captured, *_ = cm_fixture(tmp_path)
    ref = manifest["current_owners"][0]
    obj = p.yaml_value(captured[ref["path"]])
    # A timestamp is a YAML scalar type, not an invented JSON string normalization.
    raw = yaml.safe_dump(obj).encode() + b"reviewed_at: 2026-11-30T12:30:00Z\n"
    captured[ref["path"]] = raw
    ref.update(sha256=p.content_sha256(raw), bytes=len(raw))
    deltas = read(manifest, captured, "owner_deltas")
    deltas[0]["after"] = deepcopy(ref)
    put(manifest, captured, "owner_deltas", deltas)
    roster = read(manifest, captured, "readiness")
    roster[0]["historical_owner_candidates"][0]["current_owner"]["sha256"] = ref["sha256"]
    put(manifest, captured, "readiness", roster)
    routes = read(manifest, captured, "routes")
    routes["rows"][0]["owner"]["sha256"] = ref["sha256"]
    put(manifest, captured, "routes", routes)
    selected, _ = acquire(tmp_path, manifest, captured)
    owners = ri.owners_for_authority([selected["review_candidates"][0]["candidates"]] * 2)
    assert len(owners) == 1
    assert "datetime" in str(selected["review_candidates"][0]["candidates"][0]["typed_delta"])


@pytest.mark.parametrize(
    "mutation",
    ["schema", "family", "candidate_domain", "independence", "owner", "reviewer", "approval_field"],
)
def test_closed_review_decision_boundary(tmp_path, mutation):
    manifest, captured, *_ = cm_fixture(tmp_path)
    _, conserved = acquire(tmp_path, manifest, captured)
    primary, skeptic = decisions(conserved["cases"][0], "WITHHOLD")
    d = skeptic["decisions"][0]
    if mutation == "schema":
        skeptic["schema"] = "mim-cohort-decisions/v2"
    elif mutation == "family":
        d["family"] = "kg"
    elif mutation == "candidate_domain":
        d["candidate_digest_domain"] = p.NATIVE_JSON_DOMAIN
    elif mutation == "independence":
        skeptic["opposing_reasons_read_before_freeze"] = 0
    elif mutation == "owner":
        d["owner_sha256"] = "0" * 64
    elif mutation == "reviewer":
        skeptic["reviewer"] = primary["reviewer"]
    else:
        d["source_approval"] = True
    with pytest.raises(ValueError):
        ri.pair_reviews("f" * 64, conserved["cases"], primary, skeptic)


@pytest.mark.parametrize("family", ["cm", "kg"])
def test_review_unbound_and_changed_inputs_do_not_enter_legacy_acquisition(tmp_path, family):
    manifest, captured, *_ = (cm_fixture if family == "cm" else kg_fixture)(tmp_path, mode="mixed")
    method = p.acquire_selected if family == "cm" else p.acquire_kg_selected
    with pytest.raises(ValueError, match="policy"):
        method(manifest, captured, {})


def disk_ref(path):
    return pin(path, path.read_bytes())


def local_authority_fixture(root, status="UNMAPPED", mapping_present=True):
    value = {"identifier": "UNMAPPED_0042", "mim_id": "MIM:0000042", "mapping_status": status}
    if mapping_present:
        value["ontology_mapping"] = None
    raw = yaml.safe_dump(value, sort_keys=False)
    ref = pin(root / "local-owner.yaml", raw.encode())
    owners = {ref["path"]: {"ref": ref, "raw": raw, "value": value}}
    entry = {
        "owner": deepcopy(ref),
        "mim_id": "MIM:0000042",
        "mapping_status": status,
        "scope": "CURRENT_LOCAL_RECORD_ONLY",
        "external_target": None,
        "scientific_support": False,
    }
    return owners, {"declarations": [], "documents": [], "tables": [], "local_records": [entry]}


def no_authority_read(_):
    pytest.fail("Local record evidence must not invent an external document read")


@pytest.mark.parametrize(
    "status",
    [
        "MAPPED",
        "UNMAPPED",
        "PENDING_REVIEW",
        "IN_PROGRESS",
        "NEEDS_EXPERT",
        "AMBIGUOUS",
        "REJECTED",
    ],
)
@pytest.mark.parametrize("mapping_present", [True, False])
def test_local_record_authority_preserves_exact_current_state(tmp_path, status, mapping_present):
    owners, spec = local_authority_fixture(tmp_path, status, mapping_present)
    original = deepcopy((owners, spec))
    result = ri.select_review_authorities(spec, no_authority_read, owners)
    item = next(iter(owners.values()))
    assert result["local_records"] == [
        {**spec["local_records"][0], "complete_raw_utf8": item["raw"]}
    ]
    assert result["declarations"] == result["documents"] == result["tables"] == []
    assert result["local_records"][0]["external_target"] is None
    assert result["local_records"][0]["scientific_support"] is False
    assert (owners, spec) == original
    schema = yaml.safe_load(
        (
            Path(__file__).parents[1] / "src/mediaingredientmech/schema/mediaingredientmech.yaml"
        ).read_bytes()
    )
    assert status in schema["enums"]["MappingStatusEnum"]["permissible_values"]


@pytest.mark.parametrize(
    "identifier",
    ["MIM:0000042", "kgmicrobe.ingredient:local_material", "kgmicrobe.compound:local_form"],
)
def test_local_record_identifier_forms_need_no_invented_external_target(tmp_path, identifier):
    owners, spec = local_authority_fixture(tmp_path)
    item = next(iter(owners.values()))
    item["value"]["identifier"] = identifier
    item["raw"] = yaml.safe_dump(item["value"], sort_keys=False)
    item["ref"] = pin(Path(item["ref"]["path"]), item["raw"].encode())
    spec["local_records"][0]["owner"] = deepcopy(item["ref"])
    result = ri.select_review_authorities(spec, no_authority_read, owners)
    assert result["local_records"][0]["mim_id"] == "MIM:0000042"
    assert result["declarations"] == []


@pytest.mark.parametrize(
    "mutation",
    [
        "missing",
        "duplicate",
        "extra_owner",
        "wrong_path",
        "wrong_sha",
        "wrong_bytes",
        "wrong_mim",
        "wrong_status",
        "status_zero",
        "missing_status",
        "unknown_field",
        "wrong_scope",
        "external_match",
        "support_true",
        "support_zero",
        "support_null",
        "raw_drift",
        "parsed_drift",
        "non_mapping_entry",
        "missing_owner_field",
    ],
)
def test_local_record_authority_refuses_wrong_binding_or_promotion(tmp_path, mutation):
    owners, spec = local_authority_fixture(tmp_path)
    entry = spec["local_records"][0]
    item = next(iter(owners.values()))
    if mutation == "missing":
        spec["local_records"] = []
    elif mutation == "duplicate":
        spec["local_records"].append(deepcopy(entry))
    elif mutation == "extra_owner":
        other = deepcopy(entry)
        other["owner"]["path"] = str(tmp_path / "extra.yaml")
        spec["local_records"].append(other)
    elif mutation == "wrong_path":
        entry["owner"]["path"] = str(tmp_path / "wrong.yaml")
    elif mutation == "wrong_sha":
        entry["owner"]["sha256"] = "a" * 64
    elif mutation == "wrong_bytes":
        entry["owner"]["bytes"] += 1
    elif mutation == "wrong_mim":
        entry["mim_id"] = "MIM:0000043"
    elif mutation == "wrong_status":
        entry["mapping_status"] = "PENDING_REVIEW"
    elif mutation == "status_zero":
        entry["mapping_status"] = 0
    elif mutation == "missing_status":
        del entry["mapping_status"]
    elif mutation == "unknown_field":
        entry["approved"] = False
    elif mutation == "wrong_scope":
        entry["scope"] = "SUPPORTED_IDENTITY"
    elif mutation == "external_match":
        entry["external_target"] = "CHEBI:42"
    elif mutation.startswith("support_"):
        entry["scientific_support"] = {
            "support_true": True,
            "support_zero": 0,
            "support_null": None,
        }[mutation]
    elif mutation == "raw_drift":
        item["raw"] += "# changed bytes\n"
    elif mutation == "parsed_drift":
        item["value"]["mim_id"] = "MIM:0000043"
    elif mutation == "non_mapping_entry":
        spec["local_records"] = [None]
    elif mutation == "missing_owner_field":
        del entry["owner"]["sha256"]
    with pytest.raises(ValueError):
        ri.select_review_authorities(spec, no_authority_read, owners)


@pytest.mark.parametrize(
    "field,value",
    [
        ("mim_id", None),
        ("mim_id", "MIM:42"),
        ("mim_id", False),
        ("mapping_status", "PENDING"),
        ("mapping_status", None),
        ("mapping_status", False),
        ("ontology_mapping", False),
        ("ontology_mapping", []),
        ("ontology_mapping", {"ontology_id": ""}),
    ],
)
def test_invalid_local_identity_cannot_be_declared_authority(tmp_path, field, value):
    owners, spec = local_authority_fixture(tmp_path)
    item = next(iter(owners.values()))
    item["value"][field] = value
    item["raw"] = yaml.safe_dump(item["value"], sort_keys=False)
    item["ref"] = pin(Path(item["ref"]["path"]), item["raw"].encode())
    spec["local_records"][0]["owner"] = deepcopy(item["ref"])
    with pytest.raises(ValueError):
        ri.select_review_authorities(spec, no_authority_read, owners)


@pytest.mark.parametrize("external_in_mapping", [True, False])
def test_mixed_local_and_real_external_authority_stays_separate(tmp_path, external_in_mapping):
    owners, spec = local_authority_fixture(tmp_path)
    value = {
        "identifier": "UNMAPPED_0043" if external_in_mapping else "CHEBI:42",
        "mim_id": "MIM:0000043",
        "mapping_status": "PENDING_REVIEW",
    }
    if external_in_mapping:
        value["ontology_mapping"] = {"ontology_id": "CHEBI:42"}
    raw = yaml.safe_dump(value, sort_keys=False)
    ref = pin(tmp_path / "external-owner.yaml", raw.encode())
    owners[ref["path"]] = {"ref": ref, "raw": raw, "value": value}
    with pytest.raises(ValueError, match="Missing/extra authority target coverage"):
        ri.select_review_authorities(spec, no_authority_read, owners)
    invented_local = {
        **deepcopy(spec["local_records"][0]),
        "owner": ref,
        "mim_id": "MIM:0000043",
        "mapping_status": "PENDING_REVIEW",
    }
    spec["local_records"].append(invented_local)
    with pytest.raises(ValueError, match="Local authority owner coverage differs"):
        ri.select_review_authorities(spec, no_authority_read, owners)
    spec["local_records"].pop()
    declaration = b'{"CHEBI:42":{"id":"CHEBI:42","label":"exact synthetic declaration"}}'
    source = pin(tmp_path / "external-declaration.json", declaration)
    spec["declarations"] = [{"source": source, "ids": ["CHEBI:42"]}]
    reads = []

    def read_declaration(r):
        assert r == source
        reads.append(r)
        return declaration

    result = ri.select_review_authorities(spec, read_declaration, owners)
    assert reads == [source]
    assert result["declarations"] == [
        {
            "source": source,
            "declarations": {
                "CHEBI:42": {"id": "CHEBI:42", "label": "exact synthetic declaration"}
            },
        }
    ]
    assert len(result["local_records"]) == 1
    assert result["local_records"][0]["scientific_support"] is False


def test_legacy_authority_contract_remains_strict(tmp_path):
    _, spec = local_authority_fixture(tmp_path)
    with pytest.raises(ValueError, match="authority scope: fields differ"):
        p.select_authorities(spec, no_authority_read, set())
    del spec["local_records"]
    with pytest.raises(ValueError, match="Missing/extra authority target coverage"):
        p.select_authorities(spec, no_authority_read, {"UNMAPPED_0042"})


def physicalize(root, manifest, captured, writer, monkeypatch):
    for name, raw in captured.items():
        path = Path(name)
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.write_bytes(raw)
    parent = root / "current-cohort-acquisition-review-synthetic"
    parent.mkdir(mode=0o700)
    manifest.update(
        schema=p.SCHEMA,
        cohort_id="synthetic-review-input",
        authority={"declarations": [], "documents": [], "tables": []},
        provenance=[],
        output=str(parent / "selected"),
        output_parent=packet.parent_binding(parent, writer),
        code=[
            disk_ref(Path(m.__file__).absolute())
            for name, m in p.sys.modules.copy().items()
            if name.startswith("mediaingredientmech") and getattr(m, "__file__", None)
        ],
    )
    writer_ref = disk_ref(Path(os.environ["MIM_PACKET_TEST_WRITER"]))
    manifest["freshness"] = {
        "writer": writer_ref,
        "git": {"root": str(root / "authoritative"), "index": writer_ref, "installed": None},
        "runtime": {"physical": writer_ref},
        "metadata": [],
    }
    refs = p.all_content_refs(manifest) + [writer_ref]
    refs += [r for r in manifest["acquisition"]["carriers"].values() if r is not None]
    add_metadata(manifest, refs, writer)
    monkeypatch.setattr(p, "check_git", lambda _: None)
    monkeypatch.setattr(p, "check_runtime", lambda *_: None)
    monkeypatch.setattr(p, "check_runtime_links", lambda *_: None)
    return parent


def add_metadata(manifest, refs, writer):
    current = {r["path"]: r for r in manifest["freshness"]["metadata"]}
    for ref in refs:
        path = Path(ref["path"])
        current[ref["path"]] = {
            "path": str(path),
            "sha256": ref["sha256"],
            "state": writer.state(path.lstat()),
            "ancestors": packet.parent_binding(path, writer)["ancestors"],
        }
    manifest["freshness"]["metadata"] = list(current.values())


@pytest.mark.parametrize(
    "family,mode,local_status,local_mapping",
    [
        ("cm", "zero", None, "null"),
        ("cm", "mixed", None, "null"),
        ("cm", "changed", None, "null"),
        ("kg", "unbound", None, "null"),
        ("kg", "changed", None, "null"),
    ]
    + [
        (family, "changed", status, mapping)
        for family in ("cm", "kg")
        for status in ("UNMAPPED", "PENDING_REVIEW")
        for mapping in ("null", "absent")
    ]
    + [
        (family, "changed", "MAPPED", mapping)
        for family in ("cm", "kg")
        for mapping in ("registry_ingredient", "registry_compound")
    ],
)
def test_real_writer_new_acquire_prepare_pair_end_to_end(
    tmp_path,
    monkeypatch,
    reviewed_writer,
    family,
    mode,
    local_status,
    local_mapping,
    additional_status=None,
):
    manifest, captured, *_ = (cm_fixture if family == "cm" else kg_fixture)(
        tmp_path,
        mode=mode,
        local_status=local_status,
        local_mapping=local_mapping,
        additional_status=additional_status,
    )
    parent = physicalize(tmp_path, manifest, captured, reviewed_writer, monkeypatch)
    source = tmp_path / "acquire.json"
    source.write_bytes(p.canonical_json(manifest))
    result = p.run_acquire(source, disk_ref(source)["sha256"])
    acquired_ref = disk_ref(parent / "selected" / "MANIFEST.json")
    objects, _ = p.packet_objects(acquired_ref)
    acquired = p.read_json((parent / "selected" / "MANIFEST.json").read_bytes())
    assert set(acquired["private_object_encoding"]) == {
        "conservation",
        "review_inputs",
        "review_roster",
    }
    values = p.read_private_json(objects["review_inputs"])
    assert values["current_verdict"] is None
    assert result["source_approval"] is False

    def member(role):
        ref = acquired["objects"][role]
        return dict(ref, path=str(parent / "selected" / ref["path"]))

    # The actual source boundary is immutable; the prepare adds captured authority
    # and an explicit audit fixture without changing the inherited input states.
    prepare = deepcopy(manifest)
    prepare.pop("acquisition")
    prepare.update(
        contract=ri.CM_SELECTED if family == "cm" else ri.KG_SELECTED,
        inputs={
            "review_inputs": member("review_inputs"),
            "acquisition_manifest": acquired_ref,
            "acquisition_source_manifest": member("cohort_manifest"),
        },
        expected=values["counts"],
        output=str(parent / "prepared"),
    )
    data = values["selected"]
    groups = (
        [g["candidates"] for g in data["review_candidates"]]
        if family == "cm"
        else [s["owner_candidates"] for s in data["selected"]]
    )
    owners = ri.owners_for_authority(groups)
    ids = (
        set()
        if local_status
        else {
            x["value"].get("ontology_mapping", {}).get("ontology_id", x["value"]["identifier"])
            for x in owners.values()
        }
    )
    ids.update(
        assertion["ontology_id"]
        for item in owners.values()
        for assertion in item["value"].get("additional_ontology_mappings", [])
    )
    prepare["authority"]["local_records"] = (
        [
            {
                "owner": item["ref"],
                "mim_id": "MIM:0000042",
                "mapping_status": local_status,
                "scope": "CURRENT_LOCAL_RECORD_ONLY",
                "external_target": None,
                "scientific_support": False,
            }
            for item in owners.values()
        ]
        if local_status
        else []
    )
    if local_mapping in {"registry_ingredient", "registry_compound"}:
        for entry in prepare["authority"]["local_records"]:
            entry["scope"] = "CURRENT_LOCAL_REGISTRY_SELF_ASSERTION_ONLY"
            entry["registry_self_target"] = owners[entry["owner"]["path"]]["value"]["identifier"]
    authority = tmp_path / "authority.json"
    authority.write_bytes(
        p.canonical_json({term: {"id": term, "statements": ["exact capture"]} for term in ids})
    )
    prepare["authority"]["declarations"] = (
        [{"source": disk_ref(authority), "ids": sorted(ids)}] if ids else []
    )
    audit = tmp_path / "independent-audit.json"
    audit.write_text('{"fixture":"not a real scientific approval"}')
    prepare["provenance"] = [disk_ref(audit)]
    add_metadata(prepare, p.all_content_refs(prepare), reviewed_writer)
    prepared_source = tmp_path / "prepare.json"
    prepared_source.write_bytes(p.canonical_json(prepare))
    p.run(prepared_source, disk_ref(prepared_source)["sha256"])
    prepared_ref = disk_ref(parent / "prepared" / "MANIFEST.json")
    prepared_objects, _ = p.packet_objects(prepared_ref)
    conserved = p.read_private_json(prepared_objects["conservation"])
    assert conserved["counts"] == values["counts"]
    authority_result = p.read_private_json(prepared_objects["authority"])
    assert authority_result["local_records"] == [
        {**entry, "complete_raw_utf8": owners[entry["owner"]["path"]]["raw"]}
        for entry in prepare["authority"]["local_records"]
    ]
    if additional_status is not None:
        assert authority_result["declarations"] == [
            {
                "source": disk_ref(authority),
                "declarations": {"CHEBI:42": {"id": "CHEBI:42", "statements": ["exact capture"]}},
            }
        ]
        assert all(
            p.yaml_value(entry["complete_raw_utf8"].encode())["additional_ontology_mappings"]
            == [additional_assertion(additional_status)]
            and entry["scientific_support"] is False
            for entry in authority_result["local_records"]
        )
    elif local_status:
        assert authority_result["declarations"] == []
    if local_status:
        if local_mapping in {"registry_ingredient", "registry_compound"}:
            for item in owners.values():
                assert (
                    item["value"]["ontology_mapping"]["ontology_id"] == item["value"]["identifier"]
                )
            assert all(
                entry["scope"] == "CURRENT_LOCAL_REGISTRY_SELF_ASSERTION_ONLY"
                and entry["external_target"] is None
                and entry["scientific_support"] is False
                for entry in authority_result["local_records"]
            )
        else:
            assert ("ontology_mapping" in next(iter(owners.values()))["value"]) == (
                local_mapping == "null"
            )
    docs = decisions(conserved["cases"][0], "WITHHOLD")
    refs = []
    for name, doc in zip(("primary", "skeptic"), docs, strict=True):
        doc["packet_sha256"] = prepared_ref["sha256"]
        path = tmp_path / (name + ".json")
        path.write_bytes(p.canonical_json(doc))
        refs.append(disk_ref(path))
    p.run_pair(prepared_ref, *refs, parent / "paired")
    paired_objects, _ = p.packet_objects(disk_ref(parent / "paired" / "MANIFEST.json"))
    comparison = p.read_private_json(paired_objects["comparison"])
    assert comparison["schema"] == "mim-paired-source-review/v1"
    assert comparison["pairs"][0]["disposition"] == "WITHHOLD"
    assert comparison["primary"] == docs[0] and comparison["skeptic"] == docs[1]


@pytest.mark.parametrize("family", ["cm", "kg"])
@pytest.mark.parametrize("additional_status", ["SUPPORTED", "WITHHOLD"])
def test_real_writer_preserves_additional_claims_with_coverage_and_no_approval(
    tmp_path, monkeypatch, reviewed_writer, family, additional_status
):
    test_real_writer_new_acquire_prepare_pair_end_to_end(
        tmp_path,
        monkeypatch,
        reviewed_writer,
        family,
        "changed",
        "MAPPED",
        "registry_ingredient",
        additional_status=additional_status,
    )


@pytest.mark.parametrize("family", ["cm", "kg"])
@pytest.mark.parametrize("mode", ["late_input", "late_output", "late_parent", "late_member"])
def test_new_contract_keeps_final_held_boundaries(
    tmp_path, monkeypatch, reviewed_writer, family, mode
):
    manifest, captured, *_ = (cm_fixture if family == "cm" else kg_fixture)(tmp_path, mode="mixed")
    parent = physicalize(tmp_path, manifest, captured, reviewed_writer, monkeypatch)
    original = p.check_acquisition_namespace
    calls = []

    def mutate(spec, output):
        original(spec, output)
        calls.append(1)
        if len(calls) == 4:
            output = Path(output)
            if mode == "late_input":
                Path(manifest["inputs"]["readiness"]["path"]).write_bytes(b"[]")
            elif mode == "late_output":
                (output / "COMMAND.json").write_bytes(b"{}")
            elif mode == "late_parent":
                output.rename(parent / "original-partial")
                output.mkdir(mode=0o700)
            else:
                (output / "unlisted").write_bytes(b"preserved failure")

    monkeypatch.setattr(p, "check_acquisition_namespace", mutate)
    path = tmp_path / "acquire.json"
    path.write_bytes(p.canonical_json(manifest))
    with pytest.raises((ValueError, RuntimeError)):
        p.run_acquire(path, disk_ref(path)["sha256"])
    assert len(calls) == 4
    assert (parent / "selected").exists()


@pytest.mark.parametrize("family", ["cm", "kg"])
def test_review_direct_namespace_is_ignored_inclusive_and_separate_from_diagnostics(
    tmp_path, family
):
    root = tmp_path / ("current-cm-source-science-test" if family == "cm" else "current-kg-test")
    root.mkdir()
    (root / ".gitignore").write_text("ROSTER.json\n")
    roster = root / "ROSTER.json"
    roster.write_text("[]")
    spec = {
        "policy": ri.POLICY,
        "family": family,
        "exclusions": {"root": str(tmp_path), "rosters": [disk_ref(roster)], "acquired": []},
    }
    p.check_acquisition_namespace(spec, tmp_path / "future")
    diagnostic = root / "diagnostic"
    diagnostic.mkdir()
    (diagnostic / "ROSTER.json").write_text("not JSON")
    p.check_acquisition_namespace(spec, tmp_path / "future")
    added = tmp_path / (
        "current-cm-source-science-unlisted" if family == "cm" else "current-kg-unlisted"
    )
    added.mkdir()
    (added / "ROSTER.json").write_text("[]")
    with pytest.raises(ValueError, match="namespace"):
        p.check_acquisition_namespace(spec, tmp_path / "future")


@pytest.mark.parametrize("family", ["cm", "kg"])
@pytest.mark.parametrize(
    "mutation",
    [
        "missing_occurrence",
        "extra_occurrence",
        "row_hash",
        "decision",
        "extra_decision",
        "owner_group",
        "bool_count",
        "origin_or_recipe",
    ],
)
def test_complete_new_domain_rejects_lost_source_units(tmp_path, family, mutation):
    manifest, captured, *_ = (cm_fixture if family == "cm" else kg_fixture)(
        tmp_path, mode="changed"
    )
    selected, conserved = acquire(tmp_path, manifest, captured)
    expected = deepcopy(conserved["counts"])
    if family == "cm":
        rows = selected["occurrences"]["rows"]
        decisions = selected["decisions"]
        if mutation == "row_hash":
            rows[0]["original_row_sha256"] = "0" * 64
        elif mutation == "decision":
            decisions[0]["complete_original_decision"]["row_sha256"] = "0" * 64
        elif mutation == "owner_group":
            selected["review_candidates"].clear()
        elif mutation == "origin_or_recipe":
            selected["recipes"].clear()
    else:
        source = selected["selected"][0]
        rows = source["occurrences"]
        decisions = source["original_decisions"]
        if mutation == "row_hash":
            source["complete_source_node"]["source_label"] = "changed"
        elif mutation == "decision":
            decisions[0]["payload"]["case_input_sha256"] = "0" * 64
        elif mutation == "owner_group":
            source["owner_candidates"].clear()
        elif mutation == "origin_or_recipe":
            source["original_origins"].clear()
    if mutation == "missing_occurrence":
        rows.clear()
    elif mutation == "extra_occurrence":
        rows.append(deepcopy(rows[0]))
    elif mutation == "extra_decision":
        decisions.append(deepcopy(decisions[0]))
    elif mutation == "bool_count":
        expected["cases"] = True
    method = p._assemble_selected if family == "cm" else p._assemble_kg
    with pytest.raises((ValueError, KeyError)):
        method(selected, manifest["positions"], expected, review=True)
