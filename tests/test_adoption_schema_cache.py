"""Real captured-script/cache controls using only synthetic native entry points."""

import gc
import importlib.util
import json
import shutil
import subprocess
import sys
import weakref
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from linkml.generators.jsonschemagen import JsonSchemaGenerator

from tests import test_record_review_contract as contract

reviews = contract.reviews
sample = contract.sample

ROOT = Path(__file__).resolve().parents[1]
LOADER = "src/mediaingredientmech/curate/adoption_producer.py"
SCRIPT = "scripts/record_review.py"
SCHEMA = "schema/record_review.yaml"


def command(root, *args):
    return subprocess.run(
        ["git", *args], cwd=root, check=True, capture_output=True, timeout=30
    ).stdout


@pytest.fixture
def factory(tmp_path):
    spec = importlib.util.spec_from_file_location("schema_cache_fixture_loader", ROOT / LOADER)
    loader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loader)
    # Exercise the real Capture implementation and all its source/Git/runtime
    # checks without loading any native operation or campaign fixture.
    loader.MODULES = (loader.ENTRY,)
    made = []

    def create(*, other_script=False):
        root = tmp_path / f"producer-{len(made)}"
        root.mkdir()
        for name in (
            loader.LOADER,
            loader.BASE,
            "MAPPING_SEMANTICS.md",
            *loader.SCRIPTS,
            *loader.SCHEMAS,
            "uv.lock",
            "pyproject.toml",
            ".python-version",
        ):
            dest = root / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
        entry = root / ("src/" + loader.ENTRY.replace(".", "/") + ".py")
        entry.write_text("FIXTURE_ONLY = True\n")
        if other_script:
            (root / "scripts/verify_roundtrip.py").write_text("FIXTURE_ONLY_SCRIPT = True\n")
        for args in (
            ("init",),
            ("config", "user.name", "Synthetic Capture fixture"),
            ("config", "user.email", "fixture@example.invalid"),
            ("add", "."),
            ("commit", "-m", "Captured-schema fixture"),
        ):
            command(root, *args)
        capture, implementation = loader.load(root, (root / LOADER).read_bytes())
        assert implementation.FIXTURE_ONLY is True
        made.append(capture)
        return capture

    return create


@pytest.fixture
def generated(monkeypatch):
    calls = []
    original = JsonSchemaGenerator.serialize

    def counted(self, *args, **kwargs):
        calls.append(self)
        return original(self, *args, **kwargs)

    monkeypatch.setattr(JsonSchemaGenerator, "serialize", counted)
    return calls


def schema(capture):
    return capture.files[SCHEMA][0].decode("utf-8")


def test_one_generation_fresh_modules_and_validators(factory, generated):
    capture = factory()
    modules = [capture.script(SCRIPT) for _ in range(3)]
    validators = [module._schema_validator(schema(capture)) for module in modules]
    assert len(generated) == 1
    assert len({id(module) for module in modules}) == 3
    assert len({id(validator) for validator in validators}) == 3
    assert validators[0].schema == validators[1].schema == validators[2].schema
    assert modules[0]._schema_validator(schema(capture)) is validators[0]
    assert modules[0]._schema_validator.cache_info().hits == 1


def test_caller_module_class_and_validator_mutations_do_not_escape(factory, generated):
    capture = factory()
    first = capture.script(SCRIPT)
    cached = capture._review_schema_json
    first._schema_validator(schema(capture)).schema.clear()
    first.ReviewError = RuntimeError
    first.VERSION = "caller changed"
    first._schema_validator = lambda _: "caller result"
    first.JsonSchemaGenerator = object
    second = capture.script(SCRIPT)
    assert second.VERSION == "1.0.0"
    assert second.ReviewError is not RuntimeError
    assert second._schema_validator(schema(capture)).schema
    with pytest.raises(second.ReviewError):
        second.validate_review({})
    assert capture._review_schema_json == cached
    assert len(generated) == 1


