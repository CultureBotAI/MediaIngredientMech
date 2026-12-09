"""Adversarial boundaries for the single-field source adoption, separate from production authority."""

import copy
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from mediaingredientmech.curate import prospective_component_scope as operation

ROOT = Path(__file__).resolve().parents[1]


def source_pair():
    now, part = [
        yaml.safe_load((ROOT / name).read_bytes()) for name in (operation.OWNER, operation.PART)
    ]
    before = copy.deepcopy(now)
    selected = next(c for c in before["components"] if c["component_id"] == operation.CHEMICAL)
    selected["reference_scope"] = "EXTERNAL_TERM"
    return before, now, part


def test_present_field_as_distinct_from_original_edit():
    before, now, part = source_pair()
    operation.scope_delta(before, now, part)
    with pytest.raises(ValueError, match="unexpected prior"):
        operation.scope_delta(now, now, part)
    with pytest.raises(ValueError, match="unsupported or no-op source change"):
        operation.successor._validate_change(None, {"mim_id": operation.MIM}, before, now)


@pytest.mark.parametrize(
    "change", ["owner", "other_field", "duplicated_component", "inactive_part", "wrong_target"]
)
def test_rejects_another_owner_delta(change):
    before, now, part = source_pair()
    if change == "owner":
        before["mim_id"] = part["mim_id"]
    elif change == "other_field":
        now["notes"] = "another change"
    elif change == "duplicated_component":
        before["components"].append(copy.deepcopy(before["components"][0]))
    elif change == "inactive_part":
        part["mapping_status"] = "REJECTED"
    else:
        part["ontology_mapping"]["ontology_id"] = now["identifier"]
    with pytest.raises(ValueError):
        operation.scope_delta(before, now, part)


@pytest.mark.parametrize(
    "change", ["row", "decision", "evidence", "reason", "prior_owner", "current_owner"]
)
def test_requires_original_and_current_held_row(change):
    decisions = json.loads((ROOT / operation.REVIEW).read_bytes())
    evidence = json.loads((ROOT / operation.ROWS).read_bytes())
    old = evidence["entries"]["868"]["december_owner_sha256"]
    new = evidence["entries"]["868"]["owner_record_sha256"]
    check = operation.hold(decisions, evidence, old, new)
    assert check["source_position"] == 868 and check["disposition"] == "WITHHOLD"
    d = next(r for r in decisions["decisions"] if r["source_position"] == 868)
    if change == "row":
        decisions["decisions"].append(d)
    elif change == "decision":
        d["disposition"] = "SUPPORTED"
    elif change == "evidence":
        d["review_evidence"] = operation.REVIEW
    elif change == "reason":
        d["review_reason"] = "An unrelated reason"
    elif change == "prior_owner":
        old = new
    else:
        new = old
    with pytest.raises(ValueError):
        operation.hold(decisions, evidence, old, new)


def test_receipt_reread_cannot_overwrite_prior_or_publish_failed_precheck(tmp_path):
    def saved(name, value):
        operation.require(
            (tmp_path / name).read_bytes() == operation.api.encoded(value), "different bytes"
        )

    a = SimpleNamespace(root=tmp_path, check=lambda: None, saved=saved)
    operation.store(a, operation.PAYLOAD, {"state": "inspected"})
    operation.store(a, operation.PAYLOAD, {"state": "inspected"})
    with pytest.raises(ValueError, match="different bytes"):
        operation.store(a, operation.PAYLOAD, {"state": "forged"})
    assert json.loads((tmp_path / operation.PAYLOAD).read_bytes()) == {"state": "inspected"}

    def reject_drift():
        raise ValueError("drift")

    a.check = reject_drift
    with pytest.raises(ValueError, match="drift"):
        operation.store(a, operation.APPLICATION, {"state": "COMPLETE"})
    assert not (tmp_path / operation.APPLICATION).exists()


