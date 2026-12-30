"""MIM #1940/#1999, 2026-12-29. Summarize a completed M1 comparison.

Read the two serial admission logs, verified decisions and final comparison.
Emit JSON to stdout only after an independent readback. No release authority.
"""

import json
import math
import sys
from collections import Counter

from mim_replay_gate import OUT, check, evidence, fingerprint, readback


def measurements(path, maximum=None):
    stages = {}
    previous = 0.0
    cpu = 0.0
    for line in path.read_text().splitlines():
        if not line.startswith("{"):
            continue
        row = json.loads(line)
        name = row["stage"]
        if name.startswith("passed-"):
            continue
        check(
            name not in stages
            and type(row["wall_s"]) in (int, float)
            and type(row["cpu_s"]) in (int, float)
            and type(row["peak_rss_bytes"]) is int
            and math.isfinite(row["wall_s"])
            and math.isfinite(row["cpu_s"])
            and row["wall_s"] > previous
            and row["cpu_s"] >= cpu
            and row["peak_rss_bytes"] > 0,
            "duplicated or decreasing counters",
        )
        stages[name] = {
            "wall_seconds": row["wall_s"] - previous,
            "cpu_seconds": row["cpu_s"] - cpu,
            "process_peak_rss_bytes": row["peak_rss_bytes"],
        }
        previous = row["wall_s"]
        cpu = row["cpu_s"]
    check(list(stages) == ["load", "admission", "reverification"], "incomplete stage log")
    if maximum is not None:
        check(
            type(maximum) in (int, float)
            and math.isfinite(maximum)
            and previous <= maximum + 0.001,
            "arm duration exceeds wall time",
        )
    return stages


def summary(label):
    check(label.isalnum(), "invalid run")
    gate = OUT / label
    check((OUT / (label + ".all.exit")).read_text().strip() == "0", "comparison incomplete")
    check(json.loads((gate / "code.json").read_bytes()) == fingerprint(), "code changed")
    result, elapsed = readback(label)
    bound = evidence(label)
    stages = {}
    for mode in ("cached", "original"):
        measured = json.loads((gate / (mode + ".json")).read_bytes())
        check(
            measured["reference_matches"] == 584
            and measured["approval"] is False
            and measured["records_sha256"] == result["records_sha256"],
            "reference evidence",
        )
        stages[mode] = measurements(gate / (mode + ".log"), measured["wall_seconds"])
    old = stages["original"]["admission"]["wall_seconds"]
    new = stages["cached"]["admission"]["wall_seconds"]
    base = OUT / (label + "cached")
    rows = json.loads((base / "records.json").read_bytes())
    stats = json.loads((base / "stats.json").read_bytes())
    check(bound == evidence(label), "evidence changed during summary")
    result.update(
        comparison_scope="Combined parser-module, schema-validator and eight-document reuse",
        stages=stages,
        cache=stats,
        serial_wall_seconds=elapsed,
        admission_speedup=round(old / new, 3),
        disposition_counts=dict(Counter(row["decision"]["disposition"] for row in rows)),
    )
    return result


if __name__ == "__main__":
    print(json.dumps(summary(*sys.argv[1:]), sort_keys=True, indent=2))
