"""A squash clone acquires only the exact approved native-proof archive."""

import hashlib
import json
import subprocess
from pathlib import Path

import pytest
import yaml

from scripts import fetch_native_proof_history as history

ROOT = Path(__file__).resolve().parents[1]


def git(root, *args):
    return (
        subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE)
        .decode()
        .strip()
    )


def test_squash_archive_acquisition_and_refusals(tmp_path, monkeypatch):
    source = tmp_path / "source"
    source.mkdir()
    git(source, "init", "-q")
    git(source, "config", "user.name", "Fixture")
    git(source, "config", "user.email", "fixture@example.invalid")
    (source / "ancestor.txt").write_text("History must survive archive acquisition.\n")
    git(source, "add", ".")
    git(source, "commit", "-qm", "Historical parent")
    parent = git(source, "rev-parse", "HEAD")
    (source / "proof.json").write_text('{"retained": true}\n')
    (source / "consumer.py").write_text("# immutable proof consumer\n")
    git(source, "add", ".")
    git(source, "commit", "-qm", "Historical proof")
    revision = git(source, "rev-parse", "HEAD")
    ref = "refs/tags/review-source/20260101-" + revision[:8]
    manifest = {
        "version": 1,
        "git_revision": revision,
        "retained_ref": ref,
        "tag_kind": "lightweight",
        "consumer": "consumer.py",
        "consumer_sha256": hashlib.sha256((source / "consumer.py").read_bytes()).hexdigest(),
        "source_files": {
            "proof.json": hashlib.sha256((source / "proof.json").read_bytes()).hexdigest()
        },
    }
    (source / "conf").mkdir()
    (source / history.MANIFEST).write_text(json.dumps(manifest))
    git(source, "add", ".")
    tree = git(source, "write-tree")
    squash = git(source, "commit-tree", tree, "-m", "Synthetic squash")
    remote = tmp_path / "public.git"
    git(tmp_path, "init", "--bare", str(remote))
    git(source, "push", "-q", str(remote), squash + ":refs/heads/main")
    git(remote, "symbolic-ref", "HEAD", "refs/heads/main")
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--depth=1", "--no-tags", remote.as_uri(), str(clone))
    monkeypatch.setattr(history, "PUBLIC_REPOSITORY", remote.as_uri())
    before = (clone / ".git/index").read_bytes()
    with pytest.raises(history.HistoryError, match="ls-remote failed"):
        history.acquire(clone)
    git(remote, "update-ref", ref, squash)
    with pytest.raises(history.HistoryError, match="exact lightweight tag"):
        history.acquire(clone)
    git(
        source,
        "tag",
        "-a",
        ref.removeprefix("refs/tags/"),
        revision,
        "-m",
        "Unsupported annotated fixture",
    )
    git(source, "push", "-q", "--force", str(remote), ref)
    with pytest.raises(history.HistoryError, match="exact lightweight tag"):
        history.acquire(clone)
    git(source, "push", "-q", "--force", str(remote), revision + ":" + ref)
    assert history.acquire(clone)["git_revision"] == revision
    assert git(clone, "rev-parse", revision + "^") == parent
    assert git(clone, "show", parent + ":ancestor.txt") == "History must survive archive acquisition."
    assert git(clone, "rev-parse", "HEAD") == squash
    assert (clone / ".git/index").read_bytes() == before
    assert not (clone / ".git/FETCH_HEAD").exists()
    assert history.acquire(clone)["retained_ref"] == ref
    git(clone, "update-ref", ref, squash)
    with pytest.raises(history.HistoryError, match="conflicting native proof"):
        history.acquire(clone)
    assert git(clone, "rev-parse", ref) == squash


def test_real_manifest_pins_graph_test_and_historical_native_files():
    m = history.read_manifest(ROOT)
    assert m["git_revision"] == "4f57a1f3a9ed6b20d2c103c4e7f46d14c6b571f5"
    assert m["retained_ref"] == "refs/tags/review-source/20261110-4f57a1f3"
    history.verify_sources(ROOT, m)
    assert m["git_revision"] in (ROOT / m["consumer"]).read_text()
    steps = yaml.safe_load((ROOT / ".github/workflows/tests.yaml").read_text())["jobs"]["pytest"][
        "steps"
    ]
    commands = [s.get("run") for s in steps]
    assert commands.index(
        "uv run --frozen python scripts/fetch_native_proof_history.py"
    ) < commands.index(
        "uv run --with pytest --with pytest-cov --with pytest-xdist==3.8.0 "
        "pytest -n 4 --dist loadfile "
        "-o tmp_path_retention_policy=failed -o tmp_path_retention_count=1"
    )


def test_changed_graph_checkout_code_is_refused_before_git(tmp_path, monkeypatch):
    manifest = history.read_manifest(ROOT)
    manifest_path = tmp_path / history.MANIFEST
    manifest_path.parent.mkdir(parents=True)
    manifest_path.write_bytes((ROOT / history.MANIFEST).read_bytes())
    consumer = tmp_path / manifest["consumer"]
    consumer.parent.mkdir(parents=True)
    original = (ROOT / manifest["consumer"]).read_bytes()
    assert original.count(b'"--depth=1"') == 1
    consumer.write_bytes(original.replace(b'"--depth=1"', b'"--depth=2"'))
    monkeypatch.setattr(history, "git", lambda *a, **kw: pytest.fail("changed code reached Git"))
    with pytest.raises(history.HistoryError, match="native proof consumer changed"):
        history.acquire(tmp_path)


def test_frozen_postimage_archive_is_explicit_and_qualified():
    from mediaingredientmech.validation.frozen_release_proof import REVISION
    manifest = history.read_manifest(ROOT, "conf/frozen-release-proof-history.json")
    assert manifest["git_revision"] == REVISION
    assert manifest["retained_ref"] == "refs/tags/review-source/20261203-f1040cf7"
    history.verify_sources(ROOT, manifest)
    assert REVISION in (ROOT / manifest["consumer"]).read_text()


@pytest.mark.parametrize(
    "field,value",
    [
        ("version", True),
        ("git_revision", "HEAD"),
        ("retained_ref", "refs/heads/main"),
        ("tag_kind", "annotated"),
        ("source_files", {}),
        ("source_files", {"../outside": "0" * 64}),
    ],
)
def test_invalid_native_manifest_cannot_reach_acquisition(tmp_path, monkeypatch, field, value):
    m = json.loads((ROOT / history.MANIFEST).read_bytes())
    p = tmp_path / m["consumer"]
    p.parent.mkdir(parents=True)
    p.write_bytes((ROOT / m["consumer"]).read_bytes())
    m[field] = value
    (tmp_path / "conf").mkdir()
    (tmp_path / history.MANIFEST).write_text(json.dumps(m))
    monkeypatch.setattr(
        history, "git", lambda *a, **kw: pytest.fail("invalid manifest reached Git")
    )
    with pytest.raises(history.HistoryError):
        history.acquire(tmp_path)
