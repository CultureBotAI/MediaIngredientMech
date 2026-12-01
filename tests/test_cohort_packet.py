"""Synthetic unit contracts; no campaign source, provider or native producer runs."""

import json
import os
import subprocess
import types
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from mediaingredientmech import cohort_packet as p
from mediaingredientmech.ingredient_bundle_contract import canonical_json
from mediaingredientmech.review_claims import payload_sha256


def synthetic(action=""):
    before = {
        "identifier": "CHEBI:HYDRATE",
        "ontology_mapping": {"ontology_id": "CHEBI:HYDRATE"},
        "preferred_term": "a specific hydrate",
        "curation_history": [{"action": "source"}],
    }
    after = dict(before, mim_id="MIM:0000001")
    old, new = (yaml.safe_dump(x, sort_keys=False) for x in (before, after))
    before_ref = {
        "path": "/historical/owner.yaml",
        "sha256": p.content_sha256(old.encode()),
        "bytes": len(old.encode()),
    }
    after_ref = {
        "path": "/current/owner.yaml",
        "sha256": p.content_sha256(new.encode()),
        "bytes": len(new.encode()),
    }
    component = {
        "preferred_term": "a specific hydrate",
        "term": {"id": "CHEBI:HYDRATE"},
        "concentration": {"value": "1", "unit": "G_PER_L"},
        "evidence": [{"reference": "exact-captured-source"}],
    }
    recipe = {
        "id": "CultureMech:000001",
        "notes": "Complete unresolved stock note",
        "references": [{"reference": "source-url-only"}],
        "ingredients": [component],
    }
    loc = ""
    field = "ingredients"
    change = None
    if action:
        change = {
            "action": action,
            "ingredient": component,
            "source_text": "Exact source text",
            "stage": "stock preparation",
            "evidence": [{"supports": "SUPPORT"}],
        }
        recipe["variants"] = [{"ingredient_changes": [change], "notes": "Full variant note"}]
        loc = "/variants/0/ingredient_changes/0/ingredient"
        field = "variants/0/ingredient_changes"
    cid = "case-1"
    row = {
        "recipe_id": recipe["id"],
        "source_path": "bacterial/example.yaml",
        "ingredient_json": json.dumps(component),
        "change_json": json.dumps(change) if action else "",
        "source_text": "Exact source text" if action else "",
        "descriptor_path": loc,
    }
    native_hash = p.digest(row)
    positive = action != "REMOVE"
    fullrow = dict(
        row,
        case_id=cid,
        source_product="variant_ingredient_changes.tsv" if action else "ingredient_occurrences.tsv",
        source_row="1",
        counts_as_presence=str(positive).lower(),
    )
    mention = {
        "recipe_id": recipe["id"],
        "source_path": row["source_path"],
        "product": fullrow["source_product"],
        "row": 1,
        "row_sha256": native_hash,
        "descriptor_path": loc,
        "component_field": field,
        "component_index": "0",
    }
    case = {
        "case_id": cid,
        "candidate": {
            "owner_record": "data/owner.yaml",
            "owner_record_sha256": before_ref["sha256"],
        },
        "descriptors": {p.digest(component): component},
        "change_payloads": {p.digest(change): change} if action else {},
        "source_mentions": [mention],
        "positive_occurrences": int(positive),
        "context_only_mentions": int(not positive),
        "held_source_mentions": 0,
    }
    roster = {
        "source_position": 7,
        "source_id": "source:exact",
        "original_case_id": cid,
        "accepted_case_sha256": p.digest(case),
        "occurrence_count": 1,
        "expected_lanes": {
            "positive_inventory": int(positive),
            "context_only": int(not positive),
            "held": 0,
        },
        "eligible_same_path_pairs": [
            {
                "pair_id": "pair-1",
                "historical_current_reference": {
                    "historical_owner_sha256": before_ref["sha256"],
                    "historical_owner_path": "data/owner.yaml",
                    "current_owner": {"path": "data/owner.yaml", "sha256": after_ref["sha256"]},
                },
            }
        ],
    }
    binding = dict.fromkeys(p.BINDING_FIELDS, "")
    binding.update(
        case_id=cid,
        payload_sha256=p.digest(case),
        owner_record="data/owner.yaml",
        owner_record_sha256=before_ref["sha256"],
        disposition="WITHHOLD",
        positive_occurrences=str(int(positive)),
        context_only_mentions=str(int(not positive)),
        held_source_mentions="0",
        held_fields_json="[]",
        review_reason="Original hold",
    )
    hist = {
        "scope": "exact_historical_binding_rows_only",
        "current_R": None,
        "native_after_payload_sha256": None,
        "native_transition_entry_sha256": None,
        "current_owner_selected": None,
        "science_approval": False,
        "source_approval": False,
        "rows": [
            {
                "source_position": 7,
                "source_id": "source:exact",
                "case_id": cid,
                "binding_row": binding,
                "binding_row_sha256": p.digest(binding),
                "canonical_json_utf8": p.canonical_json(binding).decode(),
                "partition": "WITHHOLD",
            }
        ],
    }
    raw = yaml.safe_dump(recipe, sort_keys=False)
    data = {
        "roster": [roster],
        "cases": [case],
        "occurrences": {"rows": [{"row": fullrow, "original_row_sha256": native_hash}]},
        "recipes": {
            "data/normalized_yaml/bacterial/example.yaml": {
                "raw_utf8": raw,
                "bytes": len(raw.encode()),
                "sha256": p.content_sha256(raw.encode()),
            }
        },
        "owners": [
            {
                "pair_id": "pair-1",
                "before_raw_utf8": old,
                "after_raw_utf8": new,
                "complete_delta": {"before": before_ref, "after": after_ref},
            }
        ],
        "routes": [
            {
                "owner": {"path": "data/owner.yaml", "sha256": after_ref["sha256"]},
                "evidence": [{"locator": "Complete primary source"}],
            }
        ],
        "decisions": [
            {
                "source_position": 7,
                "approval_inherited": False,
                "complete_original_decision": {
                    "case_id": cid,
                    "row_sha256": p.digest(case),
                    "review_reason": "Full original historical reason",
                },
            }
        ],
        "historical_bindings": hist,
    }
    expected = {
        "cases": 1,
        "descriptors": 1,
        "occurrences": 1,
        "recipes": 1,
        "owner_pairs": 1,
        "historical_decisions": 1,
        "routes": 1,
        "positive": int(positive),
        "context_only": int(not positive),
        "held": 0,
    }
    return data, expected


