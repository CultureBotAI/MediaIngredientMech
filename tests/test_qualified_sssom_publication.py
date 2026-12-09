"""Exercise the four-owner source handoff and its ordered native CAS proof (#1786)."""

import copy
import csv
import io
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import (
    curation_successor,
    qualified_correction,
    qualified_publication,
)
from mediaingredientmech.curate import expanded_source_qualification as qualification
from mediaingredientmech.curate import qualified_publication_producer as op
from mediaingredientmech.curate import stable_sssom_publication as original
from tests.test_stable_id_adoption import commit, initialize

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def publisher():
    return qualified_publication.implementation()[1]


def test_publisher_preserves_both_native_producers(publisher):
    capture = publisher._CAPTURE
    assert {op.LOADER, op.CLI, op.GUIDE, op.CORRECTION} <= capture.files.keys()
    assert op.LOADER not in original._CAPTURE.files
    assert original._CAPTURE is not capture
    assert all(capture.files[k][0] == v[0] for k, v in original._CAPTURE.files.items())
    assert publisher._successor is not original._successor
    assert publisher.prepare.__code__.co_code == original.prepare.__code__.co_code
    assert publisher.verify_completed.__code__.co_code == original.verify_completed.__code__.co_code
    capture.verify()


def test_qualified_generation_checks_prospective_primary_index_before_cas(publisher, tmp_path):
    root, claw = tmp_path / "mim", tmp_path / "claw"
    initialize(root)
    claw.mkdir()
    for relative, (raw, _) in publisher._CAPTURE.files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    commit(root)
    index = root / publisher.PRIMARY_METHOD_INDEX
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_bytes((ROOT / publisher.PRIMARY_METHOD_INDEX).read_bytes())
    cas = root / "cas.json"
    cas.write_bytes(b"{}\n")

    def generate():
        return publisher.generate(
            root,
            claw,
            tmp_path,
            None,
            None,
            "trial",
            curation_successor="endpoint.json",
            curation_successor_sha256="b" * 64,
            cas_dispositions="cas.json",
            cas_dispositions_sha256="a" * 64,
        )

    with pytest.raises(ValueError, match="unversioned primary method index"):
        generate()
    commit(root)
    with pytest.raises(ValueError, match="Claw cannot consume enrolled primary methods"):
        generate()
    # The native index guard checks capability presence. The separate CAS guard
    # below deliberately stops before any Claw module or source endpoint executes.
    module = claw / publisher.CLAW_PRIMARY_METHODS
    module.parent.mkdir(parents=True)
    module.touch()
    with pytest.raises(ValueError, match="CAS disposition digest differs"):
        generate()


def test_qualified_publisher_rejects_original_four_owner_producer_files(publisher, tmp_path):
    """The #1785 operator at 8b7e6695ec1cb4db572390ecf458aa5e5faa6171 produced this fixture.

    In that checkout, run the native qualified_correction.implementation() to
    get (capture, correction), then persist the following bytes:

        api = correction.native()
        api.encoded(capture.receipt(api.Inputs(capture.root))["files"])
    """
    capture, correction = qualified_correction.implementation()
    api = publisher.native()
    producer = capture.receipt(api.Inputs(ROOT))
    fixture = ROOT / "tests/fixtures/qualified-correction-8b7e6695e-files.json"
    frozen = fixture.read_bytes()
    assert api.sha(frozen) == "c539b51a0c6484e47e605a96e02ea05035454cca3cebb9f6bc073f3127d80ae7"
    original_files = api.document(frozen)
    assert len(original_files) == 49
    assert original_files != producer["files"]
    raw = api.encoded(
        {"capability": correction.CAPABILITY, "producer": {**producer, "files": original_files}}
    )
    (tmp_path / "endpoint.json").write_bytes(raw)
    reference = {"path": "endpoint.json", "sha256": api.sha(raw)}
    for generation in (True, False):
        with pytest.raises(
            ValueError, match="completed qualified correction and its exact source producer"
        ):
            publisher._successor(tmp_path, reference, api.Inputs(tmp_path), generation=generation)


