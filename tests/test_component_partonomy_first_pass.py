"""First application of #369 to disposable, pre-mint records (#467).

The fixture projects the 57 parents before merged PR #469 (caa918a94f60).
It retains all 147 original component dictionaries in order, the three former
mapping claims and a prior event for each removal. The catalog is limited to
the local IDs and names needed to resolve the retained parts at that date.
The test uses mixtures because DEFINED_MEDIUM is no longer a valid parent type.
"""

import json
from collections import Counter
from pathlib import Path
from unittest.mock import Mock

from click.testing import CliRunner

from mediaingredientmech.utils.yaml_handler import load_yaml, save_yaml
from mediaingredientmech.validation.component_partonomy import validate_component_partonomy
from scripts import aggregate_records
from scripts import migrate_component_partonomy as migration

FIXTURE = Path(__file__).parent / "fixtures" / "component_first_pass.json"
REMOVED = {"BHI", "Fermented Rumen Extract", "Mono- And Disaccharides"}


def test_first_pass_on_disk(tmp_path, monkeypatch, capsys, pre_mint_schema_case):
    data = json.loads(FIXTURE.read_bytes())
    root = tmp_path / "ingredients"
    monkeypatch.setattr(migration, "INGREDIENTS_DIR", root)
    parents = data["parents"]
    local_ids = {r["identifier"] for r in data["catalog"]}
    assert len(parents) == 57
    assert sum(len(r["components"]) for r in parents) == 147
    for record in parents:
        record["ingredient_type"] = "UNDEFINED_MIXTURE"
    before = {}
    for index, record in enumerate(parents + data["catalog"]):
        record["mapping_status"] = "MAPPED"
        path = root / "mapped" / f"{index:03}.yaml"
        save_yaml(record, path)
        before[path] = record

    assert migration.main(["--apply"]) == 0
    first_report = capsys.readouterr().out
    after = {path: load_yaml(path) for path in before}
    assert validate_component_partonomy(after.values()) == []
    scopes = Counter()
    methods = {}
    removed = set()
    for path, old in before.items():
        new = after[path]
        if "components" not in old:
            assert new == old
            continue
        for key in ("preferred_term", "identifier", "ingredient_type", "mapping_status"):
            assert new[key] == old[key]
        label = old["preferred_term"]
        history = new["curation_history"]
        assert history[:-1] == old.get("curation_history", [])
        assert history[-1]["curator"] == "migrate_component_partonomy"
        if label in REMOVED:
            removed.add(label)
            assert "components" not in new and "component_assertion" not in new
            assert history[-1]["action"] == "REMOVED_NON_PARTONOMIC_COMPONENTS"
            assert new["ontology_mapping"]["evidence"] != old["ontology_mapping"]["evidence"]
            for key, value in old["ontology_mapping"].items():
                if key != "evidence":
                    assert new["ontology_mapping"][key] == value
            continue
        assert history[-1]["action"] == "TYPED_COMPONENT_PARTONOMY"
        assertion = new["component_assertion"]
        assert assertion["evidence"][0]["source"]
        methods[label] = (assertion["method"], assertion["completeness"])
        for part, original in zip(new["components"], old["components"], strict=True):
            identifier = original.get("component_id")
            if identifier is None:
                assert part["reference_scope"] == "UNMAPPED"
            elif identifier in local_ids:
                assert part["reference_scope"] == "MIM_CATALOG"
            else:
                assert part["reference_scope"] == "EXTERNAL_TERM"
            scopes[part["reference_scope"]] += 1
            assert {k: v for k, v in part.items() if k != "reference_scope"} == original

    assert removed == REMOVED
    assert len(methods) == 54
    assert sum(scopes.values()) == 143
    assert methods["1-butanol+CO2"] == ("LABEL_ENUMERATION", "COMPLETE")
    assert methods["GYPS"] == ("ABBREVIATION_EXPANSION", "UNKNOWN")
    assert methods["Modified Cooked Meat Medium"] == ("CURATED_INTERPRETATION", "PARTIAL")
    assert Counter(methods.values()) == {
        ("LABEL_ENUMERATION", "COMPLETE"): 39,
        ("ABBREVIATION_EXPANSION", "UNKNOWN"): 13,
        ("CURATED_INTERPRETATION", "PARTIAL"): 2,
    }
    assert scopes == {"MIM_CATALOG": 131, "EXTERNAL_TERM": 10, "UNMAPPED": 2}

    # The supported sync step reads the individual files and writes the collection.
    curated = tmp_path / "curated"
    result = CliRunner().invoke(
        aggregate_records.main,
        ["--ingredients-dir", str(root), "--output-dir", str(curated), "--validate"],
    )
    assert result.exit_code == 0, result.output
    collection = load_yaml(curated / "mapped_ingredients.yaml")
    assert collection["ingredients"] == list(after.values())

    def snapshot():
        return {path: path.read_bytes() for path in tmp_path.rglob("*.yaml")}

    first = snapshot()
    writer = Mock(wraps=migration.write_validated_ingredient)
    monkeypatch.setattr(migration, "write_validated_ingredient", writer)
    assert migration.main(["--apply"]) == 0
    assert snapshot() == first
    assert writer.call_count == 0
    assert "54 typed decompositions, 3 non-partonomies removed" in first_report
    assert capsys.readouterr().out.strip() == "APPLIED: 0 records changed"