def refresh_synthetic_case_bindings(data):
    """Refresh only surrounding case receipts when targeting a deeper guard."""
    case_hash = payload_sha256(data["cases"][0])
    data["roster"][0]["accepted_case_sha256"] = case_hash
    historical = data["historical_bindings"]["rows"][0]
    historical["binding_row"]["payload_sha256"] = case_hash
    historical["binding_row_sha256"] = payload_sha256(historical["binding_row"])
    historical["canonical_json_utf8"] = canonical_json(historical["binding_row"]).decode()
    data["decisions"][0]["complete_original_decision"]["row_sha256"] = case_hash


def producer_shaped(kind):
    """Fixed native-domain goldens, independent of the consumer's digest code."""
    fixtures = json.loads(
        (Path(__file__).parent / "fixtures/cohort_packet_cm_rows.json").read_bytes()
    )["fixtures"]
    source = fixtures[kind]
    row, recipe = source["native_row"], source["recipe"]
    assert payload_sha256(row) == source["native_sha256"]
    data, expected = synthetic()
    held, positive = kind == "held", source["counts_as_presence"] == "true"
    context = {
        key: row.get(key, "")
        for key in (
            "preferred_term",
            "resolved_identifier",
            "change_action",
            "change_stage",
            "descriptor_role",
            "variant_name",
        )
    }
    if held:
        context.update(
            preferred_term=row["source_label"],
            change_action=row["reported_action"],
            change_stage=row["stage"],
            descriptor_role="held_mention",
            held_fields=sorted(json.loads(row["held_fields_json"])),
        )
    cid = payload_sha256(context)
    augmented = dict(
        row,
        case_id=cid,
        source_product=source["product"],
        source_row="1",
        counts_as_presence=source["counts_as_presence"],
    )
    mention = {
        "product": source["product"],
        "row": 1,
        "row_sha256": source["native_sha256"],
        "recipe_id": row["recipe_id"],
        "source_path": row["source_path"],
        "descriptor_path": row["descriptor_path"],
    }
    if not held:
        mention.update(
            component_field=row["component_field"], component_index=row["component_index"]
        )
    component = json.loads(row["mention_json"] if held else row["ingredient_json"])
    change = json.loads(row["change_json"]) if row.get("change_json") else None
    case = data["cases"][0]
    case.update(
        case_id=cid,
        context=context,
        source_mentions=[mention],
        descriptors={} if held else {payload_sha256(component): component},
        change_payloads={payload_sha256(change): change} if change else {},
        held_payloads={payload_sha256(component): component} if held else {},
        positive_occurrences=int(positive),
        context_only_mentions=int(not positive and not held),
        held_source_mentions=int(held),
    )
    data["occurrences"]["rows"] = [
        {"row": augmented, "original_row_sha256": source["native_sha256"]}
    ]
    raw = yaml.safe_dump(recipe, sort_keys=False)
    data["recipes"] = {
        "data/normalized_yaml/"
        + row["source_path"]: {
            "raw_utf8": raw,
            "bytes": len(raw.encode()),
            "sha256": p.content_sha256(raw.encode()),
        }
    }
    data["roster"][0].update(
        original_case_id=cid,
        expected_lanes={
            "positive_inventory": int(positive),
            "context_only": int(not positive and not held),
            "held": int(held),
        },
    )
    historical = data["historical_bindings"]["rows"][0]
    historical["case_id"] = historical["binding_row"]["case_id"] = cid
    for key in ("positive_occurrences", "context_only_mentions", "held_source_mentions"):
        historical["binding_row"][key] = str(case[key])
    data["decisions"][0]["complete_original_decision"]["case_id"] = cid
    expected.update(
        descriptors=int(not held),
        positive=int(positive),
        context_only=int(not positive and not held),
        held=int(held),
    )
    refresh_synthetic_case_bindings(data)
    return data, expected, source["native_sha256"]


@pytest.mark.parametrize("kind", ["base", "variant", "context", "held"])
def test_native_producer_golden_hash_and_full_row_conserved(kind):
    data, expected, golden = producer_shaped(kind)
    original = deepcopy(data)
    occurrence = data["occurrences"]["rows"][0]
    # Neither expected digest comes from the consumer under test.
    assert payload_sha256(occurrence["row"]) != golden
    assert occurrence["original_row_sha256"] == golden
    result = p.assemble_selected(data, [7], expected)
    assert data == original
    assert result["counts"] == expected
    assert result["contexts"][0]["full_occurrence"] == occurrence
    if kind == "held":
        row = dict(occurrence["row"])
        for key in ("case_id", "source_product", "source_row"):
            row.pop(key)
        assert payload_sha256(row) == golden
        row.pop("counts_as_presence")
        assert payload_sha256(row) != golden


@pytest.mark.parametrize("kind", ["base", "variant", "context", "held"])
@pytest.mark.parametrize(
    "mutation",
    [
        "native_payload",
        "extra_payload",
        "missing_payload",
        "stored_hash",
        "mention_hash",
        "wrapper_hash",
        "case_coordinate",
        "product_coordinate",
        "row_coordinate",
        "presence",
        "unknown_presence",
        "cell_type",
    ],
)
def test_native_producer_row_mutations_refuse(kind, mutation):
    data, expected, _ = producer_shaped(kind)
    occurrence = data["occurrences"]["rows"][0]
    row = occurrence["row"]
    if mutation == "native_payload":
        row["source_text"] += " changed"
    elif mutation == "extra_payload":
        row["unexpected_native_cell"] = "not present in the native digest"
    elif mutation == "missing_payload":
        row.pop("source_text")
    elif mutation == "stored_hash":
        occurrence["original_row_sha256"] = "0" * 64
    elif mutation == "mention_hash":
        data["cases"][0]["source_mentions"][0]["row_sha256"] = "0" * 64
        refresh_synthetic_case_bindings(data)
    elif mutation == "wrapper_hash":
        occurrence["original_row_sha256"] = payload_sha256(row)
    elif mutation == "case_coordinate":
        row["case_id"] = "foreign"
    elif mutation == "product_coordinate":
        row["source_product"] = "foreign.tsv"
    elif mutation == "row_coordinate":
        row["source_row"] = "2"
    elif mutation == "presence":
        row["counts_as_presence"] = "false" if row["counts_as_presence"] == "true" else "true"
    elif mutation == "unknown_presence":
        row["counts_as_presence"] = "unknown"
    else:
        row["source_text"] = False
    with pytest.raises(ValueError):
        p.assemble_selected(data, [7], expected)


