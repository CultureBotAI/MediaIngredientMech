"""Protect selected chemical owners and the earlier published rows, #1653."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import export_selected_substrate_flat_rows as selected  # noqa: E402


def test_existing_label_precedence_and_multiline_rows_are_preserved():
    header = b"label,match_type,identifier\n"
    before = (
        header
        + b'"Apple\nfruit",synonym,CHEBI:10\nPear,preferred_term,CHEBI:20\npear,synonym,CHEBI:21\n'
    )
    new = header + b"Orange,preferred_term,CHEBI:15\n"
    actual = selected.label_export(before, new)
    expected = before.replace(
        b"Pear,preferred_term", b"Orange,preferred_term,CHEBI:15\nPear,preferred_term"
    )
    assert actual == expected
    collision = header + b"PEAR,preferred_term,CHEBI:32\n"
    with pytest.raises(ValueError, match="precedence"):
        selected.label_export(before, collision)


def test_omitted_counts_and_historic_column_order():
    historical = b"identifier,total_occurrences,media_count\nCHEBI:20,0,0\n"
    native = (
        b"identifier,total_occurrences,media_count,occurrence_statistics_state,occurrence_statistics_reason\n"
        b"CHEBI:21,,,MISSING,No validated occurrence coverage declaration\n"
    )
    assert selected.csv_payload(historical, native) == b"CHEBI:21,,\n"
    with pytest.raises(ValueError, match="counts"):
        selected.csv_payload(
            historical, native.replace(b"CHEBI:21,,,MISSING", b"CHEBI:21,0,0,RECORDED")
        )
    with pytest.raises(ValueError, match="columns"):
        selected.csv_payload(
            historical, native.replace(b"occurrence_statistics_reason", b"unrecognized")
        )


def test_failed_publication_can_retry_the_same_directory(tmp_path):
    from mediaingredientmech.curate.adoption_filesystem import _rename_exclusive

    target = tmp_path / "finished"
    outputs = {"one.csv": b"header\n", "two.json": b"[]"}

    def interrupt(parent, staged, _dest_fd, _dest):
        assert (tmp_path / staged / "two.json").read_bytes() == b"[]"
        raise OSError("benign interrupted rename")

    with pytest.raises(OSError, match="interrupted"):
        selected.publish(outputs, target, interrupt)
    assert not target.exists()
    assert not list(tmp_path.iterdir())
    selected.publish(outputs, target, _rename_exclusive)
    assert {p.name: p.read_bytes() for p in target.iterdir()} == outputs


def test_concurrent_empty_destination_remains(tmp_path):
    from mediaingredientmech.curate.adoption_filesystem import _rename_exclusive

    target = tmp_path / "already-here"

    def occupy(parent, stage, dest_fd, name):
        target.mkdir()
        _rename_exclusive(parent, stage, dest_fd, name)

    with pytest.raises(FileExistsError):
        selected.publish({"one.csv": b"new rows"}, target, occupy)
    assert target.is_dir() and list(target.iterdir()) == []
    assert list(tmp_path.iterdir()) == [target]
