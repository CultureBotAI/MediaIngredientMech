"""Regression cases for assigning mapping provenance to the correct release row."""

import subprocess

import yaml

from scripts.adhoc import audit_successor_mapping_methods as audit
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


def test_credited_commit_ignores_local_git_replacement(tmp_path, monkeypatch):
    def git(*args):
        return subprocess.check_output(
            [
                "git",
                "-C",
                str(tmp_path),
                "-c",
                "user.name=Fixture",
                "-c",
                "user.email=fixture@example.invalid",
                "-c",
                "commit.gpgsign=false",
                *args,
            ],
            text=True,
        ).strip()

    name = "owner.yaml"
    path = tmp_path / name
    owner = {"identifier": "local:1", "curation_history": []}

    def commit(message):
        path.write_text(yaml.safe_dump(owner))
        git("add", name)
        git("commit", "-qm", message)
        return git("rev-parse", "HEAD")

    git("init", "-q")
    parent = commit("original")
    owner["curation_history"].append(
        {"curator": "claude_culturemech_residual_grounding", "action": "UPDATED_COMPONENT_SCOPE"}
    )
    credited = commit("credited")
    credited_sha = audit.digest(path.read_bytes())
    owner["identifier"] = "local:changed"
    overlay = commit("local overlay")
    git("replace", credited, overlay)
    assert "local:changed" in git("show", f"{credited}:{name}")
    monkeypatch.setattr(audit, "GROUNDING_PARENT", parent)
    monkeypatch.setattr(audit, "GROUNDING_COMMIT", credited)
    trace = audit.trace_credit(tmp_path, name, {"object_id": "local:1"}, 1)
    assert trace["original_identifier_retained_in_commit"]
    assert trace["after_sha256"] == credited_sha
