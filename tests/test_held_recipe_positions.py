"""MIM #1999, 2026-12-31. Exercise private recipe diagnostics with synthetic observations."""

import hashlib
import json
from argparse import Namespace

import pytest

from scripts.adhoc import trace_held_recipe_positions as trace

S = "mediadive.ingredient:12"
A = "MIM:0000001"
B = "MIM:0000002"
P = "mediadive.solution:12"
T = "TEST:1"
RAW = json.dumps({"compound_id": 12, "compound": "X", "attribute": "original context"})


def claim(owner=A, target=T, predicate="skos:exactMatch", disposition="WITHHOLD"):
    return {
        "subject_id": owner,
        "object_id": target,
        "predicate_id": predicate,
        "status": "UNDECIDED",
        "prior_disposition": disposition,
        "previous_position": "2",
        "trial_position": "",
        "reason": "withdrawal",
        "obligation": "",
    }


def sample():
    return {
        "source_id": S,
        "endpoint": T,
        "identity_evidence": trace.PENDING,
        "occurrences": 1,
        "prior_source_decision": "open",
        "prior_verified_mim_id": "",
        "prior_candidates": [A],
        "prior_holds": [],
        "references": [
            {
                "coordinate": P + "#recipe/2",
                "label": "X",
                "line": 3,
                "source_record_sha256": hashlib.sha256(RAW.encode()).hexdigest(),
            }
        ],
    }


@pytest.mark.parametrize(
    ("rows", "scope"),
    [
        ([claim()], "same_pair_exact"),
        ([claim(predicate="skos:broadMatch")], "same_pair_nonexact_only"),
        ([claim(predicate="skos:closeMatch")], "same_pair_nonexact_only"),
        ([claim(B)], "target_only"),
        ([claim(target="TEST:2")], "owner_only"),
        ([claim(B, "TEST:2")], "no_overlap"),
        ([claim(disposition="SUPPORTED")], "no_overlap"),
        ([claim(disposition="NO_PRIOR_ROW")], "no_overlap"),
    ],
)
def test_evidence_does_not_create_a_decision(rows, scope):
    result = trace.compare(sample(), *trace.holds(rows))
    assert result["scope"] == scope
    assert "decision" not in result


def test_ambiguity_and_withdrawal_survive_without_position_inflation():
    case = sample()
    case["prior_holds"] = [A, B]
    detail = trace.compare(case, *trace.holds([claim(A), claim(B), claim("MIM:0000003")]))
    assert [r["subject_id"] for r in detail["same_pair"]] == [A, B]
    assert all(r["reason"] == "withdrawal" for r in detail["same_pair"])
    assert len(detail["other_owners"]) == 1
    row = {**case, **detail, "positions": [{"culturemech_parent": ""}]}
    assert trace.summarize([row])["same_pair_exact"]["positions"] == 1


def test_previous_target_is_visible_and_separate_from_verified_source():
    case = sample()
    row = {
        "source_id": S,
        "producer": "MediaDive",
        "source_decision": "open",
        "verified_mim_id": "",
        "candidate_mim_ids": json.dumps([A]),
        "withheld_mim_ids": "[]",
        "source_target_ids": json.dumps([T]),
        "owner_evidence": "target_identifier_in_mim",
    }
    trace.source_basis([row], {(S, T): case})
    assert case["endpoint_in_prior_targets"] and case["prior_verified_mim_id"] == ""
    with pytest.raises(ValueError, match="Coverage mismatch"):
        trace.source_basis([dict(row, verified_mim_id=A)], {(S, T): case})


def endpoints():
    return [
        {
            "source_assertion_id": P + "#recipe/" + i,
            "subject": P,
            "object": T,
            "predicate": "biolink:has_part",
            "source_record": RAW,
        }
        for i in ("1", "2")
    ]


def parent():
    return {
        P: {
            "direct_records": [],
            "ingredient_match_only_field": ["CultureMech:000012"],
            "status": "unlinked",
        }
    }


def test_same_endpoint_at_two_positions_with_distinct_evidence():
    cases = {(S, T): sample()}
    groups = trace.match_positions(endpoints(), cases, parent(), S)
    assert groups[S, T, False][0]["line"] == 2
    position = groups[S, T, True][0]
    assert position["line"] == 3 and position["attribute"] == "original context"
    assert not position["culturemech_parent"]
    census = [
        {"source_id": S, "endpoint": T, "identity_evidence": evidence, "occurrences": 1}
        for evidence in (trace.PENDING, "reviewed_exact_same_material")
    ]
    rows = trace.reconcile(census, groups, cases, trace.holds([claim()]))
    counts = trace.summarize(rows)
    assert counts["all"]["positions"] == 2
    assert counts["open"]["positions"] == counts["reviewed"]["positions"] == 1
    assert sum("same_pair" in row for row in rows) == 1


