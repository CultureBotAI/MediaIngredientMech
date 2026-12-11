"""#2006: real discrepant rows plus adversarial ownership mutations.

The fixture projects owner fields from b477; its row payloads are complete.
Tests preserve these assertions as evidence and never authorize their rewrite.
"""
import copy
import json
from pathlib import Path

import pytest
import yaml

from tests.test_reconcile_sssom import _row, _write_sssom, mod


@pytest.fixture
def captured():
    value = json.loads((Path(__file__).parent / "fixtures/reconcile_2006.json").read_text())
    return {"ingredients": [entry["selected_fields"] for entry in value["owners"]]}, [entry["row"] for entry in value["rows"]]


def case(captured, identity):
    curated, rows = captured
    return {"ingredients": [r for r in curated["ingredients"] if r["mim_id"] == identity]}, [r for r in rows if r["subject_id"] == identity]


def test_real_renamed_owner_is_neither_gap_nor_orphan(captured):
    curated, rows = case(captured, "MIM:0000998")
    before = copy.deepcopy((curated, rows))
    drift = mod.find_drift(curated, rows)
    assert drift["gaps"] == drift["orphans"] == drift["stale"] == []
    assert drift["historical_labels"] == [("MIM:0000998", [rows[0]["subject_label"]], curated["ingredients"][0]["preferred_term"])]
    assert (curated, rows) == before


def test_real_rename_does_not_hide_changed_target(captured):
    curated, rows = case(captured, "MIM:0000749")
    drift = mod.find_drift(curated, rows)
    assert drift["gaps"] == drift["orphans"] == []
    assert drift["stale"] == [("MIM:0000749", "kgmicrobe.ingredient:cooked_meat_medium_oxoid", ["FOODON:03305103"])]
    assert len(drift["historical_labels"]) == 1


def test_real_nonmapped_owners_keep_their_identity(captured):
    curated, rows = captured
    drift = mod.find_drift(curated, rows)
    assert drift["orphans"] == []
    assert drift["non_mapped"] == [("MIM:0000347", "AMBIGUOUS", "no eligible current mapping"),
                                    ("MIM:0001438", "UNMAPPED", "no eligible current mapping")]
    assert drift["gaps"] == ["MIM:0002957"]
    assert drift["predicate"] == [("MIM:0001416", "CHEBI:91248", "skos:broadMatch", "skos:closeMatch")]


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "invalid", "legacy_subject"])
def test_missing_and_ambiguous_ownership_stays_actionable(captured, mutation):
    curated, rows = case(captured, "MIM:0000998")
    if mutation == "missing":
        curated["ingredients"] = []
    elif mutation == "duplicate":
        curated["ingredients"].append(copy.deepcopy(curated["ingredients"][0]))
    elif mutation == "invalid":
        curated["ingredients"][0].pop("mim_id")
    else:
        rows[0]["subject_id"] = "MIM:Historical_label"
    drift = mod.find_drift(curated, rows)
    assert drift.get("ownership") or drift["orphans"]


def test_shared_current_label_cannot_mix_permanent_targets():
    records = [{"mim_id": f"MIM:{n:07d}", "identifier": f"CHEBI:{n}", "preferred_term": "Shared",
                "mapping_status": "MAPPED", "ontology_mapping": {"ontology_id": f"CHEBI:{n}"}} for n in (1, 2)]
    rows = [{"subject_id": r["mim_id"], "subject_label": "Shared", "object_id": r["identifier"],
             "predicate_id": "skos:exactMatch"} for r in records]
    assert not any(mod.find_drift({"ingredients": records}, rows).values())
    rows[0]["object_id"] = "CHEBI:2"
    assert mod.find_drift({"ingredients": records}, rows)["stale"] == [("MIM:0000001", "CHEBI:1", ["CHEBI:2"])]


@pytest.mark.parametrize("identity", ["MIM:0000998", "MIM:0000749", "MIM:0000347", "MIM:0001438"])
def test_apply_refuses_real_historical_or_nonmapped_rows_before_mutation(captured, identity, tmp_path, monkeypatch):
    curated, rows = case(captured, identity)
    path = tmp_path / "source.tsv"
    _write_sssom(path, [_row(**r) for r in rows])
    original = path.read_bytes()
    monkeypatch.setattr(mod, "SSSOM", path)
    with pytest.raises(ValueError, match="Refusing --apply"):
        mod.apply_reconcile(curated, "2026-12-10")
    assert path.read_bytes() == original


