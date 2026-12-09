"""Registry admission and preserved publisher boundaries (#1955).

The minimal review pair below is explicitly synthetic. The separately saved
Ardacin canary uses the genuine immutable scientific pairs and original bytes.
"""

import copy
import json
import types
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from mediaingredientmech import primary_mapping_methods as primary
from mediaingredientmech.curate import (
    qualified_publication,
    registry_publication,
)
from mediaingredientmech.curate import (
    registry_rows as rows,
)
from mediaingredientmech.curate import (
    stable_sssom_publication as historical,
)
from scripts import record_review as native
from tests.test_stable_id_adoption import commit, initialize

ROOT = Path(__file__).resolve().parents[1]


def encoded(value):
    return json.dumps(value, sort_keys=True).encode()


def ref(path, raw):
    return {"path": path, "sha256": primary._digest(raw)}


@pytest.fixture(scope="module")
def packet():
    owner_path = "data/ingredients/mapped/Fixture.yaml"
    proposal_path = "reports/fixture/proposal.json"
    owner = {
        "mim_id": "MIM:0000001",
        "mapping_status": "MAPPED",
        "identifier": "kgmicrobe.compound:fixture",
        "preferred_term": "Fixture",
        "ontology_mapping": {"ontology_id": "CHEBI:1"},
    }
    generated = dict.fromkeys(primary.FIELDS, "")
    generated.update(
        subject_id=owner["mim_id"],
        subject_label="Fixture",
        object_label="Fixture",
        object_id=owner["identifier"],
        predicate_id="skos:exactMatch",
        object_source="kgm:compound",
        mapping_justification="semapv:ManualMappingCuration",
        confidence="0.99",
        mapping_date="2026-01-01",
        source="historical-source",
        comment="Historical comment",
    )
    held = dict(generated, source="held-source", comment="Held comment")
    inputs = {
        owner_path: yaml.safe_dump(owner).encode(),
        "reports/fixture/declaration.tsv": b"chemical_name\tontology_id\tontology_name\nFixture\tkgmicrobe.compound:fixture\tFixture\n",
        "reports/fixture/import.yaml": yaml.safe_dump(owner).encode(),
        "reports/fixture/extra.txt": b"Required independent context",
    }
    durl = (
        "https://github.com/Knowledge-Graph-Hub/kg-microbe/blob/"
        + "a" * 40
        + "/kg_microbe/transform_utils/metatraits/mappings/special_chemical_mappings.tsv#L2"
    )
    iurl = "https://github.com/CultureBotAI/MediaIngredientMech/blob/" + "b" * 40 + "/" + owner_path
    proposed = dict(
        generated,
        source=durl + "|" + iurl,
        comment="Reviewed declaration and import",
        confidence="",
        mapping_justification="semapv:MappingReview",
        mapping_date="2026-12-09",
    )
    inputs[proposal_path] = encoded(
        {
            "owner_path": owner_path,
            "owner_sha256": primary._digest(inputs[owner_path]),
            "proposed_row": proposed,
            "proposed_row_sha256": rows.digest(proposed),
            "historical_replacement_sha256": rows.digest(generated),
            "historical_held_registry_sha256": rows.digest(held),
        }
    )
    selection = {
        "context": {},
        "rows": [
            {
                "entry_id": "row-000002",
                "candidate_position": 2,
                "owner": owner_path,
                "owner_sha256": primary._digest(inputs[owner_path]),
                "candidate_row": generated,
                "proposed_row": dict(generated, source="held-source|historical-source"),
                "before_rows": [{"position": 2, "row": held}],
                "disposition": None,
                "reason": None,
                "mandatory_disposition": "INSTALL_WITHHOLD",
            },
            {
                "entry_id": "removed-000001",
                "candidate_row": None,
                "proposed_row": None,
                "mandatory_disposition": "REMOVE_WITH_HISTORY",
                "before_rows": [{"position": 1, "row": dict(held, object_id="CHEBI:1")}],
            },
        ],
    }
    item = {
        "entry_id": "row-000002",
        "input_sha256": rows.digest(selection["rows"][0]),
        "subject_id": owner["mim_id"],
        "generated_row_sha256": rows.digest(generated),
        "historical_row_sha256": rows.digest(held),
        "owner": ref(owner_path, inputs[owner_path]),
        "proposal": ref(proposal_path, inputs[proposal_path]),
        "declaration": {
            **ref("reports/fixture/declaration.tsv", inputs["reports/fixture/declaration.tsv"]),
            "source_url": durl,
        },
        "import": {
            **ref("reports/fixture/import.yaml", inputs["reports/fixture/import.yaml"]),
            "source_url": iurl,
        },
    }
    source = [{**ref(p, raw), "role": "context"} for p, raw in inputs.items()]
    for role in ("primary", "skeptic"):
        review_id = "20261209T000000Z-synthetic-registry-" + role
        path = f"reviews/structured/{review_id}/review.yaml"
        doc = {
            "schema_version": "1.0.0",
            "review_id": review_id,
            "kind": "record",
            "repository": primary.REPOSITORY,
            "title": "Synthetic registry contract fixture",
            "started_at": "2026-12-09T00:00:00Z",
            "finished_at": "2026-12-09T00:00:00Z",
            "reviewer": {
                "identity": "Synthetic " + role,
                "kind": "agent",
                "model": "test fixture",
                "independence": "independent",
                "independence_basis": "Synthetic input for refusal tests only.",
            },
            "skill": "contract-test",
            "completion": "completed",
            "verdict": "pass",
            "scientific_review": True,
            "summary": "Synthetic row-scope fixture only.",
            "source": {"git_revision": "c" * 40, "state": "working_tree", "inputs": source},
            "targets": [
                {
                    "target_id": "row",
                    "kind": "snapshot_row",
                    "path": proposal_path,
                    "selector": "proposed_row",
                    "label": "Synthetic row",
                    "semantic_digest": {
                        "algorithm": "sha256",
                        "sha256": rows.digest(proposed),
                        "description": "Complete row",
                    },
                    "owner_paths": [
                        {
                            "repository": primary.REPOSITORY,
                            "path": owner_path,
                            "role": "Synthetic owner",
                        }
                    ],
                }
            ],
            "scope": {
                "description": "Synthetic row only",
                "selection": "Explicit synthetic row",
                "coverage": "full",
                "population_size": 1,
                "reviewed_target_ids": ["row"],
            },
            "checks": [
                {
                    "check_id": "fixture",
                    "name": "Synthetic contract",
                    "required": True,
                    "status": "passed",
                    "summary": "Fixture bytes",
                    "target_ids": ["row"],
                    "evidence_ids": ["fixture"],
                }
            ],
            "evidence": [
                {
                    "evidence_id": "fixture",
                    "reference": proposal_path,
                    "kind": "record_content",
                    "support": "supports",
                    "summary": "Synthetic proposal",
                    "accessed_at": "2026-12-09T00:00:00Z",
                }
            ],
            "assessments": [
                {
                    "assessment_id": area,
                    "area": area,
                    "topic": "Synthetic " + area,
                    "outcome": "supported",
                    "summary": "Contract fixture only",
                    "target_ids": ["row"],
                    "evidence_ids": ["fixture"],
                }
                for area in ("identity", "provenance")
            ],
            "findings": [],
            "actions": [],
            "limitations": ["Synthetic test; grants no real scientific approval."],
        }
        inputs[path] = yaml.safe_dump(doc, sort_keys=False).encode()
        md = str(Path(path).with_name("review.md"))
        inputs[md] = native.render_markdown(doc).encode()
        item[role] = {**ref(path, inputs[path]), "markdown_sha256": primary._digest(inputs[md])}
    return {"schema_version": 1, "entries": [item]}, inputs, selection


