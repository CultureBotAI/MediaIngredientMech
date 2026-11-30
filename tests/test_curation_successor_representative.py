"""Historical rejected representative restoration; synthetic provenance only (#1587)."""

import copy
import json
from types import SimpleNamespace

import pytest
import yaml

from mediaingredientmech.curate import curation_successor as successor
from tests.test_curation_successor import SuccessorFixture, ref
from tests.test_curation_successor_transition import maintained, prepared
from tests.test_stable_id_adoption import ROOT, api, command, write

SOURCE = "data/ingredients/mapped/Move.yaml"
TARGET = "data/ingredients/mapped/Exact.yaml"


def original_records():
    """These exact records/history exist before the genuine synthetic adoption."""

    def event(action, changes):
        return {
            "timestamp": "2025-12-01T00:00:00Z",
            "curator": "synthetic-historical-merger",
            "action": action,
            "changes": changes,
        }

    target = {
        "identifier": "NCIT:C80300",
        "preferred_term": "Exact",
        "mapping_status": "MAPPED",
        "ontology_mapping": {
            "ontology_id": "NCIT:C80300",
            "ontology_label": "Maltose Monohydrate",
            "ontology_source": "NCIT",
            "mapping_quality": "EXACT_MATCH",
        },
        "curation_history": [event("MERGED_FROM", "Historical Move name absorbed by Exact.")],
    }
    source = {
        "identifier": "NCIT:C80300",
        "preferred_term": "Move",
        "mapping_status": "REJECTED",
        "notes": "Original contradictory chemistry and all source quantities remain held.",
        "synonyms": [{"synonym_text": "wrong substance", "synonym_type": "REJECTED_LABEL"}],
        "curation_history": [
            event("MERGED_INTO", "Historical Move record merged into Exact."),
            {
                **event("CORRECTED", "Keep false raw label rejected; no identity approval."),
                "timestamp": "2025-12-02T00:00:00Z",
                "previous_status": "REJECTED",
                "new_status": "REJECTED",
            },
        ],
    }
    return [target, source]


def propose(before, target, target_hash):
    after = copy.deepcopy(before)
    after["representative"] = target["identifier"]
    api.record_curation_event(
        after,
        curator="synthetic-independent-primary",
        timestamp="2026-11-11T00:00:00Z",
        action="RESTORED_HISTORICAL_REPRESENTATIVE",
        changes="Restore only the historical name/record route; chemistry and source holds remain.",
        previous_status="REJECTED",
        new_status="REJECTED",
        llm_assisted=True,
        llm_model="synthetic-fixture",
    )
    hold = {"issue_key": "synthetic-chemistry-hold", "reason": "Unrelated properties remain held"}
    op = {
        "mim_id": before["mim_id"],
        "before": {"path": SOURCE},
        "after_path": SOURCE,
        "delta": successor._delta(before, after),
        "issues": ["https://github.com/CultureBotAI/MediaIngredientMech/issues/1587"],
        "inherited_holds": [hold],
        "residual_holds": [copy.deepcopy(hold)],
        "rejected_identifiers": [],
        "rejected_labels": ["wrong substance"],
        "representative_restoration": {
            "scope": "historical_name_record_route_only",
            "target": {
                "path": TARGET,
                "sha256": target_hash,
                "mim_id": target["mim_id"],
                "identifier": target["identifier"],
            },
            "source_merge_event": {"index": 0, "sha256": api.digest(before["curation_history"][0])},
            "target_merge_event": {"index": 0, "sha256": api.digest(target["curation_history"][0])},
        },
    }
    return op, after


def unit():
    target, before = original_records()
    target["mim_id"], before["mim_id"] = "MIM:0000001", "MIM:0000002"
    raw = yaml.safe_dump(target).encode()
    op, after = propose(before, target, api.sha(raw))
    ledgers = {
        successor.LEDGERS[
            0
        ]: b"mim_id\tlabel_at_minting\tminted_on\tstatus\treplaced_by\nMIM:0000001\tExact\t2026-01-01\tactive\t\nMIM:0000002\tMove\t2026-01-01\tactive\t\n",
        successor.LEDGERS[1]: b"mim_id\tstatus\treplaced_by\tchanged_at\treason\n",
    }
    loaded = SimpleNamespace(
        root=ROOT,
        request={"timestamp": "2026-11-12T00:00:00Z", "operations": [op]},
        original_records={SOURCE: before, TARGET: target},
        owners={TARGET: SimpleNamespace(content=raw)},
        inputs=SimpleNamespace(read=ledgers.__getitem__),
    )
    return loaded, op, before, after, ledgers


