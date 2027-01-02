"""Exercise the real proposal reader and validated writer on isolated collections."""

import sys

import pytest
import yaml

from scripts import merge_unmapped_into_mapped as merge


@pytest.fixture
def proposal(tmp_path, monkeypatch):
    source = {
        "mim_id": "MIM:0000001",
        "identifier": "UNMAPPED_0001",
        "preferred_term": "Na2Glycerophosphate.5H2O",
        "mapping_status": "UNMAPPED",
        "ingredient_type": "SINGLE_INGREDIENT",
        "notes": "Imported (source_id=kgmicrobe.compound:variant)",
        "occurrence_statistics": {
            "total_occurrences": 2,
            "media_count": 1,
            "source_occurrences": [{"source": "A", "count": 4}, {"source": "B", "count": 1}],
        },
    }
    target = {
        "mim_id": "MIM:0000002",
        "identifier": "cas:13408-09-8",
        "preferred_term": "Na2glycerophosphate•5H2O",
        "mapping_status": "MAPPED",
        "ingredient_type": "SINGLE_INGREDIENT",
        "occurrence_statistics": {
            "total_occurrences": 6,
            "media_count": 5,
            "source_occurrences": [{"source": "A", "count": 3}],
        },
    }
    monkeypatch.setattr(merge, "MAPPED", tmp_path / "mapped.yaml")
    monkeypatch.setattr(merge, "UNMAPPED", tmp_path / "unmapped.yaml")
    decisions = tmp_path / "merge.tsv"
    decisions.write_text(
        "source_term\ttarget_curie\trationale\n"
        f"{source['preferred_term']}\t{target['identifier']}\tspelling variant\n"
    )
    monkeypatch.setattr(sys, "argv", ["merge", "--merges", str(decisions)])

    def run(*, apply=True):
        merge.UNMAPPED.write_text(yaml.safe_dump({"ingredients": [source]}))
        merge.MAPPED.write_text(yaml.safe_dump({"ingredients": [target]}))
        before = (merge.UNMAPPED.read_bytes(), merge.MAPPED.read_bytes())
        if apply:
            monkeypatch.setattr(sys, "argv", [*sys.argv, "--apply"])
        result = merge.main()
        if not apply or result:
            assert (merge.UNMAPPED.read_bytes(), merge.MAPPED.read_bytes()) == before
        return result

    return source, target, run


def test_matching_type_moves_counts_and_preserves_permanent_ids(proposal):
    source, target, run = proposal
    assert run(apply=False) == 0
    assert run() == 0
    (survivor,) = yaml.safe_load(merge.MAPPED.read_text())["ingredients"]
    assert survivor["mim_id"] == target["mim_id"]
    assert survivor["occurrence_statistics"] == {
        "total_occurrences": 8,
        "media_count": 6,
        "source_occurrences": [{"source": "A", "count": 7}, {"source": "B", "count": 1}],
    }
    assert survivor["synonyms"][0]["synonym_text"] == source["preferred_term"]
    assert "kgmicrobe.compound:variant" in survivor["curation_history"][-1]["changes"]
    old = yaml.safe_load(merge.UNMAPPED.read_text())
    assert (old["total_count"], old["unmapped_count"]) == (1, 0)
    (former,) = old["ingredients"]
    assert former["mim_id"] == source["mim_id"]
    assert former["mapping_status"] == "REJECTED"
    assert former["representative"] == target["identifier"]
    assert former["occurrence_statistics"] == {"total_occurrences": 0, "media_count": 0}
    assert former["curation_history"][-1]["previous_status"] == "UNMAPPED"


def test_spelling_variant_keeps_its_raw_label_and_source(proposal):
    source, _, run = proposal
    raw = {
        "synonym_text": "Na2Glycerophosphate.5H2O(CAS: 13408-09-8)",
        "synonym_type": "RAW_TEXT",
        "source": "CultureMech",
    }
    source["synonyms"] = [raw, dict(raw, synonym_text=source["preferred_term"])]
    assert run() == 0
    names = yaml.safe_load(merge.MAPPED.read_text())["ingredients"][0]["synonyms"]
    assert raw in names
    assert [s["synonym_text"] for s in names].count(source["preferred_term"]) == 1
    assert all(s["source"] == "CultureMech" for s in names)


@pytest.mark.parametrize("other", ["STOCK_SOLUTION", None])
def test_conflicting_or_unconfirmed_type_refuses_write(proposal, capsys, other):
    _, target, run = proposal
    target["ingredient_type"] = other
    assert run() == 1
    assert "ingredient_type" in capsys.readouterr().out


@pytest.mark.parametrize(
    "field", ["chemical_properties", "physicochemical_roles", "synonyms", "occurrence_statistics"]
)
def test_unrepresented_data_still_refuses_write(proposal, capsys, field):
    source, _, run = proposal
    if field == "chemical_properties":
        source[field] = {"cas_rn": "13408-09-8"}
    elif field == "physicochemical_roles":
        source[field] = [{"role": "BUFFER"}]
    elif field == "synonyms":
        source[field] = [{"synonym_text": "different hydrate", "synonym_type": "HYDRATE_FORM"}]
    else:
        source[field]["concentration_range"] = "1-5 g/L"
    assert run() == 1
    assert field in capsys.readouterr().out