def admit(packet):
    index, inputs, selection = packet
    return rows.apply(
        encoded(index),
        selection,
        read=lambda path, expected: inputs[path],
        parse_review_bundle=native.parse_review_bundle,
        schema=ROOT / primary.SCHEMA,
        source_provenance=lambda report: {"status": "working_tree_attestation"},
    )


def test_complete_row_parent_tokens_and_mandatory_hold_preserved(packet):
    index, inputs, before = packet
    untouched = copy.deepcopy(packet)
    after, pins = admit(packet)
    assert packet == untouched
    entry = after["rows"][0]
    assert entry["registry_row_admission"]["prior_selection"] == before["rows"][0]
    assert entry["mandatory_disposition"] == "INSTALL_WITHHOLD"
    assert entry["disposition"] is None
    assert after["rows"][1] == before["rows"][1]
    assert (
        entry["proposed_row"]
        == json.loads(inputs[index["entries"][0]["proposal"]["path"]])["proposed_row"]
    )
    assert pins["reports/fixture/extra.txt"] == primary._digest(inputs["reports/fixture/extra.txt"])


@pytest.mark.parametrize(
    "field",
    ["owner_sha256", "candidate_position", "before_rows", "proposed_row", "mandatory_disposition"],
)
def test_changed_complete_entry_refused(packet, field):
    changed = copy.deepcopy(packet)
    changed[2]["rows"][0][field] = None
    with pytest.raises(ValueError, match="complete native selection preimage differs"):
        admit(changed)