@pytest.mark.parametrize("action", ["", "REMOVE", "REPLACE"])
def test_full_context_and_change_conserved(action):
    data, expected = synthetic(action)
    original = deepcopy(data)
    result = p.assemble_selected(data, [7], expected)
    assert data == original
    assert result["counts"] == expected
    assert result["contexts"][0]["complete_component"]["term"]["id"] == "CHEBI:HYDRATE"
    assert data["historical_bindings"]["rows"][0]["binding_row"]["disposition"] == "WITHHOLD"
    if action:
        assert result["contexts"][0]["complete_enclosing_components"][-1]["action"] == action


@pytest.mark.parametrize("disposition", ["SUPPORTED", "WITHHOLD"])
def test_historical_null_selection_preserves_original_domain(disposition):
    data, expected = synthetic()
    historical = data["historical_bindings"]
    row = historical["rows"][0]
    row["partition"] = row["binding_row"]["disposition"] = disposition
    row["binding_row_sha256"] = p.digest(row["binding_row"])
    row["canonical_json_utf8"] = p.canonical_json(row["binding_row"]).decode()
    before = p.canonical_json(historical)
    result = p.assemble_selected(data, [7], expected)
    assert historical["current_owner_selected"] is None
    assert historical["science_approval"] is False and historical["source_approval"] is False
    assert p.canonical_json(historical) == before
    assert len(row["binding_row"]) == 18
    assert all(type(value) is str for value in row["binding_row"].values())
    assert result["cases"][0]["historical_row_sha256"] == row["binding_row_sha256"]


@pytest.mark.parametrize("value", [False, True, 0, 1, "owner.yaml", {}, []])
def test_historical_owner_selection_requires_null(value):
    data, expected = synthetic()
    data["historical_bindings"]["current_owner_selected"] = value
    with pytest.raises(ValueError, match="current native claims"):
        p.assemble_selected(data, [7], expected)


@pytest.mark.parametrize("key", ["science_approval", "source_approval"])
@pytest.mark.parametrize("value", [None, True, 0, 1, "false"])
def test_historical_approval_stays_strict_false(key, value):
    data, expected = synthetic()
    data["historical_bindings"][key] = value
    with pytest.raises(ValueError, match="approval cannot transfer"):
        p.assemble_selected(data, [7], expected)


@pytest.mark.parametrize(
    "key", ["current_R", "native_after_payload_sha256", "native_transition_entry_sha256"]
)
def test_historical_native_claims_stay_unbound(key):
    data, expected = synthetic()
    data["historical_bindings"][key] = "invented"
    with pytest.raises(ValueError, match="current native claims"):
        p.assemble_selected(data, [7], expected)


def test_historical_owner_selection_field_is_required():
    data, expected = synthetic()
    del data["historical_bindings"]["current_owner_selected"]
    with pytest.raises(KeyError, match="current_owner_selected"):
        p.assemble_selected(data, [7], expected)


@pytest.mark.parametrize(
    "mutation",
    [
        lambda d, e: d["roster"][0].update(source_position=8),
        lambda d, e: d["cases"][0]["descriptors"].clear(),
        lambda d, e: d["occurrences"]["rows"].append(deepcopy(d["occurrences"]["rows"][0])),
        lambda d, e: d["recipes"].clear(),
        lambda d, e: d["owners"][0].update(after_raw_utf8="changed"),
        lambda d, e: d["routes"].clear(),
        lambda d, e: d["decisions"][0].update(approval_inherited=True),
        lambda d, e: d["historical_bindings"]["rows"][0]["binding_row"].update(
            positive_occurrences=1
        ),
        lambda d, e: d["historical_bindings"]["rows"][0]["binding_row"].update(
            review_reason="restamped"
        ),
        lambda d, e: d["historical_bindings"].update(current_R={}),
        lambda d, e: e.update(context_only=False),
        lambda d, e: d["historical_bindings"]["rows"][0].update(source_id="foreign"),
    ],
)
def test_lossless_contract_refuses_mutation(mutation):
    data, expected = synthetic("REPLACE")
    mutation(data, expected)
    with pytest.raises((ValueError, KeyError)):
        p.assemble_selected(data, [7], expected)


def test_owner_form_change_refuses_even_if_hashes_are_recomputed():
    data, expected = synthetic()
    item = data["owners"][0]
    new = yaml.safe_load(item["after_raw_utf8"])
    new["identifier"] = "CHEBI:ANHYDROUS"
    item["after_raw_utf8"] = yaml.safe_dump(new)
    item["complete_delta"]["after"].update(
        sha256=p.content_sha256(item["after_raw_utf8"].encode()), bytes=len(item["after_raw_utf8"])
    )
    with pytest.raises(ValueError, match="substantive"):
        p.assemble_selected(data, [7], expected)


def test_duplicate_yaml_keys_refuse():
    with pytest.raises(ValueError, match="Duplicate YAML"):
        p.yaml_value("identifier: hydrate\nidentifier: anhydrous\n")


def test_json_boolean_integer_are_distinct():
    assert not p.same({"exit": False}, {"exit": 0})
    with pytest.raises(ValueError):
        p.integer(False, "count")


def test_complete_authority_selection_and_empty_tables():
    docs = {
        "facts": p.canonical_json({"CHEBI:HYDRATE": {"all": ["names", "structure"]}}),
        "csv": b"Compound,Notes\nno-match,complete\n",
    }
    spec = {
        "declarations": [{"source": "facts", "ids": ["CHEBI:HYDRATE"]}],
        "documents": [],
        "tables": [{"source": "csv", "columns": ["Compound", "Notes"], "pattern": "hydrate"}],
    }
    result = p.select_authorities(spec, docs.__getitem__, {"CHEBI:HYDRATE"})
    assert result["declarations"][0]["declarations"]["CHEBI:HYDRATE"]["all"] == [
        "names",
        "structure",
    ]
    assert result["tables"][0]["rows"] == []


def test_authority_missing_target_refuses():
    with pytest.raises(ValueError, match="coverage"):
        p.select_authorities(
            {"declarations": [], "documents": [], "tables": []}, lambda _: b"", {"CHEBI:HYDRATE"}
        )


