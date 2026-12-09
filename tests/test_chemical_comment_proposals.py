"""Check the two physical, unenrolled chemical proposals against their complete rows (MIM #1900)."""

import csv
import hashlib
import io
import json
from pathlib import Path

import pytest

from mediaingredientmech import primary_mapping_methods as methods
from mediaingredientmech.review_claims import payload_sha256
from scripts.adhoc import check_rifamycin_scoped_replay as replay
from scripts.adhoc.prepare_chemical_comment_proposal import verify_complete_wording

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "reports/successor_sssom_20261208/chemical-comment-proposals"


def test_replay_rejects_metadata_change_even_when_all_thirteen_fields_match(tmp_path, monkeypatch):
    proposal = json.loads(replay.PROPOSAL.read_bytes())
    proposal["archived_disposition"] = "SUPPORTED"
    changed = tmp_path / "proposal.json"
    changed.write_text(json.dumps(proposal))
    monkeypatch.setattr(replay, "PROPOSAL", changed)
    with pytest.raises(ValueError, match="Different reviewed proposal"):
        replay.replay(tmp_path / "generation.tsv", tmp_path / "archive.tar.gz", None)


@pytest.mark.parametrize(
    "name, subject, position, proposed_sha",
    [
        (
            "xanthine",
            "MIM:0002647",
            2961,
            "167ef3718e53e93048c743566666f5349cf17dd4b373846afb332159db884991",
        ),
        (
            "rifamycin",
            "MIM:0002202",
            2459,
            "1c2f542ffdc69711a5adb8c2894334ab8233f750a1b312f02d72485a8d5da9ef",
        ),
    ],
)
def test_unenrolled_chemical_comment_packet(name, subject, position, proposed_sha):
    packet = json.loads((FOLDER / f"{name}.json").read_bytes())
    tsv = (FOLDER / f"{name}.tsv").read_bytes()
    assert packet["subject_id"] == subject and packet["withheld_canonical_position"] == position
    assert packet["correction_scope"] == methods.COMMENT_SCOPE
    assert packet["archived_disposition"] == "WITHHOLD"
    assert packet["full_row_reviews"] == [] and packet["release_approval"] is False
    old, proposed = packet["historical_generated_row"], packet["proposed_row"]
    assert set(old) == set(proposed) == methods.FIELDS
    assert payload_sha256(old) == packet["historical_replacement_sha256"]
    assert payload_sha256(proposed) == proposed_sha == packet["proposed_row_sha256"]
    assert methods.propose_chemical_comment(old, proposed["comment"]) == proposed
    assert list(csv.DictReader(io.StringIO(tsv.decode()), delimiter="\t")) == [proposed]
    assert hashlib.sha256(tsv).hexdigest() == packet["proposed_tsv_sha256"]


@pytest.mark.parametrize(
    "name,scope_note",
    [
        ("xanthine", ""),
        (
            "rifamycin",
            " The recommendation excludes source-observation claims and does not reinstate the superseded NCIT:C29406 mapping.",
        ),
    ],
)
def test_reviewed_final_caveat_cannot_be_truncated(name, scope_note):
    comment = json.loads((FOLDER / f"{name}.json").read_bytes())["proposed_row"]["comment"]
    summary = "Recommended wording for source curation: " + comment + scope_note
    verify_complete_wording(name, comment, summary)
    with pytest.raises(ValueError, match="complete scientific assessment"):
        verify_complete_wording(name, comment.split(". ")[0] + ".", summary)
    with pytest.raises(ValueError, match="complete scientific assessment"):
        verify_complete_wording(name, comment, summary + " Additional text.")