@pytest.mark.parametrize(
    "name",
    ["reports/fixture/extra.txt", "reports/fixture/declaration.tsv", "reports/fixture/import.yaml"],
)
def test_changed_original_or_review_input_refused(packet, name):
    changed = copy.deepcopy(packet)
    changed[1][name] += b"changed"
    with pytest.raises(ValueError, match="missing or changed input"):
        admit(changed)


def test_missing_skeptic_and_changed_full_row_refused(packet):
    changed = copy.deepcopy(packet)
    del changed[0]["entries"][0]["skeptic"]
    with pytest.raises(ValueError, match="invalid registry entry"):
        admit(changed)
    changed = copy.deepcopy(packet)
    item = changed[0]["entries"][0]
    proposal = json.loads(changed[1][item["proposal"]["path"]])
    proposal["proposed_row"]["comment"] += " Altered after review"
    proposal["proposed_row_sha256"] = rows.digest(proposal["proposed_row"])
    changed[1][item["proposal"]["path"]] = encoded(proposal)
    item["proposal"]["sha256"] = primary._digest(encoded(proposal))
    with pytest.raises(ValueError, match="conflicting captured input digests"):
        admit(changed)


@pytest.mark.parametrize("mutation", ["same_reviewer", "wrong_target", "not_independent"])
def test_rehashed_review_cannot_change_identity_scope_or_independence(packet, mutation):
    changed = copy.deepcopy(packet)
    item = changed[0]["entries"][0]
    ref = item["skeptic"]
    doc = native.load_document(changed[1][ref["path"]])
    if mutation == "same_reviewer":
        doc["reviewer"]["identity"] = "Synthetic primary"
    elif mutation == "wrong_target":
        doc["targets"][0]["semantic_digest"]["sha256"] = "0" * 64
    else:
        doc["reviewer"]["independence"] = "self_review"
    changed[1][ref["path"]] = yaml.safe_dump(doc, sort_keys=False).encode()
    md = primary._markdown(ref)
    changed[1][md] = native.render_markdown(doc).encode()
    ref["sha256"] = primary._digest(changed[1][ref["path"]])
    ref["markdown_sha256"] = primary._digest(changed[1][md])
    with pytest.raises(ValueError, match="same reviewer|full-row target|not independent"):
        admit(changed)


@pytest.fixture(scope="module")
def publisher():
    return registry_publication.implementation()[1]


def test_native_captures_and_installation_verification_preserved(publisher):
    qualified = qualified_publication.implementation()[1]
    for old in (historical, qualified):
        assert old._CAPTURE is not publisher._CAPTURE
        assert all(publisher._CAPTURE.files[p][0] == v[0] for p, v in old._CAPTURE.files.items())
        for method in ("prepare", "apply", "verify_completed"):
            assert (
                getattr(publisher, method).__code__.co_code == getattr(old, method).__code__.co_code
            )
    assert publisher.CAPABILITY == historical.CAPABILITY == qualified.CAPABILITY
    assert "src/mediaingredientmech/curate/registry_rows.py" in publisher._CAPTURE.files
    publisher._CAPTURE.verify()


def test_native_source_is_required_before_any_admission(publisher):
    with pytest.raises(ValueError, match="completed qualified correction required"):
        publisher._selection(SimpleNamespace(successor=None))


def test_native_archival_handoff_reaches_original_beforeimage_checks(publisher, tmp_path):
    from tests.test_qualified_sssom_publication import (
        test_archival_selection_reaches_original_receipt_and_beforeimage_checks as check,
    )

    check(publisher, tmp_path)


def test_portable_capture_reopens_exact_code_without_original_producer_paths(publisher, tmp_path):
    """Portable producer validation only; no fabricated source/publication receipt."""
    root = tmp_path / "relocated-producer"
    initialize(root)
    for relative, (raw, _) in publisher._CAPTURE.files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    commit(root)
    path = root / "src/mediaingredientmech/curate/registry_publication_producer.py"
    raw = path.read_bytes()
    loader = types.ModuleType("_relocated_registry_test")
    loader.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), loader.__dict__)
    relocated, _ = loader.load(root, raw)
    receipt = publisher._CAPTURE.receipt(publisher.native().Inputs(ROOT))
    assert relocated.root != publisher._CAPTURE.root
    assert relocated.validate_receipt(receipt, publisher.native().Inputs(ROOT)) == receipt
    assert {p: v[0] for p, v in relocated.files.items()} == {
        p: v[0] for p, v in publisher._CAPTURE.files.items()
    }
    relocated.verify()


def test_publication_rejects_missing_full_generation_pairs(publisher, tmp_path):
    with pytest.raises(ValueError, match="both digests"):
        publisher.generate(tmp_path, tmp_path, tmp_path, None, None, "stage")
    assert not (tmp_path / "stage").exists()
