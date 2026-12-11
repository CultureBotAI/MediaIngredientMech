"""Read the three native CAS currency tests row by row for MIM #2091, 2026-12-11.

Inputs are a candidate SSSOM and its expected SHA-256. Outputs are finding positions
and permanent subjects in JSON. Scientific dispositions belong to a separate review.
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src")]

from tests import test_cas_synonym_currency as checks  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path)
    parser.add_argument("sha256")
    parser.add_argument("--position", type=int)
    args = parser.parse_args()
    raw = args.table.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.sha256:
        parser.error("candidate digest differs")
    rows = checks.read_cas_rows(args.table, content=raw)
    if args.position is not None and not 1 <= args.position <= len(rows):
        parser.error("position outside candidate")
    routes = checks.annotation_routes.__wrapped__()
    mapped = checks.mapped_owners.__wrapped__()
    findings = []
    selected = (
        enumerate(rows, 1) if args.position is None else [(args.position, rows[args.position - 1])]
    )
    for position, row in selected:
        try:
            row_findings = list(checks.cas_currency_findings(row, mapped, routes))
        except ValueError as error:
            parser.error(f"row {position}, subject {row['subject_id']!r}: {error}")
        for finding, detail in row_findings:
            findings.append(
                {
                    "position": position,
                    "subject": row["subject_id"],
                    "finding": finding,
                    "detail": detail,
                }
            )
    print(
        json.dumps(
            {
                "table_sha256": args.sha256,
                "rows": len(rows),
                "position": args.position,
                "findings": findings,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
