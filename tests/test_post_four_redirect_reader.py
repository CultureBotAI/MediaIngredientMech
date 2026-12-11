"""MIM #1587. Test pinned source evidence and native proposal validation without votes."""

import ast
import copy
import hashlib
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import post_four_redirect_reader as reader

ROOT = Path(__file__).resolve().parents[1]
CASES = [
    ("Na2s2o4", "Sodium_Dithionite", 9, 9),
    ("Niso4_X_6_H2o", "Nickel_II_sulfate_hexahydrate", 9, 7),
]


def fixture_routes(root):
    api = reader.ordinary.native()
    operations, inventory, records = [], {}, {}
    for source, target, source_event, reciprocal in CASES:
        src, dst = [f"data/ingredients/mapped/{name}.yaml" for name in (source, target)]
        for path in (src, dst):
            raw = (root / path).read_bytes()
            inventory[path] = hashlib.sha256(raw).hexdigest()
            records[path] = api.load_yaml(raw)
        before, after = records[src], records[dst]
        operations.append(
            {
                "mim_id": before["mim_id"],
                "before": {"path": src, "sha256": inventory[src]},
                "after_path": src,
                "issues": [reader.ISSUE],
                "inherited_holds": [],
                "residual_holds": [],
                "rejected_identifiers": [],
                "rejected_labels": [],
                "representative_restoration": {
                    "scope": "historical_name_record_route_only",
                    "target": {
                        "mim_id": after["mim_id"],
                        "identifier": after["identifier"],
                        "path": dst,
                        "sha256": inventory[dst],
                    },
                    "source_merge_event": {
                        "index": source_event,
                        "sha256": api.digest(before["curation_history"][source_event]),
                    },
                    "target_merge_event": {
                        "index": reciprocal,
                        "sha256": api.digest(after["curation_history"][reciprocal]),
                    },
                },
            }
        )
    return operations, inventory, records


def test_exact_routes_bind_two_rejected_records_and_two_live_targets():
    operations, inventory, records = fixture_routes(ROOT)
    reader.bind_routes(operations, inventory, inventory.copy())
    assert len(inventory) == 4
    for op in operations:
        source = records[op["before"]["path"]]
        target = records[op["representative_restoration"]["target"]["path"]]
        assert source["mapping_status"] == "REJECTED" and "representative" not in source
        assert target["mapping_status"] == "MAPPED"


@pytest.mark.parametrize(
    "mutation",
    [
        "extra",
        "duplicate",
        "missing",
        "issue",
        "target",
        "hydrate",
        "reclassify",
        "move",
        "before",
        "old_drift",
        "current_drift",
    ],
)
def test_changed_or_broader_routes_refused(mutation):
    ops, older, _ = fixture_routes(ROOT)
    current = older.copy()
    op = ops[1]
    proof = op["representative_restoration"]
    if mutation == "extra":
        ops.append(copy.deepcopy(op))
    elif mutation == "duplicate":
        ops[0] = copy.deepcopy(op)
    elif mutation == "missing":
        ops.pop()
    elif mutation == "issue":
        op["issues"] = []
    elif mutation == "target":
        proof["target"]["mim_id"] = ops[0]["mim_id"]
    elif mutation == "hydrate":
        proof["target"]["identifier"] = "CHEBI:53504"
    elif mutation == "reclassify":
        proof["scope"] = "source_occurrence"
    elif mutation == "move":
        op["after_path"] = proof["target"]["path"]
    elif mutation == "before":
        op["before"]["sha256"] = "0" * 64
    elif mutation == "old_drift":
        older[op["before"]["path"]] = "0" * 64
    else:
        current[proof["target"]["path"]] = "0" * 64
    with pytest.raises(ValueError, match="Post-four redirect inspection"):
        reader.bind_routes(ops, older, current)


def test_reject_predecessor_kind_before_any_source_replay(tmp_path):
    with pytest.raises(ValueError, match="unknown predecessor"):
        reader.FourPredecessor(
            tmp_path,
            {
                "kind": "successor",
                "identity": {},
                "endpoint": {},
                "publication_beforeimages": {},
                "historical_reviews": [],
            },
        )


def older_fixture(operations):
    """Use the original native lookup on fixture history nodes, with no application receipt."""
    adoption = object.__new__(reader.ordinary.Predecessor)
    adoption.successor = False
    adoption.reference = {"kind": "adoption"}
    latest = object.__new__(reader.ordinary.Predecessor)
    latest.successor = True
    latest.reference = {"kind": "successor"}
    latest.loaded = SimpleNamespace(operations=operations, predecessor=adoption)
    return latest


