"""Replay MIM #1770 on the four-correction round-trip owners, 2026-12-09.

Read the verified round-trip input and Git reference collections. Seed two
fresh output directories and run the ordinary CLI in different time zones.
Write the physical file digests, source epoch and malformed-epoch result.
"""

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = "f807ecdd97aa5528f2e61669f189ea12c495882c"
ROUNDTRIP = "df47d9ce42611467ae3c6e60706a0feea1059c605e83407bf402e65c3a65d979"
CANARY = "mapped/CyclopentanolCO2.yaml"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def fingerprint(files, root):
    pairs = {f.relative_to(root).as_posix(): digest(f) for f in files}
    return hashlib.sha256(
        json.dumps(pairs, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    ).hexdigest()


def build(stage, inputs, categories, epoch, zone):
    stage.mkdir()
    names = [f"{category}_ingredients.yaml" for category in categories]
    for name in names:
        (stage / name).write_bytes(git("show", f"{SOURCE}:data/curated/{name}"))
    command = [
        sys.executable,
        str(ROOT / "scripts/aggregate_records.py"),
        "--ingredients-dir",
        str(inputs),
        "--output-dir",
        str(stage),
    ]
    env = dict(os.environ, SOURCE_DATE_EPOCH=epoch, TZ=zone)
    with (stage / "aggregate.log").open("w") as log:
        subprocess.run(command, env=env, stdout=log, stderr=subprocess.STDOUT, check=True)
    expected_time = datetime.fromtimestamp(int(epoch), timezone.utc).isoformat()
    hashes = {}
    for category, name in zip(categories, names, strict=True):
        path = stage / name
        with path.open("rb") as out:
            date_line = out.readline().decode().strip()
            require(
                date_line == "generation_date: '" + expected_time + "'",
                "unexpected generation_date",
            )
            require(
                out.readline().decode().strip() == f"total_count: {categories[category]}",
                "missing owners in output",
            )
        hashes[name] = digest(path)
    refused = subprocess.run(
        command, env=dict(env, SOURCE_DATE_EPOCH="1.5"), capture_output=True, text=True
    )
    require(
        refused.returncode != 0 and "SOURCE_DATE_EPOCH" in refused.stderr,
        "invalid epoch was accepted",
    )
    require(
        {name: digest(stage / name) for name in names} == hashes,
        "invalid epoch rewrote a collection",
    )
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--roundtrip",
        required=True,
        type=Path,
        help="Directory containing roundtrip.json and working/data/ingredients",
    )
    parser.add_argument("--canary", action="store_true")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    require(digest(args.roundtrip / "roundtrip.json") == ROUNDTRIP, "round-trip evidence changed")
    owners = args.roundtrip / "working/data/ingredients"
    args.output.mkdir(parents=True, exist_ok=False)
    categories = {"mapped": 1} if args.canary else {}
    if args.canary:
        subset = args.output / "canary-inputs"
        (subset / "mapped").mkdir(parents=True)
        shutil.copyfile(owners / CANARY, subset / CANARY)
        owners = subset
    else:
        for category in ("mapped", "unmapped"):
            categories[category] = len(list((owners / category).glob("*.yaml")))
        require(sum(categories.values()) == 9980, "wrong full owner count")
    files = [path for category in categories for path in (owners / category).glob("*.yaml")]
    before = fingerprint(files, owners)
    epoch = git("show", "-s", "--format=%ct", SOURCE).decode().strip()
    first = build(args.output / "run-one", owners, categories, epoch, "UTC")
    second = build(args.output / "run-two", owners, categories, epoch, "Pacific/Auckland")
    require(
        first == second and fingerprint(files, owners) == before,
        "output or source content changed between runs",
    )
    result = {
        "revision": SOURCE,
        "epoch": epoch,
        "roundtrip_sha256": ROUNDTRIP,
        "owners": categories,
        "owner_files_sha256": before,
        "cli_sha256": digest(ROOT / "scripts/aggregate_records.py"),
        "output_sha256": first,
        "time_zones": ["UTC", "Pacific/Auckland"],
        "invalid_epoch_refused": True,
    }
    with (args.output / "result.json").open("x") as out:
        out.write(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
