"""Preserve the designated review roles and source base in the Ristocetin receipt."""

import pytest

from scripts.adhoc import check_ristocetin_registry_reviews as check


def test_transposed_authentic_reviews_fail_before_io(tmp_path):
    roles = {
        "primary": check.DESIGNATED_REVIEWS["skeptic"],
        "skeptic": check.DESIGNATED_REVIEWS["primary"],
    }
    with pytest.raises(ValueError, match="in its own role"):
        check.replay(tmp_path, tmp_path / "unused.tsv", roles, None)


def test_working_tree_review_cannot_select_a_different_base(tmp_path):
    source = {"git_revision": "0" * 40, "state": "working_tree", "inputs": []}
    with pytest.raises(ValueError, match="assessed proposal revision"):
        check.verified_review_inputs(tmp_path, source, check.DESIGNATED_REVIEWS["primary"][0], None)
