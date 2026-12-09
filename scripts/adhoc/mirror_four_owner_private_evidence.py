"""Mirror the exact private four-owner evidence union from M5, 2026-12-09.

Input: the pinned original assessed request, using only operational_policy,
source_context, four proposal refs and their evidence refs. Output: unchanged
relative paths and a private byte-verification receipt for the December target.
The live operational-policy canary is mandatory before the complete transfer.
This helper reads M5 with SSH cat; it creates no remote files or current votes.
"""

import argparse
import hashlib
import json
import os
import re
import shlex
import stat
import subprocess
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

REQUEST_SHA = "b77759b4186396de912305dac125341cdc7add6b454945f1061f7c7cdf40fcb6"
OWNERS = {"MIM:0001521", "MIM:0003275", "MIM:0003279", "MIM:0003288"}
HOST = "marcins-MacBook-Pro-3.local"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode()


def regular(path):
    require(stat.S_ISREG(path.lstat().st_mode), f"not a regular file: {path}")
    return path.read_bytes()


def child(root, relative):
    name = PurePosixPath(relative)
    require(not name.is_absolute() and name.parts and ".." not in name.parts,
            f"unsafe relative path: {relative}")
    require(str(name) == relative and "\\" not in relative and "\x00" not in relative,
            f"noncanonical relative path: {relative}")
    path = root / relative
    require(not any(p.is_symlink() for p in (root, *path.parents, path)),
            f"symlink in destination: {relative}")
    return path


def specification(request_path):
    raw = regular(request_path)
    require(sha(raw) == REQUEST_SHA, "original assessed request digest differs")
    request = json.loads(raw)
    operations = request["operations"]
    require(len(operations) == 4 and {x["mim_id"] for x in operations} == OWNERS,
            "original four-owner selection differs")
    refs = []
    for name in ("operational_policy", "source_context"):
        refs.append((request[name], name))
    for operation in operations:
        refs.append((operation["proposal"], operation["mim_id"] + ":proposal"))
        refs.extend((ref, operation["mim_id"] + ":evidence") for ref in operation["evidence"])
    selected = {}
    for ref, role in refs:
        require(set(ref) == {"path", "sha256"}, "unexpected selected reference fields")
        require(re.fullmatch(r"[0-9a-f]{64}", ref["sha256"]), "invalid file digest")
        item = selected.setdefault(ref["path"], {"sha256": ref["sha256"], "roles": []})
        require(item["sha256"] == ref["sha256"], "conflicting reference digests")
        item["roles"].append(role)
    votes = {operation[role]["path"] for operation in operations for role in ("primary", "skeptic")}
    require(not votes.intersection(selected), "current-vote paths entered evidence selection")
    return request, dict(sorted(selected.items()))


def read_remote(root, relative):
    path = shlex.quote(str(PurePosixPath(root) / relative))
    # Only read-only shell builtins and cat run on M5. No remote staging/archive.
    command = f"test -f {path} && test ! -L {path} && exec /bin/cat {path}"
    result = subprocess.run(
        ["ssh", "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", HOST, command],
        check=True, capture_output=True, timeout=120,
    )
    return result.stdout


def persist(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    require(regular(path) == raw, f"persisted bytes differ: {path}")


def verify_membership(destination, selected, complete):
    actual = set()
    if destination.exists():
        for path in destination.rglob("*"):
            require(not path.is_symlink(), f"unexpected local symlink: {path}")
            if path.is_file():
                actual.add(path.relative_to(destination).as_posix())
    require(actual <= set(selected), "destination contains files outside authorized union")
    if complete:
        require(actual == set(selected), "destination does not contain the exact evidence union")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("plan", "canary", "all", "verify"))
    parser.add_argument("--request", type=Path, required=True)
    parser.add_argument("--destination", type=Path, required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--canary-receipt", type=Path)
    args = parser.parse_args()
    request, selected = specification(args.request)
    destination = args.destination.absolute()
    paths = {name: child(destination, name) for name in selected}
    verify_membership(destination, selected, False)
    pins = {name: item["sha256"] for name, item in selected.items()}
    helper_sha = sha(regular(Path(__file__)))
    common = {"request_sha256": REQUEST_SHA, "source_identity": request["identity"],
              "host": HOST, "destination": str(destination), "helper_sha256": helper_sha,
              "selection_sha256": sha(encoded(pins)), "selected_file_count": len(selected)}
    if args.operation == "plan":
        print(json.dumps({**common, "canary": request["operational_policy"], "files": pins}, sort_keys=True))
        return
    require(args.receipt is not None and not args.receipt.exists(), "select a new receipt path")
    require(not args.receipt.absolute().is_relative_to(destination), "receipt must be outside evidence union")
    if args.operation == "all":
        require(args.canary_receipt is not None, "complete transfer requires live canary receipt")
        canary = json.loads(regular(args.canary_receipt))
        require(all(canary.get(key) == value for key, value in common.items())
                and canary.get("operation") == "canary" and canary.get("status") == "verified"
                and canary["verified_file_count"] == 1, "canary differs from selected transfer")
        policy = request["operational_policy"]
        require(sha(regular(paths[policy["path"]])) == policy["sha256"], "canary readback differs")
    names = [request["operational_policy"]["path"]] if args.operation == "canary" else list(selected)
    files = []
    for name in names:
        path, item = paths[name], selected[name]
        if args.operation == "verify":
            raw = regular(path)
        else:
            raw = read_remote(request["identity"]["root"], name)
            require(raw and sha(raw) == item["sha256"], f"remote content digest differs: {name}")
            if path.exists():
                require(regular(path) == raw, f"existing evidence differs: {name}")
            else:
                persist(path, raw)
        reread = regular(path)
        require(reread and sha(reread) == item["sha256"], f"physical mirror digest differs: {name}")
        files.append({"path": name, "sha256": item["sha256"], "bytes": len(reread), "roles": item["roles"]})
    verify_membership(destination, selected, args.operation != "canary")
    # Read all selected files again before writing the receipt, including reused files.
    for item in files:
        require(sha(regular(paths[item["path"]])) == item["sha256"], "terminal readback differs")
    require(sha(regular(args.request)) == REQUEST_SHA, "original request changed")
    receipt = {**common, "operation": args.operation, "status": "verified",
               "finished_at": datetime.now(timezone.utc).isoformat(), "files": files,
               "verified_file_count": len(files), "total_bytes": sum(x["bytes"] for x in files),
               "remote_writes": 0, "current_scientific_votes_added": 0}
    persist(args.receipt, encoded(receipt))
    print(json.dumps({key: value for key, value in receipt.items() if key != "files"}, sort_keys=True))
    print("receipt_sha256=" + sha(regular(args.receipt)))


if __name__ == "__main__":
    main()
