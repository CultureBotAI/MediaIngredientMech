"""Independent two-snapshot Git checkout for native historical proof tests."""

import subprocess
from pathlib import Path

from mediaingredientmech import identity_projection as projection

# The independently checked original #1325 endpoint, before campaign adoption.
# The proof needs these two complete snapshots, not unrelated branch history.
HISTORICAL_REVISION = "4f57a1f3a9ed6b20d2c103c4e7f46d14c6b571f5"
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
    assert git(root, "rev-parse", "HEAD") == HISTORICAL_REVISION, "wrong historical endpoint"
    assert git(root, "rev-parse", "HEAD^{tree}") == HISTORICAL_TREE
    assert projection.BASE_COMMIT == HISTORICAL_BASELINE
    assert git(root, "cat-file", "-t", HISTORICAL_BASELINE) == "commit"
    assert (
        git(root, "rev-parse", HISTORICAL_BASELINE + "^{tree}")
        == HISTORICAL_BASELINE_TREE
    )
    assert git(root, "rev-parse", "--is-shallow-repository") == "true"
    assert set(git(root, "rev-list", "--all").splitlines()) == {
        HISTORICAL_REVISION,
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
    assert projection.BASE_COMMIT == HISTORICAL_BASELINE
    for revision in (HISTORICAL_REVISION, HISTORICAL_BASELINE):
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
        HISTORICAL_REVISION + ":refs/heads/fixture-historical",
        HISTORICAL_BASELINE + ":refs/heads/fixture-baseline",
    )
    git(destination, "checkout", "--quiet", "--detach", HISTORICAL_REVISION)
    assert_historical_fixture(destination)
    return destination, HISTORICAL_REVISION