def test_generation_requires_both_selected_pairs_before_any_native_reads(
    publisher, tmp_path, monkeypatch
):
    source = tmp_path / "absent-source"
    stage = tmp_path / "stage"
    args = (source, source, source, None, None, stage)
    complete = {
        "curation_successor": "corrected.json",
        "curation_successor_sha256": "c" * 64,
        "cas_dispositions": "cas.json",
        "cas_dispositions_sha256": "a" * 64,
    }
    for name in complete:
        with pytest.raises(ValueError, match="both digests"):
            publisher.generate(*args, **{k: v for k, v in complete.items() if k != name})
    with pytest.raises(ValueError, match="both digests"):
        publisher.generate(
            source,
            source,
            source,
            "adopt-stage",
            "adopt-receipt",
            stage,
            None,
            None,
            *complete.values(),
        )
    monkeypatch.setattr(
        sys,
        "argv",
        ["qualified_publication", "generate", "--root", str(source), "--stage", str(stage)],
    )
    with pytest.raises(ValueError, match="both digests"):
        publisher.main()
    assert not source.exists() and not stage.exists()


@pytest.mark.parametrize(
    "capability",
    [
        qualification.CAPABILITY,
        original.INTAKE_GENERATION,
        "reviewed-four-owner-correction-after-qualified-intake-v1",
    ],
)
def test_an_incomplete_or_foreign_producer_never_opens_a_source(publisher, tmp_path, capability):
    api = publisher.native()
    raw = api.encoded({"capability": capability, "producer": {"files": {}}})
    (tmp_path / "endpoint.json").write_bytes(raw)
    selection = {"path": "endpoint.json", "sha256": api.sha(raw)}
    for generation in (True, False):
        with pytest.raises(ValueError, match="completed qualified correction"):
            publisher._successor(tmp_path, selection, api.Inputs(tmp_path), generation=generation)


def test_archival_selection_reaches_original_receipt_and_beforeimage_checks(publisher, tmp_path):
    from mediaingredientmech.curate import qualified_correction

    capture, correction = qualified_correction.implementation()
    api = publisher.native()
    producer = capture.receipt(api.Inputs(ROOT))

    def save(name, value):
        raw = api.encoded(value)
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
        return {"path": name, "sha256": api.sha(raw)}

    selection = save(
        "endpoint.json",
        {
            "schema_version": 1,
            "capability": correction.CAPABILITY,
            "root": str(tmp_path),
            "stage": "correction",
            "manifest": save("correction/manifest.json", {"producer": producer}),
            "receipt": save("correction-application.json", {"state": "PREPARED"}),
            "producer": producer,
        },
    )
    receipt = {
        "capability": publisher.CAPABILITY,
        "state": "PREPARED",
        "recovery_required": False,
        "scientific_approval_added": False,
    }
    for message in ("not a completed native publication", "incomplete native publication archives"):
        pub_ref = save("publication.json", receipt)
        frozen = publisher.FrozenFile.capture(tmp_path / pub_ref["path"])
        with pytest.raises(ValueError, match=message):
            publisher._successor(
                tmp_path,
                selection,
                api.Inputs(tmp_path),
                before={},
                publication_receipt=frozen,
            )
        receipt.update(state="COMPLETE", beforeimages={})


