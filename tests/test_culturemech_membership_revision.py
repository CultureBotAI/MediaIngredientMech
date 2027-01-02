"""Check the independently selected CultureMech input, even if both counts agree (#886)."""

from pathlib import Path

import pytest

from mediaingredientmech.utils.culturemech_occurrences import (
    DEFAULT_MEMBERSHIP_PATH,
    membership_counts,
)

# Advance with a reviewed rebuild of membership, media_count and total_occurrences.
CULTUREMECH_COMMIT = "4c69a62c25dd5419766533205c215b0aaa5d14f7"


def check_revision(path: Path) -> None:
    with path.open(encoding="utf-8") as stream:
        fields = stream.readline().split()
    revisions = [field for field in fields if field.startswith("culturemech_rev=")]
    assert fields[:1] == ["#"] and revisions == [f"culturemech_rev={CULTUREMECH_COMMIT[:10]}"], (
        f"Expected culturemech_rev={CULTUREMECH_COMMIT[:10]}, got {revisions}. "
        "Rebuild membership and check media_count and total_occurrences before updating the pin."
    )


def test_committed_membership_revision():
    check_revision(DEFAULT_MEMBERSHIP_PATH)


def test_wrong_revision_with_identical_counts(tmp_path):
    path = tmp_path / "membership.tsv"
    with DEFAULT_MEMBERSHIP_PATH.open(encoding="utf-8") as stream:
        header = stream.readline()
    rows = "mim_identifier\trecipe_id\toccurrences\nMIM:test\tR1\t2\nMIM:test\tR2\t1\n"
    revision = next(field for field in header.split() if field.startswith("culturemech_rev="))
    path.write_text(header.replace(revision, "culturemech_rev=deadbeef00") + rows)
    assert membership_counts(path) == {"MIM:test": (2, 3)}
    with pytest.raises(AssertionError, match="culturemech_rev"):
        check_revision(path)
    path.write_text(header + rows)
    check_revision(path)
    assert membership_counts(path) == {"MIM:test": (2, 3)}
