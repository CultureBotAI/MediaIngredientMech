"""Check that build-input screens require the source observations and executable Git bytes they cite."""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
from check_bacdive_existing_owner_links import catalogue_identity, source_identity
from check_kgm_draft_registry import export_reader, receipt_owners


def test_native_writer_can_key_by_source_or_accession_without_hiding_an_owner():
    owner = "MIM:0003442"
    native = {"mim_id": owner, "record_mapping_status": "UNMAPPED", "kgm_id": "MIM.ingredient:0003442"}
    assert receipt_owners({"owners": {"source:1": native}}) == {owner: native}
    for records in ({owner: native, "source:1": native}, {"MIM:0003441": native}, {owner: {"mim_id": owner}}):
        with pytest.raises(ValueError):
            receipt_owners({"owners": records})


def test_review_uses_original_bacdive_test_material_and_preserves_conflicts():
    typed = {
        "role": "native_tested_carbon_source",
        "target_id": "CHEBI:123",
        "label": "test material",
    }
    catalog = {**typed, "role": "catalog_tested_carbon_source"}
    assert source_identity([catalog]) == (None, "no_original_typed_provider_term")
    assert source_identity([catalog, typed]) == (("test material", "CHEBI:123"), "")
    assert source_identity([typed, {**typed, "target_id": "CHEBI:124"}])[0] is None
    assert source_identity([{**typed, "target_id": ""}])[0] is None


def test_registry_reader_uses_git_object_for_uncommitted_dependency(tmp_path):
    repo, snapshot = tmp_path / "checkout", tmp_path / "snapshot"
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    for package in ("scripts", "kg_microbe"):
        (repo / package).mkdir()
        (repo / package / "reader.py").write_text("value = 'committed'\n")
    subprocess.run(["git", "-C", str(repo), "add", "."], check=True)
    revision = subprocess.check_output(["git", "-C", str(repo), "write-tree"], text=True).strip()
    (repo / "scripts/reader.py").write_text("raise RuntimeError('uncommitted dependency')\n")
    export_reader(repo, revision, snapshot)
    assert (snapshot / "scripts/reader.py").read_text() == "value = 'committed'\n"


def test_original_pubchem_identifier_requires_the_same_complete_form():
    row = {
        "chebi_id": ["123"],
        "chebi_name": [],
        "pubchem_name": [],
        "pubchem_cid": ["7"],
        "utilization_test_types": ["test"],
        "utilization_count": [1],
    }
    facts = {
        "rdfs:label": {"substance"},
        "oio:hasExactSynonym": set(),
        "chemrof:inchi_string": {"inchi"},
        "chemrof:inchi_key_string": {"key"},
        "chemrof:generalized_empirical_formula": {"formula"},
    }
    expected = {"InChI": "inchi", "InChIKey": "key", "MolecularFormula": "formula"}
    assert catalogue_identity(row, "CHEBI:123", facts, {"7": expected})
    assert not catalogue_identity(row, "CHEBI:123", facts, {})
    assert not catalogue_identity(
        row, "CHEBI:123", facts, {"7": {**expected, "InChI": "other form"}}
    )
