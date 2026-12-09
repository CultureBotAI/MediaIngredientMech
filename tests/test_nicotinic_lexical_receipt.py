"""Check that the KG lookup receipt describes the original serialized rows, MIM #1866."""

import csv
import hashlib
import io
from pathlib import Path

import pytest

from scripts.adhoc import check_nicotinic_lexical_transport_1862 as lookup


def test_lexical_names_survive_physical_replacement(tmp_path, monkeypatch):
    path = tmp_path / "brand-selected.tsv"
    header = "subject_label\tpredicate_id\n"
    labels = ["Niacin", "Niacin (B3)", "CAS:59-67-6", "pyridine-3-carboxylic acid", "old"]
    body = header + "".join(f"{label}\tskos:closeMatch\n" for label in labels)
    path.write_text(body)
    raw = path.read_bytes()
    parsed = list(csv.DictReader(io.StringIO(raw.decode()), delimiter="\t"))
    summary = {"tsv_sha256": hashlib.sha256(raw).hexdigest(), "lexical_rows": len(parsed)}
    captured = {lookup.BRAND_SELECTED: (summary, parsed)}
    path.write_text(body.replace("old\t", "new\t"))

    def refuse_read(*args, **kwargs):
        pytest.fail("The report reopened the TSV after its bytes had been hashed and parsed")

    monkeypatch.setattr(Path, "open", refuse_read)
    result = lookup.describe_projection(captured, lookup.BRAND_SELECTION)
    assert result["cases"][lookup.BRAND_SELECTED] == summary
    assert result["lexical_labels_and_predicates"] == dict.fromkeys(labels, "skos:closeMatch")

    captured[lookup.BRAND_SELECTED] = (summary, parsed[:-1] + [parsed[0]])
    with pytest.raises(ValueError, match="Lexical name count differs"):
        lookup.describe_projection(captured, lookup.BRAND_SELECTION)
