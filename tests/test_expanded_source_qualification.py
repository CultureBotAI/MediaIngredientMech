"""December correction profile: positive source evidence and fail-closed authorization boundaries."""

import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import expanded_source_qualification as op
from mediaingredientmech.curate import qualified_correction
from mediaingredientmech.curate import stable_sssom_publication as original

ROOT = Path(__file__).resolve().parents[1]


def selected_cases():
    operations, pins, inventory = [], {}, {}
    for i, mid in enumerate(op.OWNERS):
        path = "data/ingredients/mapped/test-" + mid[-4:] + ".yaml"
        before = hashlib.sha256((mid + "-before").encode()).hexdigest()
        after = hashlib.sha256((mid + "-proposal").encode()).hexdigest()
        held = ["test-levorin"] if i == 0 else {"preserved_limits": {"test": [i]}}
        proposal = {"path": "example/" + mid[-4:] + ".yaml", "sha256": after}
        operations.append(
            {
                "mim_id": mid,
                "before": {"path": path, "sha256": before},
                "after_path": path,
                "proposal": proposal,
                "inherited_holds": copy.deepcopy(held),
                "residual_holds": held,
                "rejected_labels": [],
                "rejected_identifiers": ["mesh:D002174"] if i == 0 else [],
            }
        )
        pins[mid] = {
            "path": path,
            "before_sha256": before,
            "proposal": proposal.copy(),
            "residual_holds_sha256": op.json_sha(held),
        }
        inventory[path] = before
    return operations, pins, inventory


def test_release_native_hold_reconciles_all_selected_owners():
    raw_proof = (ROOT / op.PROOF).read_bytes()
    assert hashlib.sha256(raw_proof).hexdigest() == op.PROOF_SHA
    proof = json.loads(raw_proof)
    raw_decisions = (ROOT / op.DECISIONS).read_bytes()
    assert hashlib.sha256(raw_decisions).hexdigest() == op.DECISIONS_SHA
    canonical = (ROOT / "mappings/ingredient_mappings.sssom.tsv").read_bytes()
    ledger = json.loads(raw_decisions)
    held = op.current_holds(canonical, ledger, proof["owners"])
    assert set(held) == set(op.OWNERS)
    assert [r["position"] for rows in held.values() for r in rows] == [1704]
    assert held["MIM:0001521"][0]["disposition"] == "WITHHOLD"
    ledger["decisions"][1703]["disposition"] = "SUPPORTED"
    with pytest.raises(ValueError, match="canonical obligations"):
        op.current_holds(canonical, ledger, proof["owners"])


def test_original_source_holds_keep_array_and_object_shapes():
    ops, pins, inventory = selected_cases()
    actual = op.four_operations(ops, pins, inventory)
    assert actual[op.OWNERS[0]]["residual_holds"] == ["test-levorin"]
    assert actual[op.OWNERS[1]]["residual_holds"] == {"preserved_limits": {"test": [1]}}


@pytest.mark.parametrize(
    "change", ["missing", "duplicate", "before", "proposal", "holds", "flatten"]
)
def test_selected_evidence_rejects_changed_source_or_scope(change):
    ops, pins, inventory = selected_cases()
    if change == "missing":
        ops.pop()
    elif change == "duplicate":
        ops[-1] = ops[0]
    elif change == "before":
        inventory[ops[0]["after_path"]] = "f" * 64
    elif change == "proposal":
        ops[2]["proposal"]["sha256"] = "a" * 64
    elif change == "holds":
        ops[2]["inherited_holds"] = []
    else:
        ops[1]["inherited_holds"] = ops[1]["residual_holds"] = ["preserved_limits"]
    with pytest.raises(ValueError, match="wrong owners|different owner"):
        op.four_operations(ops, pins, inventory)


def test_next_request_cannot_restore_an_original_rejection():
    ops, pins, inventory = selected_cases()
    predecessor = object.__new__(op.Predecessor)
    predecessor.item = SimpleNamespace(
        proof={"owners": pins},
        expanded=SimpleNamespace(owners=inventory),
        operations={o["mim_id"]: copy.deepcopy(o) for o in ops},
    )
    predecessor.bind_operations(ops)
    ops[0]["rejected_identifiers"] = []
    with pytest.raises(ValueError, match="rejection scope"):
        predecessor.bind_operations(ops)


def test_unaccepted_expansion_fails_before_native_acquisition(tmp_path, monkeypatch):
    source = original._intake_implementation().source
    current, historical = tmp_path / "current", tmp_path / "historical"
    historical.mkdir()
    out = current / source.APPLICATION
    out.parent.mkdir(parents=True)
    raw = source.api.encoded(
        {
            "state": "PREPARED",
            "capability": source.CAPABILITY,
            "root": str(current),
            "manifest": {"path": source.MANIFEST, "sha256": op.EXPANSION_MANIFEST_SHA},
        }
    )
    out.write_bytes(raw)
    monkeypatch.setattr(
        op.publication, "_intake_implementation", lambda: SimpleNamespace(source=source)
    )
    monkeypatch.setattr(
        source, "Acquisition", lambda *args: pytest.fail("opened full source too early")
    )
    with pytest.raises(ValueError, match="exact completed"):
        op.Qualification(current, historical, source.api.sha(raw))
    assert not (current / op.MANIFEST).exists()


