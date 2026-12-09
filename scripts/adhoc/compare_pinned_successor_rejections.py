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
    return dict(
        sha256=digest(raw), findings=len(rejects), rows=len({p for p, _ in affected}),
        by_rule=dict(counts), by_disposition=dict(by_disposition), label_findings=label_findings,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("candidate", "trial", "review", "candidate_rejects", "trial_rejects"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    header, original, old_lines = canonical(checked(args.candidate, ORIGINAL))
    new_header, proposed, new_lines = canonical(checked(args.trial, TRIAL))
    require(header == new_header, "source metadata or column header changed")
    decisions = json.loads(checked(args.review, REVIEW))["decisions"]
    counts = Counter()
    for position, (row, old, new, decision) in enumerate(zip(
        original, old_lines, new_lines, decisions, strict=True
    ), 1):
        require(decision["source_position"] == position and decision["row_sha256"] == digest(compact(row).encode()),
                f"decision does not identify the original at {position}")
        disposition = decision["disposition"]
        require(old == new or disposition == "WITHHOLD", f"protected row changed at {position}")
        counts[f"{disposition}_{'unchanged' if old == new else 'changed'}"] += 1
    report = dict(
        original_sha256=ORIGINAL, trial_sha256=TRIAL, original_review_sha256=REVIEW,
        row_bytes=dict(counts),
        candidate=rejection_summary(args.candidate_rejects, ORIGINAL_REJECTS, original, decisions),
        trial=rejection_summary(args.trial_rejects, TRIAL_REJECTS, proposed, decisions),
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