def test_apply_refuses_ambiguous_current_label_before_mutation(captured, tmp_path, monkeypatch):
    curated, rows = case(captured, "MIM:0000998")
    rows[0]["subject_label"] = curated["ingredients"][0]["preferred_term"]
    twin = dict(curated["ingredients"][0], mim_id="MIM:9999999")
    curated["ingredients"].append(twin)
    path = tmp_path / "source.tsv"
    _write_sssom(path, [_row(**r) for r in rows])
    original = path.read_bytes()
    monkeypatch.setattr(mod, "SSSOM", path)
    with pytest.raises(ValueError, match="Refusing --apply"):
        mod.apply_reconcile(curated, "2026-12-10")
    assert path.read_bytes() == original


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "invalid", "legacy_subject"])
def test_apply_refuses_unresolved_subjects_without_changing_bytes(captured, mutation, tmp_path, monkeypatch):
    curated, rows = case(captured, "MIM:0000998")
    rows[0]["subject_label"] = curated["ingredients"][0]["preferred_term"]
    if mutation == "missing":
        curated["ingredients"] = []
    elif mutation == "duplicate":
        curated["ingredients"].append(copy.deepcopy(curated["ingredients"][0]))
    elif mutation == "invalid":
        curated["ingredients"][0].pop("mim_id")
    else:
        rows[0]["subject_id"] = "MIM:Historical_label"
    path = tmp_path / "source.tsv"
    _write_sssom(path, [_row(**r) for r in rows])
    original = path.read_bytes()
    monkeypatch.setattr(mod, "SSSOM", path)
    with pytest.raises(ValueError, match="Refusing --apply"):
        mod.apply_reconcile(curated, "2026-12-10")
    assert path.read_bytes() == original


def test_current_collection_loader_includes_nonmapped_owners(captured, tmp_path, monkeypatch):
    curated, _ = captured
    mapped = [r for r in curated["ingredients"] if r["mapping_status"] == "MAPPED"]
    other = [r for r in curated["ingredients"] if r["mapping_status"] != "MAPPED"]
    path = tmp_path / "mapped_ingredients.yaml"
    path.write_text(yaml.safe_dump({"ingredients": mapped}))
    path.with_name("unmapped_ingredients.yaml").write_text(yaml.safe_dump({"ingredients": other}))
    monkeypatch.setattr(mod, "CURATED", path)
    assert len(mod.load_curated()["ingredients"]) == len(curated["ingredients"])
    path.write_text(yaml.safe_dump({"ingredients": [{"preferred_term": "Pre-MIM"}]}))
    assert mod.load_curated() == {"ingredients": [{"preferred_term": "Pre-MIM"}]}


def test_empty_mapped_collection_uses_actual_permanent_source_subject(captured, tmp_path, monkeypatch, capsys):
    curated, rows = case(captured, "MIM:0001438")
    mapped = tmp_path / "mapped_ingredients.yaml"
    mapped.write_text(yaml.safe_dump({"ingredients": []}))
    mapped.with_name("unmapped_ingredients.yaml").write_text(yaml.safe_dump(curated))
    source = tmp_path / "source.tsv"
    _write_sssom(source, [_row(**row) for row in rows])
    original = source.read_bytes()
    monkeypatch.setattr(mod, "CURATED", mapped)
    monkeypatch.setattr(mod, "SSSOM", source)
    monkeypatch.setattr("sys.argv", ["reconcile_sssom.py"])
    assert mod.main() == 1
    output = capsys.readouterr().out
    assert "ORPHAN (SSSOM subject, no eligible owner): 0" in output
    assert "NON-MAPPED OWNER: 1" in output and "MIM:0001438" in output
    assert source.read_bytes() == original
    assert mod.load_curated([dict(rows[0], subject_id="MIM:Legacy_name")]) == {"ingredients": []}