@pytest.mark.parametrize("error", ["row", "target", "line", "duplicate", "missing", "parent"])
def test_reject_coordinate_drift(error):
    edges, parents, case = endpoints(), parent(), sample()
    if error == "row":
        edges[1]["source_record"] = RAW + " "
    elif error == "target":
        edges[1]["object"] = "TEST:2"
    elif error == "line":
        case["references"][0]["line"] += 1
    elif error == "duplicate":
        edges.append(edges[1])
    elif error == "missing":
        edges.pop()
    else:
        parents[P]["direct_records"] = ["CultureMech:000012"]
    with pytest.raises(ValueError):
        trace.match_positions(edges, {(S, T): case}, parents, S)


@pytest.mark.parametrize("name", list(trace.PINS))
def test_all_inputs_are_pinned_before_use(name, tmp_path, monkeypatch):
    paths = {}
    for field in trace.PINS:
        paths[field] = tmp_path / field
        paths[field].write_bytes(field.encode())
        monkeypatch.setitem(trace.PINS, field, hashlib.sha256(field.encode()).hexdigest())
    assert trace.capture(Namespace(**paths))[name] == name
    paths[name].write_bytes(b"changed")
    with pytest.raises(ValueError, match=f"Changed {name}"):
        trace.capture(Namespace(**paths))


@pytest.mark.parametrize("fault", ["source", "endpoint", "digest", "missing", "unseen", None])
def test_review_needs_an_independent_coordinate_witness(fault):
    coord = P + "#recipe/2"
    entry = {
        "source_id": S,
        "endpoint": T,
        "identity_evidence": "reviewed_exact_same_material",
        "positions": [{"coordinate": coord, "source_record_sha256": "hash"}],
    }
    witness = [S, T, "hash", "iron.json"]
    if fault in ("source", "endpoint", "digest"):
        witness[("source", "endpoint", "digest").index(fault)] = "wrong"
    reviewed = {coord: tuple(witness)}
    if fault == "unseen":
        entry["identity_evidence"] = trace.PENDING
    if fault == "missing":
        reviewed.clear()
    if fault:
        with pytest.raises(ValueError):
            trace.check_reviewed([entry], reviewed)
    else:
        trace.check_reviewed([entry], reviewed)
        assert entry["positions"][0]["review_file"] == "iron.json"


@pytest.mark.parametrize("fault", ["digest", "overlap", "nonexact", None])
def test_ledger_composition(tmp_path, fault):
    records = {}
    for name in trace.LEDGERS:
        coord = P + "#recipe/" + ("1" if fault == "overlap" else name)
        packet = {
            "source_id": S,
            "coverage": [
                {
                    "scope": "SELECTED",
                    "disposition": "SUPPORTED",
                    "coordinate": coord,
                    "owner_id": A,
                    "source_row_sha256": "hash",
                },
                {"scope": "OPEN", "disposition": "OPEN"},
            ],
            "final_mapping": {
                "owner_assertions": [
                    {
                        "predicate": (
                            "skos:broadMatch" if fault == "nonexact" else "skos:exactMatch"
                        ),
                        "disposition": "SUPPORTED",
                        "object": T,
                    }
                ]
            },
        }
        raw = json.dumps(packet).encode()
        records[name] = {"filename": name, "sha256": hashlib.sha256(raw).hexdigest()}
        (tmp_path / name).write_bytes(raw)
    jcm = tmp_path / "jcm"
    jcm.write_text(
        "source_assertion_id\tsource_id\tkgm_id\tcomplete_source_row_sha256\nc\ts\tt\td\n"
    )
    census = {
        "ingredient_input_manifest": {"artifacts": records},
        "selected_mapping_and_review_sha256": {
            "reviewed_jcm_403_source_ledger": hashlib.sha256(jcm.read_bytes()).hexdigest()
        },
    }
    if fault == "digest":
        jcm.write_bytes(b"tampered")
    if fault:
        with pytest.raises(ValueError):
            trace.verified_selection(census, tmp_path, jcm, None)
    else:
        reviewed, proofs = trace.verified_selection(census, tmp_path, jcm, None)
        assert len(proofs) == len(reviewed) == 6
        assert reviewed["c"] == ("s", "t", "d", "source-ledger.tsv")
        assert reviewed[P + "#recipe/iron.json"] == (S, T, "hash", "iron.json")
        assert reviewed[P + "#recipe/nacl.json"][1] == "MIM.ingredient:0000001"


def test_conflicting_historical_owners_remain_visible_without_inheriting_support():
    case = sample()
    case["prior_candidates"] = [A, B]
    indexes = trace.holds(
        [
            claim(A),
            claim(B, disposition="SUPPORTED"),
            claim("MIM:0000003", predicate="skos:broadMatch", disposition="SUPPORTED"),
            claim("MIM:0000004", target="TEST:2", disposition="SUPPORTED"),
        ]
    )
    result = trace.compare(case, *indexes)
    assert result["scope"] == "same_pair_exact"
    assert [row["subject_id"] for row in result["same_pair"]] == [A]
    assert [row["subject_id"] for row in result["draft_supported_exact"]] == [B]
    assert result["draft_supported_exact"][0]["previous_position"] == "2"
    assert "decision" not in result
