"""Verify the M1 operator receipts for MIM #1905, #1906 and #1914 (2026-12-09).

Run against the five physical JSON outputs of the original native readers and the
MIM Git history. Emit a compact scope/ancestry report. No source or release writes.
"""

import argparse
import hashlib
import json
import subprocess
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PUBLISHER = "116c30c8fc7ac1e7f46528969066fad2d322a344"
REPLAY = "46d9f4b0e2ef67e8c3b94452f258520100ab1095"
OPERATOR = "a385e9ed7fb936100cc2d44ed6624b90ce7fbbd2"
TREE = "f9f3b3d27a2603910319f48d608d72ff26d47283"
MEASURED = "effe8e2d2918c22f7af7223ada98b14af3b40b8c"
ORIGINAL = "e16099f31eeea8d902698e677a66a8ace5deb7ff"
CAS = "17c338f1860a68670288bd88344bb026408f9c9e"
BASE = "reports/successor_sssom_20261208/"
CAS_DIR = BASE + "qualified-seven-cas-1879/"
HASHES = {
    "native-original-canary.json": "f2589cccae26e5a85b1da961b16a936221068e1eb7fd3276c84790d6ad2b1457",
    "original-replay.json": "e4ba0a82a40c2dbf6368832f78a042bf00054680b58f16da7ace36eef2ea8275",
    "source-publication-capture.json": "a69e373af456355cbdff88c3023827b4ff857b9db962f03389142dd7913d2bc9",
    "ardacin.json": "1503b89de2a586bb759217f338b9ce7ed240ae69bb996efa2c830595adfc13cf",
    "all-comments.json": "314dd6b13fd9536f99932735feb3c3d5a53587c23498bb7368ba88c4189b951a",
}


def git(*args):
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(ROOT), *args]
    )


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def git_doc(revision, path):
    return json.loads(git("show", f"{revision}:{path}"))


def same(left, right):
    return json.dumps(left, sort_keys=True) == json.dumps(right, sort_keys=True)


def compare_revision_only(current, prior, field):
    require(current.get(field) == OPERATOR, "Unexpected operator revision")
    require(
        same(current, {**prior, field: OPERATOR}),
        f"Historical receipt differs beyond {field}",
    )


def verify(directory):
    require(
        git("rev-parse", OPERATOR + "^{tree}").decode().strip() == TREE,
        "Chosen checkout differs",
    )
    require(
        git("merge-tree", "--write-tree", PUBLISHER, REPLAY).decode().strip() == TREE,
        "The selected tree does not equal the exact composition of the reviewed heads",
    )
    require(
        git(
            "merge-tree",
            "--write-tree",
            "2e0c8b13925d13493339e279b28281df7a8e2b6f",
            "3a4c78ace5f663fa2a265808590b6aa334802e7c",
        )
        .decode()
        .strip()
        == MEASURED,
        "Earlier measured tree differs",
    )
    reports = {}
    for name, digest in HASHES.items():
        raw = (directory / name).read_bytes()
        require(sha(raw) == digest, f"Changed physical receipt: {name}")
        reports[name] = json.loads(raw)
    capture = reports["source-publication-capture.json"]
    source, publication = capture["source_files"], capture["publication_files"]
    require(
        capture["operator_revision"] == OPERATOR
        and len(source) == 50
        and len(publication) == 53
        and all(publication.get(name) == value for name, value in source.items()),
        "Incomplete nested native captures",
    )
    for path, value in publication.items():
        actual = git("show", f"{OPERATOR}:{path}")
        require(
            sha(actual) == value and actual == git("show", f"{MEASURED}:{path}"),
            f"Changed captured member: {path}",
        )

    original, replay = (
        reports["native-original-canary.json"],
        reports["original-replay.json"],
    )
    compare_revision_only(
        replay,
        git_doc(
            REPLAY,
            BASE + "primary-grounding-intake/e160-qualification-operator-replay.json",
        ),
        "prospective_operator_revision",
    )
    require(
        original["original_operator_revision"] == ORIGINAL
        and original["publisher_files"] == 46
        and original["publisher_file_map_sha256"] == replay["publisher_file_map_sha256"]
        and original["runtime"] == capture["runtime"]
        and original["source_qualification_verified"] is False
        and replay["original_strict_reconstruction_rejected_prospective_bytes"] is True,
        "Original capture or substitution control failed",
    )
    for name, prior in (
        ("ardacin.json", "ardacin-canary.json"),
        ("all-comments.json", "three-comments.json"),
    ):
        compare_revision_only(
            reports[name],
            git_doc(PUBLISHER, BASE + "qualified-reviewed-comments/" + prior),
            "operator_revision",
        )
    full = reports["all-comments.json"]
    require(
        full["release_decisions_added"] == 0
        and full["source_bindings_added"] == 0
        and all(
            entry["release_disposition"] == "WITHHOLD" for entry in full["corrections"]
        ),
        "Unexpected publication decision",
    )

    witness_bytes = git("show", f"{CAS}:{CAS_DIR}m5-repaired-operator.json")
    witness = json.loads(witness_bytes)
    require(
        sha(witness_bytes)
        == "15891835ed20173cc22be564f6c0c1c02786e2ec28d57d2a7aa45de9014366ab"
        and set(witness["publication_files"]) == set(publication)
        and set(witness["source_files"]) == set(source),
        "Original CAS program paths or witness differ",
    )
    old = git_doc(CAS, CAS_DIR + "full.json")
    prior = git_doc(CAS, CAS_DIR + "repaired-m5-full.json")
    require(
        same(prior["diagnostics"], old["diagnostics"])
        and len(prior["diagnostics"]) == 7
        and all(
            item["bound_claims_written"] is False
            and item["scientific_approval_added"] is False
            for item in (old, prior)
        ),
        "Earlier CAS histories differ",
    )
    return {
        "scope": "M1 prospective operator code and historical publication choices",
        "operator": OPERATOR,
        "tree": TREE,
        "reviewed_parents": [PUBLISHER, REPLAY],
        "measured_intersection_tree": MEASURED,
        "native_source_files": len(source),
        "native_publication_files": len(publication),
        "historical_operator": ORIGINAL,
        "historical_native_publisher_files": original["publisher_files"],
        "portable_replay": replay["portable_code_readback"],
        "historical_named_rows": full["original_generated_rows"],
        "original_canonical_rows": full["original_canonical_rows"],
        "native_selection_entries": full["native_rows_compared"],
        "held_comment_positions": [
            entry["canonical_position"] for entry in full["corrections"]
        ],
        "prior_cas_witnesses": [
            old["operator_witness_sha256"],
            prior["operator_witness_sha256"],
        ],
        "m5_required_program_changes": {
            path: {"previous": witness["publication_files"][path], "prospective": value}
            for path, value in publication.items()
            if witness["publication_files"][path] != value
        },
        "earlier_diagnostic_actions": dict(
            Counter(entry["action"] for entry in prior["diagnostics"])
        ),
        "new_m5_witness_acquired": False,
        "live_source_qualification_verified": False,
        "new_cas_claims": 0,
        "new_release_decisions": 0,
        "physical_receipts": HASHES,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt_directory", type=Path)
    print(
        json.dumps(
            verify(parser.parse_args().receipt_directory), sort_keys=True, indent=2
        )
    )