@pytest.mark.skipif(
    "MIM_1587_RESTORATION_ROOT" not in os.environ,
    reason="requires the historical source revision for the native class fixture",
)
def test_real_1118_terminal_reference_without_a_successor_flag():
    """Load the original class definition and exercise its stored-reference shape without an application."""
    revision = "1118cc679d1f5ccb292f2fa1a91e24c58f70ad01"
    name = "src/mediaingredientmech/curate/curation_successor.py"
    raw = reader.ordinary.native().git(
        ROOT, "--no-replace-objects", "cat-file", "blob", f"{revision}:{name}"
    )
    # The old module-level bootstrap requires its entire historic execution checkout.
    # Only the unchanged class definition and original future imports are needed here.
    tree = ast.parse(raw)
    tree.body = [
        node
        for node in tree.body
        if (isinstance(node, ast.ImportFrom) and node.module == "__future__")
        or (isinstance(node, ast.ClassDef) and node.name == "Predecessor")
    ]
    namespace = {"__name__": "original_terminal_fixture"}
    exec(compile(tree, name, "exec", dont_inherit=True), namespace)
    terminal = object.__new__(namespace["Predecessor"])
    terminal.reference = {"kind": "adoption"}
    assert not hasattr(terminal, "inherited_holds")
    assert not hasattr(terminal, "successor")
    operations, _, _ = fixture_routes(ROOT)
    earlier = older_fixture({})
    earlier.loaded.predecessor = terminal
    for op in operations:
        identifier = op["mim_id"]
        assert reader.old_operation_holds(terminal, identifier) == []
        assert reader.old_operation_holds(earlier, identifier) == []


def test_original_operation_holds_preserve_the_complete_collection():
    ops, inventory, _ = fixture_routes(ROOT)
    first = ops[0]["mim_id"]
    holds = [{"issue_key": "retained-quantity", "metadata": {"value": 1}}, {"issue_key": "second"}]
    selected = older_fixture({first: {"residual_holds": holds}})
    older = older_fixture({})
    older.loaded.predecessor = selected
    older.owners = {p: reader.ordinary.FrozenFile.capture(ROOT / p) for p in inventory}
    predecessor = object.__new__(reader.FourPredecessor)
    predecessor.older, predecessor.owners = older, older.owners
    assert older.inherited_holds(ops[1]["mim_id"]) is None
    assert predecessor.inherited_holds(ops[1]["mim_id"]) == []
    for key in ("inherited_holds", "residual_holds"):
        ops[0][key] = copy.deepcopy(holds)
    predecessor.bind(ops)
    for index, wrong in (
        (1, "unverified fixture text"),
        (1, [{"issue_key": "invented"}]),
        (1, None),
        (0, holds[:1]),
        (0, list(reversed(holds))),
        (0, [{"issue_key": "retained-quantity", "metadata": {"value": True}}, holds[1]]),
    ):
        changed = copy.deepcopy(ops)
        changed[index]["inherited_holds"] = changed[index]["residual_holds"] = wrong
        with pytest.raises(ValueError, match="complete authenticated old operation holds"):
            predecessor.bind(changed)
    for wrong in (None, "invalid old entry", [1]):
        selected.loaded.operations[first]["residual_holds"] = wrong
        with pytest.raises(ValueError, match="authenticated structured list"):
            predecessor.inherited_holds(first)