def test_add_only_route_preserves_rejected_fields_and_holds():
    loaded, op, before, after, _ = unit()
    original = copy.deepcopy(before)
    assert successor._validate_change(loaded, op, before, after) == op["delta"]
    assert before == original
    expected = copy.deepcopy(after)
    expected.pop("representative")
    expected["curation_history"].pop()
    assert expected == before
    assert op["residual_holds"] == op["inherited_holds"]
    assert "representative" not in successor.EDITABLE


@pytest.mark.parametrize(
    "mutation",
    [
        "existing",
        "existing-null",
        "revive",
        "relocate",
        "rename",
        "reidentify",
        "permanent-id",
        "chemistry",
        "alias",
        "role",
        "quantity",
        "notes",
        "missing-proof",
        "extra-proof",
        "wrong-scope",
        "target-missing",
        "target-hash",
        "target-id",
        "target-identifier",
        "representative-value",
        "target-rejected",
        "target-unmapped",
        "target-self",
        "target-redirect",
        "target-cycle",
        "target-ambiguous",
        "target-coedit",
        "target-coedit-reversed",
        "target-inactive",
        "history-missing",
        "history-index-bool",
        "history-index-negative",
        "history-hash",
        "history-action",
        "target-history-hash",
        "target-history-action",
        "history-curator",
        "history-time",
        "later-merge",
        "later-revival",
        "history-prefix",
        "new-action",
        "new-attribution",
        "new-future-time",
        "hold-clearance",
        "undeclared-delta",
    ],
)
def test_restoration_rejects_identity_provenance_and_scope_expansion(mutation):
    loaded, op, before, after, ledgers = unit()
    proof = op["representative_restoration"]
    target = loaded.original_records[TARGET]
    if mutation == "existing":
        before["representative"] = "NCIT:C1"
    elif mutation == "existing-null":
        before["representative"] = None
    elif mutation == "revive":
        after["mapping_status"] = "MAPPED"
        after["curation_history"][-1]["new_status"] = "MAPPED"
    elif mutation == "relocate":
        op["after_path"] = "data/ingredients/unmapped/Move.yaml"
    elif mutation == "rename":
        after["preferred_term"] = "Different"
    elif mutation == "reidentify":
        after["identifier"] = "NCIT:C1"
    elif mutation == "permanent-id":
        after["mim_id"] = "MIM:0000003"
    elif mutation in {"chemistry", "alias", "role", "quantity", "notes"}:
        key, value = {
            "chemistry": ("chemical_properties", {"molecular_formula": "H2O"}),
            "alias": ("synonyms", []),
            "role": ("nutritional_roles", []),
            "quantity": ("media_count", 99),
            "notes": ("notes", "New approval"),
        }[mutation]
        after[key] = value
    elif mutation == "missing-proof":
        op.pop("representative_restoration")
    elif mutation == "extra-proof":
        proof["approval"] = True
    elif mutation == "wrong-scope":
        proof["scope"] = "whole_source"
    elif mutation == "target-missing":
        loaded.original_records.pop(TARGET)
    elif mutation == "target-hash":
        proof["target"]["sha256"] = "0" * 64
    elif mutation == "target-id":
        proof["target"]["mim_id"] = "MIM:0000003"
    elif mutation == "target-identifier":
        proof["target"]["identifier"] = "NCIT:C1"
    elif mutation == "representative-value":
        after["representative"] = "NCIT:C1"
    elif mutation in {"target-rejected", "target-unmapped"}:
        target["mapping_status"] = "REJECTED" if mutation == "target-rejected" else "UNMAPPED"
    elif mutation == "target-self":
        proof["target"]["mim_id"] = target["mim_id"] = before["mim_id"]
    elif mutation in {"target-redirect", "target-cycle"}:
        target["representative"] = (
            "NCIT:C9" if mutation == "target-redirect" else before["identifier"]
        )
    elif mutation == "target-ambiguous":
        loaded.original_records["data/ingredients/mapped/Duplicate.yaml"] = copy.deepcopy(target)
    elif mutation.startswith("target-coedit"):
        other = {"mim_id": target["mim_id"], "before": {"path": TARGET}, "after_path": TARGET}
        loaded.request["operations"] = [op, other] if mutation == "target-coedit" else [other, op]
    elif mutation == "target-inactive":
        ledgers[
            successor.LEDGERS[1]
        ] += b"MIM:0000001\tretired\tMIM:0000002\t2026-01-02T00:00:00Z\tSynthetic retirement\n"
    elif mutation == "history-missing":
        before["curation_history"] = []
    elif mutation == "history-index-bool":
        proof["source_merge_event"]["index"] = False
    elif mutation == "history-index-negative":
        proof["source_merge_event"]["index"] = -1
    elif mutation == "history-hash":
        proof["source_merge_event"]["sha256"] = "0" * 64
    elif mutation == "history-action":
        before["curation_history"][0]["action"] = "CORRECTED"
        after["curation_history"][0]["action"] = "CORRECTED"
        proof["source_merge_event"]["sha256"] = api.digest(before["curation_history"][0])
    elif mutation == "target-history-hash":
        proof["target_merge_event"]["sha256"] = "0" * 64
    elif mutation == "target-history-action":
        target["curation_history"][0]["action"] = "CORRECTED"
        proof["target_merge_event"]["sha256"] = api.digest(target["curation_history"][0])
    elif mutation in {"history-curator", "history-time"}:
        target["curation_history"][0][
            "curator" if mutation == "history-curator" else "timestamp"
        ] = ("another-author" if mutation == "history-curator" else "2025-11-01T00:00:00Z")
        proof["target_merge_event"]["sha256"] = api.digest(target["curation_history"][0])
    elif mutation in {"later-merge", "later-revival"}:
        event = copy.deepcopy(before["curation_history"][0])
        event.update(
            action="MERGED_INTO" if mutation == "later-merge" else "CORRECTED",
            new_status="REJECTED" if mutation == "later-merge" else "MAPPED",
        )
        before["curation_history"].append(event)
        after["curation_history"].insert(-1, copy.deepcopy(event))
    elif mutation == "history-prefix":
        after["curation_history"][0]["changes"] = "Restamped historical approval"
    elif mutation == "new-action":
        after["curation_history"][-1]["action"] = "CORRECTED"
    elif mutation == "new-attribution":
        after["curation_history"][-1].pop("llm_model")
    elif mutation == "new-future-time":
        after["curation_history"][-1]["timestamp"] = "2027-01-01T00:00:00Z"
    elif mutation == "hold-clearance":
        op["residual_holds"] = []
    elif mutation == "undeclared-delta":
        op["delta"] = {}
    if mutation != "undeclared-delta":
        op["delta"] = successor._delta(before, after)
    with pytest.raises(ValueError):
        successor._validate_change(loaded, op, before, after)


