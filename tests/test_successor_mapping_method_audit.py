"""Regression cases for assigning mapping provenance to the correct release row."""

from scripts.adhoc.audit_successor_mapping_methods import direct_agent_credits, owner_role


def test_count_only_direct_distinct_named_credits():
    source = (
        "kgm:copied[curator=claude]|MIM:curator=claude_alias_backfill|"
        "MIM:curator=claude_alias_backfill|MIM:curator=codex|MIM:curator=gptunrelated"
    )
    assert direct_agent_credits(source) == {"claude_alias_backfill", "codex"}


def test_local_handle_is_a_sibling_of_its_external_parent():
    owner = {"identifier": "kgmicrobe.compound:local", "ontology_id": "CHEBI:1"}
    assert owner_role({"object_id": owner["identifier"]}, owner) == "record_identifier_only"
    assert owner_role({"object_id": owner["ontology_id"]}, owner) == "primary_ontology_target"
    assert owner_role({"object_id": "cas:other"}, owner) == "other_target"