def test_authenticated_physical_proposal_changes_the_native_review_target(tmp_path, monkeypatch):
    api = reader.ordinary.native()
    ops, _, records = fixture_routes(ROOT)
    op = ops[0]
    after = copy.deepcopy(records[op["before"]["path"]])
    after["representative"] = op["representative_restoration"]["target"]["identifier"]
    reader.ordinary.record_curation_event(
        after,
        curator="synthetic-fixture",
        timestamp="2026-12-11T00:00:00Z",
        action="RESTORED_HISTORICAL_REPRESENTATIVE",
        changes="Test of historical route only.",
        previous_status="REJECTED",
        new_status="REJECTED",
        llm_assisted=True,
        llm_model="synthetic-fixture",
    )
    original = api.encoded(after)
    versions = [
        ("proposal.yaml", original),
        ("proposal.yaml", original + b"# retained fixture note\n"),
        ("other.yaml", original),
    ]
    targets = []
    for filename, raw in versions:
        (tmp_path / filename).write_bytes(raw)
        inputs = api.Inputs(tmp_path)
        reference = {"path": filename, "sha256": api.sha(raw)}
        payload = {
            "mim_id": op["mim_id"],
            "after": api.load_yaml(inputs.read(filename, reference["sha256"])),
        }
        assert payload["after"] == after
        loaded = SimpleNamespace(operations={op["mim_id"]: {"proposal": reference}}, inputs=inputs)
        payload["proposal"] = reader.reviewed_proposal(api, loaded, payload)
        assert payload["proposal"] == reference
        # Run the original target constructor with this one in-memory, already-read row.
        # Predecessor replay is an independent production gate, never fabricated here.
        fixture = SimpleNamespace(context={}, payloads=[payload], check=inputs.verify)
        monkeypatch.setitem(
            reader.ordinary.inspect.__globals__, "Loaded", lambda *_, row=fixture: row
        )
        result = reader.ordinary.inspect(tmp_path, "fixture")
        assert result["scientific_approval_added"] is False
        targets.append(result["targets"][0]["semantic_digest"]["sha256"])
    assert len(set(targets)) == 3
    loaded.operations[op["mim_id"]]["proposal"]["sha256"] = "0" * 64
    with pytest.raises(ValueError, match="needs the actual SHA-256"):
        reader.reviewed_proposal(api, loaded, payload)
    loaded.operations[op["mim_id"]]["proposal"]["sha256"] = None
    with pytest.raises(ValueError, match="needs the actual SHA-256"):
        reader.reviewed_proposal(api, loaded, payload)
    loaded.operations[op["mim_id"]]["proposal"]["sha256"] = api.sha(original)
    payload["after"] = records[op["before"]["path"]]
    with pytest.raises(ValueError, match="frozen proposal differs"):
        reader.reviewed_proposal(api, loaded, payload)


def test_inspection_runs_committed_adapter_and_refuses_a_later_worktree_edit(tmp_path, monkeypatch):
    """Exercise the import-to-inspection boundary with a small local Git-only adapter fixture."""
    name = "src/mediaingredientmech/curate/post_four_redirect_reader.py"
    path = tmp_path / name
    path.parent.mkdir(parents=True)
    path.write_text(
        "def _inspect_captured(root, request, frozen, revision, prospective_root):\n"
        "    return ('committed fixture', root, request, revision, prospective_root)\n"
    )

    def git(*args):
        return subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True).stdout

    git("init", "-q")
    git("add", name)
    git(
        "-c",
        "user.name=fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-qm",
        "inspection fixture",
    )
    revision = git("rev-parse", "HEAD").decode().strip()
    monkeypatch.setattr(reader, "__file__", str(path))
    monkeypatch.setattr(reader, "_inspect_captured", lambda *args: "stale imported implementation")
    assert reader.inspect("fixture-root", "fixture-request") == (
        "committed fixture",
        "fixture-root",
        "fixture-request",
        revision,
        None,
    )
    assert (
        reader.inspect("fixture-root", "fixture-request", prospective_root=tmp_path)[-1] == tmp_path
    )
    path.write_text("raise RuntimeError('uncommitted fixture must never execute')\n")
    with pytest.raises(ValueError, match="installed redirect adapter differs from its commit"):
        reader.inspect("fixture-root", "fixture-request")


@pytest.mark.parametrize(
    "change",
    ["original target", "selected target", "origin revision", "origin files", "target files"],
)
def test_prospective_endpoint_checks_both_original_git_contexts(change):
    selected = {
        "git_revision": reader.PROSPECTIVE,
        "state": "working_tree",
        "changed_inputs": {".temp/original-request.json": {}},
    }
    origin = {"git_revision": reader.PROSPECTIVE, "state": "git_commit", "changed_inputs": {}}
    manifest = {
        "identity": {"head": reader.PROSPECTIVE},
        "producer": {
            "files": {"original.py": "sha"},
            "selected_context": selected,
            "generation_origin": {"git_context": origin},
        },
    }
    reader.check_prospective_endpoint(manifest)
    if change == "original target":
        manifest["identity"]["head"] = reader.SOURCE
    elif change == "selected target":
        selected["git_revision"] = reader.SOURCE
    elif change == "origin revision":
        origin["git_revision"] = reader.SOURCE
    elif change == "origin files":
        origin["state"] = "working_tree"
        origin["changed_inputs"] = {"original.py": {}}
    else:
        selected["changed_inputs"]["original.py"] = {}
    with pytest.raises(ValueError, match="different prospective producer or target"):
        reader.check_prospective_endpoint(manifest)


