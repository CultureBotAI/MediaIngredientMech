"""Read exact frozen Madin outputs from M5 for the one-material writer audit.

Inputs: documented source root and frozen inventory. Output: private retained
files and digest receipts. Canary reads only one finalization file; full reads
the two graph files only after that canary passes. No M5 writes. 2026-12-09.
"""

import argparse
import hashlib
import json
import shlex
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOST = "marcins-MacBook-Pro-3.local"
BASE = "data/transformed/madin_etal/"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def store(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != raw:
            raise ValueError(f"Refusing changed retained file {path.name}")
    else:
        with path.open("xb") as stream:
            stream.write(raw)
    if path.read_bytes() != raw:
        raise ValueError("Persisted bytes differ")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--remote-root", required=True)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--mode", choices=("canary", "full"), required=True)
    args = parser.parse_args()
    remote = Path(args.remote_root)
    if not remote.is_absolute() or ".." in remote.parts or "\n" in str(remote):
        raise ValueError("Expected an absolute literal retained root")
    inventory_raw = args.inventory.read_bytes()
    inventory = json.loads(inventory_raw)
    if inventory["selected_kgm_revision"] != "f10fb3909ed32898a54176ca77e509a950d16b84":
        raise ValueError("Different frozen inventory")
    prefix = sha(str(remote).encode())[:12]
    output = ROOT / ".temp/madin-material-canary/retained-m5" / prefix
    manifest = BASE + "source_finalization.json"
    if args.mode == "full":
        if sha((output / manifest).read_bytes()) != inventory["inputs"][manifest]:
            raise ValueError("Verified physical manifest canary required")
    names = [manifest] if args.mode == "canary" else [BASE + "nodes.tsv", BASE + "edges.tsv"]
    receipts = []
    for name in names:
        raw = subprocess.check_output(
            [
                "ssh",
                "-o",
                "BatchMode=yes",
                "-o",
                "ConnectTimeout=10",
                HOST,
                "cat " + shlex.quote(str(remote / name)),
            ]
        )
        actual, expected = sha(raw), inventory["inputs"][name]
        store(output / name, raw)
        receipts.append(
            {
                "path": name,
                "sha256": actual,
                "expected_sha256": expected,
                "bytes": len(raw),
                "verified": actual == expected,
            }
        )
    receipt = {
        "remote_root": str(remote),
        "mode": args.mode,
        "inventory_sha256": sha(inventory_raw),
        "files": receipts,
        "remote_writes": 0,
        "all_verified": all(item["verified"] for item in receipts),
    }
    store(
        output / (args.mode + "-receipt.json"),
        (json.dumps(receipt, indent=2, sort_keys=True) + "\n").encode(),
    )
    print(json.dumps({"retained_root": str(output), **receipt}, indent=2))
    if not receipt["all_verified"]:
        raise ValueError("The retained candidate differs from the frozen source")


if __name__ == "__main__":
    main()
