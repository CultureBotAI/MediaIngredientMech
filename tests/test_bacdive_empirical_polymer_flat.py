"""Check that an empirical-only class cannot gain a Rhea or ontology assertion during export."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import export_bacdive_empirical_polymer_flat as empirical  # noqa: E402


def test_original_empirical_scope_denies_unattested_categories_and_targets():
    root = Path(__file__).resolve().parents[1]
    proof = json.loads((root / empirical.DIR / "native-readback.json").read_bytes())
    item = proof["owners"][empirical.SUBJECT]
    record = {
        "mim_id": empirical.SUBJECT,
        "identifier": item["native_identifier"],
        "preferred_term": item["label"],
        "mapping_status": "UNMAPPED",
        "ingredient_type": "CHEMICAL_CLASS",
        "notes": "whole tested polymer",
        "curation_history": [
            {
                "action": "CREATED_FROM_ASSAY_SUBSTRATE",
                "new_status": "UNMAPPED",
                "changes": " ".join(
                    item[k]
                    for k in ("source_id", "source_evidence_sha256", "identity_evidence_sha256")
                ),
            }
        ],
    }
    empirical.check_empirical_scope(record, item)
    with pytest.raises(ValueError, match="Unexpected mapped property"):
        empirical.check_empirical_scope(
            {**record, "inventory_categories": ["REACTION_SUBSTRATE"]}, item
        )
    with pytest.raises(ValueError, match="Unexpected mapped property"):
        empirical.check_empirical_scope(record, {**item, "external_target": "CHEBI:1"})
