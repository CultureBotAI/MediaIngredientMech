"""#1387 replays the genuine legacy graph before crossing the stable boundary."""

import subprocess
from pathlib import Path

import pytest

from mediaingredientmech import identity_projection as identity
from mediaingredientmech.validation import current_semantic_release as current

ROOT = Path(__file__).resolve().parents[1]
# The proof importer authenticates this whole file, including acquisition and checks.
# The independently checked original #1325 endpoint, before campaign adoption.
# The proof needs these two complete snapshots, not unrelated branch history.
HISTORY = "4f57a1f3a9ed6b20d2c103c4e7f46d14c6b571f5"
HISTORICAL_TREE = "dbbe9d1e891ad818666db9ecb6018c3c0ea4b555"
HISTORICAL_BASELINE = "0dac278466699129a083343a921c2e0ca18a9ab4"
HISTORICAL_BASELINE_TREE = "bfe02e8123a1ab63d5ba6ac4d96a4c10b6dbfa5f"


def git(root, *args):
    return (
        subprocess.check_output(
            ["git", "--no-optional-locks", *args], cwd=root, stderr=subprocess.PIPE
        )
        .decode()
        .strip()
    )


def assert_historical_fixture(root):
    assert git(root, "rev-parse", "HEAD") == HISTORY, "wrong historical endpoint"
    assert git(root, "rev-parse", "HEAD^{tree}") == HISTORICAL_TREE
    assert identity.BASE_COMMIT == HISTORICAL_BASELINE
    assert git(root, "cat-file", "-t", HISTORICAL_BASELINE) == "commit"
    assert (
        git(root, "rev-parse", HISTORICAL_BASELINE + "^{tree}")
        == HISTORICAL_BASELINE_TREE
    )
    assert git(root, "rev-parse", "--is-shallow-repository") == "true"
    assert set(git(root, "rev-list", "--all").splitlines()) == {
        HISTORY,
        HISTORICAL_BASELINE,
    }
    metadata = root / ".git"
    objects = metadata / "objects"
    assert metadata.is_dir() and not metadata.is_symlink()
    assert Path(git(root, "rev-parse", "--absolute-git-dir")) == metadata.resolve()
    assert (root / git(root, "rev-parse", "--git-common-dir")).resolve() == metadata.resolve()
    assert (
        root / git(root, "rev-parse", "--git-path", "objects")
    ).resolve() == objects.resolve()
    assert objects.is_dir() and not objects.is_symlink()
    assert not (metadata / "commondir").exists()
    assert not (objects / "info/alternates").exists()
    assert not any(
        line.startswith("alternate:")
        for line in git(root, "count-objects", "-v").splitlines()
    )
    for path in objects.rglob("*"):
        assert not path.is_symlink(), "aliased historical object database"
        if path.is_file():
            assert path.stat().st_nlink == 1, "shared historical object file"
    # Shallow boundaries intentionally omit parents; both complete trees and
    # their blobs must nevertheless be present without an external object store.
    git(root, "fsck", "--connectivity-only", "--no-dangling")


def clone_historical_fixture(source, destination):
    # Fail explicitly in an incomplete clone; never replace the endpoint with
    # current HEAD, fetch a moving ref, or skip the real historical proof.
    assert identity.BASE_COMMIT == HISTORICAL_BASELINE
    for revision in (HISTORY, HISTORICAL_BASELINE):
        try:
            git(source, "cat-file", "-e", revision + "^{commit}")
        except subprocess.CalledProcessError as error:
            raise AssertionError(
                "Historical routing fixture requires selected snapshot " + revision
            ) from error
    # Reserve a fresh destination before Git can initialize or fetch into it.
    destination.mkdir()
    subprocess.run(
        ["git", "init", "--quiet", "--template=", "--object-format=sha1", str(destination)],
        check=True,
        capture_output=True,
    )
    # file:// forces transport instead of copying the common repository's pack
    # files. Two explicit depth-one refs retain all needed data independently.
    git(
        destination,
        "-c",
        "protocol.file.allow=always",
        "fetch",
        "--quiet",
        "--depth=1",
        "--no-tags",
        "--no-write-fetch-head",
        "--no-recurse-submodules",
        source.resolve().as_uri(),
        HISTORY + ":refs/heads/fixture-historical",
        HISTORICAL_BASELINE + ":refs/heads/fixture-baseline",
    )
    git(destination, "checkout", "--quiet", "--detach", HISTORY)
    assert_historical_fixture(destination)
    return destination, HISTORY


@pytest.fixture(scope="module")
def historical(tmp_path_factory):
    parent = tmp_path_factory.mktemp("current-semantic-real-history")
    root, revision = clone_historical_fixture(ROOT, parent / "checkout")
    assert revision == HISTORY
    scratch = parent / "scratch"
    scratch.mkdir()
    return root, scratch


def test_graph_fixture_keeps_only_the_native_proof_snapshots(historical):
    root, _ = historical
    assert git(root, "rev-parse", "--is-shallow-repository") == "true"
    assert set(git(root, "rev-list", "--all").splitlines()) == {HISTORY, identity.BASE_COMMIT}


def test_real_native_legacy_graph_chain_and_identity_projection(historical):
    root, scratch = historical
    proof = current.historical_proof(root, HISTORY, scratch)
    assert proof["result"]["integrity"] == "PASS"
    assert proof["result"]["semantic_release"] == "FAIL"
    assert proof["result"]["blocking_assertions"] > 0
    assert proof["proof"].transition["old_rows"] != proof["proof"].transition["rows"]
    assert (
        identity.sha(proof["proof"].before[identity.SOURCE])
        == "d5f76fc404967477903fafc79eaba86ecfef9e2c391926ec08c3c1af4a5220b6"
    )
    assert (
        identity.sha(proof["proof"].after[identity.SOURCE])
        == "3d9f1ac412209266034319542f225918b78b4e6a8e0658b53ee0689b4fb4dafe"
    )
    assert not list(scratch.iterdir())


def test_rehashed_or_changed_historical_receipt_is_not_a_new_baseline(historical):
    root, scratch = historical
    path = (
        root
        / "reports/sssom_completion_20260921/mapping_changes/issue669-deferred-owned-aliases.json"
    )
    before = path.read_bytes()
    try:
        path.write_bytes(before + b"\n")
        with pytest.raises(ValueError, match="historical committed bytes differ"):
            current.historical_proof(root, HISTORY, scratch)
    finally:
        path.write_bytes(before)


def test_historical_revision_cannot_follow_an_unreviewed_head(historical):
    root, scratch = historical
    with pytest.raises(ValueError, match="historical HEAD differs"):
        current.historical_proof(root, "0" * 40, scratch)
