"""Verify exact #2217 path changes against the real seven historical occurrences."""

import json
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mediaingredientmech import retained_companion as retained
from mediaingredientmech.ingredient_bundle_contract import canonical_json, content_sha256

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "reports/stable_ids_1265_20261108/historical-companion"
CLAIMS = ROOT / "reports/successor_sssom_20261208/companion-claims.json"


@pytest.mark.parametrize("path", [None, 1, "recipe.yaml"])
def test_archived_path_format_checked_even_for_known_digest(monkeypatch, path):
    claim = {"payload": {"source_payload": {"path": path}}}
    digest = content_sha256(canonical_json(claim))
    monkeypatch.setitem(retained.PUBLIC_OCCURRENCES, digest, "unused")
    with pytest.raises(ValueError, match="invalid archived occurrence path"):
        retained.public_occurrence_path(claim)


def test_only_exact_withheld_recipe_relocations():
    history = json.loads((OLD / "reports/ingredient_bundle_20260924/claims.json").read_bytes())
    current = {c["claim_id"]: c for c in json.loads(CLAIMS.read_bytes())["claims"]}
    checked = {}
    for old in history["claims"]:
        source = old["payload"].get("source_payload", {})
        if old["kind"] != "occurrence" or not source.get("path"):
            continue
        new = current[old["claim_id"]]
        name = old["owner_record"]
        owner = yaml.safe_load((ROOT / name).read_bytes())
        original = yaml.safe_load((OLD / name).read_bytes())
        registry = {name: owner["mim_id"]}
        assert new["payload"]["review_status"] == "WITHHOLD"
        assert (
            new["payload"]["source_payload"]["path"]
            == "CultureMech/" + source["path"].split("/CultureMech/", 1)[1]
        )
        retained._lineage(old, new, original, owner, registry)
        checked[content_sha256(canonical_json(old))] = content_sha256(canonical_json(new))
        for field in ("path", "sha256", "name"):
            changed = deepcopy(new)
            changed["payload"]["source_payload"][field] = "different"
            with pytest.raises(ValueError, match="raw payload changed"):
                retained._lineage(old, changed, original, owner, registry)
        promoted = deepcopy(new)
        promoted["payload"]["review_status"] = "SUPPORTED"
        with pytest.raises(ValueError):
            retained._lineage(old, promoted, original, owner, registry)
    assert len(checked) == 7
    assert checked == retained.PUBLIC_OCCURRENCES
