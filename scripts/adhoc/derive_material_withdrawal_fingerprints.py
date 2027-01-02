"""Derive opaque withdrawal-line fingerprints for material-only coverage (MIM #2037, 2026-12-11).

Read the seven archived #2031 decisions from its immutable, hashed Git blob.
Print only ordered row fingerprints and grouped material counts.
"""

import argparse
import ast
import hashlib
import json
import subprocess
import sys
from collections import Counter

COMMIT = "2c9d93869bfe6de6364d2154f189d0f5ac330549"
PATH = "scripts/adhoc/rehearse_jcm1503_membership.py"
BLOB = "64f374ef24c33ccffbc90d78f1cbffd2475bde6254e4f1ed33ad9e800b381805"


def derive(data=None):
    if data is None:
        data = subprocess.check_output(["git", "show", f"{COMMIT}:{PATH}"])
    if hashlib.sha256(data).hexdigest() != BLOB:
        raise ValueError("Unexpected archived native reader")
    profiles = {
        item.targets[0].id: item.value
        for item in ast.parse(data).body
        if isinstance(item, ast.Assign) and isinstance(item.targets[0], ast.Name)
    }
    parent = profiles["JCM"].args[-1]
    successor = profiles["HYDRATES"].args[-1]
    if not isinstance(successor, ast.BinOp) or ast.unparse(successor.left) != "JCM.excluded":
        raise ValueError("Unexpected successor decision schema")
    selected = ast.literal_eval(parent) + ast.literal_eval(successor.right)
    if len(selected) != len(set(selected)) or len(selected) != 7:
        raise ValueError("Expected exactly seven unique archived withdrawals")
    fingerprints = sorted(
        hashlib.sha256(f"{identifier}\t{key}\t1\n".encode()).hexdigest()
        for identifier, key in selected
    )
    return {
        "source_commit": COMMIT,
        "source_path": PATH,
        "source_sha256": BLOB,
        "withdrawn_row_sha256": fingerprints,
        "withdrawals_per_material": dict(sorted(Counter(item[0] for item in selected).items())),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--archived-source-stdin",
        action="store_true",
        help="Read the pinned historical source bytes from standard input.",
    )
    args = parser.parse_args()
    data = sys.stdin.buffer.read() if args.archived_source_stdin else None
    print(json.dumps(derive(data), indent=2, sort_keys=True))
