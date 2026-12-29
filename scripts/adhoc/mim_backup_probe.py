"""MIM #1940/#1999, 2026-12-29. M1-only offline reservation proof.

Inputs are the pinned v7 request and unchanged M1 material checkout. Write
exclusive backup samples, readback and timings in MIM_CACHE_RUN. No entry
into native prepare, registration, application, network or M5 operations.
"""

import json
import os
import resource
import shutil
import sys
from pathlib import Path

from mediaingredientmech.curate import checked_preparation as prep
from mediaingredientmech.curate import curation_successor as native
from mediaingredientmech.curate.review_metrics import Measurements


def run(mode, label):
    prep._check(mode in ("plan", "pilot", "all") and label.isalnum(), "mode")
    root = Path(os.environ["MIM_V7_SOURCE"]).absolute()
    out = Path(os.environ["MIM_CACHE_RUN"]).resolve()
    prep._check(
        root.resolve(strict=True) == root
        and Path.cwd() == Path(__file__).resolve().parents[2]
        and not out.is_relative_to(root)
        and root.stat().st_dev == out.stat().st_dev,
        "M1 checkout and local evidence required",
    )
    prep._check(shutil.disk_usage(out).free >= 15 * 1024**3, "M1 disk pause")
    metrics = Measurements()
    script = Path(prep.__file__)
    with metrics.stage("capture"):
        capture = native._CAPTURE
        capture.verify()
        api = native.native()
        code = api.sha(script.read_bytes())
        request = api.FrozenFile.capture(Path(os.environ["MIM_V7_PREFLIGHT_REQUEST"]))
        prep._check(api.sha(request.content) == prep.REQUEST_SHA, "wrong request")
        states = prep._states(api.document(request.content))
        pins = {
            "request": prep.REQUEST_SHA,
            "module": code,
            "helper": api.sha(Path(__file__).read_bytes()),
            "inventory": api.digest(states),
            "source_root": api.sha(os.fsencode(root)),
            "native": api.digest({n: api.sha(v[0]) for n, v in capture.files.items()}),
            "runtime": capture.runtime,
            "metrics": api.sha(Path(sys.modules[Measurements.__module__].__file__).read_bytes()),
        }
    if mode == "plan":
        print(pins, len(states), sum(pin is not None for pin in states.values()), flush=True)
        return
    if mode == "pilot":
        name = next(n for n, pin in states.items() if pin is not None)
        selected = {name: states[name]}
    else:
        pilot = json.loads((out / (label + "pilot") / "verified.json").read_bytes())
        prep._check(pilot["pins"] == pins and pilot["count"] == 1, "different pilot")
        selected = states
        name = next(n for n, pin in states.items() if pin is not None)
        first = api.FrozenFile.capture(out / (label + "pilot") / "before-00000.bin")
        prep._check(api.sha(first.content) == states[name], "pilot backup bytes differ")
    folder = out / (label + mode)
    prior = resource.getrlimit(resource.RLIMIT_NOFILE)
    print("Initial limits", prior, "requested backups", len(selected), flush=True)
    tree, result = prep.preflight(native, root, folder, selected, floor_bytes=15 * 1024**3)
    prep._check(resource.getrlimit(resource.RLIMIT_NOFILE) == prior, "process limit changed")
    with metrics.stage("independent_readback"):
        order = result.pop("order")
        prep._check(order == [n for n, pin in selected.items() if pin is not None], "wrong order")
        prep._check(
            result["backups"] == len(order) and len(list(folder.iterdir())) == len(order) + 3,
            "incomplete backup probe",
        )
        for i, name in enumerate(order):
            raw = api.FrozenFile.capture(folder / f"before-{i:05d}.bin").content
            prep._check(
                api.sha(raw) == selected[name] and raw == (root / name).read_bytes(), "bad backup"
            )
        if mode == "all":
            prep._check(
                len(order) == 9987 and result["total_bytes"] == 57313873, "different inventory"
            )
        request.verify()
        capture.verify()
        prep._check(api.sha(script.read_bytes()) == code, "code drift")
    tree.put(
        "verified.json",
        api.encoded(
            {
                "count": len(order),
                "pins": pins,
                "result": result,
                "stages": metrics.totals,
                "restored_limits": list(prior),
            }
        ),
    )
    tree.check()
    print("Verified", result, flush=True)


if __name__ == "__main__":
    os.umask(0o077)
    run(*sys.argv[1:])
