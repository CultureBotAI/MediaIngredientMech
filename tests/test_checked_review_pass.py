"""Bounded parser and strict-input regressions for the read-only v7 qualification."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from mediaingredientmech.curate import checked_review_pass as candidate
from mediaingredientmech.curate import stable_id_adoption as api
from mediaingredientmech.curate.review_metrics import Measurements


@pytest.fixture
def sample(tmp_path):
    root = tmp_path.resolve()
    capture = SimpleNamespace(files={}, root=root)
    project = Path(__file__).resolve().parents[1]
    for name in candidate.PINS:
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        raw = (project / name).read_bytes()
        path.write_bytes(raw)
        capture.files[name] = (raw, None)
    pins = {}
    inputs = api.Inputs(root)
    pairs = []
    for i in range(9):
        base = f"reviews/structured/review-{i}/review."
        (root / base).parent.mkdir(parents=True)
        for ext in ("yaml", "md"):
            name = base + ext
            (root / name).write_bytes(ext.encode())
            pins[name] = api.sha(inputs.read(name))
        pairs.append((base + "yaml", b"yaml", b"md", root / candidate.SCHEMA))
    loaded = SimpleNamespace(inputs=inputs, request={"review_inputs": pins})
    calls = []

    def parse(*args):
        calls.append(args[0])
        return {"path": args[0]}

    native = SimpleNamespace(
        parse_review_bundle=parse, source_provenance=lambda root, r: len(calls)
    )
    capture.script = lambda name: native

    def create():
        return candidate._Reader(api, capture, loaded, Measurements())

    return SimpleNamespace(
        reader=create(),
        create=create,
        pairs=pairs,
        calls=calls,
        root=root,
        loaded=loaded,
        capture=capture,
    )


def test_lru_capacity_path_separation_and_fresh_pass(sample):
    reader = sample.reader
    for i in (*range(8), 0, 8, 0, 1):
        args = sample.pairs[i]
        assert reader.parse_review_bundle(*args) == {"path": args[0]}
    assert len(sample.calls) == reader.misses == 10
    assert len(reader.entries) == reader.high_water == 8
    assert reader.hits == 2
    sample.create().parse_review_bundle(*sample.pairs[0])
    assert len(sample.calls) == 11


@pytest.mark.parametrize("which", ["yaml", "md", candidate.PARSER, candidate.SCHEMA])
def test_late_disk_change_rejected_on_hit(sample, which):
    reader = sample.reader
    args = sample.pairs[0]
    reader.parse_review_bundle(*args)
    path = sample.root / which
    if which in ("yaml", "md"):
        path = (sample.root / args[0]).with_suffix("." + which)
    path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        reader.parse_review_bundle(*args)
    assert reader.hits == 0 and reader.misses == 1


@pytest.mark.parametrize("position", [1, 2, 3])
def test_hit_rechecks_supplied_bytes_and_schema_path(sample, position):
    args = list(sample.pairs[0])
    sample.reader.parse_review_bundle(*args)
    args[position] = b"changed" if position < 3 else sample.root / "unused"
    with pytest.raises(ValueError):
        sample.reader.parse_review_bundle(*args)
    assert sample.reader.hits == 0


def test_invalid_parse_never_cached(sample):
    reader = sample.reader

    def fail(*args):
        raise ValueError("rejected")

    reader.native.parse_review_bundle = fail
    for _ in range(2):
        with pytest.raises(ValueError, match="rejected"):
            reader.parse_review_bundle(*sample.pairs[0])
    assert not reader.entries and reader.metrics.totals["native_parse"]["failed"] == 2


def test_cached_nested_values_are_private_on_misses_and_hits(sample):
    reader = sample.reader
    reader.native.parse_review_bundle = lambda *args: {"reviews": [{"status": "held"}]}
    for _ in range(3):
        report = reader.parse_review_bundle(*sample.pairs[0])
        assert report["reviews"][0]["status"] == "held"
        report["reviews"][0]["status"] = "changed"
    assert (reader.hits, reader.misses) == (2, 1)


def test_failed_ninth_parse_keeps_all_valid_entries(sample):
    reader = sample.reader
    for args in sample.pairs[:8]:
        reader.parse_review_bundle(*args)
    initial = list(reader.entries)

    def reject(*args):
        raise ValueError("invalid ninth review")

    reader.native.parse_review_bundle = reject
    with pytest.raises(ValueError, match="invalid ninth"):
        reader.parse_review_bundle(*sample.pairs[8])
    assert list(reader.entries) == initial
    assert reader.parse_review_bundle(*sample.pairs[0])["path"] == sample.pairs[0][0]


def test_changed_markdown_during_parse(sample):
    reader = sample.reader
    args = sample.pairs[0]

    def replace(*args):
        (sample.root / args[0]).with_suffix(".md").write_bytes(b"new")
        return {}

    reader.native.parse_review_bundle = replace
    with pytest.raises(ValueError):
        reader.parse_review_bundle(*args)
    assert not reader.entries


def test_captured_source_and_unpinned_review_refused(sample):
    args = sample.pairs[0]
    sample.reader.parse_review_bundle(*args)
    sample.capture.files[candidate.PARSER] = (b"changed", None)
    with pytest.raises(ValueError, match="producer changed"):
        sample.reader.parse_review_bundle(*args)
    with pytest.raises(ValueError, match="unsupported captured producer"):
        sample.create()
    del sample.reader.pins[args[0]]
    with pytest.raises(ValueError, match="unbound review"):
        sample.reader.parse_review_bundle(*args)


def test_provenance_is_live_on_hit_and_no_public_rebinding(sample):
    reader = sample.reader
    original = api._CAPTURE
    private = candidate._private(api._reviews, _CAPTURE=reader)
    assert private.__code__ is api._reviews.__code__
    assert private.__kwdefaults__ == {"scientific": True}
    assert api._reviews.__globals__["_CAPTURE"] is original
    for status in ("git_commit_verified", "invalid"):
        reader.native.source_provenance = lambda root, report, status=status: status
        report = reader.parse_review_bundle(*sample.pairs[0])
        assert reader.source_provenance(sample.root, report) == status
    assert reader.metrics.totals["git_provenance"]["calls"] == 2
    assert reader.hits == 1


@pytest.mark.parametrize("rebind", ["_reviews", "_admitted", "require", "defaults"])
def test_reject_rebinding_before_any_progress(monkeypatch, rebind):
    capture = api._CAPTURE
    impl = capture.load("mediaingredientmech.curate.stable_id_adoption")
    if rebind == "defaults":
        monkeypatch.setattr(impl._reviews, "__kwdefaults__", {"scientific": False})
    else:
        monkeypatch.setattr(impl, rebind, lambda *args: None)
    loaded = SimpleNamespace(inputs=api.Inputs(capture.root))
    with pytest.raises(ValueError, match="changed admission binding"):
        candidate.validate_reviews(impl, capture, loaded, pytest.fail)


def test_native_admission_rejects_invalid_provenance_on_hit(monkeypatch):
    # Exercise the original _admitted and _reviews, with small synthetic parsed
    # reports over two real byte pairs. Only parsing and Git results are stubbed.
    capture = api._CAPTURE
    impl = capture.load("mediaingredientmech.curate.stable_id_adoption")
    original = (impl._reviews, impl._admitted, impl._CAPTURE)
    inputs = api.Inputs(capture.root)
    paths = sorted((capture.root / "reviews/structured").glob("*/review.yaml"))[:2]
    assert len(paths) == 2
    pairs = [str(path.relative_to(capture.root)) for path in paths]
    pins = {
        str(f.relative_to(capture.root)): api.sha(f.read_bytes())
        for path in paths
        for f in (path, path.with_name("review.md"))
    }
    ref = {"path": "MAPPING_SEMANTICS.md", "sha256": api.sha(inputs.read("MAPPING_SEMANTICS.md"))}
    request = {
        "context": ref,
        "payloads": ref.copy(),
        "eligibility_intake": ref,
        "review_inputs": pins,
    }
    payloads = [{"operation_id": k} for k in ("one", "two")]
    monkeypatch.setattr(
        inputs, "ref", lambda value: payloads if value is request["payloads"] else {}
    )
    row = {"disposition": "WITHHOLD_IDENTITY", "identity_holds": [], "other_holds": []}
    for role, path in zip(("primary", "skeptic"), pairs, strict=True):
        row[role] = {"path": path, "target_id": "target", "assessment_id": "assessment"}
    loaded = SimpleNamespace(
        inputs=inputs,
        request=request,
        context={},
        payloads=payloads,
        decisions={"one": row, "two": row},
    )
    dimensions = {
        "concept_disposition": row["disposition"],
        "concept_scope": "complete_source_and_duplicate_boundary",
        "residual_identity_holds": "[]",
        "residual_other_holds": "[]",
    }

    def parse(path, *args):
        return {
            "repository": api.REPOSITORY,
            "completion": "completed",
            "scientific_review": True,
            "source": {"inputs": [ref]},
            "scope": {"reviewed_target_ids": ["target"]},
            "reviewer": {
                "identity": path,
                "independence": "independent",
                "independence_basis": "separate",
            },
            "targets": [
                {
                    "target_id": "target",
                    "path": ref["path"],
                    "kind": "snapshot_row",
                    "selector": "one",
                    "semantic_digest": {
                        "algorithm": api.CLAIM_ALGORITHM,
                        "sha256": api.digest(payloads[0]),
                        "description": api.CLAIM_DESCRIPTION,
                    },
                    "owner_paths": [
                        {
                            "repository": api.REPOSITORY,
                            "path": ref["path"],
                            "role": "proposed pre-ID concept",
                        }
                    ],
                }
            ],
            "assessments": [
                {
                    "assessment_id": "assessment",
                    "target_ids": ["target"],
                    "area": "identity",
                    "dimensions": [{"name": k, "value": v} for k, v in dimensions.items()],
                }
            ],
        }

    readers = []
    create = candidate._Reader.__init__

    def configure(self, *args):
        create(self, *args)
        readers.append(self)
        self.native.parse_review_bundle = parse
        self.native.source_provenance = lambda root, report: {
            "status": "invalid" if self.hits else "working_tree_attestation"
        }

    monkeypatch.setattr(candidate._Reader, "__init__", configure)
    for _ in range(2):
        progress = []
        with pytest.raises(ValueError, match="invalid native provenance"):
            candidate.validate_reviews(impl, capture, loaded, progress.append)
        assert progress == payloads[:1]
        reader = readers[-1]
        assert (reader.misses, reader.hits, len(reader.entries)) == (2, 1, 0)
        assert (impl._reviews, impl._admitted, impl._CAPTURE) == original
    assert readers[0].native is not readers[1].native
    assert readers[0].native._schema_validator is not readers[1].native._schema_validator
    progress = []
    stats = candidate.validate_reviews(impl, capture, loaded, progress.append, pilot=True)
    assert progress == payloads[:1]
    assert (stats["hits"], stats["parses"]) == (0, 2)