def test_apply_cli_preserves_held_permanent_row(captured, tmp_path, monkeypatch):
    curated, rows = case(captured, "MIM:0001416")
    mapped = tmp_path / "mapped_ingredients.yaml"
    mapped.write_text(yaml.safe_dump(curated))
    source = tmp_path / "source.tsv"
    _write_sssom(source, [_row(**row) for row in rows])
    original = source.read_bytes()
    monkeypatch.setattr(mod, "SSSOM", source)
    monkeypatch.setattr(mod, "CURATED", mapped)
    monkeypatch.setattr(mod, "_canonical_label_resolver", lambda: lambda _: None)
    monkeypatch.setattr("sys.argv", ["reconcile_sssom.py", "--apply", "--date", "2026-12-10"])
    with pytest.raises(ValueError, match="Refusing --apply"):
        mod.main()
    assert source.read_bytes() == original


def test_check_reads_selected_table_against_the_same_owners(captured, tmp_path, monkeypatch, capsys):
    curated, rows = case(captured, "MIM:0000998")
    mapped = tmp_path / "mapped_ingredients.yaml"
    mapped.write_text(yaml.safe_dump(curated))
    installed = tmp_path / "installed.tsv"
    staged = tmp_path / "staged.tsv"
    _write_sssom(installed, [])
    _write_sssom(staged, [_row(**row) for row in rows])
    original = {path: path.read_bytes() for path in (installed, staged, mapped)}
    monkeypatch.setattr(mod, "SSSOM", installed)
    monkeypatch.setattr(mod, "CURATED", mapped)
    monkeypatch.setattr("sys.argv", ["reconcile_sssom.py"])
    assert mod.main() == 1
    default_output = capsys.readouterr().out
    assert "GAP    (mapped record, no SSSOM row):   1" in default_output

    monkeypatch.setattr("sys.argv", ["reconcile_sssom.py", "--check"])
    assert mod.main() == 1
    assert capsys.readouterr().out == default_output

    monkeypatch.setattr("sys.argv", ["reconcile_sssom.py", "--check", str(staged)])
    assert mod.main() == 1
    staged_output = capsys.readouterr().out
    assert "GAP    (mapped record, no SSSOM row):   0" in staged_output
    assert "HISTORICAL LABEL: 1" in staged_output
    assert {path: path.read_bytes() for path in original} == original


def test_staged_check_refuses_apply_before_opening_inputs(tmp_path, monkeypatch, capsys):
    missing = tmp_path / "absent.tsv"
    monkeypatch.setattr(mod, "SSSOM", missing)
    monkeypatch.setattr("sys.argv", ["reconcile_sssom.py", "--check", str(missing), "--apply",
                                     "--date", "2026-12-10"])
    with pytest.raises(SystemExit) as error:
        mod.main()
    assert error.value.code == 2
    assert "not allowed with argument --check" in capsys.readouterr().err
    assert not missing.exists()


@pytest.mark.parametrize("change", ["preedited_row", "duplicate_occurrence", "changed_ontology_target"])
def test_permanent_apply_preserves_existing_occurrences(captured, tmp_path, monkeypatch, change):
    curated, rows = case(captured, "MIM:0001416")
    if change == "preedited_row":
        rows[0]["other"] += "|unreviewed alias"
    elif change == "duplicate_occurrence":
        rows.append(dict(rows[0]))
    else:
        # A legacy repair would also change this registry sibling's comment.
        curated["ingredients"][0]["ontology_mapping"]["ontology_id"] = "CHEBI:1"
        rows[1]["comment"] = "Registry row alongside parent CHEBI:91248."
    source = tmp_path / "source.tsv"
    _write_sssom(source, [_row(**row) for row in rows])
    original = source.read_bytes()
    monkeypatch.setattr(mod, "SSSOM", source)
    with pytest.raises(ValueError, match="Refusing --apply"):
        mod.apply_reconcile(curated, "2026-12-10")
    assert source.read_bytes() == original


def test_permanent_noop_preserves_header_and_line_endings(captured, tmp_path, monkeypatch):
    curated, rows = case(captured, "MIM:0001416")
    predicate, justification, confidence = mod.expected_grade("NARROW_MATCH")
    rows[0].update(predicate_id=predicate, mapping_justification=justification, confidence=confidence)
    source = tmp_path / "source.tsv"
    _write_sssom(source, [_row(**row) for row in rows])
    original = source.read_bytes().replace(b"\n", b"\r\n")
    source.write_bytes(original)
    monkeypatch.setattr(mod, "SSSOM", source)
    assert mod.apply_reconcile(curated, "2026-12-10") == (0, 0, 0, 0)
    assert source.read_bytes() == original
