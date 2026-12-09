"""Verify immutable scoped registry-publication evidence (#1955, 2026-12-09).

Inputs: this checkout, persisted original/integrated canaries, authentic private
packet, and focused native-test logs. Output: one aggregate phase receipt.
No source, review, index, mapping or release mutation is performed.
"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "45ccdc360cf706bcd5a0e2cd29974b2d3159a556"
REPORT = Path("reports/ardacin_registry_publication_1955")
PRESERVED = (
    "src/mediaingredientmech/curate/stable_sssom_publication.py",
    "src/mediaingredientmech/curate/stable_publication_producer.py",
    "src/mediaingredientmech/curate/qualified_publication.py",
    "src/mediaingredientmech/curate/qualified_publication_producer.py",
    "src/mediaingredientmech/primary_mapping_methods.py",
)
REVIEWED_ROW = "9f27ef71df7b0f72a781a58dc3485718b844d8f060b8fca893c75c2c176a5a75"


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(ROOT), *args])


def verify_admitted_row(row, recorded_sha256, proposal):
    """Recompute the complete payload; a digest label alone is not verification."""
    actual = sha(
        json.dumps(row, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    )
    require(
        row == proposal and actual == recorded_sha256 == REVIEWED_ROW,
        "Admitted payload differs from the exact reviewed row",
    )


def verify():
    head = git("rev-parse", "HEAD").decode().strip()
    baseline_raw = (ROOT / REPORT / "original-canary.json").read_bytes()
    integrated_raw = (ROOT / REPORT / "compatible-canary.json").read_bytes()
    baseline, integrated = json.loads(baseline_raw), json.loads(integrated_raw)
    require(integrated["baseline_sha256"] == sha(baseline_raw), "Original canary not selected")
    require(
        all(integrated[k] == v for k, v in baseline.items()), "Canary changed original provenance"
    )
    require(
        baseline["release_decisions_added"] == 0 and not baseline["source_qualification_verified"],
        "False source or release scope",
    )
    captured = {}
    for path, digest in baseline["input_sha256"].items():
        captured[path] = (ROOT / ".temp/registry-publication-1955/inputs" / path).read_bytes()
        require(
            sha(captured[path]) == digest,
            "Changed private review input: " + path,
        )
    proposal_ref = baseline["primary_index_probe"]["entries"][0]["proposal"]
    require(
        sha(captured[proposal_ref["path"]]) == proposal_ref["sha256"], "Frozen proposal differs"
    )
    proposal = json.loads(captured[proposal_ref["path"]])["proposed_row"]
    before, after = baseline["native_selection"], integrated["admitted_selection"]
    target = integrated["registry_admission"]["entry_id"]
    changed = []
    for old, new in zip(before["rows"], after["rows"], strict=True):
        if old["entry_id"] != target:
            require(old == new, "Separate parent or history changed")
        else:
            require(
                new["registry_row_admission"]["prior_selection"] == old, "Original selection lost"
            )
            require(
                all(
                    new.get(k) == old.get(k)
                    for k in (
                        "before_rows",
                        "candidate_row",
                        "mandatory_disposition",
                        "disposition",
                        "reason",
                    )
                ),
                "Original row or hold changed",
            )
            verify_admitted_row(
                new["proposed_row"], new["registry_row_admission"]["reviewed_row_sha256"], proposal
            )
            changed.append(new["registry_row_admission"]["reviewed_row_sha256"])
    require(
        changed == [REVIEWED_ROW],
        "Wrong admitted material row",
    )
    require(
        integrated["native_prepare_code_preserved"] and integrated["native_verify_code_preserved"],
        "Original native functions differ",
    )
    require(
        "completed qualified correction required" in integrated["publication_source_refusal"],
        "No qualified-source refusal",
    )
    producer = integrated["publication_producer_files"]
    for path, digest in producer.items():
        raw = (ROOT / path).read_bytes()
        require(
            sha(raw) == digest and git("show", f"{head}:{path}") == raw,
            "Producer not immutable at HEAD: " + path,
        )
    preserved = {}
    for path in PRESERVED:
        raw = git("show", f"{BASE}:{path}")
        require(raw == (ROOT / path).read_bytes(), "Historical operator changed: " + path)
        preserved[path] = sha(raw)
    require(
        not (ROOT / "reports/registry_publication/admissions.json").exists(),
        "Unexpected live enrollment",
    )
    log_paths = ("compatible-tests.log", "historical-native-canary-final.log")
    checks = {}
    for name, expected in zip(log_paths, ("52 passed", "1 passed"), strict=True):
        raw = (ROOT / REPORT / name).read_bytes()
        require(
            expected in raw.decode() and "FAILED " not in raw.decode(),
            "Required native test did not pass: " + name,
        )
        checks[name] = sha(raw)
    helper_log = (ROOT / REPORT / "receipt-mutation-tests.log").read_bytes()
    require(
        "5 passed" in helper_log.decode() and "FAILED " not in helper_log.decode(),
        "Receipt mutation tests did not pass",
    )
    return {
        "implementation_commit": head,
        "base_commit": BASE,
        "scope": "tested registry admission implementation; complete qualified-source publication remains pending",
        "original_canary_sha256": sha(baseline_raw),
        "integrated_canary_sha256": sha(integrated_raw),
        "authentic_input_files": len(baseline["input_sha256"]),
        "reviewed_row_sha256": changed[0],
        "preserved_operators": preserved,
        "publication_producer_files": producer,
        "native_test_logs": checks,
        "receipt_mutation_tests_sha256": sha(helper_log),
        "qualified_source_verified": False,
        "canonical_writes": 0,
        "enrolled_assertions": 0,
        "remaining_step": "Reopen the actual complete qualified four-owner source and current CAS proof; generate its current full native selection; bind its exact registry entry and every scientific input; obtain both complete publication assessments and technical acceptance; then exercise prepare/verify under separate authorization. Ordinary release review remains separate.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    receipt = verify()
    raw = json.dumps(receipt, indent=2, sort_keys=True).encode() + b"\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(raw)
    require(args.output.read_bytes() == raw, "Verification receipt not persisted")
    print(
        json.dumps(
            {
                "path": str(args.output),
                "sha256": sha(raw),
                "implementation_commit": receipt["implementation_commit"],
            }
        )
    )


if __name__ == "__main__":
    main()
