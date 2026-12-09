"""Portable source-history boundaries for the December qualified release (#1793)."""

import copy
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from mediaingredientmech.validation import qualified_intake_history as history
from mediaingredientmech.validation import qualified_source_steps as steps
from mediaingredientmech.validation import semantic_transition as transition

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def history_root():
    git = subprocess.run(
        ["git", "cat-file", "-e", history.intake.BASE + "^{commit}"], cwd=ROOT, capture_output=True
    )
    if git.returncode:
        pytest.skip("full December MIM Git history is required for the original-object checks")
    return ROOT


def test_original_mapping_history_contains_the_separate_final_review_and_explicit_absences(
    history_root,
):
    states = history.publication_states(history_root)
    assert len(states) == 13
    assert states[0]["revision"] == history.intake.BASE
    assert states[-1]["revision"] == history.TERMINAL_MAPPING_REVIEW
    outputs = history.publication
    assert all(state["sha256_by_path"][outputs.PROVENANCE] is None for state in states)
    assert all(state["sha256_by_path"][outputs.DIAGNOSTIC_MANIFEST] is None for state in states)
    assert len({state["sha256_by_path"][outputs.SUPPRESSIONS] for state in states}) == 1
    assert len({state["sha256_by_path"][outputs.CANONICAL] for state in states}) == 13


def test_original_whole_row_review_requires_exact_inputs(history_root):
    get = history.intake.scope._tracked
    canonical = get(history_root, history.TERMINAL_MAPPING_REVIEW, history.publication.CANONICAL)
    ledger = get(history_root, history.TERMINAL_MAPPING_REVIEW, history.qualification.DECISIONS)
    assert history.checked_mapping_review(history_root, canonical, ledger) == {
        "SUPPORTED": 8312,
        "WITHHOLD": 1308,
    }
    with pytest.raises(ValueError, match="does not select"):
        history.checked_mapping_review(history_root, canonical, ledger + b" ")


def test_original_member_requires_bytes_pinned_by_the_same_physical_acquisition():
    raw = b"test owned bytes"
    expected = history.intake.api.sha(raw)
    inputs = history.OriginalInputs("/source", lambda root, ref: raw)
    with pytest.raises(ValueError, match="unbound"):
        inputs.read("receipt.json")
    assert inputs.read("receipt.json", expected) == raw
    assert inputs.read("receipt.json") == raw
    with pytest.raises(ValueError, match="contradictory"):
        inputs.read("receipt.json", "0" * 64)
    changed = history.OriginalInputs("/source", lambda root, ref: b"changed")
    with pytest.raises(ValueError, match="digest differs"):
        changed.read("receipt.json", expected)


def test_only_prepared_qualification_cannot_stand_in_for_its_completed_application(tmp_path):
    api = history.intake.api
    root = str(tmp_path / "original")
    ident = {"root": root}
    value = {
        "capability": history.qualification.CAPABILITY,
        "schema_version": 1,
        "state": "PREPARED",
        "source_identity": ident,
    }
    ref = {"path": history.qualification.MANIFEST, "sha256": api.sha(api.encoded(value))}
    incomplete = copy.deepcopy(value)
    application = {
        "path": history.qualification.APPLICATION,
        "sha256": api.sha(api.encoded(incomplete)),
    }
    selector = {
        "kind": history.qualification.CAPABILITY,
        "identity": ident,
        "manifest": ref,
        "receipt": application,
        "publication_beforeimages": {},
        "historical_reviews": [],
    }
    with pytest.raises(ValueError, match="completed qualification and its acceptance"):
        history.original_qualification(tmp_path, lambda origin, item: api.encoded(value), selector)


def test_archive_cannot_introduce_unscoped_source_or_remove_current_cas(tmp_path):
    with pytest.raises(ValueError, match="complete qualified owner chain"):
        steps.verify([], None, {}, {}, {}, {}, tmp_path, b"", {})
    with pytest.raises(ValueError, match="qualified source requires current CAS"):
        transition._cas(None, None, {}, {}, b"", [], {}, {"protected_cas_owners": {}})


def test_absolute_stages_must_be_under_the_selected_acquisition(tmp_path):
    with pytest.raises(ValueError):
        transition.capture(
            tmp_path / "source", tmp_path / "another" / "stage", "receipt.json", "evidence"
        )


@pytest.mark.parametrize(
    "change", ["missing_absence", "different_owner", "lost_draft", "extra_draft"]
)
def test_portable_predecessor_requires_named_absences_and_exact_original_draft_group(change):
    required = {
        "/originals": {"dry.json": "a", "apply.json": "b"},
        "/source": {"owner": "o", "formerly-absent": None},
    }
    groups = copy.deepcopy(required)
    groups["/source"]["another-native-input"] = "z"
    steps.check_groups(groups, required, "/originals")
    if change == "missing_absence":
        del groups["/source"]["formerly-absent"]
    elif change == "different_owner":
        groups["/source"]["owner"] = "changed"
    elif change == "lost_draft":
        del groups["/originals"]["dry.json"]
    else:
        groups["/originals"]["unselected.json"] = "x"
    with pytest.raises(ValueError, match="group"):
        steps.check_groups(groups, required, "/originals")


def test_reader_execution_uses_both_frozen_sources_despite_an_earlier_public_import(
    tmp_path, monkeypatch
):
    package = "src/mediaingredientmech/validation/"
    originals = {}
    for name in ("qualified_intake_history", "qualified_source_steps"):
        rel = package + name + ".py"
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        originals[rel] = (ROOT / rel).read_bytes() + b"\nPORTABLE_TEST_VERSION='current-frozen-B'\n"
        path.write_bytes(originals[rel])
    monkeypatch.setattr(steps, "PORTABLE_TEST_VERSION", "cached-A", raising=False)
    monkeypatch.setattr(history, "PORTABLE_TEST_VERSION", "cached-A", raising=False)
    reader = transition._QualifiedReaders(tmp_path, SimpleNamespace(read=originals.__getitem__))
    assert (
        reader.steps.PORTABLE_TEST_VERSION
        == reader.steps.history.PORTABLE_TEST_VERSION
        == "current-frozen-B"
    )
    assert reader.steps.history is not history and reader.steps is not steps
    assert (
        reader.steps.history.qualification._EXECUTED_MODULE
        == reader.source_capture.files[
            "src/mediaingredientmech/curate/expanded_source_qualification.py"
        ][0]
    )
    (tmp_path / (package + "qualified_intake_history.py")).write_bytes(
        originals[package + "qualified_intake_history.py"] + b"# changed\n"
    )
    with pytest.raises(ValueError, match="Captured input changed"):
        reader.check()
    with pytest.raises(ValueError, match="qualified semantic implementation differs"):
        transition._QualifiedReaders(tmp_path, SimpleNamespace(read=originals.__getitem__))
