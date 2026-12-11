"""Exercise native candidate readback and the input gates for MIM #2020."""

import io
from dataclasses import replace

import pytest

from scripts import build_culturemech_membership as native
from scripts.adhoc import rehearse_jcm1503_membership as replay


def test_readback_requires_complete_native_product_and_detects_duplicates():
    records = {("CHEBI:1", "CM:1"): 2}
    accepted = replay.readback(
        native.write_edges_stream, records, "scope=test", replay.EDGE_COLUMNS, records
    )
    assert accepted["rows"] == 1 and accepted["bytes"] > 0
    with pytest.raises(ValueError, match="predecessor delta"):
        replay.readback(native.write_edges_stream, records, "scope=test", replay.EDGE_COLUMNS, {})
    header = "# test\n" + "\t".join(replay.UNKNOWN_COLUMNS) + "\n"
    with pytest.raises(ValueError, match="duplicate"):
        replay.read_product(
            io.StringIO(header + "CHEBI:1\t2\nCHEBI:1\t2\n"), replay.UNKNOWN_COLUMNS
        )


def test_receipt_fails_before_opening_source(tmp_path):
    receipt = tmp_path / "bad.json"
    receipt.write_text("{}")
    with pytest.raises(ValueError, match="Unexpected SHA256"):
        replay.rehearse(tmp_path / "absent.tsv", receipt, canary=True)
    with pytest.raises(ValueError, match="Unexpected SHA256"):
        replay.rehearse(tmp_path / "absent.tsv", receipt, canary=False)


@pytest.mark.parametrize(
    "profile", [replace(replay.HYDRATES), replace(replay.JCM, producer="other")]
)
def test_only_frozen_profiles_can_select_owner_and_source_gates(tmp_path, profile):
    with pytest.raises(ValueError, match="Unknown reviewed membership source profile"):
        replay.rehearse(tmp_path / "absent", tmp_path / "absent", canary=True, profile=profile)


def test_sulfite_successor_keeps_historical_canary_separate(tmp_path):
    held = ("CHEBI:86477", "CultureMech:000812")
    candidate, unknown = replay.expected_products(replay.HYDRATES, 24)
    assert len(candidate) == sum(candidate.values()) == 23
    assert held not in candidate and unknown == {}
    historical, unknown = replay.expected_products(replay.JCM, 15)
    assert len(historical) == 12 and sum(historical.values()) == 14 and unknown == {}
    with pytest.raises(ValueError, match="Unexpected SHA256"):
        replay.rehearse(
            tmp_path / "absent",
            replay.ROOT / "reports/culturemech_membership_2020/producer-canary.json",
            canary=True,
            profile=replay.HYDRATES,
        )


def test_header_and_canonical_sort_order_are_part_of_native_readback():
    header = "# wrong source\n" + "\t".join(replay.UNKNOWN_COLUMNS) + "\n"
    rows = "CHEBI:2\t1\nCHEBI:1\t3\n"
    with pytest.raises(ValueError, match="producer-bound header"):
        replay.read_product(io.StringIO(header + rows), replay.UNKNOWN_COLUMNS, "qualified source")
    with pytest.raises(ValueError, match="out of order"):
        replay.read_product(io.StringIO(header + rows), replay.UNKNOWN_COLUMNS, "wrong source")


def test_unknown_id_serializer_roundtrip_uses_native_counts():
    actual = {"CHEBI:1": 2}
    result = replay.readback(
        native.write_unknown_stream, actual, "scope=test", replay.UNKNOWN_COLUMNS, {("CHEBI:1",): 2}
    )
    assert result["rows"] == 1
