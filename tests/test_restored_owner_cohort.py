"""Protect the target scope used for the 412 November registry additions."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
from report_restored_owner_cohort import classify  # noqa: E402


@pytest.mark.parametrize(
    ("target", "kind"),
    [
        ("kgmicrobe.ingredient:x", "kgmicrobe_local"),
        ("kgmicrobe.compound:y", "kgmicrobe_local"),
        ("CHEBI:1", "external"),
    ],
)
def test_historical_target_namespace(target, kind):
    row = {
        "primary_target": target,
        "archive_result": "recovered_exact_primary",
        "historical_install_decision": "INSTALL_SUPPORTED",
    }
    assert classify(row) == (kind, "historical_install_supported")


def test_foreign_target_requires_its_own_policy():
    row = {
        "primary_target": "provider:y",
        "archive_result": "owner_changed",
        "historical_install_decision": "",
    }
    with pytest.raises(ValueError, match="namespace"):
        classify(row)
