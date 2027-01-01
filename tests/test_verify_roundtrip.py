"""Guards for the curated <-> per-record round-trip gate.

The gate exists because `just export-individual` projects data/curated/ over the
per-record tree, so anything written directly into data/ingredients/ is reverted
on the next export. That silently destroyed 55 curation events from PR #116
(issue #148). These tests pin the behaviour the gate depends on — above all that
it *fails* when it should, since a gate that can only pass is worthless.
"""

import importlib.util
import sys
from copy import deepcopy
from pathlib import Path

import yaml

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "src"))


def _load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _write_collection(path: Path, records: list[dict]) -> None:
    mapped = sum(1 for r in records if r.get("mapping_status") == "MAPPED")
    path.write_text(
        yaml.safe_dump(
            {
                "generation_date": "2026-08-02T00:00:00+00:00",
                "total_count": len(records),
                "mapped_count": mapped,
                "unmapped_count": len(records) - mapped,
                "ingredients": records,
            },
            sort_keys=False,
        )
    )


def _record(identifier: str, term: str, **extra) -> dict:
    return {
        "identifier": identifier,
        "preferred_term": term,
        "mapping_status": "MAPPED",
        **extra,
    }


def _pair(tmp_path: Path, original: list[dict], aggregated: list[dict]):
    orig_dir, agg_dir = tmp_path / "curated", tmp_path / "agg"
    orig_dir.mkdir()
    agg_dir.mkdir()
    for d, recs in ((orig_dir, original), (agg_dir, aggregated)):
        _write_collection(d / "mapped_ingredients.yaml", recs)
        _write_collection(d / "unmapped_ingredients.yaml", [])
    return orig_dir, agg_dir


# --- the constant must not drift from the exporter's -------------------------


def test_per_record_only_fields_tracks_the_exporter():
    """Drift here is silent in the unsafe direction: a field listed only in the
    verifier is wiped on every export while the gate stays green."""
    vr = _load("verify_roundtrip")
    exp = _load("export_individual_records")
    assert vr.PER_RECORD_ONLY_FIELDS == tuple(exp.PER_RECORD_AUTHORED_FIELDS)


# --- the gate must pass when it should ---------------------------------------


def test_identical_collections_pass(tmp_path):
    vr = _load("verify_roundtrip")
    recs = [_record("CHEBI:1", "Glucose"), _record("CHEBI:2", "NaCl")]
    orig, agg = _pair(tmp_path, recs, [dict(r) for r in recs])

    results = vr.verify_round_trip(orig, agg)
    assert results["data_diffs"] == 0
    assert results["errors"] == []


def test_nested_component_assertion_round_trips_and_scope_drift_is_caught(tmp_path):
    vr = _load("verify_roundtrip")
    record = _record(
        "kgmicrobe.ingredient:test_mix",
        "Test mix",
        ingredient_type="NAMED_MEDIUM",
        components=[
            {
                "component_name": "alpha",
                "component_id": "CHEBI:1",
                "reference_scope": "MIM_CATALOG",
            }
        ],
        component_assertion={
            "method": "LABEL_ENUMERATION",
            "completeness": "COMPLETE",
            "evidence": [{"evidence_type": "SOURCE_LABEL", "source": "test"}],
        },
    )
    original, aggregated = _pair(tmp_path, [record], [deepcopy(record)])
    assert vr.verify_round_trip(original, aggregated)["errors"] == []

    changed = deepcopy(record)
    changed["components"][0]["reference_scope"] = "EXTERNAL_TERM"
    drift_dir = tmp_path / "drift"
    drift_dir.mkdir()
    original, aggregated = _pair(drift_dir, [record], [changed])
    assert vr.verify_round_trip(original, aggregated)["data_diffs"] == 1


def test_per_record_only_field_is_ignored(tmp_path):
    """`discussions` lives only on per-record files by design; comparing it
    would report a permanent expected difference and make the gate useless."""
    vr = _load("verify_roundtrip")
    orig = [_record("CHEBI:1", "Glucose")]
    agg = [_record("CHEBI:1", "Glucose", discussions=[{"discussion_id": "kgscan-1"}])]
    o, a = _pair(tmp_path, orig, agg)

    assert vr.verify_round_trip(o, a)["errors"] == []


# --- the gate must FAIL when it should ---------------------------------------


def test_single_field_drift_is_caught_with_counts_unchanged(tmp_path):
    """The subtle case: record counts match, one field differs. This is the
    shape of the #148 drift (ingredient_type flipped on 53 records)."""
    vr = _load("verify_roundtrip")
    orig = [_record("UNMAPPED_0113", "BCYE agar", ingredient_type="UNDEFINED_MIXTURE")]
    agg = [_record("UNMAPPED_0113", "BCYE agar", ingredient_type="NAMED_MEDIUM")]
    o, a = _pair(tmp_path, orig, agg)

    results = vr.verify_round_trip(o, a)
    assert results["data_diffs"] == 1
    assert any("UNMAPPED_0113" in e for e in results["errors"])


def test_record_count_mismatch_is_caught(tmp_path):
    vr = _load("verify_roundtrip")
    o, a = _pair(
        tmp_path, [_record("CHEBI:1", "A"), _record("CHEBI:2", "B")], [_record("CHEBI:1", "A")]
    )

    assert vr.verify_round_trip(o, a)["errors"]