def representative_fixture(tmp_path, monkeypatch, *, publication_baseline=False):
    f = SuccessorFixture(
        tmp_path,
        monkeypatch,
        predecessor_records=original_records(),
        publication_baseline=publication_baseline,
    )
    before = api.load_yaml(f.before[SOURCE])
    target = api.load_yaml(f.before[TARGET])
    op, after = propose(before, target, api.sha(f.before[TARGET]))
    f.proposal.write_text(yaml.safe_dump(after, sort_keys=False))
    op.update(
        before=ref(f.target, f.target / SOURCE),
        proposal=ref(f.target, f.proposal),
        evidence=[ref(f.target, f.target / "primary.txt")],
        primary=None,
        skeptic=None,
    )
    f.request["operations"] = [op]
    write(f.path, f.request)
    return f, after


def test_native_representative_restoration_preserves_predecessor_and_postcommit_proof(
    tmp_path, monkeypatch
):
    """Genuine synthetic native workflow; no real ingredient or campaign approval."""
    f, after = representative_fixture(tmp_path, monkeypatch)
    original = maintained(f.predecessor)
    before = maintained(f.target)
    stage, acceptance, manifest = prepared(f)
    receipt = f.target / ".temp/representative-application"
    result = successor.apply(f.target, stage, acceptance, receipt, enabled=True)
    assert result["state"] == "COMPLETE"
    assert result["release_approval_added"] is False
    assert manifest["moves"] == {}
    assert api.load_yaml((f.target / SOURCE).read_bytes()) == after
    for name, raw in before.items():
        if name not in {SOURCE, *api.AGGREGATES, successor.MARKER}:
            assert maintained(f.target)[name] == raw
    assert maintained(f.predecessor) == original
    assert (f.target / result["beforeimages"][SOURCE]["path"]).read_bytes() == before[SOURCE]
    assert f.request["operations"][0]["residual_holds"] == [
        {"issue_key": "synthetic-chemistry-hold", "reason": "Unrelated properties remain held"}
    ]
    checked = successor.verify_completed(f.target, stage, receipt / "application.json")
    assert checked["status"] == "COMPLETE_CURRENT_SOURCE_SUCCESSOR"
    assert checked["release_approval_added"] is False
    # Commit only actual synthetic native maintained outputs. Historical roots,
    # source captures and review artifacts remain at their original locations.
    command(f.target, "add", SOURCE, *api.AGGREGATES, successor.MARKER)
    command(f.target, "commit", "-m", "Synthetic reviewed representative restoration")
    post = successor.verify_completed(f.target, stage, receipt / "application.json")
    assert post["status"] == "COMPLETE_CURRENT_SOURCE_SUCCESSOR"
    assert maintained(f.predecessor) == original
    producer = json.loads((stage / "manifest.json").read_bytes())["producer"]
    assert producer and (f.predecessor / f.original.receipt / "application.json").exists()