def test_quoted_csv_row_is_preserved():
    spec = {
        "declarations": [],
        "documents": [],
        "tables": [{"source": "csv", "columns": ["Compound", "Notes"], "pattern": "hydrate"}],
    }
    result = p.select_authorities(
        spec, lambda _: b'Compound,Notes\nhydrate,"line1\nline2"\n', set()
    )
    assert result["tables"][0]["rows"][0]["complete_row"]["Notes"] == "line1\nline2"


def test_git_timeout_is_forwarded_and_propagates(monkeypatch):
    seen = []

    def timeout(*a, **kw):
        seen.append(kw)
        raise subprocess.TimeoutExpired(a[0], kw["timeout"])

    monkeypatch.setattr(p.subprocess, "run", timeout)
    with pytest.raises(subprocess.TimeoutExpired):
        p.git_bytes("/unexecuted", "status")
    assert seen[0]["timeout"] == 30 and seen[0]["check"] is True


@pytest.mark.parametrize("changed", ["HEAD", "status", "stage"])
def test_git_context_drift(monkeypatch, changed):
    expected = {
        "root": "/unexecuted",
        "head": "head",
        "index": {},
        "stage_sha256": p.content_sha256(b"stage"),
        "status": "",
        "installed": None,
    }

    def fake(root, *args):
        if args[0] == "rev-parse":
            return b"other" if changed == "HEAD" else b"head"
        if args[0] == "status":
            return b" M extra\n" if changed == "status" else b""
        return b"other" if changed == "stage" else b"stage"

    monkeypatch.setattr(p, "git_bytes", fake)
    monkeypatch.setattr(p, "read_ref", lambda _: b"")
    with pytest.raises(ValueError):
        p.check_git(expected)


@pytest.mark.parametrize("missing", ["application", "beforeimages", "files"])
def test_installed_contract_cannot_omit_prerequisites(monkeypatch, missing):
    monkeypatch.setattr(
        p,
        "git_bytes",
        lambda root, *args: (
            b"/unexecuted/index"
            if "--git-path" in args
            else (
                b"head"
                if args[0] == "rev-parse"
                else (
                    b"stage"
                    if args[0] == "ls-files"
                    else b" M mappings/ingredient_mappings.sssom.tsv\n M mappings/suppressed_aliases.tsv\n"
                )
            )
        ),
    )
    monkeypatch.setattr(p, "read_ref", lambda _: b"")
    installed = {"application": {}, "files": {}, "beforeimages": [{}]}
    del installed[missing]
    with pytest.raises(ValueError):
        p.check_git(
            {
                "root": "/unexecuted",
                "head": "head",
                "index": {"path": "/unexecuted/index"},
                "stage_sha256": p.content_sha256(b"stage"),
                "status": " M mappings/ingredient_mappings.sssom.tsv\n M mappings/suppressed_aliases.tsv\n",
                "installed": installed,
            }
        )


def test_changed_content_ref_and_symlink(tmp_path):
    source = tmp_path / "source"
    source.write_bytes(b"original")
    ref = {"path": str(source), "sha256": p.content_sha256(b"original"), "bytes": 8}
    assert p.read_ref(ref) == b"original"
    source.write_bytes(b"tampered")
    with pytest.raises(ValueError):
        p.read_ref(ref)
    source.unlink()
    actual = tmp_path / "actual"
    actual.write_bytes(b"original")
    source.symlink_to(actual)
    with pytest.raises(ValueError, match="Symlink"):
        p.read_ref(ref)


@pytest.fixture
def reviewed_writer():
    path = os.environ.get("MIM_PACKET_TEST_WRITER")
    if not path:
        pytest.skip("supply the exact reviewed private writer for filesystem tests")
    raw = Path(path).read_bytes()
    return p.load_writer({"path": path, "sha256": p.content_sha256(raw), "bytes": len(raw)})


def parent_binding(path, writer):
    return {
        "path": str(path),
        "identity": writer.identity(path.lstat()),
        "ancestors": [
            {"path": str(a), "identity": writer.identity(a.lstat())} for a in reversed(path.parents)
        ],
    }


@pytest.mark.parametrize("target", ["COMMAND.json", "object", "extra"])
def test_late_output_mutation_after_external_guard_refuses(tmp_path, target, reviewed_writer):
    output = tmp_path / "new"
    calls = []
    raw = b'{"complete":"payload"}'
    object_name = p.content_sha256(raw) + ".blob"

    def guard():
        calls.append(1)
        if len(calls) == 2:
            name = object_name if target == "object" else target
            (output / name).write_bytes(b"late mutation")

    with pytest.raises(
        (ValueError, RuntimeError), match="Output membership|Final output|output state"
    ):
        p.publish(
            output,
            {"case": raw},
            {"argv": ["synthetic"]},
            reviewed_writer,
            guard,
            lambda: None,
            parent_binding(tmp_path, reviewed_writer),
        )
    assert len(calls) == 2


def test_content_addressed_output_and_command(tmp_path, reviewed_writer):
    out = tmp_path / "packet"
    result = p.publish(
        out,
        {"case": b'{"source":"complete"}'},
        {"argv": ["synthetic"]},
        reviewed_writer,
        lambda: None,
        lambda: None,
        parent_binding(tmp_path, reviewed_writer),
    )
    manifest = json.loads((out / "MANIFEST.json").read_bytes())
    assert result["scientific_approval"] is False and result["native_R"] is None
    assert manifest["command_sha256"] == p.content_sha256((out / "COMMAND.json").read_bytes())
    assert result["manifest_sha256"] == p.content_sha256((out / "MANIFEST.json").read_bytes())


def reviews():
    data, expected = synthetic()
    case = p.assemble_selected(data, [7], expected)["cases"][0]
    decision = {
        "case_id": case["case_id"],
        "case_sha256": case["case_sha256"],
        "case_digest_domain": case["case_digest_domain"],
        "owner_sha256": case["current_owner_sha256"],
        "disposition": "LIMITED_PREPARATION",
        "scope": "declared source material identity only",
        "reason": "Whole source identity at supplied form scope",
        "limits": ["No native approval; unresolved quantity"],
        "evidence": ["captured:exact"],
    }

    def doc(role):
        return {
            "schema": "mim-cohort-decisions/v2",
            "packet_sha256": "f" * 64,
            "reviewer": role,
            "role": role,
            "opposing_reasons_read_before_freeze": False,
            "decisions": [deepcopy(decision)],
        }

    return [case], doc("primary"), doc("skeptic")


