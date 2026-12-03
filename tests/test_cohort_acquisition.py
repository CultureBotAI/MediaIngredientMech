"""Finite acquisition contracts with producer-derived goldens; no real source runs."""

import csv
import io
import json
import os
import tarfile
from copy import deepcopy
from pathlib import Path

import pytest

from mediaingredientmech import cohort_packet as p
from tests import test_cohort_packet as packet_fixtures
from tests.test_cohort_packet import parent_binding, producer_shaped

reviewed_writer = packet_fixtures.reviewed_writer


@pytest.fixture(autouse=True)
def _fresh_acquisition_csv_state():
    """Model the fresh CLI process; restore other producer tests' shared state."""
    previous = csv.field_size_limit(131072)
    try:
        yield
    finally:
        csv.field_size_limit(previous)


def test_csv_fixture_restores_prior_producer_process_state():
    previous = csv.field_size_limit(1 << 30)
    scope = _fresh_acquisition_csv_state.__wrapped__()
    try:
        next(scope)
        assert csv.field_size_limit() == 131072
        scope.close()
        assert csv.field_size_limit() == 1 << 30
    finally:
        scope.close()
        csv.field_size_limit(previous)


def test_changed_initial_csv_limit_remains_refused(tmp_path):
    manifest, captured, _, _ = fixture()
    csv.field_size_limit(1 << 30)
    with pytest.raises(ValueError, match="CSV field limit changed"):
        acquire_fixture(tmp_path, manifest, captured)
    assert csv.field_size_limit() == 1 << 30


def test_csv_limit_change_during_acquisition_remains_refused(tmp_path, monkeypatch):
    manifest, captured, _, _ = fixture()
    original = p.acquire_occurrences

    def change_after_read(*args, **kwargs):
        result = original(*args, **kwargs)
        csv.field_size_limit(131073)
        return result

    monkeypatch.setattr(p, "acquire_occurrences", change_after_read)
    with pytest.raises(ValueError, match="CSV field limit changed during acquisition"):
        acquire_fixture(tmp_path, manifest, captured)
    assert csv.field_size_limit() == 131073


