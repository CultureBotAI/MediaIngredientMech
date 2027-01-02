"""Compare native rejection TSVs for the December candidate and #1743 trial.

Inputs are both mapping files, the original review, and two native reject TSVs.
Writes a JSON review with original positions and byte-preservation counts for
release issues #1841 and #1843. 2026-12-09.
"""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from review_successor_new_rows import canonical, compact, digest, require


ORIGINAL = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
REVIEW = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
TRIAL = "956121229645554215975ddd24956fe1401982fde42520017bfcf643335668e1"
ORIGINAL_REJECTS = "00ace5792b276786a124d376460336a671f1dc53e510089c7690c73b297b85d5"
TRIAL_REJECTS = "9c90bc88155037b4188652195884425690a7252dc3878cab56d482e594ec25c3"
ROOT = Path(__file__).resolve().parents[2]
VALIDATOR_REVISION = "e5628799b8ebbad122269caa93fb7ec98b8f0d16"
VALIDATOR_SHA256 = "23a0c1a469fe7e26a65da545966f46b49b0a275690b22150d44fdc98c1db135f"
MANIFEST_SHA256 = "a970aa4b9da159c42993cdae09e4750f52fddb27fea8a35a4308707fab45629c"
VERIFIED = "Verified pinned Rule B4 node tables: BTO, CHEBI, ENVO, FOODON, MICRO, UBERON."
M5_LOGS = ("bb905003b9ee767b6744c4123d6ec6779f47e511e6516f28448158da7fac7dd8",
           "6987ebb4c95e8111ceae79e2add51267cd3ac17e1c3dd863edb3a1c40c768f2b")


def checked(path, expected):
    raw = path.read_bytes()
    require(digest(raw) == expected, f"unexpected content for {path}")
    return raw


def rejection_summary(path, expected, rows, decisions):
    lookup = defaultdict(list)
    for position, row in enumerate(rows, 1):
        lookup[compact(row)].append(position)
    raw = checked(path, expected)
    _, rejects, _ = canonical(raw)
    counts = Counter()
    by_disposition = Counter()
    affected = set()
    label_findings = []
    for rejection in rejects:
        reason = rejection.pop("reject_reason")
        matches = lookup[compact(rejection)]
        require(len(matches) == 1, "rejection must identify one complete source row")
        position = matches[0]
        rule = reason.split(":", 1)[0]
        require((position, rule) not in affected, "duplicate finding at source position")
        affected.add((position, rule))
        counts[rule] += 1
        disposition = decisions[position - 1]["disposition"]
        by_disposition[disposition] += 1
        if rule == "Rule B4":
            label_findings.append(dict(position=position, disposition=disposition, reason=reason))
    positions = {p for p, _ in affected}
    return dict(
        sha256=digest(raw), findings=len(rejects), rows=len(positions),
        by_rule=dict(counts), by_disposition=dict(by_disposition), label_findings=label_findings,
    ), positions


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "trial", "review", "candidate_rejects", "trial_rejects", "candidate_log", "trial_log"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--recorded-m5", action="store_true", help="Require both original M5 transcript hashes.")
    args = parser.parse_args()
    checked(ROOT / "scripts/validate_sssom_invariants.py", VALIDATOR_SHA256)
    checked(ROOT / "reports/successor_sssom_20261208/kg-microbe-ontology-nodes.sha256", MANIFEST_SHA256)
    logs = []
    for path, recorded in zip((args.candidate_log, args.trial_log), M5_LOGS, strict=True):
        raw = checked(path, recorded) if args.recorded_m5 else path.read_bytes()
        log = raw.decode()
        require(log.splitlines().count(VERIFIED) == 1, f"{path} lacks exact six-table verification")
        logs.append(log)
    candidate_log, trial_log = logs
    require(f"FAIL: 81 reject(s) in {args.candidate.name} " in candidate_log and
            "with exit code 2" in candidate_log, "candidate log lacks the expected failed release check")
    require(f"OK: {args.trial.name} passed Rules " in trial_log and ", B4." in trial_log and
            "written with header only." in trial_log and "with exit code" not in trial_log,
            "trial log lacks the completed native pass")
    header, original, old_lines = canonical(checked(args.candidate, ORIGINAL))
    new_header, proposed, new_lines = canonical(checked(args.trial, TRIAL))
    require(header == new_header, "source metadata or column header changed")
    decisions = json.loads(checked(args.review, REVIEW))["decisions"]
    counts = Counter()
    changes = set()
    for position, (row, old, new, decision) in enumerate(zip(
        original, old_lines, new_lines, decisions, strict=True
    ), 1):
        require(decision["source_position"] == position and decision["row_sha256"] == digest(compact(row).encode()),
                f"decision does not identify the original at {position}")
        disposition = decision["disposition"]
        require(old == new or disposition == "WITHHOLD", f"protected row changed at {position}")
        if old != new:
            changes.add(position)
        counts[f"{disposition}_{'unchanged' if old == new else 'changed'}"] += 1
    candidate, rejected = rejection_summary(args.candidate_rejects, ORIGINAL_REJECTS, original, decisions)
    trial, trial_rejected = rejection_summary(args.trial_rejects, TRIAL_REJECTS, proposed, decisions)
    require(changes == rejected and not trial_rejected, "changed positions must match all original rejections")
    report = dict(
        execution=dict(validator_revision=VALIDATOR_REVISION, validator_sha256=VALIDATOR_SHA256,
                       ontology_manifest_sha256=MANIFEST_SHA256, verified_namespaces=VERIFIED,
                       expected_native_exits=[2, 0]),
        original_sha256=ORIGINAL, trial_sha256=TRIAL, original_review_sha256=REVIEW,
        row_bytes=dict(counts),
        changed_positions_equal_original_rejections=True, candidate=candidate, trial=trial,
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
