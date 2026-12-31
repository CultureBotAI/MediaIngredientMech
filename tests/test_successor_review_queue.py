"""#1999, 2026-12-31. Verify the review planner on synthetic rows, owners and ledgers."""

import csv
import hashlib
import io
import json

import pytest

from scripts.adhoc import trace_successor_review_queue as plan


def digest(data):
    return hashlib.sha256(data).hexdigest()


def as_tsv(rows, prefix=""):
    result = io.StringIO(newline="")
    result.write(prefix)
    writer = csv.DictWriter(result, list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return result.getvalue().encode()


def table(rows):
    return as_tsv(rows, "# mapping_set_id: example\n# predicate_semantics: skos\n")


def encoded(value):
    return json.dumps(value).encode()


@pytest.fixture
def packet():
    sid = plan.PILOT
    key = "kgmicrobe.ingredient:test"
    path = "data/ingredients/mapped/example.yaml"
    row = {
        "subject_id": sid,
        "predicate_id": "skos:exactMatch",
        "object_id": key,
        "subject_label": "Example",
        "object_label": "Example",
        "other": "",
        "source": "A",
        "comment": "",
    }
    owner = {"mim_id": sid, "legacy_identifiers": [key]}
    excluded = {"mim_id": "MIM:0000002", "legacy_identifiers": [key]}
    graph = {
        "mim_nodes.tsv": b"id\tnode_kind\tsource_record\trecord_json\n"
        + f"{sid}\tingredient\t{path}\t".encode()
        + encoded(owner)
        + b"\n",
        "excluded_records.tsv": b"source_record\trecord_json\nold.yaml\t"
        + encoded(excluded)
        + b"\n",
    }
    sha = plan.row_sha256(row)
    return {
        **graph,
        "manifest": encoded(
            {
                "inputs": {
                    "mappings/ingredient_mappings.sssom.tsv": plan.PINS["trial"],
                    path: "now",
                },
                "members": {k: {"sha256": digest(v)} for k, v in graph.items()},
            }
        ),
        "review": encoded(
            {
                "source_sha256": plan.PINS["previous"],
                "decisions": [
                    {
                        "source_position": 1,
                        "row_sha256": sha,
                        "owner_record": path,
                        "disposition": "WITHHOLD",
                    }
                ],
                "record_inputs": {path: "before"},
            }
        ),
        "assessed": encoded(
            {
                "rows": [
                    {
                        "entry_id": "row-1",
                        "owner": path,
                        "owner_sha256": "before",
                        "disposition": "INSTALL_SUPPORTED",
                        "proposed_row": row,
                    }
                ]
            }
        ),
        "applied": table([row]),
        "previous": table([row]),
        "trial": table([row]),
        "scope": as_tsv(
            [
                {
                    "permanent_id": sid,
                    "predicate": row["predicate_id"],
                    "target": key,
                    "status": "UNDECIDED",
                    "old_position": 1,
                    "trial_position": 1,
                    "owner": path,
                    "owner_sha256": "before",
                    "previous_disposition": "WITHHOLD",
                    "prior_row_sha256": sha,
                    "trial_row_sha256": sha,
                    "default_retention_row_sha256": sha,
                    "obligation": "INSTALL_WITHHOLD",
                    "draft_consumer_constraint": "",
                    "requires_trial_exact_positions": "",
                }
            ]
        ),
    }


@pytest.mark.parametrize("pilot", [False, True])
def test_matching_row_does_not_inherit_approval_or_ignore_excluded_owner(packet, pilot):
    (row,) = list(plan.trace(packet, pilot=pilot))
    assert row["reason"] == "owner_only"
    assert row["registration_changed_owner"] and row["historical_payload_match"]
    assert not row["historical_owner_match"]
    assert row["legacy_lookup"] == "ambiguous"
    assert row["legacy_owners"] == "MIM:0000002|" + plan.PILOT
    assert row["historical_disposition"] == "INSTALL_SUPPORTED"
    assert row["historical_scope"] == "canonical_installation_only"
    assert row["prior_disposition"] == "WITHHOLD"
    assert row["prior_scope"] == "december_release_draft"
    assert row["obligation"] == "INSTALL_WITHHOLD"
    assert row["status"] == "UNDECIDED"


def test_earlier_hold_carries_installation_scope_even_when_owner_changes(packet):
    history = json.loads(packet["assessed"])
    history["rows"][0]["disposition"] = "INSTALL_WITHHOLD"
    packet["assessed"] = encoded(history)
    (item,) = list(plan.trace(packet, pilot=False))
    assert item["historical_disposition"] == "INSTALL_WITHHOLD"
    assert item["historical_scope"] == "canonical_installation_only"
    assert item["status"] == "UNDECIDED"


@pytest.mark.parametrize("member", ["excluded_records.tsv", "mim_nodes.tsv"])
def test_changed_member(packet, member):
    packet[member] += b"\n"
    with pytest.raises(ValueError, match="Changed"):
        list(plan.trace(packet, pilot=False))


@pytest.mark.parametrize("name", list(plan.PINS))
def test_input_pins_precede_parsing(name, tmp_path):
    p = tmp_path / name
    p.write_bytes(b"changed")
    with pytest.raises(ValueError, match="Changed " + name):
        plan.pinned(p, name)


@pytest.mark.parametrize(
    "field,value",
    [
        ("status", "SUPPORTED"),
        ("trial_position", "2"),
        ("owner", "different.yaml"),
        ("prior_row_sha256", "stale"),
        ("previous_disposition", "SUPPORTED"),
        ("default_retention_row_sha256", "changed"),
    ],
)
def test_reject_stale_scope(packet, field, value):
    (item,) = list(csv.DictReader(io.StringIO(packet["scope"].decode()), delimiter="\t"))
    item[field] = value
    packet["scope"] = as_tsv([item])
    with pytest.raises(ValueError):
        list(plan.trace(packet, pilot=False))


def test_duplicate_or_empty_scope(packet):
    header, item = packet["scope"].splitlines(keepends=True)
    for content in (header, header + item + item):
        with pytest.raises(ValueError):
            list(plan.trace({**packet, "scope": content}, pilot=False))


def test_removed_history_has_no_installed_decision(packet):
    original = json.loads(packet["assessed"])["rows"][0]
    old = original["proposed_row"]
    removed = {
        "disposition": "REMOVE_WITH_HISTORY",
        "proposed_row": None,
        "before_rows": [{"row": old}],
    }
    history, withdrawals = plan.historical_index({"rows": [removed]}, [])
    assert not history
    assert withdrawals[plan.key(old)] == removed
    with pytest.raises(ValueError, match="Conflicting removal"):
        plan.historical_index({"rows": [removed]}, [old])


def test_changed_applied_payload(packet):
    history = json.loads(packet["assessed"])
    old = history["rows"][0]["proposed_row"]
    with pytest.raises(ValueError, match="Applied row mismatch"):
        plan.historical_index(history, [{**old, "comment": "changed"}])


def test_preserve_sources_and_comments_without_reviving_validation():
    prior = {"source": "A|B|A", "comment": "prior", "validation_method": "old"}
    proposed = plan.proposed({"source": "B|C", "comment": "new", "validation_method": ""}, prior)
    assert proposed == {"source": "A|B|C", "comment": "prior new", "validation_method": ""}
    assert plan.reason(prior, proposed, False) == "payload_and_owner_changed"
    assert plan.reason(prior, proposed, True) == "payload_changed"
    assert plan.reason(prior, {}, True) == "withdrawal"
    assert plan.reason({}, proposed, False) == "new_to_previous"


@pytest.mark.parametrize(
    ("owners", "expected"),
    [
        (set(), "missing"),
        ({plan.PILOT}, "unique_same"),
        ({"MIM:0000001"}, "conflict"),
        ({plan.PILOT, "MIM:0000001"}, "ambiguous"),
    ],
)
def test_literal_alias_ownership(owners, expected):
    assert plan.alias_status(plan.PILOT, owners) == expected


def test_attachment_depends_on_predicate_as_well_as_owner_and_target(packet):
    row = json.loads(packet["assessed"])["rows"][0]["proposed_row"]
    other = {**row, "predicate_id": "skos:broadMatch"}
    assert len(plan.index([row, other])) == 2
    with pytest.raises(ValueError, match="Duplicate assertion"):
        plan.index([row, {**row, "comment": "different"}])
