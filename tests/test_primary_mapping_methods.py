"""Coverage for scientific evidence, row scope and replay of MIM #1856."""

import hashlib
import json
from pathlib import Path

import pytest
import yaml

from mediaingredientmech import primary_mapping_methods as methods
from mediaingredientmech.review_claims import payload_sha256
from scripts import record_review as native

ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "mappings/reviewed_primary_mapping_methods.json").read_bytes()


@pytest.fixture
def captured():
    return {name: (ROOT / name).read_bytes() for name in methods.required_inputs(INDEX)}


def load(index, inputs):
    return methods.load_reviewed(index, inputs, parse_review_bundle=native.parse_review_bundle)


def test_reviewed_salt_changes_only_two_fields(captured):
    entry = load(INDEX, captured)["MIM:0002144"]
    generated = dict(
        entry.reviewed_row, confidence="0.99", mapping_justification="semapv:ManualMappingCuration"
    )
    assert payload_sha256(generated) == entry.generated_sha256
    revised = methods.apply_reviewed(entry, generated, entry.owner_path)
    assert revised == entry.reviewed_row
    assert revised is not generated
    assert {k for k in generated if generated[k] != revised[k]} == {
        "confidence",
        "mapping_justification",
    }
    assert (
        payload_sha256(revised)
        == "196848688d7a16bcf53dbfccbf45d39e55769891639f1628a2908096ad136a84"
    )
    with pytest.raises(ValueError, match="another owner"):
        methods.apply_reviewed(entry, generated, "data/ingredients/mapped/Putrescine.yaml")
    changed = dict(generated, other="Putrescine")
    with pytest.raises(ValueError, match="primary row differs"):
        methods.apply_reviewed(entry, changed, entry.owner_path)
    with pytest.raises(ValueError, match="another field"):
        methods.apply_reviewed(
            entry._replace(generated_sha256=payload_sha256(changed)), changed, entry.owner_path
        )


@pytest.mark.parametrize("role", ["owner", "proposal", "primary", "skeptic"])
def test_stale_scientific_artifact_refused(captured, role):
    path = json.loads(INDEX)["entries"][0][role]["path"]
    captured[path] += b"\n"
    with pytest.raises(ValueError, match="missing or changed input"):
        load(INDEX, captured)


@pytest.mark.parametrize("mutation", ["wrong_target", "same_reviewer", "changed_owner"])
def test_rehashed_native_review_cannot_change_scope(captured, mutation):
    index = json.loads(INDEX)
    item = index["entries"][0]
    skeptic = item["skeptic"]
    path = skeptic["path"]
    doc = native.load_document(captured[path])
    if mutation == "wrong_target":
        doc["targets"][0]["semantic_digest"]["sha256"] = "0" * 64
    elif mutation == "same_reviewer":
        primary = native.load_document(captured[item["primary"]["path"]])
        doc["reviewer"]["identity"] = primary["reviewer"]["identity"]
    else:
        (owner,) = (ref for ref in doc["source"]["inputs"] if ref["path"] == item["owner"]["path"])
        owner["sha256"] = "1" * 64
    # Both files remain a valid, signed-to-this-test native pair.
    captured[path] = yaml.safe_dump(doc, sort_keys=False, allow_unicode=True).encode()
    md = str(Path(path).with_name("review.md"))
    captured[md] = native.render_markdown(doc, ROOT / methods.SCHEMA).encode()
    skeptic["sha256"] = hashlib.sha256(captured[path]).hexdigest()
    skeptic["markdown_sha256"] = hashlib.sha256(captured[md]).hexdigest()
    with pytest.raises(ValueError, match="full-row target|same reviewer|different input bytes"):
        load(json.dumps(index).encode(), captured)


def test_empty_and_unsafe_inputs():
    empty = b'{"schema_version":1,"entries":[]}'
    assert methods.required_inputs(empty) == set()
    assert load(empty, {}) == {}
    data = json.loads(INDEX)
    data["entries"][0]["proposal"]["path"] = "reports/../outside.json"
    with pytest.raises(ValueError, match="unsafe proposal path"):
        methods.required_inputs(json.dumps(data).encode())