def native_sequence(tmp_path):
    api = original.native()
    current = {}
    protected = {}
    old = {}
    before_raw = {}
    prior_ops = []
    entries = []
    for i in range(7):
        name = f"protected/{i}.yaml"
        mid = f"MIM:{i + 1:07d}"
        token = f"CAS:test-{i}"
        content = api.encoded({"mim_id": mid})
        current[name] = SimpleNamespace(content=content)
        protected[name] = api.sha(content)
        old[name] = api.sha(content)
        retired = i < 2
        if retired:
            before_raw[mid] = api.encoded({"mim_id": mid, "legacy_identifiers": [token]})
            old[name] = api.sha(before_raw[mid])
            prior_ops.append(
                {
                    "mim_id": mid,
                    "before": {"path": name, "sha256": old[name]},
                    "after_path": name,
                    "proposal": {"sha256": api.sha(content)},
                    "rejected_identifiers": [token],
                }
            )
        entries.append(
            {
                "action": "RETIRE_INVALID_CAS" if retired else "RETAIN_INVALID_CAS_WITHHOLD",
                "row": {"object_id": token},
                "owner": {"mim_id": mid, "path": name, "sha256": api.sha(content)},
            }
        )
    changes = []
    for mid in qualification.OWNERS:
        name = mid + ".yaml"
        content = api.encoded({"mim_id": mid})
        current[name] = SimpleNamespace(content=content)
        changes.append(
            {
                "mim_id": mid,
                "before": {"path": name, "sha256": api.sha(content)},
                "after_path": name,
                "proposal": {"sha256": api.sha(mid.encode())},
            }
        )
    roots = [tmp_path / name for name in ("older", "intake", "four")]
    for root in roots:
        root.mkdir()
    older = SimpleNamespace(root=roots[0])
    ancestry = SimpleNamespace(endpoint=older)
    before = api.hashes(current)
    after = {**before, **{op["after_path"]: op["proposal"]["sha256"] for op in changes}}
    intake = SimpleNamespace(
        predecessor=ancestry,
        prior_owners=protected.copy(),
        owners=before.copy(),
        lineage={"protected_cas_owner_sha256": protected.copy()},
    )
    previous = SimpleNamespace(
        root=roots[1],
        reference={"kind": op.QUALIFICATION},
        item=SimpleNamespace(before=ancestry, expanded=intake),
        owners=current,
        native=curation_successor,
        bind_operations=lambda operations: qualification.require(
            [x["mim_id"] for x in operations] == list(qualification.OWNERS), "owners differ"
        ),
    )
    endpoint = SimpleNamespace(
        root=roots[2],
        loaded=SimpleNamespace(
            predecessor=previous,
            request={"operations": changes},
            owners=current,
            after_inventory=after.copy(),
        ),
        manifest={"before_inventory": before.copy(), "after_inventory": after.copy()},
    )
    step = {
        "root": str(older.root),
        "operations": prior_ops,
        "before": old,
        "after": protected.copy(),
        "selected_before": before_raw,
    }
    ref = {"path": "current.json", "sha256": "e" * 64}
    return endpoint, step, {"entries": entries, "source_correction": ref}


def test_ordered_claims_join_old_real_withdrawals_to_current_source(tmp_path):
    endpoint, step, claims = native_sequence(tmp_path)
    actual = op.correction_steps(original, endpoint, lambda old: [step])
    assert [x["root"] for x in actual] == [str(tmp_path / p) for p in ("older", "intake", "four")]
    assert actual[1]["operations"] == []
    assert len(actual[-1]["selected_before"]) == 4
    pub = SimpleNamespace(
        require=original.require,
        _cas_source_claims=original._cas_source_claims,
        _cas_correction_steps=lambda selected: actual,
        _cas_source_withdrawals=original._cas_source_withdrawals,
    )
    manifest = {"cas_dispositions": {"content": claims}}
    op.check_claims(pub, manifest, endpoint, claims["source_correction"])
    for invalid in (
        {},
        {"cas_dispositions": {"content": {**claims, "entries": claims["entries"][:-1]}}},
    ):
        with pytest.raises(ValueError, match="seven"):
            op.check_claims(pub, invalid, endpoint, claims["source_correction"])
    with pytest.raises(ValueError, match="genuinely selected"):
        op.check_claims(pub, manifest, endpoint, {"path": "ancestor", "sha256": "f" * 64})
    step["operations"][0]["rejected_identifiers"] = []
    with pytest.raises(ValueError, match="reviewed corrective"):
        op.check_claims(pub, manifest, endpoint, claims["source_correction"])


