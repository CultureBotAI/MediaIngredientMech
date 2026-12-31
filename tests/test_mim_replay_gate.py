"""Regression checks for comparison failures and stage counter readback."""

import importlib
import io
import json
import os
import subprocess
import sys
import tarfile
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace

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


@pytest.mark.parametrize("key", ["wall_s", "cpu_s", "peak_rss_bytes"])
def test_stage_booleans_are_not_measurements(timing, tmp_path, key):
    rows = [
        {"stage": name, "wall_s": i, "cpu_s": i, "peak_rss_bytes": 20}
        for i, name in enumerate(("load", "admission", "reverification"), 1)
    ]
    rows[0][key] = True
    log = tmp_path / "events"
    log.write_text("\n".join(map(json.dumps, rows)))
    with pytest.raises(ValueError):
        timing.measurements(log)


def test_short_stage_preserves_precision(timing, tmp_path, monkeypatch):
    worker = sys.modules["mim_compare_reviews"]
    ticks = iter([1.0, 1.00001, 1.00002])
    monkeypatch.setattr(
        worker, "time", SimpleNamespace(perf_counter=lambda: next(ticks), process_time=lambda: 0.4)
    )
    log = tmp_path / "stages"
    with log.open("w") as f, redirect_stdout(f):
        for stage in ("load", "admission", "reverification"):
            worker.mark(stage, 0, 0)
    assert timing.measurements(log, 1.1)["admission"]["wall_seconds"] == pytest.approx(0.00001)
    with pytest.raises(ValueError, match="exceeds wall time"):
        timing.measurements(log, 0.7)


def test_launcher_checks_the_evidence_volume_first(tmp_path):
    out = tmp_path / "output space"
    out.mkdir()
    (tmp_path / "adoption.json").write_text("{}")
    fake = tmp_path / "df"
    fake.write_text(
        "#!/bin/sh\n"
        'if [ "$2" = "$MIM_CACHE_RUN" ]; then echo "disk 99 98 1"; '
        'else echo "disk 90000000 0 90000000"; fi\n'
    )
    fake.chmod(0o700)
    launcher = Path(__file__).resolve().parents[1] / "scripts/adhoc/mim_cache_serial.sh"
    result = subprocess.run(
        ["bash", str(launcher), "/usr/bin/true", "pilot", "empty"],
        env=dict(
            os.environ,
            PATH=f"{tmp_path}:{os.environ['PATH']}",
            MIM_CACHE_RUN=str(out),
            MIM_BENCH=str(tmp_path),
        ),
        capture_output=True,
    )
    assert result.returncode != 0
    assert not list(out.iterdir())


@pytest.mark.parametrize("member", ["original", "other", "../escape"])
def test_unpack_requires_expected_member_and_separates_case_alias(
    timing, tmp_path, monkeypatch, member
):
    inputs = sys.modules["mim_history_inputs"]
    (inputs.ROOT / ".git").mkdir(parents=True)
    assert inputs.physical(inputs.ALIAS).is_relative_to(inputs.ROOT / ".temp")
    raw = b"record"
    monkeypatch.setattr(inputs, "mapping", lambda: {"original": (inputs.PILOT, inputs.sha(raw))})
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w:gz") as archive:
        info = tarfile.TarInfo(member)
        info.size = len(raw)
        archive.addfile(info, io.BytesIO(raw))
    stream.seek(0)
    monkeypatch.setattr(inputs.sys, "stdin", SimpleNamespace(buffer=stream))
    if member == "original":
        inputs.main("unpack", "pilot")
        assert inputs.physical(inputs.PILOT).read_bytes() == raw
    else:
        with pytest.raises(ValueError, match="unexpected member"):
            inputs.main("unpack", "pilot")
        assert not inputs.physical(inputs.PILOT).exists()
    assert not (tmp_path / "escape").exists()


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


def test_gate_runs_serially_and_summary_reads_both_arms(timing, tmp_path, monkeypatch):
    gate = sys.modules["mim_replay_gate"]
    seen = []
    raw = json.dumps([{"decision": {"disposition": "held"}}] * 584).encode()
    runtime = gate.fingerprint()["runtime"]

    def arm(cmd, *, stdout, **kwargs):
        mode, scope, name = cmd[-3:]
        assert scope == "all" and name == "case" + mode
        seen.append(mode)
        folder = tmp_path / name
        folder.mkdir()
        for file in ("stats.json", "complete.json", "progress.jsonl"):
            (folder / file).write_bytes(b"{}")
        (folder / "records.json").write_bytes(raw)
        for i, stage in enumerate(("load", "admission", "reverification"), 1):
            event = {"stage": stage, "wall_s": i, "cpu_s": i, "peak_rss_bytes": 100}
            stdout.write((json.dumps(event) + "\n").encode())

    ticks = iter((0, 1, 5, 6, 10, 11))
    monkeypatch.setattr(gate, "perf_counter", lambda: next(ticks))
    monkeypatch.setattr(gate, "subprocess", SimpleNamespace(run=arm, STDOUT=subprocess.STDOUT))
    monkeypatch.setattr(gate, "verify", lambda mode, name, count: (raw, runtime))
    monkeypatch.setattr(gate.shutil, "disk_usage", lambda p: SimpleNamespace(free=32 * 1024**3))
    gate.gate("pilotoriginal", "pilotcached", "case")
    assert seen == ["cached", "original"]
    (tmp_path / "case.all.exit").write_text("0\n")
    summary = timing.summary("case")
    assert summary["disposition_counts"] == {"held": 584}
    assert summary["serial_wall_seconds"] == 11
    assert summary["admission_speedup"] == 1
    assert summary["production_approval"] is False