def test_index_cannot_select_another_generated_preimage(captured):
    index = json.loads(INDEX)
    index["entries"][0]["generated_row_sha256"] = "1" * 64
    with pytest.raises(ValueError, match="preimage differs from the reviewed proposal"):
        load(json.dumps(index).encode(), captured)


def test_generator_cannot_modify_approved_scientific_row(captured):
    entry = load(INDEX, captured)["MIM:0002144"]
    generated = dict(
        entry.reviewed_row, confidence="0.99", mapping_justification="semapv:ManualMappingCuration"
    )
    exposed = entry.reviewed_row
    exposed["confidence"] = "0.25"
    revised = methods.apply_reviewed(entry, generated, entry.owner_path)
    revised["other"] = "Putrescine"
    assert entry.reviewed_row["confidence"] == ""
    assert (
        payload_sha256(entry.reviewed_row)
        == "196848688d7a16bcf53dbfccbf45d39e55769891639f1628a2908096ad136a84"
    )


def test_v2_preserves_the_original_method_proposal_and_reviews(captured):
    index = json.loads(INDEX)
    index["schema_version"] = 2
    index["entries"][0]["correction_scope"] = methods.METHOD_SCOPE
    assert load(json.dumps(index).encode(), captured) == load(INDEX, captured)
    index["entries"][0]["correction_scope"] = methods.COMMENT_SCOPE
    with pytest.raises(ValueError, match="proposal correction scope differs"):
        load(json.dumps(index).encode(), captured)


@pytest.mark.parametrize("version,scope", [(1, "chemical_scope_comment"), (2, None), (2, "any")])
def test_scope_is_strictly_versioned(version, scope):
    index = json.loads(INDEX)
    index["schema_version"] = version
    if scope is not None:
        index["entries"][0]["correction_scope"] = scope
    with pytest.raises(ValueError, match="incomplete index entry|unknown correction scope"):
        methods.required_inputs(json.dumps(index).encode())


def test_comment_scope_applies_only_to_the_exact_empty_comment():
    source = dict.fromkeys(methods.FIELDS, "")
    source.update(subject_id="MIM:0012345", object_id="CHEBI:1", other="old alias")
    reviewed = methods.propose_chemical_comment(source, "Reviewed representation.")
    entry = methods.ReviewedPrimary(
        "data/ingredients/mapped/Example.yaml",
        payload_sha256(source),
        tuple(reviewed.items()),
        methods.COMMENT_SCOPE,
    )
    assert methods.apply_reviewed(entry, source, entry.owner_path) == reviewed
    for field in set(source) - {"comment"}:
        changed = dict(reviewed, **{field: "other"})
        with pytest.raises(ValueError, match="change another field"):
            methods.apply_reviewed(
                entry._replace(reviewed_items=tuple(changed.items())), source, entry.owner_path
            )
    with pytest.raises(ValueError, match="primary row differs"):
        methods.apply_reviewed(entry, dict(source, confidence="0.9"), entry.owner_path)
    with pytest.raises(ValueError, match="change another field"):
        methods.apply_reviewed(
            entry._replace(correction_scope=methods.METHOD_SCOPE), source, entry.owner_path
        )
    for comment in ("", "  ", "another\tfield", "second\nrow"):
        with pytest.raises(ValueError, match="empty original"):
            methods.propose_chemical_comment(source, comment)
    with pytest.raises(ValueError, match="empty original"):
        methods.propose_chemical_comment(reviewed, "A replacement.")


PROPOSALS = ROOT / "reports/successor_sssom_20261208/chemical-comment-proposals"