def test_independent_captures_never_reuse_schema_or_mutable_authority(factory, generated):
    first, second = factory(), factory()
    a, b = first.script(SCRIPT), second.script(SCRIPT)
    assert len(generated) == 2
    assert first.root != second.root and first.prefix != second.prefix
    assert a.ReviewError is not b.ReviewError
    assert a._schema_validator(schema(first)) is not b._schema_validator(schema(second))
    assert first._review_schema_json == second._review_schema_json


def test_alternate_schema_never_populates_capture_cache(factory, generated):
    capture = factory()
    first = capture.script(SCRIPT)
    cached = capture._review_schema_json
    alternate = schema(capture).replace(
        "id: https://w3id.org/claw/record-review", "id: https://example.org/alternate"
    )
    # A harmless appended comment guarantees distinct text without changing shape.
    alternate += "\n# Independent schema text\n"
    first._schema_validator(alternate)
    capture.script(SCRIPT)._schema_validator(alternate)
    assert len(generated) == 3
    assert capture._review_schema_json == cached


def test_changed_captured_schema_cannot_reuse_an_old_generation(factory):
    capture = factory()
    capture.script(SCRIPT)
    raw, identity = capture.files[SCHEMA]
    capture.files[SCHEMA] = (raw + b"\n# changed captured text\n", identity)
    with pytest.raises(ValueError, match="captured review schema changed"):
        capture.script(SCRIPT)


@pytest.mark.parametrize("kind", ["script", "schema", "base", "same-byte-inode", "git", "runtime"])
@pytest.mark.parametrize("use", ["script", "warm-validator"])
def test_original_currentness_boundary_refuses_warm_cache_drift(factory, monkeypatch, kind, use):
    capture = factory()
    module = capture.script(SCRIPT)
    module._schema_validator(schema(capture))
    cached = capture._review_schema_json
    if kind in {"script", "schema", "base"}:
        path = (
            capture.root
            / {
                "script": SCRIPT,
                "schema": SCHEMA,
                "base": "src/mediaingredientmech/export/source_producer.py",
            }[kind]
        )
        path.write_bytes(path.read_bytes() + b"\n# changed\n")
    elif kind == "same-byte-inode":
        path = capture.root / SCRIPT
        replacement = capture.root / "replacement.py"
        replacement.write_bytes(path.read_bytes())
        assert replacement.stat().st_ino != path.stat().st_ino
        replacement.replace(path)
    elif kind == "git":
        command(capture.root, "commit", "--allow-empty", "-m", "Changed context")
    else:
        monkeypatch.setitem(
            capture.verify.__func__.__globals__, "runtime", lambda: {"changed": True}
        )
    with pytest.raises(ValueError, match="changed"):
        if use == "script":
            capture.script(SCRIPT)
        else:
            module._schema_validator(schema(capture))
        # script() historically executes captured buffers; the native operation
        # checks Capture separately. Cache reuse must not cache this verdict.
        capture.verify()
    assert capture._review_schema_json == cached


def test_failed_generation_does_not_cache_a_result(factory, monkeypatch):
    capture = factory()
    original = JsonSchemaGenerator.serialize

    def fail(*args, **kwargs):
        raise RuntimeError("synthetic schema generation failure")

    monkeypatch.setattr(JsonSchemaGenerator, "serialize", fail)
    with pytest.raises(RuntimeError, match="synthetic"):
        capture.script(SCRIPT)
    assert capture._review_schema_json is None
    monkeypatch.setattr(JsonSchemaGenerator, "serialize", original)
    assert capture.script(SCRIPT)._schema_validator(schema(capture)).schema


def test_mutation_during_generation_refuses_before_cache_install(factory, monkeypatch):
    capture = factory()
    original = JsonSchemaGenerator.serialize

    def changed(self, *args, **kwargs):
        result = original(self, *args, **kwargs)
        path = capture.root / SCHEMA
        path.write_bytes(path.read_bytes() + b"\n# late drift\n")
        return result

    monkeypatch.setattr(JsonSchemaGenerator, "serialize", changed)
    with pytest.raises(ValueError, match="changed"):
        capture.script(SCRIPT)
    assert capture._review_schema_json is None


