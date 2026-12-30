"""MIM #2150, 2026-12-30. Compare a captured replay with the #2135 original.

Inputs are the private MIM_BENCH and MIM_CACHE_RUN archives. Emit a pilot or
full decision comparison under a fresh evidence directory. No writer actions.
"""

import json
import os
import shutil
import sys
import time
import types
from pathlib import Path

from mim_compare_reviews import emit, prepare
from mim_history_inputs import BENCH, MANIFEST, OUT, check, fingerprint, read, sha

ROOT = Path(__file__).resolve().parents[2]
LOADER = "src/mediaingredientmech/curate/bounded_successor_producer.py"
REFERENCE = "4ba74fd292ff1d8d8e7f2ef2fe02dbfca2b2ccd1cf4ee3fd2e4a2086d6811b3a"


def decision(api, loaded, payload):
    row = loaded.decisions[payload["operation_id"]]
    pairs = {}
    for role in ("primary", "skeptic"):
        name = row[role]["path"]
        for path in (name, name[:-4] + "md"):
            pairs[path] = api.sha(loaded.inputs.read(path))
    return {
        "decision": row,
        "payload_sha256": api.digest(payload),
        "status": "passed",
        "review_bytes": pairs,
    }


def require_pilot(previous, context, pilot_bytes, expected):
    stats = previous["stats"]
    check(
        previous["context"] == context
        and previous["scope"] == "pilot"
        and previous["count"] == 1
        and previous["production_approval"] is False
        and stats["parses"] == stats["max_entries"] == 2
        and stats["hits"] == 0
        and stats["capacity"] == 8
        and stats["stages"]["git_provenance"]["calls"] == 2
        and all(row["failed"] == 0 for row in stats["stages"].values())
        and json.loads(pilot_bytes) == expected[:1],
        "matching pilot required",
    )


def run(scope, directory):
    check(scope in ("pilot", "all"), "pilot or all")
    directory = Path(directory).resolve()
    check(shutil.disk_usage(directory.parent).free > 15 * 2**30, "disk headroom")
    if scope == "pilot":
        directory.mkdir(mode=0o700)
    target = directory / scope
    target.mkdir(mode=0o700)
    started = time.perf_counter()
    reference = read(OUT / "prReview3original/records.json", REFERENCE)
    expected = json.loads(reference)
    check(len(expected) == 584, "original comparison scope")
    raw = (ROOT / LOADER).read_bytes()
    loader = types.ModuleType("_qualification_loader")
    loader.__file__ = str(ROOT / LOADER)
    exec(compile(raw, loader.__file__, "exec"), vars(loader))
    producer, native = loader.load(ROOT, raw)
    policy = native._bounded()
    loaded, capture, api, manifest = prepare()

    def inputs():
        producer.verify()
        capture.verify()
        read(BENCH / "adoption.json", MANIFEST)
        return {
            "execution": fingerprint(),
            "driver": sha(Path(__file__).read_bytes()),
            "files": {name: sha(data) for name, (data, _) in producer.files.items()},
            "git": producer.git,
            "history": {"root": str(capture.root), "git": capture.git, "manifest": MANIFEST},
            "reference": REFERENCE,
        }

    context = inputs()
    if scope == "all":
        pilot = directory / "pilot"
        previous = json.loads((pilot / "complete.json").read_bytes())
        pilot_bytes = read(pilot / "records.json", previous["records"])
        require_pilot(previous, context, pilot_bytes, expected)
    replay = policy.Replay(api, capture)
    print("Original admission inputs verified", len(loaded.inputs.files), flush=True)
    if scope == "pilot":
        passed = []
        stats = policy.reviews.validate_reviews(api, capture, loaded, passed.append, pilot=True)
        check(passed == loaded.payloads[:1], "different pilot")
        counts = (2, 0, 2, 2)
    else:
        replay.admit(loaded)
        (stats,) = replay.passes
        passed = loaded.payloads
        counts = (351, 817, 1168, 8)
    check(
        (
            stats["parses"],
            stats["hits"],
            stats["stages"]["git_provenance"]["calls"],
            stats["max_entries"],
        )
        == counts,
        "different review coverage",
    )
    records = [decision(api, loaded, payload) for payload in passed]
    check(records == (expected[:1] if scope == "pilot" else expected), "decision mismatch")
    capture.verify()
    loaded.inputs.verify()
    check(
        len(manifest["inputs"]) == 7346 and api.hashes(loaded.inputs.files) == manifest["inputs"],
        "historical input mismatch",
    )
    emit(target / "records.json", records)
    saved = (target / "records.json").read_bytes()
    check(scope == "pilot" or saved == reference, "record bytes changed")
    check(inputs() == context, "producer or runtime changed")
    emit(
        target / "complete.json",
        {
            "context": context,
            "scope": scope,
            "count": len(records),
            "records": sha(saved),
            "stats": stats,
            "elapsed": time.perf_counter() - started,
            "production_approval": False,
        },
    )
    print("Verified", len(records), sha(saved), flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    run(*sys.argv[1:])
