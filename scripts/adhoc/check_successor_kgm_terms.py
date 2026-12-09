"""Check the successor's supported/withheld term compatibility for release #1697, 2026-12-08.

Inputs are canonical SSSOM, full row review, native invariant rejects, and KG-Microbe
ontology transforms. Write a JSON receipt with disposition counts and positions.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from review_successor_new_rows import canonical, compact, digest, require

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validate_sssom_invariants as validator  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source", "review", "rejects", "transforms", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    parser.add_argument("--only", type=int, help="Limit the check to one source position")
    args = parser.parse_args()
    raw = args.source.read_bytes()
    _, rows, _ = canonical(raw)
    review = json.loads(args.review.read_bytes())
    require(review["source_sha256"] == digest(raw), "stale selection")
    selected = review["decisions"]
    require(len(selected) == len(rows), "incomplete selection")
    _, rejects, _ = canonical(args.rejects.read_bytes())
    reject_by_row = defaultdict(list)
    for row in rejects:
        reason = row.pop("reject_reason")
        rule = re.search(r"Rule ([A-L][0-9]?):", reason)
        require(rule, "unknown invariant reject")
        reject_by_row[digest(compact(row).encode())].append(rule[1])
    transform_dir = args.transforms.resolve()
    stubs = transform_dir.with_name("ontologies_stubs")
    counts = defaultdict(Counter)
    positions = defaultdict(lambda: defaultdict(list))
    sources = {}
    cohorts = defaultdict(list)
    for index, (decision, row) in enumerate(zip(selected, rows, strict=True), 1):
        row_hash = digest(compact(row).encode())
        require(
            decision["source_position"] == index and row_hash == decision["row_sha256"], "stale row"
        )
        if args.only is not None and args.only != index:
            continue
        disposition = decision["disposition"]
        counts[disposition]["total"] += 1
        for rule in reject_by_row[row_hash]:
            positions[disposition][f"native_rule_{rule}"].append(index)
        prefix = row["object_id"].split(":", 1)[0]
        if prefix not in validator.B4_PREFIXES and prefix not in {"NCIT", "mesh", "PO"}:
            counts[disposition][f"out_of_scope:{prefix}"] += 1
        else:
            cohorts[prefix].append((index, disposition, row))
    for prefix, chunk in sorted(cohorts.items()):
        filename = f"{prefix.lower()}_nodes.tsv"
        path = transform_dir / filename
        if not path.is_file() and (stubs / filename).is_file():
            path = stubs / filename
        validator.KGM_TRANSFORMS_DIR = path.parent
        labels = validator._load_ontology_labels(prefix)
        sources[prefix] = (
            {"path": f"{path.parent.name}/{filename}", "sha256": digest(path.read_bytes())}
            if labels is not None
            else None
        )
        failures = {n for n, _, _ in validator.evaluate_rule_b4([row for _, _, row in chunk])}
        for n, (index, disposition, row) in enumerate(chunk, 1):
            term = row["object_id"]
            if labels is None:
                result = "unavailable_transform"
            elif term not in labels:
                result = "absent_term"
            elif not any(labels[term]):
                result = "term_without_label"
            elif n in failures or (
                prefix not in validator.B4_PREFIXES
                and row["object_label"] != labels[term][0]
                and row["object_label"] not in labels[term][1]
            ):
                result = "label_mismatch"
            else:
                result = "confirmed_label"
            counts[disposition][result + ":" + prefix] += 1
            if result in {
                "absent_term",
                "term_without_label",
                "label_mismatch",
                "unavailable_transform",
            }:
                positions[disposition][result + ":" + prefix].append(index)
    require(
        sum(group["total"] for group in counts.values()) == (1 if args.only else len(rows)),
        "incomplete check",
    )
    receipt = {
        "source_sha256": digest(raw),
        "review_sha256": digest(args.review.read_bytes()),
        "native_rejects_sha256": digest(args.rejects.read_bytes()),
        "transform_sha256": sources,
        "counts": counts,
        "positions": positions,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
