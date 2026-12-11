"""Fetch exact public archives without changing saved reviews or their native gate."""

import hashlib
import importlib.util
import json
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from tests.test_record_review_contract import reviews as reviews
from tests.test_record_review_contract import sample as sample

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def history():
    spec = importlib.util.spec_from_file_location("fetch_review_history", ROOT / "scripts/fetch_review_history.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.PIPE).decode().strip()


def bundle_entry(path):
    return {
        "review_id": path.parent.name,
        "yaml_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        "markdown_sha256": hashlib.sha256(path.with_name("review.md").read_bytes()).hexdigest(),
    }


def test_archiving_an_existing_ancestor_preserves_full_history(history, sample, tmp_path, monkeypatch):
    source, _ = sample
    git(source, "commit", "--allow-empty", "-qm", "Archival review base")
    revision = git(source, "rev-parse", "HEAD")
    ref = "refs/tags/review-source/20260101-" + revision[:8]
    git(source, "update-ref", ref, revision)
    git(source, "commit", "--allow-empty", "-qm", "Release descendant")

    clone = tmp_path / "full-consumer"
    git(tmp_path, "clone", "--quiet", "--no-tags", source.as_uri(), str(clone))
    original_history = git(clone, "rev-list", "HEAD")
    monkeypatch.setattr(history, "PUBLIC_REPOSITORY", source.as_uri())

    history.acquire_base(clone, {"git_revision": revision, "retained_ref": ref})

    assert git(clone, "rev-parse", ref) == revision
    assert git(clone, "rev-list", "HEAD") == original_history
    assert git(clone, "rev-parse", "--is-shallow-repository") == "false"


def test_fresh_squash_clone_requires_archives_and_preserves_all_sixteen_files(
    history, reviews, sample, tmp_path, monkeypatch
):
    source, record = sample
    first_revision = record["source"]["git_revision"]
    first = reviews.save_review(source, record)
    git(source, "add", ".")
    git(source, "commit", "-qm", "Second historical review base")
    second_revision = git(source, "rev-parse", "HEAD")
    others = []
    for number in range(1, 8):
        successor = deepcopy(record)
        successor["review_id"] = f"20260101T000000Z-synthetic-contract-{number}"
        successor["source"] = reviews.inspect_source(source, successor["targets"])["source"]
        assert successor["source"]["git_revision"] == second_revision
        others.append(reviews.save_review(source, successor))
    bases = [
        {"git_revision": revision, "retained_ref": "refs/tags/review-source/20260101-" + revision[:8],
         "reviews": [bundle_entry(path) for path in paths]}
        for revision, paths in ((first_revision, [first]), (second_revision, others))
    ]
    (source / "conf").mkdir()
    (source / history.MANIFEST).write_text(json.dumps({"version": 1, "bases": bases}))
    git(source, "add", ".")
    tree = git(source, "write-tree")
    squash = git(source, "commit-tree", tree, "-m", "Synthetic squash with no historical parents")
    remote = tmp_path / "public.git"
    git(tmp_path, "init", "--bare", str(remote))
    git(source, "push", "--quiet", str(remote), squash + ":refs/heads/main")
    git(remote, "symbolic-ref", "HEAD", "refs/heads/main")
    clone = tmp_path / "fresh-main"
    git(tmp_path, "clone", "--quiet", "--depth=1", "--no-tags", "--branch=main", remote.as_uri(), str(clone))
    # Only this test substitutes a synthetic local public server; production has
    # no URL argument and does not trust the checkout's origin configuration.
    monkeypatch.setattr(history, "PUBLIC_REPOSITORY", remote.as_uri())
    before = {str(p.relative_to(clone)): p.read_bytes() for p in (clone / "reviews/structured").glob("*/*")}
    assert len(before) == 16
    index_before = (clone / ".git/index").read_bytes()
    assert git(clone, "rev-parse", "HEAD") == squash
    assert reviews.source_provenance(clone, record)["status"] == "unverified"
    with pytest.raises(reviews.ReviewError, match="source provenance unverified"):
        reviews.read_review(clone, str(first.relative_to(source)))
    with pytest.raises(history.HistoryError, match="ls-remote failed"):
        history.acquire_history(clone)

    # A wrong public tag is refused even though it points to a real commit.
    git(remote, "update-ref", bases[0]["retained_ref"], squash)
    with pytest.raises(history.HistoryError, match="does not resolve"):
        history.acquire_history(clone)
    git(remote, "update-ref", "-d", bases[0]["retained_ref"])
    git(source, "tag", bases[0]["retained_ref"].removeprefix("refs/tags/"), first_revision)
    git(source, "tag", "-a", bases[1]["retained_ref"].removeprefix("refs/tags/"), second_revision,
        "-m", "Synthetic archival provenance")
    git(source, "push", "--quiet", str(remote), *(b["retained_ref"] for b in bases))
    assert git(remote, "for-each-ref", "--format=%(refname)", "refs/heads") == "refs/heads/main"
    assert history.acquire_history(clone) == [
        {k: b[k] for k in ("git_revision", "retained_ref")} for b in bases
    ]
    for path in reviews.review_paths(clone):
        restored = reviews.read_review(clone, path)
        assert reviews.source_provenance(clone, restored)["status"] == "working_tree_attestation"
    assert all((clone / p).read_bytes() == body for p, body in before.items())
    assert (clone / ".git/index").read_bytes() == index_before
    assert git(clone, "rev-parse", "HEAD") == squash
    assert not (clone / ".git/FETCH_HEAD").exists()

    # Restoration cannot turn a false committed-byte claim into valid provenance.
    false_claim = deepcopy(record)
    false_claim["source"]["state"] = "git_commit"
    false_claim["source"]["inputs"][0]["sha256"] = "0" * 64
    assert reviews.source_provenance(clone, false_claim)["status"] == "invalid"
    git(clone, "update-ref", bases[0]["retained_ref"], squash)
    with pytest.raises(history.HistoryError, match="local archival tag disagrees"):
        history.acquire_history(clone)
    assert git(clone, "rev-parse", bases[0]["retained_ref"]) == squash
    assert all((clone / p).read_bytes() == body for p, body in before.items())


def test_actual_manifest_matches_twelve_original_reviews_and_twenty_four_files(history, reviews):
    expected = {
        "fda3e6db69f4f379983d99d923192b171de1f390": (
            "refs/tags/review-source/20261117-fda3e6db",
            "working_tree",
            {
                "20261117T012215Z-culturemech-intake-first-source-bindings",
            },
        ),
        "557d2bd45347ccc87e1daf49119524f82c9743ed": (
            "refs/tags/review-source/20261117-557d2bd4",
            "working_tree",
            {
                "20261117T013017Z-culturemech-intake-bounded-cross-review",
                "20261117T013247Z-culturemech-intake-middle-source-bindings",
                "20261117T013351Z-culturemech-intake-second-source-bindings",
                "20261117T013559Z-culturemech-intake-second-source-bindings",
                "20261117T013626Z-culturemech-intake-second-cross-review",
                "20261117T013734Z-culturemech-second-provenance-followup",
                "20261117T013904Z-culturemech-intake-root-source-bindings",
            },
        ),
        "d557de2d66fe8fed5b0a37bcca9d5cc9cb533958": (
            "refs/tags/review-source/20261114-d557de2d",
            "working_tree",
            {
                "20261114T065701Z-full-successor12-current-primary",
                "20261114T070130Z-full-twelve-source-deltas-independent-skeptic",
                "20261114T091258Z-full-twelve-source-prepared-independent-technical",
            },
        ),
        "1aadd0e69040c2a331b8e1e6c009fcdd921b36c0": (
            "refs/tags/review-source/20261209-1aadd0e6",
            "git_commit",
            {
                "20261209T010112Z-successor-changed-owners",
            },
        ),
    }
    bases = history.read_manifest(ROOT)
    assert {base["git_revision"] for base in bases} == set(expected)
    for base in bases:
        ref, state, review_ids = expected[base["git_revision"]]
        assert base["retained_ref"] == ref
        assert {entry["review_id"] for entry in base["reviews"]} == review_ids
        for entry in base["reviews"]:
            path = ROOT / "reviews/structured" / entry["review_id"] / "review.yaml"
            review = reviews.read_review(ROOT, path.relative_to(ROOT).as_posix())
            assert review["review_id"] == entry["review_id"]
            assert review["source"]["git_revision"] == base["git_revision"]
            assert review["source"]["state"] == state
            for leaf in (path, path.with_name("review.md")):
                assert leaf.read_bytes() == subprocess.check_output([
                    "git", "--no-replace-objects", "-C", str(ROOT), "show", "HEAD:" + str(leaf.relative_to(ROOT))
                ])


@pytest.mark.parametrize("change", [
    lambda d: d.update(version=True),
    lambda d: d.update(url="https://untrusted.invalid/repository"),
    lambda d: d["bases"][0].update(retained_ref="refs/pull/1460/head"),
    lambda d: d["bases"][0].update(git_revision="HEAD"),
    lambda d: d["bases"][0]["reviews"][0].update(review_id="../../outside"),
    lambda d: d["bases"][0]["reviews"][0].update(yaml_sha256="0" * 64),
    lambda d: d["bases"].append(deepcopy(d["bases"][0])),
])
def test_invalid_manifest_refuses_before_any_git_acquisition(history, tmp_path, monkeypatch, change):
    document = json.loads((ROOT / history.MANIFEST).read_bytes())
    for base in document["bases"]:
        for entry in base["reviews"]:
            for name in ("review.yaml", "review.md"):
                relative = Path("reviews/structured") / entry["review_id"] / name
                (tmp_path / relative).parent.mkdir(parents=True, exist_ok=True)
                (tmp_path / relative).write_bytes((ROOT / relative).read_bytes())
    change(document)
    (tmp_path / "conf").mkdir()
    (tmp_path / history.MANIFEST).write_text(json.dumps(document))
    monkeypatch.setattr(history, "git", lambda *a, **k: pytest.fail("invalid manifest reached Git"))
    with pytest.raises(history.HistoryError):
        history.acquire_history(tmp_path)


def test_workflow_acquires_before_unchanged_native_gate():
    workflow = yaml.safe_load((ROOT / ".github/workflows/tests.yaml").read_bytes())
    steps = workflow["jobs"]["pytest"]["steps"]
    commands = [step.get("run") for step in steps]
    acquisition = "uv run --frozen python scripts/fetch_review_history.py"
    assert commands.count(acquisition) == 1
    assert commands.index(acquisition) < commands.index("just test-record-reviews") < commands.index(
        "uv run --with pytest --with pytest-cov --with pytest-xdist==3.8.0 "
        "pytest -n 4 --dist loadfile "
        "-o tmp_path_retention_policy=failed -o tmp_path_retention_count=1"
    )
    assert next(step["with"]["fetch-depth"] for step in steps if step.get("uses", "").startswith("actions/checkout@")) == 0


def test_git_probes_are_bounded_and_timeout_is_not_success(history, tmp_path, monkeypatch):
    seen = []
    def expired(args, **kwargs):
        seen.append((args, kwargs))
        raise subprocess.TimeoutExpired(args, kwargs["timeout"])
    monkeypatch.setattr(history.subprocess, "run", expired)
    for timeout in (30, 180):
        with pytest.raises(subprocess.TimeoutExpired):
            history.git(tmp_path, "ls-remote", timeout=timeout)
        assert seen[-1][1]["timeout"] == timeout
        assert seen[-1][1]["env"]["GIT_TERMINAL_PROMPT"] == "0"


@pytest.mark.parametrize("base_index", range(4))
def test_unavailable_archive_reports_the_exact_ref_without_fallback(history, tmp_path, monkeypatch, base_index):
    base = json.loads((ROOT / history.MANIFEST).read_bytes())["bases"][base_index]
    calls = []
    def unavailable(root, *args):
        calls.append(args)
        raise history.HistoryError("git ls-remote failed")
    monkeypatch.setattr(history, "git", unavailable)
    with pytest.raises(history.HistoryError, match="required public archival tag unavailable: " + base["retained_ref"]):
        history.acquire_base(tmp_path, base)
    assert calls == [("ls-remote", "--exit-code", "--tags", history.PUBLIC_REPOSITORY,
                      base["retained_ref"], base["retained_ref"] + "^{}")]
