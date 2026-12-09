"""The successor KG-Microbe compatibility receipt cannot omit or borrow native findings."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
import check_successor_kgm_terms as terms  # noqa: E402


def test_supplied_transform_directory_must_exist_and_remains_the_selected_root(tmp_path):
    (tmp_path / "ontologies").mkdir()
    wrong = tmp_path / "mistyped"
    with pytest.raises(ValueError, match="directory does not exist"):
        terms.transform_roots(wrong)
    wrong.mkdir()
    assert terms.transform_roots(wrong) == {
        "ontologies": wrong.resolve(),
        "ontologies_stubs": tmp_path.resolve() / "ontologies_stubs",
    }


def test_complete_native_reject_coverage():
    header = b"subject_id\tobject_id\treject_reason\n"
    subject = {"subject_id": "MIM:0000001", "object_id": "CHEBI:1"}
    known = {terms.digest(terms.compact(subject).encode()): 1}
    row = b"MIM:0000001\tCHEBI:1\tRule E: rejected label\n"
    raw = header + row
    expected = terms.digest(raw)
    assert terms.native_rejects(raw, known, expected, {"E": 1}) == {next(iter(known)): {"E"}}
    with pytest.raises(ValueError, match="incomplete"):
        terms.native_rejects(header, known, expected, {"E": 1})
    with pytest.raises(ValueError, match="foreign"):
        terms.native_rejects(raw.replace(b"CHEBI:1", b"CHEBI:2"), known, expected, {"E": 1})
    with pytest.raises(ValueError, match="duplicate"):
        terms.native_rejects(raw + row, known, expected, {"E": 1})
    with pytest.raises(ValueError, match="receipt differs"):
        terms.native_rejects(
            raw.replace(b"rejected label", b"edited reason"), known, expected, {"E": 1}
        )