def test_whole_case_hold_and_originals_preserved():
    cases, a, b = reviews()
    b["decisions"][0]["disposition"] = "WITHHOLD"
    originals = deepcopy((a, b))
    result = p.pair_decisions("f" * 64, cases, a, b)
    assert result["pairs"][0]["disposition"] == "WITHHOLD"
    assert result["pairs"][0]["disagreement"] is True
    assert result["primary"] == originals[0] and result["skeptic"] == originals[1]
    assert result["source_approval"] is False


@pytest.mark.parametrize(
    "mutation",
    [
        lambda a, b: b.update(reviewer=a["reviewer"]),
        lambda a, b: b.update(opposing_reasons_read_before_freeze=0),
        lambda a, b: b.update(packet_sha256="e" * 64),
        lambda a, b: b["decisions"][0].update(owner_sha256="e" * 64),
        lambda a, b: b["decisions"][0].update(disposition="SUPPORTED"),
        lambda a, b: b["decisions"][0].update(evidence=[]),
        lambda a, b: b["decisions"].clear(),
    ],
)
def test_pair_refuses_scope_or_independence_gap(mutation):
    cases, a, b = reviews()
    mutation(a, b)
    with pytest.raises(ValueError):
        p.pair_decisions("f" * 64, cases, a, b)


def test_two_limited_reviews_with_different_form_scopes_are_withheld():
    cases, a, b = reviews()
    b["decisions"][0]["scope"] = "generic family only"
    result = p.pair_decisions("f" * 64, cases, a, b)
    assert result["pairs"][0]["disposition"] == "WITHHOLD"
    assert result["pairs"][0]["disagreement"] is True


@pytest.mark.parametrize("mutation", ["text", "ctime"])
def test_runtime_link_rechecked_after_physical_read(tmp_path, monkeypatch, mutation):
    physical = tmp_path / "python-physical"
    physical.write_bytes(b"synthetic-runtime")
    link = tmp_path / "python"
    link.symlink_to(physical)

    def state(s):
        return [s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_size, s.st_mtime_ns, s.st_ctime_ns]

    writer = types.SimpleNamespace(state=state, identity=lambda s: [s.st_dev, s.st_ino, s.st_mode])
    spec = {
        "literal_argv0": str(link),
        "physical": {"path": str(physical)},
        "links": [
            {
                "path": str(link),
                "link_text": str(physical),
                "state": state(link.lstat()),
                "ancestors": [],
            }
        ],
        "version": p.platform.python_version(),
        "packages": {},
    }
    monkeypatch.setattr(p.sys, "executable", str(link))

    def late(ref):
        if mutation == "text":
            link.unlink()
            link.symlink_to(tmp_path / "different")
        else:
            link.unlink()
            link.symlink_to(physical)
        return b"synthetic-runtime"

    monkeypatch.setattr(p, "read_ref", late)
    with pytest.raises(ValueError, match="Runtime link"):
        p.check_runtime(spec, writer)


def test_real_reviewed_writer_with_synthetic_inputs(tmp_path, monkeypatch):
    """Opt-in local integration uses the actual unchanged reviewed writer.

    All payloads are synthetic. The test never visits campaign source files;
    the sole external file read is the explicitly supplied hash-pinned writer.
    """
    writer_path = os.environ.get("MIM_PACKET_TEST_WRITER")
    if not writer_path:
        pytest.skip("supply the reviewed private writer for local integration")
    writer_raw = Path(writer_path).read_bytes()
    writer_ref = {
        "path": writer_path,
        "sha256": p.content_sha256(writer_raw),
        "bytes": len(writer_raw),
    }
    writer = p.load_writer(writer_ref)
    data, expected = synthetic("REPLACE")
    owner = tmp_path / "current-owner.yaml"
    owner.write_text(data["owners"][0]["after_raw_utf8"])
    data["owners"][0]["complete_delta"]["after"]["path"] = str(owner)

    def ref(path):
        raw = path.read_bytes()
        return {"path": str(path), "sha256": p.content_sha256(raw), "bytes": len(raw)}

    input_refs = {}
    for role, value in data.items():
        path = tmp_path / (role + ".json")
        path.write_bytes(p.canonical_json(value))
        input_refs[role] = ref(path)
    facts = tmp_path / "facts.json"
    facts.write_bytes(
        p.canonical_json({"CHEBI:HYDRATE": {"statement": "Synthetic complete facts"}})
    )
    code = [
        ref(Path(m.__file__).absolute())
        for name, m in p.sys.modules.copy().items()
        if name.startswith("mediaingredientmech") and getattr(m, "__file__", None)
    ]
    refs = list(input_refs.values()) + code + [ref(facts), ref(owner), writer_ref]
    metadata = []
    for item in {r["path"]: r for r in refs}.values():
        path = Path(item["path"])
        metadata.append(
            {
                "path": str(path),
                "sha256": item["sha256"],
                "state": writer.state(path.lstat()),
                "ancestors": [
                    {"path": str(x), "identity": writer.identity(x.lstat())}
                    for x in reversed(path.parents)
                ],
            }
        )
    manifest = {
        "schema": p.SCHEMA,
        "contract": p.CONTRACT,
        "cohort_id": "SYNTHETIC",
        "positions": [7],
        "expected": expected,
        "inputs": input_refs,
        "authority": {
            "declarations": [{"source": ref(facts), "ids": ["CHEBI:HYDRATE"]}],
            "documents": [],
            "tables": [],
        },
        "provenance": [],
        "current_owners": [ref(owner)],
        "code": code,
        "freshness": {
            "writer": writer_ref,
            "metadata": metadata,
            "git": {
                "root": str(tmp_path / "synthetic-source-root"),
                "index": ref(facts),
                "installed": None,
            },
            "runtime": {"physical": ref(facts)},
        },
        "output": str(tmp_path / "packet"),
        "output_parent": parent_binding(tmp_path, writer),
    }
    manifest_path = tmp_path / "cohort.json"
    manifest_path.write_bytes(p.canonical_json(manifest))
    # Dedicated pure controls above exercise these external/runtime branches.
    monkeypatch.setattr(p, "check_git", lambda _: None)
    monkeypatch.setattr(p, "check_runtime", lambda *_: None)
    monkeypatch.setattr(p, "check_runtime_links", lambda *_: None)
    actual = p.run(manifest_path, ref(manifest_path)["sha256"])
    packet_ref = ref(tmp_path / "packet" / "MANIFEST.json")
    assert actual["manifest_sha256"] == packet_ref["sha256"]
    objects, _ = p.packet_objects(packet_ref)
    conservation = p.read_private_json(objects["conservation"])
    assert conservation["counts"] == expected
    cases, primary, skeptic = reviews()
    for d in (primary, skeptic):
        d["packet_sha256"] = packet_ref["sha256"]
        d["decisions"][0].update(
            case_sha256=conservation["cases"][0]["case_sha256"],
            owner_sha256=conservation["cases"][0]["current_owner_sha256"],
        )
    skeptic["decisions"][0]["disposition"] = "WITHHOLD"
    paths = []
    for name, d in (("primary", primary), ("skeptic", skeptic)):
        path = tmp_path / (name + ".json")
        path.write_bytes(p.canonical_json(d))
        paths.append(ref(path))
    result = p.run_pair(packet_ref, *paths, tmp_path / "paired")
    assert result["source_approval"] is False
    paired_objects, _ = p.packet_objects(ref(tmp_path / "paired" / "MANIFEST.json"))
    assert (
        p.read_private_json(paired_objects["comparison"])["pairs"][0]["disposition"] == "WITHHOLD"
    )