@pytest.mark.parametrize(
    "failure", ["persisted_read", "terminal_source", "replaced", "preexisting"]
)
def test_failed_verification_of_published_leaf_preserves_ownership(tmp_path, failure):
    value = {"state": "COMPLETE"}
    path = tmp_path / operation.APPLICATION
    if failure == "preexisting":
        path.parent.mkdir(parents=True)
        path.write_bytes(operation.api.encoded(value))
    calls = []

    def check():
        calls.append(1)
        if len(calls) == 2:
            raise ValueError("terminal validation failed")

    def saved(name, expected):
        assert path.read_bytes() == operation.api.encoded(expected)
        if failure == "persisted_read":
            raise ValueError("persisted read failed")
        if failure == "replaced":
            path.unlink()
            path.write_bytes(b"independent owner")

    with pytest.raises(ValueError):
        operation.store(
            SimpleNamespace(root=tmp_path, check=check, saved=saved), operation.APPLICATION, value
        )
    if failure == "preexisting":
        assert path.read_bytes() == operation.api.encoded(value)
    elif failure == "replaced":
        assert path.read_bytes() == b"independent owner"
    else:
        assert not path.exists()


def test_successful_concurrent_retry_outlives_failed_creator(tmp_path, monkeypatch):
    published, retry_waiting, release = threading.Event(), threading.Event(), threading.Event()
    path = tmp_path / operation.APPLICATION
    value = {"state": "COMPLETE"}
    locked = operation.fcntl.flock

    def observe_lock(fd, flags):
        if published.is_set():
            retry_waiting.set()
        return locked(fd, flags)

    monkeypatch.setattr(operation.fcntl, "flock", observe_lock)

    def verify_leaf(name, expected):
        assert path.read_bytes() == operation.api.encoded(expected)

    def fail_created_leaf(name, expected):
        verify_leaf(name, expected)
        published.set()
        assert release.wait(3)
        raise ValueError("initial writer failed")

    original = SimpleNamespace(root=tmp_path, check=lambda: None, saved=fail_created_leaf)
    retry = SimpleNamespace(root=tmp_path, check=lambda: None, saved=verify_leaf)
    with ThreadPoolExecutor(max_workers=2) as executor:
        failed = executor.submit(operation.store, original, operation.APPLICATION, value)
        assert published.wait(3)
        retried = executor.submit(operation.store, retry, operation.APPLICATION, value)
        try:
            assert retry_waiting.wait(3)
            assert not retried.done()
        finally:
            release.set()
        with pytest.raises(ValueError, match="initial writer failed"):
            failed.result(timeout=3)
        retried.result(timeout=3)
    verify_leaf(operation.APPLICATION, value)


@pytest.mark.parametrize(
    "skeptical_kind, identity", [("self_review", "second"), ("independent", "first")]
)
def test_pair_requires_independent_distinct_skeptical_scientist(skeptical_kind, identity):
    a = object.__new__(operation.Acquisition)
    a.saved = lambda *args: None
    a.payload = {}

    def review(name):
        reviewer = {
            "identity": "first" if name == "primary" else identity,
            "independence": "self_review" if name == "primary" else skeptical_kind,
            "independence_basis": "Distinct data review.",
        }
        return {"sha256": "yaml", "markdown_sha256": "md"}, reviewer, {}

    a.review = review
    with pytest.raises(ValueError, match="independent skeptical"):
        a.prepare("primary", "skeptic")


@pytest.mark.parametrize(
    "technical_identity, finish, applied, problem",
    [
        ("skeptical-scientist", "06:02", "06:03", "independent prepared"),
        ("technician", "05:59", "06:03", "chronology"),
        ("technician", "06:02", "06:01", "chronology"),
    ],
)
def test_technical_role_and_effective_time(technical_identity, finish, applied, problem):
    def stamp(hour):
        return "2026-12-01T" + hour + ":00Z"

    a = object.__new__(operation.Acquisition)
    a.prepare, a.saved = lambda *args: {}, lambda *args: None
    a.scientists = ["primary-scientist", "skeptical-scientist"]
    a.review_times = {
        name: operation.rr.timestamp(stamp(time))
        for name, time in (("primary", "06:00"), ("skeptic", "06:01"), ("acceptance", finish))
    }
    a.review = lambda *args, **kwargs: (
        {},
        {
            "identity": technical_identity,
            "independence": "independent",
            "independence_basis": "Separate operator.",
        },
        {},
    )
    with pytest.raises(ValueError, match=problem):
        a.complete("primary", "skeptic", "acceptance", stamp(applied))
