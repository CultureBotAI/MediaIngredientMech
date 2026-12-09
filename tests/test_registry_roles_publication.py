"""Explicit-role refusal and publication-boundary tests (#1972).

Synthetic scientific fixtures test contracts only. Real immutable scientific
pairs are exercised by scripts/adhoc/replay_registry_roles_1972.py.
"""

import copy
import json
import types
from types import SimpleNamespace

import pytest
import yaml

from mediaingredientmech import primary_mapping_methods as primary
from mediaingredientmech.curate import (
    registry_publication,
    registry_roles,
    registry_roles_publication,
)
from scripts import record_review as native
from tests.test_registry_sssom_publication import (
    ROOT,
    encoded,
)
from tests.test_registry_sssom_publication import (
    packet as sibling_packet,  # noqa: F401 -- reused synthetic fixture
)
from tests.test_registry_sssom_publication import (
    test_native_archival_handoff_reaches_original_beforeimage_checks as archive_check,
)
from tests.test_registry_sssom_publication import (
    test_native_captures_and_installation_verification_preserved as capture_check,
)
from tests.test_stable_id_adoption import commit, initialize


@pytest.fixture(params=[registry_roles.SIBLING, registry_roles.PRIMARY])
def role_packet(request):
    index, inputs, selection = copy.deepcopy(request.getfixturevalue("sibling_packet"))
    item = index["entries"][0]
    index["schema_version"] = 2
    item["registry_role"] = request.param
    inputs[primary.SCHEMA] = (ROOT / primary.SCHEMA).read_bytes()
    if request.param == registry_roles.PRIMARY:
        owner_ref, proposal_ref = item["owner"], item["proposal"]
        owner = yaml.safe_load(inputs[owner_ref["path"]])
        owner["ontology_mapping"]["ontology_id"] = owner["identifier"]
        inputs[owner_ref["path"]] = yaml.safe_dump(owner).encode()
        owner_ref["sha256"] = primary._digest(inputs[owner_ref["path"]])
        proposal = json.loads(inputs[proposal_ref["path"]])
        proposal["owner_sha256"] = owner_ref["sha256"]
        inputs[proposal_ref["path"]] = encoded(proposal)
        proposal_ref["sha256"] = primary._digest(inputs[proposal_ref["path"]])
        selection["rows"][0]["owner_sha256"] = owner_ref["sha256"]
        item["input_sha256"] = primary._row_digest(selection["rows"][0])
        for role in ("primary", "skeptic"):
            ref = item[role]
            doc = native.load_document(inputs[ref["path"]])
            for source in doc["source"]["inputs"]:
                source["sha256"] = primary._digest(inputs[source["path"]])
            inputs[ref["path"]] = yaml.safe_dump(doc, sort_keys=False).encode()
            inputs[primary._markdown(ref)] = native.render_markdown(doc).encode()
            ref["sha256"] = primary._digest(inputs[ref["path"]])
            ref["markdown_sha256"] = primary._digest(inputs[primary._markdown(ref)])
    return index, inputs, selection


def admit(packet):
    index, inputs, selection = packet
    return registry_roles.apply(
        encoded(index),
        selection,
        read=lambda path, expected: inputs[path],
        parse_review_bundle=native.parse_review_bundle,
        schema=ROOT / primary.SCHEMA,
        source_provenance=lambda report: {"status": "working_tree_attestation"},
    )


def test_explicit_roles_preserve_parent_preimage_holds_and_inputs(role_packet):
    before = copy.deepcopy(role_packet)
    index, inputs, selection = role_packet
    revised, pins = admit(role_packet)
    assert role_packet == before
    entry = revised["rows"][0]
    item = index["entries"][0]
    assert entry["proposed_row"] == json.loads(inputs[item["proposal"]["path"]])["proposed_row"]
    assert entry["registry_row_admission"]["prior_selection"] == selection["rows"][0]
    assert entry["registry_row_admission"]["registry_role"] == item["registry_role"]
    assert entry["registry_row_admission"]["role_index_entry_sha256"] == primary._row_digest(item)
    assert entry["disposition"] is None and entry["mandatory_disposition"] == "INSTALL_WITHHOLD"
    assert revised["rows"][1] == selection["rows"][1]
    assert pins["reports/fixture/extra.txt"] == primary._digest(inputs["reports/fixture/extra.txt"])