@pytest.mark.parametrize(
    "fault", [None, "missing-target", "wrong-target", "missing-scope", "wrong-scope"]
)
def test_native_review_requires_complete_target_and_restoration_digest(monkeypatch, fault):
    """Isolate the new review join; the real saver/apply path is tested above."""
    loaded, op, before, after, _ = unit()
    proof = op["representative_restoration"]
    payload = {"mim_id": before["mim_id"], "representative_restoration": copy.deepcopy(proof)}
    contents = {
        "before.yaml": b"synthetic-before",
        "after.yaml": b"synthetic-after",
        "source.json": b"synthetic-original-source",
        "policy.json": b"synthetic-policy",
        "primary.txt": b"synthetic-primary-evidence",
        "MAPPING_SEMANTICS.md": b"synthetic-semantics",
        TARGET: loaded.owners[TARGET].content,
    }
    for role in ("primary", "skeptic"):
        contents[role + "/review.yaml"] = role.encode()
        contents[role + "/review.md"] = (role + " markdown").encode()
    refs = {name: {"path": name, "sha256": api.sha(raw)} for name, raw in contents.items()}
    op.update(
        before=refs["before.yaml"],
        proposal=refs["after.yaml"],
        evidence=[refs["primary.txt"]],
    )
    for role in ("primary", "skeptic"):
        op[role] = {
            **refs[role + "/review.yaml"],
            "markdown_sha256": refs[role + "/review.md"]["sha256"],
            "target_id": op["mim_id"],
            "assessment_id": "correct",
        }
    request = {
        "context": {"path": "context.json", "sha256": "context"},
        "payloads": {"path": "payloads.json", "sha256": "payloads"},
        "source_context": refs["source.json"],
        "operational_policy": refs["policy.json"],
        "review_inputs": {
            name: ref["sha256"]
            for name, ref in refs.items()
            if name.endswith((".yaml", ".md")) and name.startswith(("primary/", "skeptic/"))
        },
    }
    context = {"synthetic": True}
    source = {name: ref["sha256"] for name, ref in refs.items()}
    source.update({"context.json": "context", "payloads.json": "payloads"})
    if fault == "missing-target":
        source.pop(TARGET)
    elif fault == "wrong-target":
        source[TARGET] = "0" * 64
    target = {
        "kind": "snapshot_row",
        "path": "payloads.json",
        "selector": op["mim_id"],
        "semantic_digest": {
            "algorithm": "sha256-canonical-json-v1",
            "sha256": api.digest(payload),
            "description": successor.DESCRIPTION,
        },
        "owner_paths": [
            {
                "repository": api.REPOSITORY,
                "path": "payloads.json",
                "role": "proposed source correction",
            }
        ],
    }
    dims = {
        "curation_action": "apply_exact_source_delta",
        "delta_sha256": api.digest(op["delta"]),
        "permanent_mim_id": op["mim_id"],
        "residual_holds_json": api.encoded(op["residual_holds"]).decode().strip(),
        "rejected_identifiers_json": api.encoded([]).decode().strip(),
        "corrective_delta_findings": "none",
        "residual_findings_json": api.encoded([]).decode().strip(),
        "representative_restoration_sha256": api.digest(payload["representative_restoration"]),
    }
    if fault == "missing-scope":
        dims.pop("representative_restoration_sha256")
    elif fault == "wrong-scope":
        dims["representative_restoration_sha256"] = "0" * 64

    def read(name, expected=None):
        raw = contents[name]
        assert expected is None or api.sha(raw) == expected
        return raw

    loaded = SimpleNamespace(
        request=request,
        context=context,
        payloads=[payload],
        operations={op["mim_id"]: op},
        inputs=SimpleNamespace(
            read=read,
            ref=lambda ref: context if ref["path"] == "context.json" else [payload],
        ),
    )

    def review(_loaded, ref, *, scientific):
        assert scientific is True
        role = ref["path"].split("/")[0]
        report = {
            "reviewer": {
                "identity": role,
                "independence": "independent",
                "independence_basis": "Separate synthetic review",
            },
            "findings": [],
            "evidence": [
                {
                    "evidence_id": "primary",
                    "kind": "primary_source",
                    "support": "supports",
                    "reference": "primary.txt",
                    "snapshot_sha256": source["primary.txt"],
                }
            ],
        }
        return report, target, {"evidence_ids": ["primary"]}, dims, source

    monkeypatch.setitem(successor._admitted.__globals__, "_review", review)
    if fault is None:
        successor._admitted(loaded)
        assert loaded.scientists == {"primary", "skeptic"}
    else:
        with pytest.raises(ValueError, match="representative scope|omits current"):
            successor._admitted(loaded)
