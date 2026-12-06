"""Large ingredient and KG fields retain their reader's local budget (#1628)."""

import csv
import io

import pytest

from mediaingredientmech.utils.wide_tsv import wide_tsv_reader


def test_interleaved_readers_keep_independent_character_limits():
    limit = csv.field_size_limit()
    value = "é" * (limit + 1)
    data = "id\ttext\nx\t" + value + "\n"
    large = wide_tsv_reader(io.StringIO(data), len(value))
    smaller = wide_tsv_reader(io.StringIO(data), limit)
    ordinary = csv.DictReader(io.StringIO(data), delimiter="\t")
    assert next(large) == {"id": "x", "text": value}
    for reader in (smaller, ordinary):
        with pytest.raises(csv.Error, match="field larger"):
            next(reader)
    assert csv.field_size_limit() == limit