def test_versioned_profile_captures_its_extension_and_preserves_legacy():
    standard = original.successor_native()
    capture, current = qualified_correction.implementation()
    assert set(standard._CAPTURE.files) < set(capture.files)
    assert current.CAPABILITY != standard.CAPABILITY
    assert current.Predecessor is not standard.Predecessor
    assert current.Loaded.__base__ is not standard.Loaded
    assert current.Loaded.__base__.__name__ == standard.Loaded.__name__
    for module in (
        "expanded_source_qualification",
        "qualified_correction_producer",
        "qualified_correction",
    ):
        path = "src/mediaingredientmech/curate/" + module + ".py"
        assert capture.files[path][0] == (ROOT / path).read_bytes()
    with pytest.raises(ValueError, match="unexpected contract fields"):
        current.Predecessor(ROOT, {"kind": "reviewed-source-inventory-for-generation-v1"})


def test_public_qualification_cli_uses_the_immutable_implementation(monkeypatch):
    import runpy

    capture, native = qualified_correction.implementation()
    private = native.qualification_main.__globals__
    expected = capture.files["src/mediaingredientmech/curate/expanded_source_qualification.py"][0]
    source = SimpleNamespace(FrozenFile=original.successor_native().FrozenFile)
    assert private["executing_module"](source).content == expected
    monkeypatch.setitem(private, "_EXECUTED_MODULE", b"different executing implementation")
    with pytest.raises(ValueError, match="captured implementation"):
        private["executing_module"](source)
    invoked = []
    monkeypatch.setattr(
        qualified_correction,
        "implementation",
        lambda: (capture, SimpleNamespace(qualification_main=lambda: invoked.append(True))),
    )
    runpy.run_path(
        str(ROOT / "src/mediaingredientmech/curate/expanded_source_qualification.py"),
        run_name="__main__",
    )
    assert invoked == [True]


@pytest.mark.parametrize(
    "change",
    [
        None,
        "earlier_review",
        "wrong_target",
        "missing_input",
        "scientist",
        "authority",
        "open_finding",
        "uncited_manifest",
    ],
)
def test_source_qualification_requires_its_own_current_technical_assessment(change, tmp_path):
    # Exercise the qualification policy after the ordinary schema/provenance checks.
    manifest_sha = "1" * 64
    expansion_sha = "2" * 64
    report = {
        "targets": [op.TARGET],
        "scope": {"coverage": "full"},
        "findings": [],
        "reviewer": {
            "identity": "synthetic-independent",
            "independence": "independent",
            "independence_basis": "test fixture",
        },
        "started_at": 3,
        "finished_at": 4,
        "evidence": [
            {
                "evidence_id": "prepared",
                "reference": op.MANIFEST,
                "snapshot_sha256": manifest_sha,
                "support": "supports",
            }
        ],
    }
    target = op.review_target(manifest_sha)
    dims = op.LIMITS.copy()
    required = {
        op.MANIFEST: manifest_sha,
        op.PROOF: op.PROOF_SHA,
        op.DECISIONS: op.DECISIONS_SHA,
        "expansion/application.json": expansion_sha,
        "expansion/prepared.json": op.EXPANSION_MANIFEST_SHA,
    }
    if change == "earlier_review":
        report["started_at"] = 1
    elif change == "wrong_target":
        target["semantic_digest"]["sha256"] = expansion_sha
    elif change == "missing_input":
        del required[op.PROOF]
    elif change == "scientist":
        report["reviewer"]["identity"] = "synthetic-component-scientist"
    elif change == "authority":
        dims["release_authority"] = "grant"
    elif change == "open_finding":
        report["findings"].append({"status": "open"})
    elif change == "uncited_manifest":
        report["evidence"][0]["evidence_id"] = "uncited"

    def parsed(loaded, ref, *, scientific):
        assert not scientific and ref["target_id"] == op.TARGET
        return report, target, {"evidence_ids": ["prepared"]}, dims, required

    item = object.__new__(op.Qualification)
    item.root = tmp_path
    item.source = SimpleNamespace(
        api=SimpleNamespace(sha=lambda content: hashlib.sha256(content).hexdigest()),
        successor=SimpleNamespace(_review=parsed),
        rr=SimpleNamespace(timestamp=int, utc_now=lambda: 5),
        APPLICATION="expansion/application.json",
        MANIFEST="expansion/prepared.json",
    )
    item.inputs = SimpleNamespace(read=lambda name: name.encode())
    item.expanded = SimpleNamespace(identity={"head": "synthetic"})
    item.reviewers = {"synthetic-component-scientist"}
    item.intake_finished = 2
    item.expansion_ref = {"sha256": expansion_sha}
    if change is None:
        assert item.acceptance("example/review.yaml", manifest_sha)["target_id"] == op.TARGET
    else:
        with pytest.raises(ValueError, match="separate independent"):
            item.acceptance("example/review.yaml", manifest_sha)


