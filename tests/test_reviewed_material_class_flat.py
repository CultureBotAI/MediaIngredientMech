"""Guard the flat class declaration's exact physical columns independently of native class construction."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
from verify_reviewed_class_flat_rows import EXPECTED_HEADER, class_rows


def test_flat_class_rows_require_physical_width_and_order():
    good = (
        EXPECTED_HEADER + "\nMIM:0008819\tCHEMICAL_CLASS\tCHEBI:4986\tMAPPED\tdefinition\towner\n"
    ).encode()
    assert class_rows(good)[0][:4] == ["MIM:0008819", "CHEMICAL_CLASS", "CHEBI:4986", "MAPPED"]
    for bad in (
        good.replace(b"mim_id\t", b"mim_id\tmim_id\t", 1),
        good.replace(b"\towner\n", b"\textra\towner\n"),
        good.replace(b"\n", b"\r\n"),
    ):
        with pytest.raises(ValueError):
            class_rows(bad)
