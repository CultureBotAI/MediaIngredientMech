"""The explicit successor requires current ordinary evidence and December's original holds."""

import json
from pathlib import Path

import pytest

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export import sssom_successor as successor


@pytest.fixture
def setup_selection(tmp_path, monkeypatch):
    root = tmp_path / "candidate"
    history = tmp_path / "frozen"
    (root / successor.DIRECTORY).mkdir(parents=True)
    history.mkdir()
    (history / successor.POLICY).write_bytes(b"old")
    (root / successor.POLICY).write_bytes(b"current")
    policy_review = {
        "previous_policy_sha256": ip.sha(b"old"),
        "current_policy_sha256": ip.sha(b"current"),
        "reviewer": "fixture curator",
        "assessment": "Reviewed both complete policy texts.",
    }
    policy_bytes = json.dumps(policy_review).encode()
    (root / successor.POLICY_REVIEW).write_bytes(policy_bytes)
    selector = {
        "kind": successor.KIND,
        "source_sha256": "c" * 64,
        "mapping_review_sha256": "a" * 64,
        "companion_review_sha256": "b" * 64,
        "policy_review_sha256": ip.sha(policy_bytes),
    }
    (root / successor.SELECTION).write_text(json.dumps(selector))
    row = {"subject_id": "MIM:0000001", "predicate_id": "skos:exactMatch", "object_id": "CHEBI:1"}
    retained = dict(row, object_id="CHEBI:2")
    loaded = {
        "review": {
            "owner_resolution": "registered-permanent-withholds/v1",
            "source_sssom": ip.SOURCE,
            "source_sha256": selector["source_sha256"],
            "inputs": {
                successor.POLICY: ip.sha(b"current"),
                successor.POLICY_REVIEW: ip.sha(policy_bytes),
            },
            "decisions": [],
        },
        "review_sha256": selector["mapping_review_sha256"],
        "input_snapshot": {},
        "rows": [row, retained],
        "decisions": [{"disposition": "WITHHOLD"}, {"disposition": "SUPPORTED"}],
    }
    hist = {
        "review_path": history / ip.MAPPING_REVIEW,
        "rows": [row, retained],
        "decisions": [{"disposition": "WITHHOLD"}, {"disposition": "SUPPORTED"}],
        "withdrawals": {"positions": [1]},
        "input_snapshot": {},
        "frozen_checker": {},
    }
    monkeypatch.setattr(successor.native, "load_review", lambda *args: loaded)
    monkeypatch.setattr(release, "load_historical_release", lambda root: hist)
    return root, selector, loaded, hist


def test_explicit_selector_checks_both_reviews_and_withdrawn_pairs(setup_selection, monkeypatch):
    root, _, loaded, _ = setup_selection
    # A real missing companion is refused before any products can be constructed.
    with pytest.raises(FileNotFoundError):
        release.load_release_review(root, Path(successor.MAPPING))
    (root / successor.PAIRED).write_bytes(b"{}")
    with pytest.raises(ValueError, match="paired review bytes differ"):
        release.load_release_review(root, Path(successor.MAPPING))
    monkeypatch.setattr(successor, "_check_companion", lambda *args: None)
    actual = release.load_release_review(root, Path(successor.MAPPING))
    assert actual["successor_selection"]["kept"] == 1
    loaded["decisions"][0]["disposition"] = "SUPPORTED"
    with pytest.raises(ValueError, match="December withdrawal"):
        release.load_release_review(root, Path(successor.MAPPING))


def test_selector_rejects_policy_drift_and_unregistered_paths(setup_selection):
    root, _, _, _ = setup_selection
    (root / successor.POLICY).write_bytes(b"modified current policy")
    with pytest.raises(ValueError, match="policy assessment"):
        release.load_release_review(root, Path(successor.MAPPING))
    with pytest.raises(ValueError, match="unexpected release review"):
        release.load_release_review(root, Path("reports/unreviewed/mapping-review.json"))
