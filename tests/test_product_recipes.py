"""Dependency and reporting contracts for MIM's local just recipes."""

import shutil
import subprocess
from pathlib import Path

import pytest


def recipe(name):
    if not shutil.which("just"):
        pytest.skip("just is required to inspect the expanded recipe")
    return subprocess.run(
        ["just", "--dry-run", name], cwd=Path(__file__).parents[1],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=True,
    ).stdout


def test_pytest_recipes_provide_the_coverage_plugin():
    for name in ("test", "test-cov"):
        assert "just test-native tests/" in recipe(name), name
    for name in ("test-native", "curie-validate", "test-record-reviews"):
        command, = (line for line in recipe(name).splitlines() if " pytest " in line)
        assert "--extra dev" in command or "--with pytest-cov" in command, name


def test_product_totals_explain_the_two_csv_targets():
    for name in ("validate-products", "report-label-drift"):
        body = recipe(name)
        assert "mapped_ingredients.csv" in body
        assert "ontology_label" in body and "preferred_term" in body
        assert body.index("mapped_ingredients.csv") < body.index("validate_id_label_correspondence.py")


def test_roundtrip_checks_indexes_without_publishing():
    assert "generate_index_files.py --check" in recipe("qc-roundtrip")