def test_prospective_selector_refuses_the_original_adapter_checkout_before_source_replay(
    monkeypatch,
):
    monkeypatch.setattr(
        reader.qualified_publication,
        "implementation",
        lambda: pytest.fail("unexpected prospective execution"),
    )
    with pytest.raises(ValueError, match="exact prospective operator"):
        reader.source_reader(ROOT)


def test_prospective_preflight_refuses_a_restoration_checkout_under_adapter(tmp_path, monkeypatch):
    operator, adapter = tmp_path / "source", tmp_path / "adapter"
    restoration = adapter / "nested-restoration"
    for checkout in (operator, restoration):
        checkout.mkdir(parents=True)
        subprocess.run(["git", "init", "-q", str(checkout)], check=True)
    module = adapter / "src/mediaingredientmech/curate/post_four_redirect_reader.py"
    monkeypatch.setattr(reader, "__file__", str(module))
    monkeypatch.setattr(
        reader, "source_reader", lambda selected: (SimpleNamespace(root=operator), None)
    )
    monkeypatch.setattr(
        reader.ordinary, "_identity", lambda *a: pytest.fail("unexpected acquisition")
    )
    monkeypatch.setattr(
        reader, "restoration_reader", lambda *a: pytest.fail("unexpected acquisition")
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "redirect",
            "check-operators",
            "--prospective-operator",
            str(operator),
            "--restoration-root",
            str(restoration),
        ],
    )
    with pytest.raises(ValueError, match="roots overlap"):
        reader.main()


@pytest.mark.skipif(
    "MIM_1587_RESTORATION_ROOT" not in os.environ,
    reason="requires upstream #1592 checkout for cross-revision canary",
)
def test_original_native_providers_and_both_real_reciprocal_events(tmp_path):
    """The only synthetic inputs here are ephemeral unsigned proposals, never a four-owner receipt."""
    root = Path(os.environ["MIM_1587_RESTORATION_ROOT"])
    original, publisher = reader.source_reader()
    unsupported = tmp_path / "unqualified-fixture.json"
    unsupported.write_bytes(b"{}\n")
    with pytest.raises(ValueError, match="select the completed qualified correction"):
        publisher._successor(
            tmp_path,
            {
                "path": unsupported.name,
                "sha256": hashlib.sha256(unsupported.read_bytes()).hexdigest(),
            },
            publisher.native().Inputs(tmp_path),
        )
    guard, capture, engine = reader.restoration_reader(root)
    assert (len(original.files), len(capture.files)) == (53, 28)
    ops, inventory, records = fixture_routes(root)
    reader.bind_routes(ops, inventory, inventory)
    api = engine.native()
    stamp = "2026-12-11T00:00:00Z"
    loaded = SimpleNamespace(
        root=root,
        original_records=records,
        owners={p: engine.FrozenFile.capture(root / p) for p in records},
        inputs=api.Inputs(root),
        request={"timestamp": stamp, "operations": ops},
    )
    for op in ops:
        before = records[op["before"]["path"]]
        after = copy.deepcopy(before)
        after["representative"] = op["representative_restoration"]["target"]["identifier"]
        engine.record_curation_event(
            after,
            curator="synthetic-fixture",
            timestamp=stamp,
            action="RESTORED_HISTORICAL_REPRESENTATIVE",
            changes="Test of historical route only.",
            previous_status="REJECTED",
            new_status="REJECTED",
            llm_assisted=True,
            llm_model="synthetic-fixture",
        )
        op["delta"] = engine._delta(before, after)
        assert engine._validate_change(loaded, op, before, after) == op["delta"]
        altered = copy.deepcopy(op)
        altered["representative_restoration"]["source_merge_event"]["index"] -= 1
        with pytest.raises(ValueError, match="historical merge event differs"):
            engine._validate_change(loaded, altered, before, after)
        changed = copy.deepcopy(after)
        changed["identifier"] = "FIXTURE:unrelated-change"
        with pytest.raises(ValueError, match="unsupported or no-op"):
            engine._validate_change(loaded, op, before, changed)
    capture.verify()
    guard.verify()
    original.verify()