def test_mixed_historical_roster_authenticates_each_native_review_pair(captured):
    index = (PROPOSALS / "reviewed-historical-index-v3.json").read_bytes()
    inputs = {name: (ROOT / name).read_bytes() for name in methods.required_inputs(index)}
    selected = load(index, inputs)
    assert selected.keys() == {"MIM:0002144", "MIM:0002202"}
    assert selected["MIM:0002144"] == load(INDEX, captured)["MIM:0002144"]
    entry = selected["MIM:0002202"]
    original = json.loads((PROPOSALS / "rifamycin.json").read_bytes())["historical_generated_row"]
    proposal = json.loads((PROPOSALS / "rifamycin-no-confidence.json").read_bytes())
    assert methods.apply_reviewed(entry, original, entry.owner_path) == proposal["proposed_row"]


def test_rifamycin_unscored_comment_replays_only_the_signed_changes():
    source = json.loads((PROPOSALS / "rifamycin.json").read_bytes())["historical_generated_row"]
    proposal = json.loads((PROPOSALS / "rifamycin-no-confidence.json").read_bytes())
    reviewed = proposal["proposed_row"]
    entry = methods.ReviewedPrimary(
        proposal["owner_path"],
        proposal["historical_replacement_sha256"],
        tuple(reviewed.items()),
        methods.UNSCORED_COMMENT_SCOPE,
    )
    assert methods.apply_reviewed(entry, source, entry.owner_path) == reviewed
    assert sorted(key for key in source if source[key] != reviewed[key]) == [
        "comment",
        "confidence",
    ]
    for field in set(reviewed) - {"comment"}:
        changed = dict(reviewed, **{field: "0.5"})
        with pytest.raises(ValueError, match="change another field"):
            methods.apply_reviewed(
                entry._replace(reviewed_items=tuple(changed.items())), source, entry.owner_path
            )
    for score in ("", "NaN", "Infinity", "-0.1", "1.01", "missing"):
        altered = dict(source, confidence=score)
        with pytest.raises(ValueError, match="confidence"):
            methods.apply_reviewed(
                entry._replace(generated_sha256=payload_sha256(altered)), altered, entry.owner_path
            )
    for older_scope in (methods.COMMENT_SCOPE, methods.METHOD_SCOPE):
        with pytest.raises(ValueError, match="change another field"):
            methods.apply_reviewed(
                entry._replace(correction_scope=older_scope), source, entry.owner_path
            )


@pytest.mark.parametrize("version", [1, 2])
def test_unscored_comment_requires_v3(version):
    index = json.loads(INDEX)
    index["schema_version"] = version
    index["entries"][0]["correction_scope"] = methods.UNSCORED_COMMENT_SCOPE
    with pytest.raises(ValueError, match="incomplete index entry|unknown correction scope"):
        methods.required_inputs(json.dumps(index).encode())


def test_unscored_scope_requires_signed_field_list_and_consistent_declaration(captured):
    index = json.loads(INDEX)
    index["schema_version"] = 3
    item = index["entries"][0]
    item["correction_scope"] = methods.METHOD_SCOPE
    assert load(json.dumps(index).encode(), captured) == load(INDEX, captured)
    item["correction_scope"] = methods.UNSCORED_COMMENT_SCOPE
    ref = item["proposal"]
    proposal = json.loads(captured[ref["path"]])
    for edits in (
        None,
        ["confidence"],
        ["confidence", "comment"],
        ["comment", "confidence", "other"],
    ):
        proposal["prospective_edit_fields_from_generation"] = edits
        captured[ref["path"]] = json.dumps(proposal).encode()
        ref["sha256"] = hashlib.sha256(captured[ref["path"]]).hexdigest()
        with pytest.raises(ValueError, match="comment addition and confidence removal"):
            load(json.dumps(index).encode(), captured)
    proposal.update(
        correction_scope=methods.METHOD_SCOPE,
        prospective_edit_fields_from_generation=["comment", "confidence"],
    )
    captured[ref["path"]] = json.dumps(proposal).encode()
    ref["sha256"] = hashlib.sha256(captured[ref["path"]]).hexdigest()
    with pytest.raises(ValueError, match="proposal correction scope differs"):
        load(json.dumps(index).encode(), captured)
