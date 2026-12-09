"""Mutated nested canary rows cannot pass the secondary phase receipt verifier."""

import json
from pathlib import Path

import pytest

from scripts.adhoc.verify_registry_publication_phase_1955 import REVIEWED_ROW, verify_admitted_row

ROOT = Path(__file__).resolve().parents[1]
PROPOSAL = json.loads(
    (ROOT / "reports/ardacin_registry_identity_20261209/mapping-review-proposal.json").read_bytes()
)["proposed_row"]


def test_exact_reviewed_payload_recomputed():
    verify_admitted_row(dict(PROPOSAL), REVIEWED_ROW, PROPOSAL)


@pytest.mark.parametrize("field", ["confidence", "comment", "object_id", "validation_method"])
def test_unchanged_digest_label_cannot_hide_changed_or_missing_payload(field):
    row = dict(PROPOSAL)
    if field == "validation_method":
        del row[field]
    else:
        row[field] += "changed"
    with pytest.raises(ValueError, match="Admitted payload differs"):
        verify_admitted_row(row, REVIEWED_ROW, PROPOSAL)