def installed_fixture(monkeypatch):
    paths = [
        "mappings/ingredient_mappings.sssom.tsv",
        "mappings/suppressed_aliases.tsv",
        "mappings/stable_sssom_generation.json",
        "mappings/stable_sssom_publication.json",
    ]
    files = {x: {"path": "/unexecuted/" + x, "sha256": "a" * 64, "bytes": 1} for x in paths}
    before = {
        x: (
            {"path": "/unexecuted/before-" + str(i), "sha256": "b" * 64, "bytes": 1}
            if i < 2
            else None
        )
        for i, x in enumerate(paths)
    }
    app = {
        "schema_version": 1,
        "capability": "reviewed-stable-sssom-publication-v1",
        "state": "COMPLETE",
        "scientific_approval_added": False,
        "recovery_required": False,
        "outputs": dict.fromkeys(paths, "a" * 64),
        "beforeimages": {
            x: {"path": "before-" + str(i), "sha256": "b" * 64} if i < 2 else None
            for i, x in enumerate(paths)
        },
    }
    status = " M mappings/ingredient_mappings.sssom.tsv\n M mappings/suppressed_aliases.tsv\n"
    spec = {
        "root": "/unexecuted",
        "head": "head",
        "index": {"path": "/unexecuted/index"},
        "stage_sha256": p.content_sha256(b"stage"),
        "status": status,
        "installed": {
            "files": files,
            "application": {"path": "/unexecuted/application"},
            "beforeimages": before,
        },
    }

    def git(root, *args):
        if "--git-path" in args:
            return b"/unexecuted/index"
        return (
            b"head"
            if args[0] == "rev-parse"
            else b"stage" if args[0] == "ls-files" else status.encode()
        )

    def read(ref):
        return p.canonical_json(app) if ref["path"].endswith("application") else b"x"

    monkeypatch.setattr(p, "git_bytes", git)
    monkeypatch.setattr(p, "read_ref", read)
    return spec, app


def test_exact_installed_candidate_passes_without_verifier_claim(monkeypatch):
    spec, _ = installed_fixture(monkeypatch)
    p.check_git(spec)
    assert "verifier_success" not in spec


@pytest.mark.parametrize(
    "mutation",
    [
        lambda s, a: a.update(scientific_approval_added=0),
        lambda s, a: a.update(schema_version=True),
        lambda s, a: a.update(recovery_required=True),
        lambda s, a: a["outputs"].update({"mappings/suppressed_aliases.tsv": "c" * 64}),
        lambda s, a: s["installed"]["beforeimages"].pop("mappings/ingredient_mappings.sssom.tsv"),
        lambda s, a: s["installed"]["beforeimages"]["mappings/suppressed_aliases.tsv"].update(
            path="/wrong"
        ),
        lambda s, a: s.update(verifier_success=True),
    ],
)
def test_installed_candidate_refusals(monkeypatch, mutation):
    spec, app = installed_fixture(monkeypatch)
    mutation(spec, app)
    with pytest.raises(ValueError):
        p.check_git(spec)


