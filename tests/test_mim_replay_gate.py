"""Regression checks for comparison failures and stage counter readback."""

import importlib
import json
import sys
from pathlib import Path

import pytest


@pytest.fixture
def timing(tmp_path, monkeypatch):
    monkeypatch.setenv("MIM_BENCH", str(tmp_path))
    monkeypatch.setenv("MIM_CACHE_RUN", str(tmp_path))
    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
    names = ("mim_history_inputs", "mim_compare_reviews", "mim_replay_gate", "mim_review_timing")
    for name in names:
        monkeypatch.delitem(sys.modules, name, raising=False)
    try:
        yield importlib.import_module("mim_review_timing")
    finally:
        for name in names:
            sys.modules.pop(name, None)


def test_durations_are_deltas_not_cumulative(timing, tmp_path):
    log = tmp_path / "example.log"
    events = [
        {"stage": name, "wall_s": i * 2, "cpu_s": i, "peak_rss_bytes": i * 100}
        for i, name in enumerate(("load", "passed-1", "admission", "reverification"), 1)
    ]
    log.write_text("\n".join(json.dumps(e) for e in events))
    result = timing.measurements(log)
    assert result["admission"] == {
        "wall_seconds": 4,
        "cpu_seconds": 2,
        "process_peak_rss_bytes": 300,
    }
    assert result["reverification"]["wall_seconds"] == 2
    log.write_text(json.dumps(events[0]))
    with pytest.raises(ValueError, match="incomplete"):
        timing.measurements(log)


@pytest.mark.parametrize("failure", ["decision", "runtime"])
def test_gate_requires_byte_and_runtime_parity(timing, failure, monkeypatch):
    gate = sys.modules["mim_replay_gate"]

    def check_side(mode, name, count):
        return (
            mode.encode() if failure == "decision" else b"same",
            mode if failure == "runtime" else "same",
        )

    monkeypatch.setattr(gate, "verify", check_side)
    with pytest.raises(ValueError, match="mismatch"):
        gate.compare("original", "cached", 584)


def test_unfinished_run_cannot_report_success(timing, tmp_path):
    (tmp_path / "sample.all.exit").write_text("1\n")
    with pytest.raises(ValueError, match="incomplete"):
        timing.summary("sample")


@pytest.mark.parametrize(
    "mutation", ["valid", "hold", "order", "truncated", "count", "provenance", "overcapacity"]
)
def test_recomputed_local_digest_cannot_replace_historical_result(
    timing, tmp_path, monkeypatch, mutation
):
    gate = sys.modules["mim_replay_gate"]
    count = 584
    records = []
    pins = {
        str(Path("reviews") / role / name): "a" * 64
        for role in ("primary", "skeptic")
        for name in ("review.yaml", "review.md")
    }
    decisions = []
    payloads = []
    for n in range(count):
        row = {
            "operation_id": str(n),
            "other_holds": ["keep"],
            **{role: {"path": f"reviews/{role}/review.yaml"} for role in ("primary", "skeptic")},
        }
        payload = {"operation_id": str(n)}
        decisions.append(row)
        payloads.append(payload)
        records.append(
            {
                "decision": dict(row),
                "payload_sha256": gate.digest(payload),
                "review_bytes": pins,
                "status": "passed",
            }
        )
    raw = json.dumps(payloads).encode()
    (tmp_path / "payloads.json").write_bytes(raw)
    source = "src/mediaingredientmech/curate/stable_id_adoption.py"
    inventory = {**pins, **{str(i): "x" for i in range(7346 - len(pins))}}
    manifest = {
        "decisions": decisions,
        "inputs": inventory,
        "producer": {"files": {source: "fixed"}, "runtime": {}},
    }
    request = {"review_inputs": pins, "payloads": {"sha256": gate.sha(raw)}}
    monkeypatch.setattr(gate, "metadata", lambda: (manifest, {}, request))
    folder = tmp_path / "trial"
    folder.mkdir()
    if mutation == "hold":
        records[76]["decision"]["other_holds"] = []
    if mutation == "order":
        records.reverse()
    if mutation == "truncated":
        records.pop()
    receipt = {
        "mode": "cached",
        "scope": "all",
        "count": 583 if mutation == "count" else count,
        "approval": False,
        "input_count": 7346,
        "digest": gate.digest(records),
        "source": "fixed",
        "prior_runtime": {},
        "execution": gate.fingerprint(),
        "runtime": gate.fingerprint()["runtime"],
    }
    stats = {
        "hits": 817,
        "parses": 351,
        "capacity": 8,
        "max_entries": 9 if mutation == "overcapacity" else 8,
        "stages": stage_rows(
            {
                "git_provenance": 1167 if mutation == "provenance" else 1168,
                "decision": 584,
                "admission": 1,
                "setup": 1,
                "producer_recheck": 1,
                "native_parse": 351,
                "input_validation": 1519,
            }
        ),
    }
    for filename, obj in (("complete", receipt), ("records", records), ("stats", stats)):
        (folder / (filename + ".json")).write_text(json.dumps(obj))
    (folder / "progress.jsonl").write_text(
        "".join(
            json.dumps({"n": i, "digest": gate.digest(r)}) + "\n" for i, r in enumerate(records, 1)
        )
    )
    if mutation == "valid":
        assert gate.verify("cached", "trial", 584)[0] == (folder / "records.json").read_bytes()
    else:
        with pytest.raises(ValueError):
            gate.verify("cached", "trial", 584)