@pytest.mark.parametrize("defect", ["prior", "intake", "protected", "extra", "cycle", "kind"])
def test_broken_or_substituted_source_sequence_fails(tmp_path, defect):
    endpoint, step, _ = native_sequence(tmp_path)
    predecessor = endpoint.loaded.predecessor
    if defect == "prior":
        step["after"]["unrelated.yaml"] = "f" * 64
    elif defect == "intake":
        predecessor.item.expanded.owners.pop("protected/1.yaml")
    elif defect == "protected":
        predecessor.item.expanded.lineage["protected_cas_owner_sha256"].pop("protected/1.yaml")
    elif defect == "extra":
        for after in (endpoint.manifest["after_inventory"], endpoint.loaded.after_inventory):
            after["protected/1.yaml"] = "1" * 64
    elif defect == "cycle":
        endpoint.root = predecessor.root
    else:
        predecessor.reference["kind"] = "successor"
    with pytest.raises(ValueError, match="continuity|protected|overlap|predecessor"):
        op.correction_steps(original, endpoint, lambda old: [step])


@pytest.mark.parametrize("retained", [True, False])
def test_real_levorin_hold_remains_in_selection(retained):
    pins = json.loads((ROOT / qualification.PROOF).read_bytes())["owners"]
    raw = (ROOT / original.CANONICAL).read_text()
    records = csv.DictReader((s for s in io.StringIO(raw) if not s.startswith("#")), delimiter="\t")
    item = next(row for n, row in enumerate(records, 1) if n == 1704)
    obligations = {mid: x["current_canonical_rows"] for mid, x in pins.items()}
    draft = {
        "rows": [
            {
                "before_rows": [{"position": 1704, "row": item}],
                "candidate_position": 1 if retained else None,
                "candidate_row": item if retained else None,
                "proposed_row": item if retained else None,
            }
        ]
    }
    operations = [{"mim_id": "MIM:0001521", "rejected_identifiers": ["mesh:D002174"]}]
    selected = op.bind_holds(original, copy.deepcopy(draft), obligations, operations)
    entry = selected["rows"][0]
    assert entry["mandatory_disposition"] == (
        "INSTALL_WITHHOLD" if retained else "REMOVE_WITH_HISTORY"
    )
    assert entry["qualified_source_obligation"]["object_id"] == "mesh:D002174"
    draft["rows"][0]["before_rows"][0]["row"]["object_id"] = "mesh:other"
    with pytest.raises(ValueError, match="obligation differs"):
        op.bind_holds(original, draft, obligations, operations)


@pytest.mark.parametrize(
    "owner,predicate,object_id,aliases,surfaces",
    [
        ("MIM:0001521", "skos:exactMatch", "MESH:D002174", "", ["object_id"]),
        (
            "MIM:0001521",
            "skos:exactMatch",
            "MESH:D002174",
            "other|mesh:D002174",
            ["object_id", "other"],
        ),
        ("MIM:0001521", "skos:broadMatch", "other", "MeSH:D002174", ["other"]),
        ("MIM:0001521", "skos:broadMatch", "MESH:D002174", "", []),
        ("MIM:0001521", "skos:exactMatch", "other", "unrelated", []),
        ("MIM:0003275", "skos:exactMatch", "MESH:D002174", "mesh:D002174", []),
    ],
)
def test_only_resolving_surfaces_of_the_reviewed_owner_are_held(
    owner, predicate, object_id, aliases, surfaces
):
    candidate = {
        "subject_id": owner,
        "predicate_id": predicate,
        "object_id": object_id,
        "comment": "Earlier rejected identifier mesh:D002174",
        "other": aliases,
    }
    entry = {"candidate_row": candidate, "proposed_row": candidate, "before_rows": []}
    operations = [{"mim_id": "MIM:0001521", "rejected_identifiers": ["mesh:D002174"]}]
    op.bind_holds(original, {"rows": [entry]}, {}, operations)
    if surfaces:
        assert entry["mandatory_disposition"] == "INSTALL_WITHHOLD"
        assert entry["rejected_source_identifiers"] == {"mesh:D002174": surfaces}
    else:
        assert "mandatory_disposition" not in entry