def kg_synthetic(multiple=False):
    cm, _ = synthetic()
    base = cm["owners"][0]
    base["complete_delta"]["historical_owner_path"] = "data/owner.yaml"

    def candidate(i, value):
        pair = value["complete_delta"]
        pair["pair_id"] = value["pair_id"]
        return {
            "candidate_index": i,
            "owner_pair": pair,
            "historical_owner_raw": value["before_raw_utf8"],
            "current_owner_raw": value["after_raw_utf8"],
            "historical_owner_ref": pair["before"],
            "current_owner_ref": pair["after"],
            "reference": {
                "selected_current_owner": False,
                "historical_owner_path": pair["historical_owner_path"],
                "historical_owner_sha256": pair["before"]["sha256"],
                "current_owner": {"sha256": pair["after"]["sha256"]},
            },
        }

    candidates = [candidate(0, deepcopy(base))]
    if multiple:
        second = deepcopy(base)
        second["pair_id"] = "pair-2"
        second["complete_delta"]["historical_owner_path"] = "data/other-owner.yaml"
        for side in ("before", "after"):
            value = yaml.safe_load(second[side + "_raw_utf8"])
            value["identifier"] = "CHEBI:OTHER"
            raw = yaml.safe_dump(value)
            second[side + "_raw_utf8"] = raw
            second["complete_delta"][side] = {
                "path": "/" + side + "/other.yaml",
                "bytes": len(raw.encode()),
                "sha256": p.content_sha256(raw.encode()),
            }
        candidates.append(candidate(1, second))
    row = {
        "source_id": "kg:one",
        "context_json": '{"stock":"complete","negative":false}',
        "source_record_json": '{"supplier":"literal supplied form"}',
    }
    occurrence = {
        "whole_row": row,
        "context": json.loads(row["context_json"]),
        "original_kg_position": 2,
        "combined_position": 11,
        "position_join": {
            "kind": "occurrences",
            "native_position": 11,
            "original_position": 2,
            "original_table": "original.tsv",
            "original_sha256": "a" * 64,
        },
    }
    providers = [
        {
            "payload": {"case_id": "original-case", "complete": ["original", "form"]},
            "reference": {"case_id": "original-case", "current_source_approval": False},
        }
    ]
    decisions = [
        {
            "payload": {
                "case_id": "original-case",
                "case_input_sha256": "b" * 64,
                "reasoning": ["original full hold"],
            },
            "reference": {"case_id": "original-case", "original_sha256": "b" * 64},
        }
    ]
    node = {
        "source_id": "kg:one",
        "source_label": "exact stock",
        "negative_evidence_json": '{"unresolved":true}',
    }
    source = {
        "source_position": 8,
        "source_id": "kg:one",
        "complete_source_node": node,
        "current_owner_selection": None,
        "occurrences": [occurrence],
        "owner_candidates": candidates,
        "original_provider_cases": providers,
        "original_decisions": decisions,
        "original_origins": [],
    }
    for key in (
        "owner_pair",
        "historical_owner_raw",
        "current_owner_raw",
        "historical_owner_ref",
        "current_owner_ref",
    ):
        source[key] = None if multiple else candidates[0][key]
    roster = {
        "source_position": 8,
        "source_id": "kg:one",
        "current_R": None,
        "current_owner_selection": None,
        "source_row_canonical_sha256": p.digest(node),
        "occurrence_count": 1,
        "native_occurrence_positions_sha256": p.digest([11]),
        "historical_owner_candidates": [x["reference"] for x in candidates],
        "historical_KG_provider_context": [x["reference"] for x in providers],
        "original_case_obligations": [x["reference"] for x in decisions],
        "original_origin_obligations": [],
    }
    count = len(candidates)
    result = {
        "owner_payload_schema_version": 2,
        "native_call": False,
        "scientific_assessment": False,
        "current_owner_selection": None,
        "state": "COMPLETE_SYNTHETIC_PREPARATION_EXTRACTION_ONLY",
        "source_positions": [8],
        "occurrences": 1,
        "provider_cases": 1,
        "original_decisions": 1,
        "origin_proposals": 0,
        "owner_pairs": count,
        "owner_candidate_links": count,
    }
    data = {
        "roster": [roster],
        "selected": [source],
        "result": result,
        "extraction_inputs": [{"sha256": "a" * 64}],
    }
    counts = {
        "cases": 1,
        "occurrences": 1,
        "provider_cases": 1,
        "historical_decisions": 1,
        "origin_proposals": 0,
        "owner_pairs": count,
        "owner_candidate_links": count,
    }
    return data, counts


@pytest.mark.parametrize("multiple", [False, True])
def test_kg_full_payload_and_candidate_multiplicity(multiple):
    data, expected = kg_synthetic(multiple)
    original = deepcopy(data)
    assembled, owners = p.assemble_kg(data, [8], expected)
    assert data == original and assembled["counts"] == expected
    assert assembled["cases"][0]["lanes"] is None
    assert len(owners) == (2 if multiple else 1)
    assert (assembled["cases"][0]["current_owner_sha256"] is None) is multiple
    assert assembled["contexts"][0]["complete_occurrence"]["context"]["negative"] is False


@pytest.mark.parametrize(
    "mutation",
    [
        lambda d, c: d["selected"][0].update(current_owner_selection="invented"),
        lambda d, c: d["selected"][0]["complete_source_node"].update(source_label="normalized"),
        lambda d, c: d["selected"][0]["occurrences"][0]["context"].update(negative=0),
        lambda d, c: d["selected"][0]["occurrences"][0]["position_join"].update(native_position=12),
        lambda d, c: d["selected"][0]["owner_candidates"][0].update(candidate_index=True),
        lambda d, c: d["selected"][0]["original_decisions"].clear(),
        lambda d, c: d["selected"][0]["original_origins"].append({"origin_id": "unbound"}),
        lambda d, c: d["result"].update(scientific_assessment=0),
        lambda d, c: d["extraction_inputs"].clear(),
    ],
)
def test_kg_changed_or_missing_original_payload_refuses(mutation):
    data, counts = kg_synthetic()
    mutation(data, counts)
    with pytest.raises((ValueError, KeyError)):
        p.assemble_kg(data, [8], counts)


def test_kg_conflicting_owner_cannot_become_limited_preparation():
    data, expected = kg_synthetic(True)
    assembled, _ = p.assemble_kg(data, [8], expected)
    _, a, b = reviews()
    for document in (a, b):
        d = document["decisions"][0]
        d.update(
            case_id="kg:one",
            case_sha256=assembled["cases"][0]["case_sha256"],
            case_digest_domain=assembled["cases"][0]["case_digest_domain"],
            owner_sha256=None,
        )
    with pytest.raises(ValueError, match="Unresolved owner"):
        p.pair_decisions("f" * 64, assembled["cases"], a, b)


@pytest.mark.parametrize("mode", ["late_output", "late_source"])
def test_final_long_read_mutations_refuse(tmp_path, monkeypatch, reviewed_writer, mode):
    """Exact #1566 ordering: mutate after the second final manifest read."""
    w = reviewed_writer
    source = tmp_path / "source"
    source.write_bytes(b"original")
    ref = {
        "path": str(source),
        "sha256": p.content_sha256(b"original"),
        "state": w.state(source.lstat()),
        "ancestors": parent_binding(source, w)["ancestors"],
    }
    tree = w.HeldPaths([ref])
    held = w.Source(tree, ref)
    output = tmp_path / "packet"
    raw = b'{"whole":"original"}'
    blob = output / (p.content_sha256(raw) + ".blob")
    read = Path.read_bytes
    hits = []

    def intercepted(path):
        data = read(path)
        if path == output / "MANIFEST.json":
            hits.append(1)
            if len(hits) == 2:
                (blob if mode == "late_output" else source).write_bytes(b"changed")
        return data

    monkeypatch.setattr(Path, "read_bytes", intercepted)
    try:
        with pytest.raises(RuntimeError, match="changed"):
            p.publish(
                output,
                {"case": raw},
                {"argv": ["synthetic"]},
                w,
                held.check,
                held.check,
                parent_binding(tmp_path, w),
            )
        assert len(hits) == 2
    finally:
        held.close()
        tree.close()