def test_wrong_or_missing_role_refused(role_packet):
    changed = copy.deepcopy(role_packet)
    item = changed[0]["entries"][0]
    item["registry_role"] = (
        registry_roles.PRIMARY
        if item["registry_role"] == registry_roles.SIBLING
        else registry_roles.SIBLING
    )
    with pytest.raises(ValueError, match="role contradicts the frozen owner"):
        admit(changed)
    del item["registry_role"]
    with pytest.raises(ValueError, match="explicit supported registry role"):
        admit(changed)


@pytest.mark.parametrize(
    "name",
    [
        "reports/fixture/declaration.tsv",
        "reports/fixture/import.yaml",
        "reports/fixture/extra.txt",
        "data/ingredients/mapped/Fixture.yaml",
    ],
)
def test_altered_authority_owner_or_scientific_input_refused(role_packet, name):
    changed = copy.deepcopy(role_packet)
    changed[1][name] += b"altered"
    with pytest.raises(ValueError, match="missing or changed input"):
        admit(changed)


@pytest.mark.parametrize(
    "field",
    ["owner_sha256", "candidate_position", "before_rows", "proposed_row", "mandatory_disposition"],
)
def test_complete_selection_preimage_cannot_change(role_packet, field):
    changed = copy.deepcopy(role_packet)
    changed[2]["rows"][0][field] = None
    with pytest.raises(ValueError, match="complete native selection preimage"):
        admit(changed)


def test_missing_skeptic_and_duplicate_selection_refused(role_packet):
    changed = copy.deepcopy(role_packet)
    del changed[0]["entries"][0]["skeptic"]
    with pytest.raises(ValueError, match="invalid registry entry"):
        admit(changed)
    changed = copy.deepcopy(role_packet)
    changed[2]["rows"].append(copy.deepcopy(changed[2]["rows"][1]))
    with pytest.raises(ValueError, match="duplicate native selection entry"):
        admit(changed)


def test_rehashed_proposal_cannot_replace_reviewed_source(role_packet):
    changed = copy.deepcopy(role_packet)
    ref = changed[0]["entries"][0]["proposal"]
    proposal = json.loads(changed[1][ref["path"]])
    proposal["proposed_row"]["source"] += "|unreviewed-source"
    proposal["proposed_row_sha256"] = primary._row_digest(proposal["proposed_row"])
    changed[1][ref["path"]] = encoded(proposal)
    ref["sha256"] = primary._digest(changed[1][ref["path"]])
    with pytest.raises(
        ValueError,
        match="missing or changed input|conflicting captured input|reviewed source must name exactly",
    ):
        admit(changed)


@pytest.fixture(scope="module")
def publisher():
    return registry_roles_publication.implementation()[1]


def test_existing_operator_bytes_and_native_transaction_preserved(publisher):
    capture_check(publisher)
    sibling = registry_publication.implementation()[1]
    assert all(
        publisher._CAPTURE.files[path][0] == raw
        for path, (raw, _) in sibling._CAPTURE.files.items()
    )
    assert publisher._CAPTURE is not sibling._CAPTURE


def test_full_source_required_before_admission(publisher, tmp_path):
    with pytest.raises(ValueError, match="completed qualified correction required"):
        publisher._selection(SimpleNamespace(successor=None))
    with pytest.raises(ValueError, match="both digests"):
        publisher.generate(tmp_path, tmp_path, tmp_path, None, None, "stage")
    assert not (tmp_path / "stage").exists()


def test_native_archival_beforeimage_guards_preserved(publisher, tmp_path):
    archive_check(publisher, tmp_path)


def test_portable_role_producer_reopens_exact_captured_bytes(publisher, tmp_path):
    root = tmp_path / "relocated-roles"
    initialize(root)
    for relative, (raw, _) in publisher._CAPTURE.files.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    commit(root)
    path = root / "src/mediaingredientmech/curate/registry_roles_producer.py"
    raw = path.read_bytes()
    loader = types.ModuleType("_relocated_roles_test")
    loader.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), loader.__dict__)
    relocated, _ = loader.load(root, raw)
    receipt = publisher._CAPTURE.receipt(publisher.native().Inputs(ROOT))
    assert relocated.validate_receipt(receipt, publisher.native().Inputs(ROOT)) == receipt
    assert {p: v[0] for p, v in relocated.files.items()} == {
        p: v[0] for p, v in publisher._CAPTURE.files.items()
    }
    relocated.verify()