def tsv(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, list(rows[0]), delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def fixture(kind="base", root=None):
    # The native hashes come from committed producer fixtures, not acquisition code.
    selected, counts, _ = producer_shaped(kind)
    roster = deepcopy(selected["roster"][0])
    roster.update(source_label="Exact original source", native_selector={"reference_only": True})
    link = roster["eligible_same_path_pairs"][0]["historical_current_reference"]
    pair = {
        "pair_id": "pair-1",
        "historical_owner_path": link["historical_owner_path"],
        "before_sha256": link["historical_owner_sha256"],
        "after_sha256": link["current_owner"]["sha256"],
        "only_id_legacy_history_value_changes": "True",
        "old_history_prefix_preserved": "True",
        "additional_changed_fields": "",
    }
    case = selected["cases"][0]
    original = selected["decisions"][0]["complete_original_decision"]
    # Native binding-review decision shape independently verified for #1571.
    original.update(
        disposition="SUPPORTED",
        evidence_key="synthetic-evidence",
        owner_record=case["candidate"]["owner_record"],
        review_evidence="synthetic retained source",
    )
    captured = {}

    def ref(name, raw):
        path = str(root / "inputs" / name) if root else "/synthetic/" + name
        if root and name == "prior.json":
            path = str(root / "current-cm-source-science-synthetic" / "ROSTER.json")
        captured[path] = raw
        return {"path": path, "sha256": p.content_sha256(raw), "bytes": len(raw)}

    def obj(name, value):
        return ref(name, p.canonical_json(value))

    history = obj("history.json", [original])
    provenance = {"input": history, "pointer": "/0", "decision": deepcopy(original)}
    readiness = {
        **roster,
        "family": "cm",
        "historical_owner_candidates": [link],
        "historical_CM_decision": provenance,
        "historical_author_decisions": [],
        "accepted_complete_case_reconstruction": {"exact": True},
        "accepted_case_and_occurrence_payloads_preserved": True,
    }
    delta = {
        "source_position": 7,
        "source_id": roster["source_id"],
        "readiness_index_pointer": "/0",
        "owner_pair_ids": ["pair-1"],
    }
    coverage = {
        "case_id": case["case_id"],
        "exact_reconstruction": True,
        "full_case_sha256": roster["accepted_case_sha256"],
        "occurrence_count": 1,
        "lanes": roster["expected_lanes"],
    }
    owner = selected["owners"][0]
    for side in ("before", "after"):
        pin = owner["complete_delta"][side]
        if root:
            pin["path"] = str(root / "inputs" / (side + ".yaml"))
        captured[pin["path"]] = owner[side + "_raw_utf8"].encode()
    row = deepcopy(selected["historical_bindings"]["rows"][0]["binding_row"])
    row = {key: row[key] for key in p.BINDING_COLUMNS}
    row["disposition"] = "SUPPORTED"
    other = dict(row, case_id="other-original-case", disposition="WITHHOLD")
    raw_tables = {
        "dispositions": tsv([row, other]),
        "supported": tsv([row]),
        "withheld": tsv([other]),
    }
    filenames = {
        "dispositions": "binding-dispositions.tsv",
        "supported": "supported-bindings.tsv",
        "withheld": "withheld-bindings.tsv",
    }
    files = {
        filenames[k]: {"sha256": p.content_sha256(v), "bytes": len(v)}
        for k, v in raw_tables.items()
    }
    reviewed = {"files": files, "counts": {"SUPPORTED": 1, "WITHHOLD": 1}}
    reviewed_ref = obj("binding-manifest.json", reviewed)
    package = {
        "files": {"consumer/reviewed/" + k: v for k, v in files.items()},
        "reviewed_path": "reviewed",
        "reviewed_sha256": reviewed_ref["sha256"],
    }
    recipe = selected["recipes"]
    producer = {
        "inputs": {
            k.removeprefix("data/normalized_yaml/"): {key: v[key] for key in ("sha256", "bytes")}
            for k, v in recipe.items()
        }
    }
    values = {
        "readiness": [readiness],
        "delta_index": [delta],
        "coverage": [coverage],
        "case_packet": {"cases": [case]},
        "recipe_manifest": producer,
        "owner_deltas": [owner["complete_delta"] | {"pair_id": "pair-1"}],
        "routes": {"rows": selected["routes"]},
        "binding_package": package,
    }
    inputs = {k: obj(k + ".json", v) for k, v in values.items()}
    inputs.update({k: ref(k + ".tsv", v) for k, v in raw_tables.items()})
    inputs["binding_manifest"] = reviewed_ref
    inputs["pair_index"] = ref("pair-index.tsv", tsv([pair]))
    prior = obj("prior.json", [{"source_position": 6}])
    occurrence = selected["occurrences"]["rows"][0]["row"]
    # Native held and ordinary tables are separate; never normalize one into the other.
    table = tsv([occurrence])
    empty = tsv([occurrence]).split(b"\n", 1)[0] + b"\n"
    stream_refs = {
        "occurrences": ref("ordinary.tsv", empty if kind == "held" else table),
        "held_occurrences": ref("held.tsv", table) if kind == "held" else None,
    }
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w:gz") as tar:
        for name, item in recipe.items():
            contents = item["raw_utf8"].encode()
            member = tarfile.TarInfo("producer/" + name)
            member.size = len(contents)
            tar.addfile(member, io.BytesIO(contents))
    stream_refs["recipes"] = ref("recipes.tar.gz", archive.getvalue())
    spec = {
        "policy": p.ACQUIRE_POLICY,
        "lower_bound_exclusive": 6,
        "exclusions": {
            "root": str(root) if root else "/synthetic",
            "rosters": [prior],
            "acquired": [],
        },
        "carriers": stream_refs,
        "historical_documents": [history],
        "historical_owners": [owner["complete_delta"]["before"]],
        "archive_prefix": "producer/",
    }
    manifest = {
        "positions": [7],
        "inputs": inputs,
        "acquisition": spec,
        "expected": {"cases": 1, "bindings": 2, "supported": 1, "withheld": 1},
        "current_owners": [owner["complete_delta"]["after"]],
    }
    return manifest, captured, selected, counts


class SyntheticHeldSource:
    """Test-only fd source; production uses the already reviewed Source class."""

    def __init__(self, path, raw):
        path.write_bytes(raw)
        self.path, self.expected = path, raw
        self.fd = os.open(path, os.O_RDONLY)

    def check(self):
        assert self.path.read_bytes() == self.expected

    def read(self, retain):
        self.check()
        return self.expected if retain else None


def acquire_fixture(tmp_path, manifest, captured):
    sources = {}
    try:
        for n, ref in enumerate(manifest["acquisition"]["carriers"].values()):
            if ref is not None:
                sources[ref["path"]] = SyntheticHeldSource(tmp_path / str(n), captured[ref["path"]])
        return p.acquire_selected(manifest, captured, sources)
    finally:
        for source in sources.values():
            os.close(source.fd)


@pytest.mark.parametrize("kind", ["base", "variant", "context", "held"])
def test_complete_producer_shaped_acquisition(tmp_path, kind):
    manifest, captured, original, expected = fixture(kind)
    selected, conserved = acquire_fixture(tmp_path, manifest, captured)
    assert conserved["counts"] == expected
    assert selected["cases"] == original["cases"]
    assert selected["occurrences"]["rows"][0]["row"] == original["occurrences"]["rows"][0]["row"]
    assert (
        selected["decisions"][0]["complete_original_decision"]
        == original["decisions"][0]["complete_original_decision"]
    )
    assert selected["historical_bindings"]["current_owner_selected"] is None
    assert selected["historical_bindings"]["science_approval"] is False


@pytest.mark.parametrize(
    "mutation", ["missing", "extra", "changed", "native_hash", "coordinate", "presence"]
)
def test_selected_occurrence_mutations_refuse(tmp_path, mutation):
    manifest, captured, _, _ = fixture()
    key = manifest["acquisition"]["carriers"]["occurrences"]["path"]
    rows = p.tsv_rows(captured[key])
    if mutation == "missing":
        captured[key] = captured[key].split(b"\n", 1)[0] + b"\n"
    elif mutation == "extra":
        captured[key] = tsv(rows + rows)
    else:
        field = {
            "changed": "preferred_term",
            "native_hash": "source_text",
            "coordinate": "source_row",
            "presence": "counts_as_presence",
        }[mutation]
        rows[0][field] = "false" if mutation == "presence" else "changed"
        captured[key] = tsv(rows)
    with pytest.raises((ValueError, KeyError)):
        acquire_fixture(tmp_path, manifest, captured)


@pytest.mark.parametrize(
    "mutation",
    ["decision", "history", "owner_pin", "recipe", "partition", "cells", "selection", "exclusion"],
)
def test_incomplete_payload_history_and_wrong_pins_refuse(tmp_path, mutation):
    manifest, captured, _, _ = fixture()
    if mutation == "decision":
        captured[manifest["acquisition"]["historical_documents"][0]["path"]] = b"[]"
    elif mutation == "history":
        ref = manifest["acquisition"]["historical_owners"][0]
        captured[ref["path"]] += b"curation_history: []\n"
    elif mutation == "owner_pin":
        manifest["current_owners"][0]["sha256"] = "0" * 64
    elif mutation == "recipe":
        ref = manifest["inputs"]["recipe_manifest"]
        captured[ref["path"]] = b'{"inputs":{}}'
    elif mutation in {"partition", "cells"}:
        key = manifest["inputs"]["supported"]["path"]
        rows = p.tsv_rows(captured[key])
        if mutation == "cells":
            rows[0].pop("review_reason")
        else:
            rows[0]["disposition"] = "WITHHOLD"
        captured[key] = tsv(rows)
    elif mutation == "selection":
        manifest["positions"] = [8]
    else:
        key = manifest["acquisition"]["exclusions"]["rosters"][0]["path"]
        captured[key] = b'[{"source_position":6},{"source_position":7}]'
    with pytest.raises((ValueError, KeyError, IndexError)):
        acquire_fixture(tmp_path, manifest, captured)


@pytest.mark.parametrize("mode", ["missing", "duplicate", "symlink", "wrong_bytes"])
def test_selected_archive_members_refuse(mode):
    manifest, captured, selected, _ = fixture()
    producer = json.loads(captured[manifest["inputs"]["recipe_manifest"]["path"]])
    name, item = next(iter(selected["recipes"].items()))
    archive = io.BytesIO()
    with tarfile.open(fileobj=archive, mode="w:gz") as tar:
        for _ in range(0 if mode == "missing" else 2 if mode == "duplicate" else 1):
            member = tarfile.TarInfo("producer/" + name)
            raw = item["raw_utf8"].encode()
            if mode == "wrong_bytes":
                raw = b"x" * len(raw)
            member.size = len(raw)
            if mode == "symlink":
                member.type = tarfile.SYMTYPE
                member.linkname = "elsewhere"
            tar.addfile(member, io.BytesIO(raw))
    archive.seek(0)
    with pytest.raises((ValueError, KeyError)):
        p.acquire_recipes(archive, selected["cases"], producer, "producer/")


def test_ignored_inclusive_exclusion_namespace(tmp_path):
    root = tmp_path / "current-cm-source-science-example"
    root.mkdir()
    (root / ".gitignore").write_text("ROSTER.json\n")
    roster = root / "ROSTER.json"
    roster.write_text("[]")
    spec = {
        "exclusions": {"root": str(tmp_path), "rosters": [{"path": str(roster)}], "acquired": []}
    }
    p.check_acquisition_namespace(spec, tmp_path / "future")
    hidden = root / ".hidden"
    hidden.mkdir()
    (hidden / "ROSTER.json").write_text("[]")
    with pytest.raises(ValueError, match="namespace"):
        p.check_acquisition_namespace(spec, tmp_path / "future")


def test_metadata_boolean_count_is_not_an_integer(tmp_path):
    manifest, captured, _, _ = fixture()
    for role in ("readiness", "coverage"):
        path = manifest["inputs"][role]["path"]
        data = p.read_json(captured[path])
        data[0]["occurrence_count"] = True
        captured[path] = p.canonical_json(data)
    with pytest.raises(ValueError, match="selected occurrence count"):
        acquire_fixture(tmp_path, manifest, captured)


@pytest.mark.parametrize(
    "field",
    [
        "case_id",
        "disposition",
        "evidence_key",
        "owner_record",
        "review_evidence",
        "review_reason",
        "row_sha256",
    ],
)
def test_original_historical_decision_must_equal_complete_snapshot(tmp_path, field):
    manifest, captured, _, _ = fixture()
    ref = manifest["acquisition"]["historical_documents"][0]
    original = p.read_json(captured[ref["path"]])
    original[0][field] = "WITHHOLD" if field == "disposition" else "changed"
    raw = p.canonical_json(original)
    captured[ref["path"]] = raw
    ref.update(sha256=p.content_sha256(raw), bytes=len(raw))
    readiness_ref = manifest["inputs"]["readiness"]
    readiness = p.read_json(captured[readiness_ref["path"]])
    readiness[0]["historical_CM_decision"]["input"] = dict(ref)
    captured[readiness_ref["path"]] = p.canonical_json(readiness)
    readiness_ref.update(
        sha256=p.content_sha256(captured[readiness_ref["path"]]),
        bytes=len(captured[readiness_ref["path"]]),
    )
    with pytest.raises(ValueError, match="Original historical decision differs"):
        acquire_fixture(tmp_path, manifest, captured)


def test_historical_wrong_pointer_refuses_and_author_disagreement_is_preserved(tmp_path):
    manifest, captured, _, _ = fixture()
    ref = manifest["acquisition"]["historical_documents"][0]
    originals = p.read_json(captured[ref["path"]])
    originals.append(
        dict(originals[0], disposition="WITHHOLD", review_reason="Distinct author's hold")
    )
    raw = p.canonical_json(originals)
    captured[ref["path"]] = raw
    ref.update(sha256=p.content_sha256(raw), bytes=len(raw))
    rr = manifest["inputs"]["readiness"]
    readiness = p.read_json(captured[rr["path"]])
    readiness[0]["historical_CM_decision"]["input"] = dict(ref)
    readiness[0]["historical_author_decisions"] = [
        {"input": dict(ref), "pointer": "/1", "disposition": "WITHHOLD"}
    ]
    captured[rr["path"]] = p.canonical_json(readiness)
    rr.update(sha256=p.content_sha256(captured[rr["path"]]), bytes=len(captured[rr["path"]]))
    selected, conserved = acquire_fixture(tmp_path, manifest, captured)
    assert [x["complete_original_decision"] for x in selected["decisions"]] == originals
    assert conserved["counts"]["historical_decisions"] == 2
    readiness[0]["historical_CM_decision"]["pointer"] = "/1"
    captured[rr["path"]] = p.canonical_json(readiness)
    rr.update(sha256=p.content_sha256(captured[rr["path"]]), bytes=len(captured[rr["path"]]))
    with pytest.raises(ValueError, match="Original historical decision differs"):
        acquire_fixture(tmp_path, manifest, captured)


def test_selected_historical_partition_must_satisfy_acquisition_policy(tmp_path):
    manifest, captured, _, _ = fixture()
    full = p.tsv_rows(captured[manifest["inputs"]["dispositions"]["path"]])
    full[0]["disposition"], full[1]["disposition"] = "WITHHOLD", "SUPPORTED"
    # Preserve complete 2 = 1 + 1 partition and all correct content pins.
    reviewed = p.read_json(captured[manifest["inputs"]["binding_manifest"]["path"]])
    package = p.read_json(captured[manifest["inputs"]["binding_package"]["path"]])
    for role, rows, basename in (
        ("dispositions", full, "binding-dispositions.tsv"),
        ("supported", [full[1]], "supported-bindings.tsv"),
        ("withheld", [full[0]], "withheld-bindings.tsv"),
    ):
        raw = tsv(rows)
        ref = manifest["inputs"][role]
        captured[ref["path"]] = raw
        ref.update(sha256=p.content_sha256(raw), bytes=len(raw))
        pin = {key: ref[key] for key in ("sha256", "bytes")}
        reviewed["files"][basename] = pin
        package["files"]["consumer/reviewed/" + basename] = pin
    rr = manifest["inputs"]["binding_manifest"]
    raw = p.canonical_json(reviewed)
    captured[rr["path"]] = raw
    rr.update(sha256=p.content_sha256(raw), bytes=len(raw))
    package["reviewed_sha256"] = rr["sha256"]
    pr = manifest["inputs"]["binding_package"]
    raw = p.canonical_json(package)
    captured[pr["path"]] = raw
    pr.update(sha256=p.content_sha256(raw), bytes=len(raw))
    with pytest.raises(ValueError, match="Historical partition violates acquisition policy"):
        acquire_fixture(tmp_path, manifest, captured)


def test_real_held_carrier_changed_bytes_and_final_state_refuse(
    tmp_path, reviewed_writer
):  # noqa: F811
    parent = tmp_path / "parent"
    parent.mkdir(mode=0o700)
    path = tmp_path / "carrier"
    path.write_bytes(b"complete source\n")
    ref = {
        "path": str(path),
        "sha256": p.content_sha256(path.read_bytes()),
        "state": reviewed_writer.state(path.lstat()),
        "ancestors": parent_binding(path, reviewed_writer)["ancestors"],
    }
    tree = reviewed_writer.HeldPaths([ref], parent_binding(parent, reviewed_writer))
    source = reviewed_writer.Source(tree, ref)
    try:
        with p.acquisition_stream(source) as stream:
            assert stream.read() == b"complete source\n"
        with pytest.raises(reviewed_writer.Refusal, match="source state changed"):
            with p.acquisition_stream(source) as stream:
                stream.read()
                path.write_bytes(b"changed source!\n")
    finally:
        source.close()
        tree.close()


@pytest.mark.parametrize(
    "mode",
    [
        "complete",
        "wrong_manifest",
        "wrong_carrier_pin",
        "source_drift",
        "extra_roster",
        "unsafe_output",
        "namespace_early_source",
        "namespace_late_source",
        "namespace_late_runtime",
        "namespace_late_ancestry",
        "namespace_late_output",
        "namespace_late_parent",
        "namespace_late_member",
    ],
)
def test_acquisition_uses_shared_held_publication_lifecycle(
    tmp_path, monkeypatch, reviewed_writer, mode
):  # noqa: F811
    manifest, captured, _, expected = fixture(root=tmp_path)
    for path, raw in captured.items():
        target = Path(path)
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        target.write_bytes(raw)
    parent = tmp_path / "current-cohort-acquisition-synthetic"
    parent.mkdir(mode=0o700)

    def ref(path):
        raw = path.read_bytes()
        return {"path": str(path), "sha256": p.content_sha256(raw), "bytes": len(raw)}

    writer_ref = ref(Path(os.environ["MIM_PACKET_TEST_WRITER"]))
    code = [
        ref(Path(m.__file__).absolute())
        for name, m in p.sys.modules.copy().items()
        if name.startswith("mediaingredientmech") and getattr(m, "__file__", None)
    ]
    manifest.update(
        schema=p.SCHEMA,
        contract=p.ACQUIRE_CONTRACT,
        cohort_id="SYNTHETIC",
        authority={"declarations": [], "documents": [], "tables": []},
        provenance=[],
        code=code,
        output=str(parent / "packet"),
        output_parent=parent_binding(parent, reviewed_writer),
    )
    if mode == "wrong_carrier_pin":
        manifest["acquisition"]["carriers"]["occurrences"]["sha256"] = "0" * 64
    refs = p.all_content_refs(manifest) + [writer_ref]
    refs += [r for r in manifest["acquisition"]["carriers"].values() if r is not None]
    runtime = {"physical": writer_ref}
    if mode == "namespace_late_runtime":
        runtime_link = tmp_path / "synthetic-runtime-link"
        runtime_link.symlink_to("original-synthetic-target")
        physical = ref(Path(p.sys.executable).resolve())
        runtime = {
            "physical": physical,
            "links": [
                {
                    "path": str(runtime_link),
                    "link_text": "original-synthetic-target",
                    "state": reviewed_writer.state(runtime_link.lstat()),
                    "ancestors": parent_binding(runtime_link, reviewed_writer)["ancestors"],
                }
            ],
        }
        refs.append(physical)
    metadata = [
        {
            "path": r["path"],
            "sha256": r["sha256"],
            "state": reviewed_writer.state(Path(r["path"]).lstat()),
            "ancestors": parent_binding(Path(r["path"]), reviewed_writer)["ancestors"],
        }
        for r in {r["path"]: r for r in refs}.values()
    ]
    manifest["freshness"] = {
        "writer": writer_ref,
        "metadata": metadata,
        "git": {"root": str(tmp_path / "authoritative"), "index": writer_ref, "installed": None},
        "runtime": runtime,
    }
    monkeypatch.setattr(p, "check_git", lambda _: None)
    monkeypatch.setattr(p, "check_runtime", lambda *_: None)
    if mode != "namespace_late_runtime":
        monkeypatch.setattr(p, "check_runtime_links", lambda *_: None)
    namespace_calls = []
    if mode.startswith("namespace_"):
        original_namespace = p.check_acquisition_namespace

        def mutate_after_namespace(spec, output):
            original_namespace(spec, output)
            namespace_calls.append(len(namespace_calls) + 1)
            if len(namespace_calls) != (3 if mode == "namespace_early_source" else 4):
                return
            packet = Path(output)
            if mode.endswith("source"):
                Path(manifest["inputs"]["case_packet"]["path"]).write_bytes(b"{}")
            elif mode.endswith("runtime"):
                runtime_link.unlink()
                runtime_link.symlink_to("changed-synthetic-target")
            elif mode.endswith("ancestry"):
                inputs = tmp_path / "inputs"
                inputs.rename(tmp_path / "original-inputs")
                inputs.mkdir(mode=0o700)
            elif mode.endswith("output"):
                (packet / "MANIFEST.json").write_bytes(b"{}")
            elif mode.endswith("parent"):
                packet.rename(packet.parent / "original-packet")
                packet.mkdir(mode=0o700)
            else:
                (packet / "extra").write_bytes(b"unexpected member")

        monkeypatch.setattr(p, "check_acquisition_namespace", mutate_after_namespace)
    if mode in {"source_drift", "extra_roster"}:
        original = p.acquire_occurrences

        def late(stream, cases, **kwargs):
            result = original(stream, cases, **kwargs)
            if mode == "source_drift":
                Path(manifest["inputs"]["case_packet"]["path"]).write_bytes(b"{}")
            else:
                new = tmp_path / "current-cm-source-science-new"
                new.mkdir()
                (new / "ROSTER.json").write_bytes(b"[]")
            return result

        monkeypatch.setattr(p, "acquire_occurrences", late)
    if mode == "unsafe_output":
        manifest["output"] = str(parent / ".." / "escape")
    path = tmp_path / "cohort.json"
    path.write_bytes(p.canonical_json(manifest))
    pin = "0" * 64 if mode == "wrong_manifest" else ref(path)["sha256"]
    if mode != "complete":
        with pytest.raises((ValueError, RuntimeError)) as failure:
            p.run_acquire(path, pin)
        assert any(
            message in str(failure.value)
            for message in (
                "Input differs",
                "source digest changed",
                "source state changed",
                "namespace changed",
                "namespace ancestry changed",
                "Canonical absolute output required",
                "Output parent binding differs",
                "Runtime link changed",
                "directory",
                "output final state changed",
                "Final output membership changed",
            )
        )
        if mode.startswith("namespace_"):
            assert namespace_calls[-1] == (3 if mode == "namespace_early_source" else 4)
            assert (parent / "packet").is_dir()  # Failed partial evidence is retained.
        else:
            assert not (parent / "packet").exists()
        return
    result = p.run_acquire(path, pin)
    objects, _ = p.packet_objects(ref(parent / "packet" / "MANIFEST.json"))
    assert p.read_private_json(objects["conservation"])["counts"] == expected
    assert p.read_json(objects["acquisition_scope"])["independent_actual_audit_required"] is True
    assert result["source_approval"] is False and result["native_R"] is None
