"""Identity corrections must survive refreshes from older occurrence tables."""

import pytest

from mediaingredientmech.utils.culturemech_occurrences import mim_identifier_for_occurrence


@pytest.mark.parametrize(
    ("label", "old_id", "expected"),
    [
        ("NaNO", "NCIT:C54713", "CHEBI:63005"),
        ("Sodium phosphate dibasic", "CHEBI:37583", "CHEBI:34683"),
        ("Sodium dihydrogen phosphate", "CHEBI:37583", "CHEBI:37585"),
        (
            "0.5 M Nitrilotriacetic acid, disodium salt",
            "CHEBI:132766",
            "kgmicrobe.ingredient:05_m_nitrilotriacetic_acid_disodium_salt",
        ),
        ("Nitrilotriacetic acid, trisodium salt", "CHEBI:132766", "CHEBI:132766"),
        ("Artificial Sea Salt", "MICRO:0001647", "kgmicrobe.ingredient:artificial_sea_salt"),
        ("Ca(NO3)2•4H2O", "UNMAPPED_0049", "CHEBI:86159"),
        ("D-Maltose monohydrate", "cas:6363-53-7", "NCIT:C80300"),
        ("Maltose monohydrate", "cas:6363-53-7", "NCIT:C80300"),
        ("CeCl3 x 7 H2O", "kgmicrobe.compound:cecl3_x_7_h2o", "cas:18618-55-8"),
        ("Cu(NO3)2 x 3 H2O", "kgmicrobe.compound:cu_no32_x_3_h2o", "cas:10031-43-3"),
        (
            "copper(II) nitrate (anhydrous)",
            "kgmicrobe.compound:cu_no32_x_3_h2o",
            "kgmicrobe.compound:cu_no32_x_3_h2o",
        ),
        ("Unrelated ingredient", "CHEBI:37583", "CHEBI:37583"),
    ],
)
def test_correct_source_label_without_rewriting_whole_identifier_group(label, old_id, expected):
    assert (
        mim_identifier_for_occurrence({"preferred_term": label, "resolved_identifier": old_id})
        == expected
    )
