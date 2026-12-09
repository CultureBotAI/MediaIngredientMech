"""Verify native 4178 readback and unchanged earlier stock packets (#1981, 2026-12-09).

Inputs: the existing frozen native CLI inputs, persisted 4178 canary/full packet,
and three immutable d68027a7e packets. Outputs: scoped readback receipt and
ignored native replay packets/logs. No graph or release writes.
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import prepare_nested_stock_intake_2074 as intake
from probe_stock_4178_intake import BASE, EXPECTED

PREFIX = "reports/successor_sssom_20261208/withheld-graph-priorities/nested-solutions"


def same_producer(path, captured):
    intake.require(path.read_bytes() == captured, "Intake helper changed during native replays")


def native_replay(invocation, path, captured):
    """Each subprocess uses the captured helper at both invocation boundaries."""
    same_producer(path, captured)
    result = subprocess.run(
        invocation, cwd=intake.ROOT, env={**os.environ, "PYTHONPATH": "src:."}, capture_output=True
    )
    same_producer(path, captured)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("raw", "ledger", "census", "companion", "sssom", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument(
        "--replays", type=Path, default=intake.ROOT / ".temp/stock-4178/legacy-replays"
    )
    args = parser.parse_args()
    helper_path = intake.ROOT / "scripts/adhoc/prepare_nested_stock_intake_2074.py"
    helper = helper_path.read_bytes()
    args.replays.mkdir(parents=True, exist_ok=True)
    material_dir = intake.ROOT / "reports/stock_4178_native_intake"
    canary_raw, complete_raw = [
        (material_dir / (name + ".json")).read_bytes() for name in ("canary", "complete")
    ]
    canary, complete = json.loads(canary_raw), json.loads(complete_raw)
    intake.require(
        canary["packet_positions"] == len(canary["coordinates"]) == 1
        and complete["packet_positions"] == len(complete["coordinates"]) == 21
        and canary["coordinates"][0] in complete["coordinates"],
        "Persisted native 4178 cohort differs",
    )
    intake.require(
        complete["owner"]["external_mapping_commitments"] == EXPECTED
        and complete["owner"]["external_assertions"] == 2
        and complete["generic_label_disposition"] == "SOURCE_ID_ONLY"
        and complete["graph_positions_admitted"] == 0
        and complete["production_release_approval"] is False,
        "Native 4178 scope differs",
    )
    intake.require(
        intake.sha(intake.encoded(complete["coordinates"])) == complete["coordinates_sha256"],
        "Actual coordinate digest differs",
    )
    command = [sys.executable, "scripts/adhoc/prepare_nested_stock_intake_2074.py"]
    for name in ("raw", "ledger", "census", "companion", "sssom"):
        command += ["--" + name, str(getattr(args, name).resolve())]
    results = {}
    # One real native invocation through the same launcher/env/output directory
    # verifies persisted original behavior before the three full comparisons.
    units = [(5980, True), (5980, False), (777, False), (241, False)]
    for number, first in units:
        name = str(number) + ("-canary" if first else "-complete")
        output = args.replays / (name + ".json")
        invocation = [*command, "--stock", str(number), "--out", str(output)]
        if first:
            invocation.append("--canary")
        run = native_replay(invocation, helper_path, helper)
        with (args.replays / (name + ".log")).open("xb") as stream:
            stream.write(run.stdout + run.stderr)
        intake.require(run.returncode == 0, "Native old-stock replay failed: " + name)
        raw = output.read_bytes()
        intake.require(bool(raw), "Empty persisted replay: " + name)
        if first:
            intake.require(
                intake.sha(raw)
                == "c328af4772e5fae5382b0f0f0b2ea9dbd01911bf9958f1728ae8f6b17c375001",
                "Original first-unit canary differs",
            )
        else:
            prior = subprocess.check_output(
                [
                    "git",
                    "--no-replace-objects",
                    "show",
                    f"{BASE}:{PREFIX}/stock-{number}-intake.json",
                ],
                cwd=intake.ROOT,
            )
            intake.require(raw == prior, "Original complete stock packet changed: " + name)
        results[name] = {
            "sha256": intake.sha(raw),
            "native_exit_code": run.returncode,
            "matches_original_bytes": True,
            "packet_positions": json.loads(raw)["packet_positions"],
        }
    same_producer(helper_path, helper)
    report = {
        "base_commit": BASE,
        "helper_sha256": intake.sha(helper),
        "stock_4178_canary_sha256": intake.sha(canary_raw),
        "stock_4178_complete_sha256": intake.sha(complete_raw),
        "stock_4178_coordinates_sha256": complete["coordinates_sha256"],
        "stock_4178_positions": 21,
        "prior_native_replays": results,
        "graph_positions_admitted": 0,
        "release_decisions_changed": 0,
    }
    payload = json.dumps(report, indent=2, sort_keys=True).encode() + b"\n"
    with args.out.open("xb") as stream:
        stream.write(payload)
    intake.require(args.out.read_bytes() == payload, "Persisted regression receipt differs")
    print(intake.sha(payload))


if __name__ == "__main__":
    main()
