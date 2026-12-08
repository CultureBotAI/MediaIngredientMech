"""Check source material spelling and distinct alkylene repeat units in the BacDive intake."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))

from register_bacdive_unmapped_polycarbonate import family


def test_polycarbonate_repeat_unit_names_remain_distinct():
    assert family("poly(tetramethylene carbonate)") == "tetramethylene"
    assert family("poly(oxy-1,4-butanediyloxycarbonyl)") == "tetramethylene"
    assert family("poly(1,4-butanediol carbonate)") == "tetramethylene"
    assert family("Poly hexamethylene carbonate") == "hexamethylene"
    assert family("polycarbonate") == ""
    assert family("1,4-tetramethylenediamine") == ""