@pytest.mark.parametrize("mode", ["replace", "symlink", "occupied"])
def test_output_parent_is_bound_before_first_guard(tmp_path, reviewed_writer, mode):
    w = reviewed_writer
    parent = tmp_path / "parent"
    parent.mkdir(mode=0o700)
    binding = parent_binding(parent, w)
    output = parent / "packet"
    if mode == "occupied":
        output.mkdir(mode=0o700)
    calls = []

    def guard():
        calls.append(1)
        if len(calls) == 1 and mode != "occupied":
            parent.rename(tmp_path / "original-parent")
            if mode == "replace":
                parent.mkdir(mode=0o700)
            else:
                target = tmp_path / "other"
                target.mkdir(mode=0o700)
                parent.symlink_to(target, target_is_directory=True)

    with pytest.raises((RuntimeError, OSError)):
        p.publish(output, {"case": b"original"}, {}, w, guard, lambda: None, binding)
    assert len(calls) == 1
    assert not (output / "MANIFEST.json").exists()


def test_new_output_child_membership_refuses(tmp_path, monkeypatch, reviewed_writer):
    w = reviewed_writer
    output = tmp_path / "packet"
    sync = os.fsync
    changed = []

    def fsync(fd):
        sync(fd)
        if output.exists() and not changed:
            (output / "unexpected").write_bytes(b"foreign")
            changed.append(1)

    monkeypatch.setattr(os, "fsync", fsync)
    with pytest.raises(ValueError, match="not empty"):
        p.publish(
            output,
            {"case": b"original"},
            {},
            w,
            lambda: None,
            lambda: None,
            parent_binding(tmp_path, w),
        )
    assert changed == [1]


@pytest.mark.parametrize("mode", ["replacement", "symlink", "fsync_failure"])
def test_new_child_is_held_before_parent_fsync(tmp_path, monkeypatch, reviewed_writer, mode):
    w = reviewed_writer
    output = tmp_path / "packet"
    binding = parent_binding(tmp_path, w)
    original_sync = os.fsync
    triggered = []
    original_identity = []

    def fsync(fd):
        if not triggered and w.identity(os.fstat(fd)) == binding["identity"]:
            original_identity.append(w.identity(output.lstat()))
            triggered.append(1)
            if mode == "fsync_failure":
                raise OSError("synthetic parent fsync failure")
            output.rename(tmp_path / "preserved-original-child")
            if mode == "replacement":
                output.mkdir(mode=0o700)
            else:
                target = tmp_path / "symlink-target"
                target.mkdir(mode=0o700)
                output.symlink_to(target, target_is_directory=True)
        return original_sync(fd)

    monkeypatch.setattr(os, "fsync", fsync)
    with pytest.raises((OSError, RuntimeError)):
        p.publish(output, {"case": b"original"}, {}, w, lambda: None, lambda: None, binding)
    assert triggered == [1]
    assert not (output / "MANIFEST.json").exists()
    if mode == "fsync_failure":
        assert w.identity(output.lstat()) == original_identity[0]
        assert list(output.iterdir()) == []
    else:
        assert w.identity(output.lstat()) != original_identity[0]
        assert list((tmp_path / "preserved-original-child").iterdir()) == []


@pytest.mark.parametrize("literal", ["\udca0", "\\udca0", "\ud83d\ude00", "\U0001f600", "é", "\\n"])
def test_private_unicode_domain_round_trips_exact_code_points(literal):
    value = {literal: [literal, {"nested": literal}, False, 0, None, 1.0]}
    encoded = p.private_json(value)
    decoded = p.read_private_json(encoded)
    assert list(decoded) == [literal]
    assert [ord(x) for x in decoded[literal][0]] == [ord(x) for x in literal]
    assert type(decoded[literal][2]) is bool and type(decoded[literal][3]) is int
    assert type(decoded[literal][5]) is float
    assert p.private_json(decoded) == encoded


def test_private_domain_does_not_merge_surrogates_or_change_native_digest():
    assert not p.same("\ud83d\ude00", "\U0001f600")
    assert not p.same("\udca0", "\\udca0")
    assert not p.same(False, 0)
    value = {"native": "é", "count": 1}
    assert p.digest(value) == p.content_sha256(p.canonical_json(value))
    assert p.private_digest(value) != p.digest(value)


@pytest.mark.parametrize("creation_umask", [0o022, 0o077], ids=["umask022", "umask077"])
def test_nonprivate_parent_refuses_before_guard(tmp_path, reviewed_writer, creation_umask):
    parent = tmp_path / "public-parent"
    previous_umask = os.umask(creation_umask)
    try:
        parent.mkdir(mode=0o755)
    finally:
        os.umask(previous_umask)

    # Verify both creation outcomes before making this synthetic fixture public.
    assert parent.lstat().st_mode == (0o40000 | (0o755 & ~creation_umask))
    parent.chmod(0o755)
    assert parent.lstat().st_mode == 0o40755

    called = []
    with pytest.raises(ValueError, match="must be private"):
        p.publish(
            parent / "packet",
            {"case": b"x"},
            {},
            reviewed_writer,
            lambda: called.append(1),
            lambda: None,
            parent_binding(parent, reviewed_writer),
        )
    assert not called and not (parent / "packet").exists()


def test_review_cannot_substitute_digest_domain():
    cases, a, b = reviews()
    b["decisions"][0]["case_digest_domain"] = p.PRIVATE_JSON_DOMAIN
    with pytest.raises(ValueError, match="Review scope differs"):
        p.pair_decisions("f" * 64, cases, a, b)


def test_kg_escaped_surrogate_preserves_complete_private_payload():
    data, expected = kg_synthetic()
    occurrence = data["selected"][0]["occurrences"][0]
    occurrence["context"]["source_literal"] = "\udca0"
    occurrence["whole_row"]["context_json"] = json.dumps(occurrence["context"], ensure_ascii=True)
    original = deepcopy(data)
    assembled, _ = p.assemble_kg(data, [8], expected)
    decoded = p.read_private_json(p.private_json(assembled))
    assert decoded["contexts"][0]["complete_occurrence"]["context"]["source_literal"] == "\udca0"
    assert decoded["cases"][0]["case_digest_domain"] == p.PRIVATE_JSON_DOMAIN
    assert p.same(data, original)
    assert (
        p.digest(data["selected"][0]["complete_source_node"])
        == data["roster"][0]["source_row_canonical_sha256"]
    )