def stage_rows(counts):
    return {
        name: {
            "calls": count,
            "failed": 0,
            "wall_ns": 2,
            "cpu_ns": 1,
            "peak_rss_bytes": 5,
            "peak_growth_bytes": 0,
        }
        for name, count in counts.items()
    }


@pytest.mark.parametrize("field", ["code", "runtime", "environment", "executable"])
def test_pilot_cannot_survive_environment_or_code_drift(timing, field):
    gate = sys.modules["mim_replay_gate"]
    receipt = {"execution": gate.fingerprint(), "runtime": gate.fingerprint()["runtime"]}
    gate.verify_execution(receipt)
    receipt["execution"][field] = "new"
    with pytest.raises(ValueError, match="drift"):
        gate.verify_execution(receipt)


@pytest.mark.parametrize("stage", ["native_parse", "input_validation", "admission", "setup"])
def test_pilot_incomplete_or_miscounted_metrics(timing, stage):
    gate = sys.modules["mim_replay_gate"]
    stats = {
        "hits": 0,
        "parses": 2,
        "max_entries": 2,
        "capacity": 8,
        "stages": stage_rows(
            {
                "setup": 1,
                "admission": 1,
                "decision": 1,
                "producer_recheck": 1,
                "git_provenance": 2,
                "native_parse": 2,
                "input_validation": 4,
            }
        ),
    }
    gate.check_counts(stats, 1)
    stats["stages"][stage]["calls"] = 0
    with pytest.raises(ValueError):
        gate.check_counts(stats, 1)
    del stats["stages"][stage]
    with pytest.raises(ValueError):
        gate.check_counts(stats, 1)


@pytest.mark.parametrize("target", ["cached.log", "stats.json"])
def test_reject_substituted_log_or_stats(timing, tmp_path, target):
    gate = sys.modules["mim_replay_gate"]
    folder = tmp_path / "case"
    folder.mkdir()
    for mode in ("cached", "original"):
        root = tmp_path / ("case" + mode)
        root.mkdir()
        (folder / (mode + ".log")).write_text(mode)
        for name in ("complete.json", "progress.jsonl", "stats.json"):
            (root / name).write_text(mode)
        (folder / (mode + ".json")).write_text(
            json.dumps({"artifacts": gate.arm_evidence("case", mode), "wall_seconds": 3.5})
        )
    assert set(gate.evidence("case")) == {"original", "cached"}
    path = folder / target if target == "cached.log" else tmp_path / "casecached" / target
    path.write_text("original")
    with pytest.raises(ValueError, match="changed evidence"):
        gate.evidence("case")


def test_serial_total_must_cover_both_runs(timing, tmp_path, monkeypatch):
    gate = sys.modules["mim_replay_gate"]
    folder = tmp_path / "case"
    folder.mkdir()
    monkeypatch.setattr(gate, "arm_evidence", lambda label, mode: {})
    monkeypatch.setattr(gate, "compare", lambda *args: {"matching_decisions": 584})
    for mode in ("original", "cached"):
        (folder / (mode + ".json")).write_text(json.dumps({"wall_seconds": 12.5, "artifacts": {}}))
    proof = {
        "execution": gate.fingerprint(),
        "arm_sha256": gate.evidence("case"),
        "wall_seconds": 25.0,
        "matching_decisions": 584,
    }
    path = folder / "comparison.json"
    path.write_text(json.dumps(proof))
    assert gate.readback("case")[1] == 25.0
    proof["wall_seconds"] = 1.0
    path.write_text(json.dumps(proof))
    with pytest.raises(ValueError, match="serial"):
        gate.readback("case")
