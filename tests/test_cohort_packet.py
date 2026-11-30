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
        "current_owner_selected": False,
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
        "occurrences": {"rows": [{"row": fullrow, "original_row_sha256": p.digest(fullrow)}]},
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


class FakeWriter:
    """Synthetic output harness; never claims descriptor-bound publication."""

    @staticmethod
    def identity(s):
        return [s.st_dev, s.st_ino, s.st_mode]

    class EvidenceWriter:
        def __init__(self, parent, names, protected):
            assert protected == []
            self.parent = Path(parent["path"])

        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def write(self, name, raw):
            (self.parent / name).write_bytes(raw)

        def finish(self):
            pass

        def check(self):
            pass


@pytest.mark.parametrize("target", ["COMMAND.json", "object", "extra"])
def test_late_output_mutation_after_external_guard_refuses(tmp_path, target):
    output = tmp_path / "new"
    calls = []
    raw = b'{"complete":"payload"}'
    object_name = p.content_sha256(raw) + ".blob"

    def guard():
        calls.append(1)
        if len(calls) == 2:
            name = object_name if target == "object" else target
            (output / name).write_bytes(b"late mutation")

    with pytest.raises(ValueError, match="Output membership|Final output"):
        p.publish(output, {"case": raw}, {"argv": ["synthetic"]}, FakeWriter, guard)
    assert len(calls) == 2


def test_content_addressed_output_and_command(tmp_path):
    out = tmp_path / "packet"
    result = p.publish(
        out, {"case": b'{"source":"complete"}'}, {"argv": ["synthetic"]}, FakeWriter, lambda: None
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
        "owner_sha256": case["current_owner_sha256"],
        "disposition": "LIMITED_PREPARATION",
        "scope": "declared source material identity only",
        "reason": "Whole source identity at supplied form scope",
        "limits": ["No native approval; unresolved quantity"],
        "evidence": ["captured:exact"],
    }

    def doc(role):
        return {
            "schema": "mim-cohort-decisions/v1",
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

    writer = types.SimpleNamespace(state=state, identity=FakeWriter.identity)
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
    }
    manifest_path = tmp_path / "cohort.json"
    manifest_path.write_bytes(p.canonical_json(manifest))
    # Dedicated pure controls above exercise these external/runtime branches.
    monkeypatch.setattr(p, "check_git", lambda _: None)
    monkeypatch.setattr(p, "check_runtime", lambda *_: None)
    actual = p.run(manifest_path, ref(manifest_path)["sha256"])
    packet_ref = ref(tmp_path / "packet" / "MANIFEST.json")
    assert actual["manifest_sha256"] == packet_ref["sha256"]
    objects, _ = p.packet_objects(packet_ref)
    conservation = p.read_json(objects["conservation"])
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
    assert p.read_json(paired_objects["comparison"])["pairs"][0]["disposition"] == "WITHHOLD"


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
            case_id="kg:one", case_sha256=assembled["cases"][0]["case_sha256"], owner_sha256=None
        )
    with pytest.raises(ValueError, match="Unresolved owner"):
        p.pair_decisions("f" * 64, assembled["cases"], a, b)
