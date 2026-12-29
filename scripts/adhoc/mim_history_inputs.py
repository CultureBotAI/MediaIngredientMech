"""MIM #1940/#1999, 2026-12-29. Reconstruct an offline audit input set.

Read the saved original request, manifest and receipt. Emit a NUL-delimited
archive list or verify and materialize only pinned regular files from stdin in
an empty private M1 checkout. No Git writes, remote commands or source edits.
"""

import hashlib
import importlib.metadata
import json
import os
import platform
import sys
import tarfile
from pathlib import Path

BENCH = Path(os.environ["MIM_BENCH"])
OUT = Path(os.environ["MIM_CACHE_RUN"])
ROOT = OUT / "root"
MANIFEST = "e463d70611fbda835e1d487108261f7bbb6bba02d73854109e672e3dcb8d18ad"
APPLICATION = "a771f9813926003f9d1fcd31890b9dafbf565d3d8d5c31b1e0d55056aa6eac3f"
CONTEXT = "cd77d7404e3596af3664fa689060eb614de24fc09a76a39ecdda9ef26fd3b63b"
PILOT = "data/curated/unmapped_ingredients.yaml"
ALIAS = "data/ingredients/mapped/PPLO_Medium.yaml"


def physical(name):
    # Both spellings occur as keys. Keep a distinct file for the second on
    # case-insensitive APFS, and bind it by the original logical key in Inputs.
    if name == ALIAS:
        return ROOT / ".temp/verified-case-evidence" / name
    return ROOT / name


def check(value, why):
    if not value:
        raise ValueError(why)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path, pin):
    check(path.resolve(strict=True) == path and path.is_file(), str(path))
    data = path.read_bytes()
    check(sha(data) == pin, "input mismatch " + str(path))
    return data


def fingerprint():
    """Bind the launcher, evidence helpers, actual reader, runtime and interpreter."""
    root = Path(__file__).resolve().parents[2]
    files = [
        "scripts/adhoc/mim_cache_serial.sh",
        "scripts/adhoc/mim_compare_reviews.py",
        "scripts/adhoc/mim_replay_gate.py",
        "scripts/adhoc/mim_history_inputs.py",
        "scripts/adhoc/mim_review_timing.py",
        "src/mediaingredientmech/curate/checked_review_pass.py",
        "src/mediaingredientmech/curate/review_metrics.py",
    ]
    return {
        "code": {name: sha((root / name).read_bytes()) for name in files},
        "executable": sha(Path(sys.executable).read_bytes()),
        "environment": sha(os.fsencode(sys.executable) + b"\0" + os.fsencode(sys.prefix)),
        "runtime": current_runtime(),
    }


def current_runtime():
    return {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "packages": {
            name: importlib.metadata.version(name)
            for name in (
                "PyYAML",
                "curies",
                "jsonschema",
                "linkml",
                "linkml-runtime",
                "pandas",
                "sssom",
            )
        },
    }


def metadata():
    m = json.loads(read(BENCH / "adoption.json", MANIFEST))
    receipt = json.loads(read(OUT / "application.json", APPLICATION))
    request = json.loads(read(BENCH / "request.json", m["request"]["sha256"]))
    check(
        receipt["state"] == "COMPLETE"
        and receipt["manifest"]["sha256"] == MANIFEST
        and receipt["recovery_required"] is False
        and m["decisions"] == request["decisions"]
        and len(m["decisions"]) == 584,
        "historical receipt",
    )
    return m, receipt, request


def safe(name):
    p = Path(name)
    check(
        p.as_posix() == name
        and p.parts
        and not p.is_absolute()
        and not name.startswith("-")
        and not set(p.parts) & {"..", ".git"}
        and not any(c in name for c in "\r\n\0"),
        "invalid path",
    )
    return name


def mapping():
    m, receipt, _ = metadata()
    pins = json.loads(read(BENCH.parent / "prior-fit-context.json", CONTEXT))[
        "predecessor_closure"
    ][m["root"]]
    result = {}
    for dest, pin in m["inputs"].items():
        original = receipt["beforeimages"].get(dest)
        source = original["path"] if original else dest
        if original:
            check(pin == original["sha256"], "beforeimage")
        check(pins[source] == pin and source not in result, "missing or duplicate " + source)
        result[safe(source)] = (safe(dest), pin)
    check(len(result) == 7346, "scope")
    return result


def main(mode, phase):
    os.umask(0o077)
    check(phase in ("pilot", "rest", "all") and mode in ("plan", "unpack", "verify"), "mode")
    check(ROOT.resolve(strict=True) == ROOT and (ROOT / ".git").is_dir(), "private root")
    items = mapping()
    if phase == "rest":
        read(ROOT / PILOT, next(pin for dest, pin in items.values() if dest == PILOT))
    subset = {
        k: v for k, v in items.items() if phase == "all" or (v[0] == PILOT) == (phase == "pilot")
    }
    if mode in ("plan", "unpack"):
        for source, (name, pin) in list(subset.items()):
            if os.path.lexists(physical(name)):
                read(physical(name), pin)
                del subset[source]
    if mode == "plan":
        sys.stdout.buffer.write(b"".join(os.fsencode(k) + b"\0" for k in subset))
        return
    if mode == "unpack":
        check(phase != "all", "run pilot first")
        missing = dict(subset)
        with tarfile.open(fileobj=sys.stdin.buffer, mode="r|gz") as tree:
            for member in tree:
                check(
                    member.name in missing and member.isreg() and not member.linkname,
                    "unexpected member " + member.name,
                )
                name, pin = missing.pop(member.name)
                data = tree.extractfile(member).read()
                check(len(data) == member.size and sha(data) == pin, "archive digest " + name)
                path = physical(name)
                check(path.resolve() == path, "nonphysical output")
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("xb") as output:
                    output.write(data)
        check(not missing, "short archive")
    sizes = [len(read(physical(name), pin)) for name, pin in subset.values()]
    print(json.dumps({"files": len(sizes), "bytes": sum(sizes), "phase": phase, "checked": mode}))


if __name__ == "__main__":
    main(*sys.argv[1:])
