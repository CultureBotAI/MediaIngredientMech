"""MIM #1940/#1999, 2026-12-29. M1-only serial qualification, no write authority.

Read verified inputs and completed one-decision canaries. Verify each decision
against the original COMPLETE receipt, then independently replay the uncached
producer. The comparison requires two complete, byte-identical result sets.
Outputs under MIM_CACHE_RUN are exclusive. No resume from partial results.
"""

import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path
from time import perf_counter

from mim_compare_reviews import emit
from mim_history_inputs import BENCH, MANIFEST, OUT, check, fingerprint, metadata, read, sha

HERE = Path(__file__).resolve().parent


def digest(obj):
    return sha(
        json.dumps(
            obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode()
    )


def verify_execution(receipt):
    execution = fingerprint()
    check(
        receipt.get("execution") == execution and receipt.get("runtime") == execution["runtime"],
        "pilot or arm code/runtime drift",
    )


def check_counts(stats, count):
    hits, parses, peak = (0, 2, 2) if count == 1 else (817, 351, 8)
    expected = {
        "setup": 1,
        "admission": 1,
        "producer_recheck": 1,
        "decision": count,
        "git_provenance": 2 * count,
        "native_parse": parses,
        "input_validation": 2 * count + parses,
    }
    stages = stats["stages"]
    check(
        (stats["hits"], stats["parses"], stats["max_entries"], stats["capacity"])
        == (hits, parses, peak, 8)
        and set(stages) == set(expected),
        "cache metrics",
    )
    for name, calls in expected.items():
        row = stages[name]
        check(
            row.get("calls") == calls
            and row.get("failed") == 0
            and all(
                type(row.get(k)) is int and row[k] >= 0
                for k in ("wall_ns", "cpu_ns", "peak_rss_bytes", "peak_growth_bytes")
            )
            and row["wall_ns"] > 0
            and row["peak_rss_bytes"] > 0,
            "stage metrics: " + name,
        )


def verify(mode, name, count):
    manifest, _, request = metadata()
    payloads = json.loads(read(BENCH / "payloads.json", request["payloads"]["sha256"]))
    check(len(payloads) == 584 and count in {1, 584}, "coverage")
    check(name.isalnum(), "invalid arm")
    base = OUT / name
    receipt = json.loads((base / "complete.json").read_bytes())
    verify_execution(receipt)
    raw = (base / "records.json").read_bytes()
    records = json.loads(raw)
    check(
        receipt["mode"] == mode
        and receipt["scope"] == ("pilot" if count == 1 else "all")
        and receipt["count"] == len(records) == count
        and receipt["approval"] is False
        and receipt["input_count"] == len(manifest["inputs"]) == 7346
        and receipt["digest"] == digest(records)
        and receipt["source"]
        == manifest["producer"]["files"]["src/mediaingredientmech/curate/stable_id_adoption.py"]
        and receipt["prior_runtime"] == manifest["producer"]["runtime"],
        "completion",
    )
    progress = (base / "progress.jsonl").read_text().splitlines()
    check(len(progress) == count, "partial progress")
    for i, (row, payload, record, line) in enumerate(
        zip(manifest["decisions"][:count], payloads[:count], records, progress, strict=True), 1
    ):
        pins = {}
        for role in ("primary", "skeptic"):
            path = Path(row[role]["path"])
            for key in (str(path), str(path.with_name("review.md"))):
                pins[key] = request["review_inputs"][key]
                check(pins[key] == manifest["inputs"][key], "unbound pair")
        event = json.loads(line)
        expected = {
            "decision": row,
            "payload_sha256": digest(payload),
            "status": "passed",
            "review_bytes": pins,
        }
        check(
            payload["operation_id"] == row["operation_id"]
            and len(pins) == 4
            and record == expected
            and event["n"] == i
            and event["digest"] == digest(expected),
            "historical decision differs at position " + str(i),
        )
    if mode == "cached":
        stats = json.loads((base / "stats.json").read_bytes())
        check_counts(stats, count)
    return raw, receipt["runtime"]


def compare(first, second, count):
    left, env1 = verify("original", first, count)
    right, env2 = verify("cached", second, count)
    check(left == right and env1 == env2, "parity or runtime mismatch")
    return {
        "matching_decisions": count,
        "identical_bytes": True,
        "records_sha256": sha(left),
        "runtime": env1,
        "manifest": MANIFEST,
        "production_approval": False,
    }


def arm_evidence(label, mode):
    base = OUT / (label + mode)
    paths = [OUT / label / (mode + ".log"), base / "complete.json", base / "progress.jsonl"]
    if mode == "cached":
        paths.append(base / "stats.json")
    return {p.name: sha(p.read_bytes()) for p in paths}


def evidence(label, *, elapsed=None):
    base = OUT / label
    proof = {}
    arm_seconds = 0.0
    for mode in ("cached", "original"):
        raw = (base / (mode + ".json")).read_bytes()
        record = json.loads(raw)
        check(record["artifacts"] == arm_evidence(label, mode), "changed evidence: " + mode)
        duration = record["wall_seconds"]
        check(
            type(duration) in (int, float) and math.isfinite(duration) and duration > 0,
            "invalid arm duration",
        )
        arm_seconds += duration
        proof[mode] = sha(raw)
    if elapsed is not None:
        check(elapsed + 0.001 >= arm_seconds, "serial time shorter than both arms")
    return proof


def readback(label):
    folder = OUT / label
    proof = json.loads((folder / "comparison.json").read_bytes())
    elapsed = proof.pop("wall_seconds")
    check(type(elapsed) in (int, float) and math.isfinite(elapsed) and elapsed > 0, "elapsed time")
    check(proof.pop("arm_sha256") == evidence(label, elapsed=elapsed), "arm proof mismatch")
    check(proof.pop("execution") == fingerprint(), "comparison execution")
    result = compare(label + "original", label + "cached", 584)
    check(proof == result, "comparison evidence mismatch")
    return result, elapsed


def gate(first, second, label):
    check(label.isalnum(), "invalid label")
    folder = OUT / label
    folder.mkdir(mode=0o700)
    start = perf_counter()
    pins = fingerprint()
    emit(folder / "code.json", pins)
    pilot = compare(first, second, 1)
    check(pilot["runtime"] == pins["runtime"], "pilot runtime differs")
    emit(folder / "pilot.json", pilot)
    for mode in ("cached", "original"):
        name = label + mode
        check(fingerprint() == pins, "code drift")
        free = shutil.disk_usage(OUT).free
        check(free >= 15 * 1024**3, "M1 disk pause")
        print(mode, "start", free, "free bytes", flush=True)
        before = perf_counter()
        with (folder / (mode + ".log")).open("xb") as log:
            subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-s",
                    "-u",
                    str(HERE / "mim_compare_reviews.py"),
                    mode,
                    "all",
                    name,
                ],
                check=True,
                stdout=log,
                stderr=subprocess.STDOUT,
            )
        check(fingerprint() == pins, "code drift")
        raw, _ = verify(mode, name, 584)
        emit(
            folder / (mode + ".json"),
            {
                "artifacts": arm_evidence(label, mode),
                "reference_matches": 584,
                "records_sha256": sha(raw),
                "wall_seconds": perf_counter() - before,
                "approval": False,
            },
        )
        print(mode, "matched historical receipt", flush=True)
    result = compare(label + "original", label + "cached", 584)
    result["arm_sha256"] = evidence(label)
    result["execution"] = pins
    result["wall_seconds"] = perf_counter() - start
    check(fingerprint() == pins, "code drift")
    emit(folder / "comparison.json", result)
    print("Verified", result, flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    mode, first, second, *rest = sys.argv[1:]
    if mode == "pilot":
        print(compare(first, second, 1))
    elif mode == "run":
        gate(first, second, *rest)
    elif mode == "readback":
        label = first.removesuffix("original")
        check(
            label.isalnum() and first == label + "original" and second == label + "cached",
            "arm names",
        )
        print(readback(label))
    else:
        raise ValueError("mode must be pilot, run or readback")
