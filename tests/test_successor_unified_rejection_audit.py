"""Regression controls for the original-ledger replay in #1715."""

from pathlib import Path

import pytest

from scripts.adhoc import audit_successor_unified_rejections as audit

ROOT = Path(__file__).resolve().parents[1]


def test_duplicate_of_refused_key_remains_a_ledger_error(tmp_path):
    ledger = tmp_path / "ledger.tsv"
    ledger.write_text(
        "ingredient_name\trejected_id\tmim_id\treason\n"
        "Old owner label\tCHEBI:1\tCHEBI:2\tFirst retained rejection\n"
        "Another spelling\tCHEBI:1\tCHEBI:2\tSecond retained rejection\n"
    )
    with pytest.raises(ValueError, match="duplicate or invalid rejection"):
        audit.check_ledger_structure(ROOT, ledger, tmp_path)


@pytest.mark.parametrize("whole", ["39: original reason", "20: other reason", None])
def test_first_refusal_requires_the_original_line_and_reason(whole):
    with pytest.raises(ValueError, match="first isolated line or reason"):
        audit.check_first_refusal(whole, [{"ledger_line": 20, "reason": "original reason"}])
