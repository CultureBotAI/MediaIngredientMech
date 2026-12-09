"""Large ingredient and KG fields retain their reader's local budget (#1628)."""

import csv
import io

import pytest

from mediaingredientmech.utils.wide_tsv import wide_tsv_reader


@pytest.mark.parametrize("caller_limit", [64, 1 << 30])
def test_interleaved_readers_keep_independent_character_limits(caller_limit):
    value = "é" * 65
    data = "id\ttext\nx\t" + value + "\n"
    previous_limit = csv.field_size_limit(caller_limit)
    try:
        large = wide_tsv_reader(io.StringIO(data), len(value))
        smaller = wide_tsv_reader(io.StringIO(data), len(value) - 1)
        ordinary = csv.DictReader(io.StringIO(data), delimiter="\t")
        expected = {"id": "x", "text": value}
        assert next(large) == expected
        with pytest.raises(csv.Error, match="field larger"):
            next(smaller)
        if caller_limit < len(value):
            with pytest.raises(csv.Error, match="field larger"):
                next(ordinary)
        else:
            assert next(ordinary) == expected
        assert csv.field_size_limit() == caller_limit
    finally:
        csv.field_size_limit(previous_limit)