def test_a_field_present_only_in_the_collection_is_caught(tmp_path):
    """Direction matters: the exporter would wipe this on the next run."""
    vr = _load("verify_roundtrip")
    orig = [_record("CHEBI:1", "Glucose", notes="curated note")]
    agg = [_record("CHEBI:1", "Glucose")]
    o, a = _pair(tmp_path, orig, agg)

    assert vr.verify_round_trip(o, a)["data_diffs"] == 1


def test_many_mismatches_still_fail_despite_the_error_cap(tmp_path):
    """The cap bounds *reporting*, not the verdict — data_diffs is set before it."""
    vr = _load("verify_roundtrip")
    orig = [_record(f"CHEBI:{i}", f"T{i}", ingredient_type="UNDEFINED_MIXTURE") for i in range(60)]
    agg = [_record(f"CHEBI:{i}", f"T{i}", ingredient_type="NAMED_MEDIUM") for i in range(60)]
    o, a = _pair(tmp_path, orig, agg)

    results = vr.verify_round_trip(o, a)
    assert results["data_diffs"] > 0
    assert len(results["errors"]) <= 30  # capped, but non-empty
    assert results["errors"]


def test_more_than_one_mismatch_is_reported_per_file(tmp_path):
    """It used to stop after the first, turning one fix into many CI rounds."""
    vr = _load("verify_roundtrip")
    orig = [_record(f"CHEBI:{i}", f"T{i}", notes="a") for i in range(5)]
    agg = [_record(f"CHEBI:{i}", f"T{i}", notes="b") for i in range(5)]
    o, a = _pair(tmp_path, orig, agg)

    assert len(vr.verify_round_trip(o, a)["errors"]) > 1


# --- duplicate sort keys must refuse to compare, not mispair (#176) ----------


def test_duplicate_sort_key_refuses_to_compare(tmp_path):
    """Records are paired by sorting both sides and zipping, which is only sound
    while (identifier, preferred_term) is unique. Two records sharing both would
    be paired by each side's differing input order — masking a real diff."""
    vr = _load("verify_roundtrip")
    dup = [_record("CHEBI:1", "Same"), _record("CHEBI:1", "Same")]
    o, a = _pair(tmp_path, dup, [dict(r) for r in dup])

    results = vr.verify_round_trip(o, a)

    assert results["data_diffs"] == 1
    assert any("duplicate (identifier, preferred_term)" in e for e in results["errors"])


def test_duplicate_identifier_with_distinct_terms_still_compares(tmp_path):
    """61 identifiers are duplicated today, but each has a distinct
    preferred_term — so the composite key is unique and the gate must still run."""
    vr = _load("verify_roundtrip")
    recs = [_record("CHEBI:1", "Alpha"), _record("CHEBI:1", "Beta")]
    o, a = _pair(tmp_path, recs, [dict(r) for r in recs])

    results = vr.verify_round_trip(o, a)

    assert results["errors"] == []
    assert results["data_diffs"] == 0


def test_sync_individual_warns_before_overwriting_local_edits(tmp_path, monkeypatch):
    import os
    import shutil
    import subprocess

    import pytest

    if not shutil.which("just"):
        pytest.skip("requires just")
    shutil.copyfile(ROOT / "justfile", tmp_path / "justfile")
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    for name in ("aggregate_records.py", "verify_roundtrip.py", "export_individual_records.py"):
        shutil.copyfile(ROOT / "scripts" / name, scripts / name)
    # Run the real round-trip commands with this interpreter, omitting unrelated gates.
    uv = tmp_path / "uv"
    uv.write_text(
        '#!/bin/sh\nwhile [ "$1" != python ]; do shift; done\nshift\n'
        'case "$1" in\n'
        '  scripts/check_record_filename_case.py|scripts/validate_all.py) exit 0;;\n'
        '  scripts/generate_index_files.py) touch "$3/index"; exit 0;;\n'
        '  scripts/check_visualization_currency.py) exit 0;;\n'
        'esac\nexec "$TEST_PYTHON" "$@"\n'
    )
    uv.chmod(0o755)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("TEST_PYTHON", sys.executable)
    monkeypatch.setenv("PYTHONPATH", str(ROOT / "src"))
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    curated = tmp_path / "data/curated"
    curated.mkdir(parents=True)
    (curated / "index").touch()
    for category, number in [("mapped", 1), ("unmapped", 2)]:
        record = _record(f"TEST:{number}", "Original", mim_id=f"MIM:{number:07d}")
        record["mapping_status"] = category.upper()
        _write_collection(curated / f"{category}_ingredients.yaml", [record])
        path = tmp_path / f"data/ingredients/{category}/Sample.yaml"
        path.parent.mkdir(parents=True)
        path.write_text(yaml.safe_dump(record))

    def run(recipe):
        return subprocess.run(
            ["just", recipe], cwd=tmp_path, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )

    path = tmp_path / "data/ingredients/mapped/Sample.yaml"
    path.write_text(path.read_text().replace("Original", "Edited"))
    before = path.read_bytes()
    check = run("qc-roundtrip")
    assert check.returncode != 0 and "preferred_term" in check.stdout, check.stdout
    assert path.read_bytes() == before
    sync = run("sync-individual")
    assert sync.returncode == 0, sync.stdout
    assert yaml.safe_load(path.read_text())["preferred_term"] == "Original"
    warning, started, _ = sync.stdout.partition("Export Individual Ingredient Records")
    assert started
    assert "WARNING" in warning and "overwrite" in warning
    assert "data/curated" in warning and "data/ingredients" in warning
    assert "just sync-curated" in warning and "just qc-roundtrip" in warning
