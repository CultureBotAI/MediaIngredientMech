"""MIM #1940/#1999, 2026-12-29. Compare two read-only 584-decision admissions.

Use the verified M1 original inputs and producer. The reference calls the
original captured admission code. Write progress and a completion digest
only after rechecking inputs. No application or permission to publish.
"""

import json
import os
import resource
import sys
import time
import types

from mim_history_inputs import ALIAS, OUT, ROOT, check, fingerprint, metadata, physical, read, sha

LOADER = "src/mediaingredientmech/curate/adoption_producer.py"
APP = "src/mediaingredientmech/curate/stable_id_adoption.py"


def emit(path, obj):
    with path.open("x") as out:
        json.dump(obj, out, indent=2, sort_keys=True)
        out.write("\n")
        out.flush()
        os.fsync(out.fileno())
    check(json.loads(path.read_bytes()) == obj, "readback")


def mark(stage, start, cpu):
    mem = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(
        json.dumps(
            {
                "stage": stage,
                "wall_s": round(time.perf_counter() - start, 4),
                "cpu_s": round(time.process_time() - cpu, 4),
                "peak_rss_bytes": mem if sys.platform == "darwin" else mem * 1024,
            }
        ),
        flush=True,
    )


def prepare():
    manifest, _, request = metadata()
    producer = manifest["producer"]
    for name, pin in producer["files"].items():
        read(ROOT / name, pin)
    module = types.ModuleType("_historical_adoption")
    module.__file__ = str(ROOT / LOADER)
    raw = read(ROOT / LOADER, producer["files"][LOADER])
    exec(compile(raw, module.__file__, "exec"), module.__dict__)
    capture, api = module.load(ROOT, raw)
    check(
        {n: sha(data[0]) for n, data in capture.files.items()} == producer["files"],
        "producer closure differs",
    )
    check(
        capture.runtime["packages"] == producer["runtime"]["packages"]
        and capture.runtime["python"].split(".")[:2]
        == producer["runtime"]["python"].split(".")[:2],
        "runtime differs",
    )
    inputs = api.Inputs(ROOT, {ALIAS: api.FrozenFile.capture(physical(ALIAS))})
    for name, pin in manifest["inputs"].items():
        inputs.read(name, pin)
    check(inputs.ref(manifest["request"]) == request, "unbound request")
    rows = request["decisions"]
    decisions = {d["operation_id"]: d for d in rows}
    payloads = inputs.ref(request["payloads"])
    check(
        len(payloads) == len(decisions) == 584
        and list(decisions) == [p["operation_id"] for p in payloads],
        "order or coverage",
    )
    loaded = types.SimpleNamespace(
        inputs=inputs,
        request=request,
        decisions=decisions,
        context=inputs.ref(request["context"]),
        payloads=payloads,
    )
    return loaded, capture, api, manifest


def run(mode, scope, name):
    if mode not in ("original", "cached") or scope not in ("pilot", "all"):
        raise ValueError("expected original or cached and pilot or all")
    check(name.isalnum(), "invalid output")
    execution = fingerprint()
    folder = OUT / name
    folder.mkdir(mode=0o700)
    start, cpu = time.perf_counter(), time.process_time()
    loaded, capture, api, manifest = prepare()
    check(capture.runtime == execution["runtime"], "captured runtime differs")
    mark("load", start, cpu)
    check(
        sha(capture.files[APP][0])
        == "bdcbb9c7cd639f7d0cc27e6e57ce6317b390c1924591cd23bc8a68481242a404",
        "admission implementation changed",
    )
    records = []
    with (folder / "progress.jsonl").open("x") as progress:

        def passed(payload):
            row = loaded.decisions[payload["operation_id"]]
            record = {
                "decision": row,
                "payload_sha256": api.digest(payload),
                "status": "passed",
                "review_bytes": {},
            }
            for role in ("primary", "skeptic"):
                key = row[role]["path"]
                for n in (key, key[:-4] + "md"):
                    record["review_bytes"][n] = api.sha(loaded.inputs.read(n))
            records.append(record)
            progress.write(
                json.dumps(
                    {
                        "n": len(records),
                        "digest": api.digest(record),
                        "elapsed_s": time.perf_counter() - start,
                    }
                )
                + "\n"
            )
            progress.flush()
            if len(records) == 1 or len(records) % 10 == 0:
                mark("passed-" + str(len(records)), start, cpu)

        if mode == "original":
            if scope == "pilot":
                payload = loaded.payloads[0]
                row = loaded.decisions[payload["operation_id"]]
                api._reviews(loaded, [row["primary"], row["skeptic"]], payload)
                passed(payload)
            else:

                class Trace(list):
                    """List equality and order unchanged. Record each completed iteration."""

                    def __iter__(self):
                        for payload in super().__iter__():
                            yield payload
                            passed(payload)

                loaded.payloads = Trace(loaded.payloads)
                api._admitted(loaded)
        else:
            from mediaingredientmech.curate.checked_review_pass import validate_reviews

            stats = validate_reviews(api, capture, loaded, passed, pilot=scope == "pilot")
            emit(folder / "stats.json", stats)
    mark("admission", start, cpu)
    check(
        [r["decision"] for r in records] == manifest["decisions"][: 1 if scope == "pilot" else 584],
        "missing or changed decision",
    )
    capture.verify()
    loaded.inputs.verify()
    check(api.hashes(loaded.inputs.files) == manifest["inputs"], "unbound input")
    mark("reverification", start, cpu)
    emit(folder / "records.json", records)
    check(fingerprint() == execution, "execution changed during validation")
    emit(
        folder / "complete.json",
        {
            "execution": execution,
            "mode": mode,
            "scope": scope,
            "count": len(records),
            "digest": api.digest(records),
            "runtime": capture.runtime,
            "prior_runtime": manifest["producer"]["runtime"],
            "input_count": len(loaded.inputs.files),
            "source": api.sha(capture.files[APP][0]),
            "approval": False,
        },
    )
    print("Complete", len(records), api.digest(records), flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    run(*sys.argv[1:])