def test_versioned_native_inspect_binds_current_row_to_new_scientific_target(monkeypatch):
    _, current = qualified_correction.implementation()
    ops, pins, inventory = selected_cases()
    held = {
        mid: ([{"position": 1704, "disposition": "WITHHOLD"}] if mid == op.OWNERS[0] else [])
        for mid in op.OWNERS
    }
    pred = object.__new__(op.Predecessor)
    pred.item = SimpleNamespace(
        proof={"owners": pins},
        expanded=SimpleNamespace(owners=inventory),
        operations={x["mim_id"]: x for x in ops},
        final_holds=held,
    )

    def ordinary(loaded, root, request):
        loaded.predecessor = pred
        loaded.request = {"operations": ops}
        loaded.context = {}
        loaded.payloads = [{"mim_id": x["mim_id"]} for x in ops]
        loaded.check = lambda: None

    monkeypatch.setattr(current.Loaded.__base__, "__init__", ordinary)
    result = current.inspect(ROOT, None)
    assert result["context"]["current_canonical_obligations"] == held
    assert result["scientific_approval_added"] is False
    for payload, target in zip(result["payloads"], result["targets"], strict=True):
        assert payload["current_canonical_obligations"] == held[payload["mim_id"]]
        assert target["semantic_digest"]["sha256"] == current.native().digest(payload)


def test_replay_authenticates_original_operator_from_another_trusted_checkout(tmp_path):
    from tests.test_stable_id_adoption import commit, initialize

    source = original._intake_implementation().source
    roots = [tmp_path / "initial", tmp_path / "reader"]
    for root in roots:
        initialize(root)
        (root / "qualification.py").write_bytes(b"fixture implementation\n")
        (root / "intake.py").write_bytes(b"fixture native dependency\n")
        commit(root)

    def open_operator(root, selected=None, runtime="fixture-runtime"):
        inputs = source.api.Inputs(root)
        native = inputs.read("intake.py")
        capture = SimpleNamespace(
            root=root, files={"intake.py": (native, None)}, runtime=runtime, verify=inputs.verify
        )
        return op.OriginalOperator(
            source, capture, source.FrozenFile.capture(root / "qualification.py"), selected
        )

    first = open_operator(roots[0])
    replay = open_operator(roots[1], first.reference)
    assert replay.reference == first.reference
    assert replay.inputs.root == roots[0] and replay.capture.root == roots[1]
    assert set(replay.inputs.files) == {"qualification.py", "intake.py"}
    with pytest.raises(ValueError, match="current producer differs"):
        open_operator(roots[1], first.reference, runtime="different-runtime")
    (roots[1] / "intake.py").write_bytes(b"changed reader dependency\n")
    with pytest.raises(ValueError, match="current producer differs"):
        open_operator(roots[1], first.reference)
    (roots[1] / "intake.py").write_bytes(b"fixture native dependency\n")
    replay.check()
    (roots[0] / "intake.py").write_bytes(b"changed original dependency\n")
    with pytest.raises(ValueError, match="Captured input changed"):
        replay.check()
    with pytest.raises(ValueError, match="input hash differs"):
        open_operator(roots[1], first.reference)


def test_copy_of_completed_qualification_cannot_select_a_foreign_root(tmp_path):
    api = original.native()
    target, copied = tmp_path / "target", tmp_path / "copied"
    target.mkdir()
    (copied / op.DIRECTORY).mkdir(parents=True)
    identity = {"root": str(copied)}
    manifest = api.encoded({"source_identity": identity})
    selected = {"path": op.MANIFEST, "sha256": api.sha(manifest)}
    receipt = api.encoded(
        {
            "manifest": selected,
            "state": "COMPLETE",
            "capability": op.CAPABILITY,
            "root": str(tmp_path / "original"),
        }
    )
    (copied / op.MANIFEST).write_bytes(manifest)
    (copied / op.APPLICATION).write_bytes(receipt)
    with pytest.raises(ValueError, match="identity or receipt differs"):
        op.Predecessor(
            target,
            {
                "kind": op.CAPABILITY,
                "identity": identity,
                "manifest": selected,
                "receipt": {"path": op.APPLICATION, "sha256": api.sha(receipt)},
                "publication_beforeimages": {},
                "historical_reviews": [],
            },
        )