def test_original_boundary_catches_mutation_during_cached_construction(factory, monkeypatch):
    capture = factory()
    module = capture.script(SCRIPT)
    original = module.validator_for

    def changed(value):
        result = original(value)
        path = capture.root / SCRIPT
        path.write_bytes(path.read_bytes() + b"\n# late drift\n")
        return result

    monkeypatch.setattr(module, "validator_for", changed)
    with pytest.raises(ValueError, match="changed"):
        module._schema_validator(schema(capture))
        capture.verify()


def test_concurrent_calls_share_only_one_immutable_generation(factory, generated):
    capture = factory()
    with ThreadPoolExecutor(max_workers=3) as pool:
        modules = list(pool.map(lambda _: capture.script(SCRIPT), range(3)))
    assert len(generated) == 1
    assert len({id(module) for module in modules}) == 3
    assert len({id(module._schema_validator(schema(capture))) for module in modules}) == 3


def test_cache_does_not_retain_previous_script_modules_or_validators(factory):
    capture = factory()
    first = capture.script(SCRIPT)
    first_validator = first._schema_validator(schema(capture))
    module_ref, validator_ref = weakref.ref(first), weakref.ref(first_validator)
    expected_name = first.__name__
    second = capture.script(SCRIPT)
    del first, first_validator
    gc.collect()
    assert module_ref() is None and validator_ref() is None
    assert sys.modules[expected_name] is second
    assert type(capture._review_schema_json) is tuple
    assert len(capture._review_schema_json) == 2
    assert all(type(value) is str for value in capture._review_schema_json)
    assert len([name for name in sys.modules if name == expected_name]) == 1
    # Existing native registration can still retain Capture (#1545); this test
    # establishes only that the new cache adds no earlier script/module root.


@pytest.mark.parametrize("text", ["\udca0", "\ud83d\ude00", "\U0001f600"])
def test_immutable_text_roundtrip_preserves_admitted_unicode(factory, monkeypatch, text):
    capture = factory()
    original = JsonSchemaGenerator.serialize

    def with_description(self, *args, **kwargs):
        value = json.loads(original(self, *args, **kwargs))
        value["description"] = text
        return json.dumps(value, ensure_ascii=False)

    monkeypatch.setattr(JsonSchemaGenerator, "serialize", with_description)
    first, second = capture.script(SCRIPT), capture.script(SCRIPT)
    assert first._schema_validator(schema(capture)).schema["description"] == text
    assert second._schema_validator(schema(capture)).schema["description"] == text


def test_other_scripts_and_uncaptured_paths_do_not_use_review_cache(factory):
    capture = factory(other_script=True)
    # A second captured synthetic script needs no unlisted native imports.
    assert capture.script("scripts/verify_roundtrip.py").FIXTURE_ONLY_SCRIPT is True
    assert capture._review_schema_json is None
    with pytest.raises(ValueError, match="uncaptured script"):
        capture.script("scripts/not-captured.py")


@pytest.mark.parametrize(
    "change", ["none", "failed-check", "false-science", "bool-count", "missing"]
)
def test_real_review_shape_and_semantics_match_uncached_module(factory, sample, reviews, change):
    _, record = sample
    if change == "failed-check":
        record["checks"][0]["status"] = "failed"
    elif change == "false-science":
        record["scientific_review"] = True
    elif change == "bool-count":
        record["scope"]["population_size"] = True
    elif change == "missing":
        del record["targets"]
    before = json.dumps(record, ensure_ascii=False)
    capture = factory()
    first, second = capture.script(SCRIPT), capture.script(SCRIPT)
    for module in (reviews, first, second):
        if change == "none":
            module.validate_review(record, capture.root / SCHEMA)
        else:
            with pytest.raises(module.ReviewError):
                module.validate_review(record, capture.root / SCHEMA)
    assert json.dumps(record, ensure_ascii=False) == before
