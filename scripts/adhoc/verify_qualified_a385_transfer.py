#!/usr/bin/env python3
"""Verify the private M1 a385 transfer canary for MIM #1914, 2026-12-09.

Inputs: bundle, fresh baseline-plus-bundle sparse checkout and the earlier M1
native capture. Outputs: one actual native capture, its stderr, and a compact
engineering receipt in the private transfer directory. Existing output files
are never overwritten. This runs no M5 command and grants no scientific status.
"""
import argparse
import hashlib
import json
import os
import platform
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OPERATOR = "a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2"
BASELINE = "e16099f31eeea8d902698e677a66a8ace5deb7ff"
TREE = "f9f3b3d27a2603910319f48d608d72ff26d47283"
EVIDENCE = "2d1b23fcd095d841ce00751044e437b6736b4ab1"
EVIDENCE_PATH = "reports/successor_sssom_20261208/composed-qualified-operator/source-publication-capture.json"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def git(root, *args):
    return subprocess.check_output(["git", "--no-lazy-fetch", "-C", str(root), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transfer_directory", type=Path)
    parser.add_argument("reference_capture", type=Path)
    parser.add_argument("--python", type=Path, required=True)
    args = parser.parse_args()
    destination = args.transfer_directory.resolve()
    checkout = destination / "canary-checkout"
    bundle = destination / "a385e9ed7-from-e16099f31.bundle"
    receipts = destination / "receipts"
    capture_path = receipts / "source-publication-capture.json"
    stderr_path = receipts / "native-capture.stderr"
    output = receipts / "transfer-verification.json"
    for path in (capture_path, stderr_path, output):
        if path.exists():
            raise FileExistsError(f"Preserve existing output; choose a fresh canary: {path}")
    assert git(checkout, "rev-parse", "HEAD").decode().strip() == OPERATOR
    assert git(checkout, "rev-parse", "HEAD^{tree}").decode().strip() == TREE
    assert git(checkout, "rev-parse", "baseline-e160").decode().strip() == BASELINE
    assert git(checkout, "cat-file", "-t", BASELINE).decode().strip() == "commit"
    assert git(checkout, "cat-file", "-t", OPERATOR).decode().strip() == "commit"
    assert not git(checkout, "status", "--porcelain", "--untracked-files=all").strip()
    assert not (checkout / ".git/objects/info/alternates").exists()
    assert "GIT_ALTERNATE_OBJECT_DIRECTORIES" not in os.environ
    before = (receipts / "operator-before-import.txt").read_text()
    assert "Not a valid object name " + OPERATOR + "^{commit}" in before
    verify = subprocess.run(["git", "-C", str(checkout), "bundle", "verify", str(bundle)],
                            capture_output=True, text=True, check=True)
    assert BASELINE in verify.stdout + verify.stderr
    assert git(checkout, "bundle", "list-heads", str(bundle)).decode().strip() == OPERATOR + " HEAD"
    reference = args.reference_capture.read_bytes()
    recorded = git(ROOT, "show", EVIDENCE + ":" + EVIDENCE_PATH)
    assert reference == recorded
    env = os.environ.copy()
    env["PYTHONPATH"] = str(checkout / "src")
    env["GIT_NO_LAZY_FETCH"] = "1"
    command = [str(args.python.absolute()), "scripts/adhoc/check_qualified_successor_operator_1871.py", "inspect"]
    with capture_path.open("xb") as stdout, stderr_path.open("xb") as stderr:
        subprocess.run(command, cwd=checkout, env=env, stdout=stdout, stderr=stderr, check=True)
    actual_raw = capture_path.read_bytes()
    actual = json.loads(actual_raw)
    assert actual_raw == reference
    assert actual["operator_revision"] == OPERATOR
    assert len(actual["source_files"]) == 50
    assert len(actual["publication_files"]) == 53
    for path, expected in actual["publication_files"].items():
        physical = (checkout / path).read_bytes()
        assert digest(physical) == expected
        assert physical == git(checkout, "show", OPERATOR + ":" + path)
    assert all(actual["publication_files"][path] == pin for path, pin in actual["source_files"].items())
    assert not git(checkout, "status", "--porcelain", "--untracked-files=all").strip()
    git(checkout, "fsck", "--connectivity-only", "--no-dangling")
    result = {
        "scope": "M1 operator-transfer engineering canary; no M5 witness or scientific review",
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "operator_revision": OPERATOR,
        "operator_tree": TREE,
        "required_baseline": BASELINE,
        "bundle": {"name": bundle.name, "bytes": bundle.stat().st_size,
                   "sha256": digest(bundle.read_bytes()), "verify_passed": True},
        "fresh_operator_absent_before_import": True,
        "git_object_alternates": False,
        "baseline_bootstrap": "shallow local blob-filtered fetch of e160; unchanged base blobs hydrated for sparse paths",
        "source_files": 50,
        "publication_files": 53,
        "all_publication_files_match_physical_and_git_bytes": True,
        "native_capture": {"path": "receipts/source-publication-capture.json",
                           "sha256": digest(actual_raw), "bytes": len(actual_raw),
                           "byte_identical_to_1917_capture": True},
        "reference_capture": {"revision": EVIDENCE, "path": EVIDENCE_PATH,
                              "sha256": digest(reference)},
        "runtime": actual["runtime"],
        "machine_architecture": platform.machine(),
        "native_command": command,
        "native_lazy_fetch_disabled": True,
        "clean_checkout_after_capture": True,
        "disk_free_bytes_at_verification": shutil.disk_usage(destination).free,
        "m5_commands_executed": False,
        "production_enrollment": False,
        "release_votes": 0,
        "source_bindings": 0,
    }
    output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
