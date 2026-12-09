"""Check the assembled pair against the two independent edition references."""

import hashlib
import json
import subprocess

import pytest

from mediaingredientmech.export import paired_release_candidate as package


@pytest.fixture
def archive_pair(tmp_path, monkeypatch):
    standalone = tmp_path / "sssom"
    companion = tmp_path / "registry"
    standalone.mkdir()
    companion.mkdir()
    inner, outer = b"original mapping archive", b"original registry archive"
    inner_name, outer_name = package.registry.ARCHIVE, package.registry.COMPANION
    for directory in standalone, companion:
        (directory / inner_name).write_bytes(inner)
    (standalone / (inner_name + ".sha256")).write_bytes(package.checksum(inner_name, inner))
    (companion / outer_name).write_bytes(outer)
    (companion / (outer_name + ".sha256")).write_bytes(package.checksum(outer_name, outer))
    (companion / "manifest.json").write_bytes(b"registered-owner reference")
    references = {
        "full-manifest.json": b"registered-owner reference",
        "canary-manifest.json": b"registered-owner reference",
        outer_name + ".sha256": package.checksum(outer_name, outer),
    }
    monkeypatch.setattr(package.registry, "ARCHIVE_SHA", hashlib.sha256(inner).hexdigest())

    def fixed_reference(repository, command, selector):
        assert repository == tmp_path and command == "show"
        prefix = f"{package.COMPANION_REVISION}:{package.REFERENCES}/"
        assert selector.startswith(prefix)
        return references[selector.removeprefix(prefix)]

    monkeypatch.setattr(package, "git", fixed_reference)
    return tmp_path, standalone, companion, {outer_name: outer}


def test_complete_pair_exposes_only_fixed_physical_archives_and_sums(archive_pair):
    files = package.verified_archives(*archive_pair, canary=False)
    for name in package.registry.ARCHIVE, package.registry.COMPANION:
        assert files[name + ".sha256"] == package.checksum(name, files[name])
    assert len(files) == 4


@pytest.mark.parametrize("changed", ["standalone", "inner_member", "outer", "manifest"])
def test_rehashed_substitute_has_no_frozen_authority(archive_pair, changed):
    _, standalone, companion, _ = archive_pair
    name = package.registry.ARCHIVE
    if changed == "manifest":
        (companion / "manifest.json").write_bytes(b"other registry")
    elif changed == "inner_member":
        (companion / name).write_bytes(b"other package")
    else:
        directory = standalone if changed == "standalone" else companion
        name = name if changed == "standalone" else package.registry.COMPANION
        (directory / name).write_bytes(b"other package")
        (directory / (name + ".sha256")).write_bytes(package.checksum(name, b"other package"))
    with pytest.raises(ValueError, match="Different"):
        package.verified_archives(*archive_pair, canary=False)


def test_canary_requires_native_archive_even_if_checksum_matches(archive_pair):
    _, _, companion, native_members = archive_pair
    name = "mim-registered-owner-canary.tar.gz"
    native_members[name] = b"authentic one-owner archive"
    for content in (native_members[name], b"substituted archive with its own valid checksum"):
        (companion / name).write_bytes(content)
        (companion / (name + ".sha256")).write_bytes(package.checksum(name, content))
        if content == native_members[name]:
            assert package.verified_archives(*archive_pair, canary=True)[name] == content
        else:
            with pytest.raises(ValueError, match="Different registry companion archive"):
                package.verified_archives(*archive_pair, canary=True)


def test_existing_pair_refuses_before_acquiring_or_overwriting(tmp_path):
    output = tmp_path / "published"
    output.mkdir()
    (output / "saved").write_bytes(b"original")
    with pytest.raises(ValueError, match="must be new"):
        package.build(tmp_path, output)
    assert (output / "saved").read_bytes() == b"original"


@pytest.mark.parametrize("proof_present", [False, True])
def test_checkout_selects_original_producer_and_acquires_only_missing_proof(
    tmp_path, monkeypatch, proof_present
):
    git_calls = []
    child_calls = []

    def selected_git(root, *args):
        git_calls.append(args)
        if args[0] == "rev-parse":
            return f"{package.registry.REVISION}\n{package.SSSOM_TREE}\n".encode()
        if args[0] == "show":
            return json.dumps({"git_revision": "f" * 40}).encode()
        return b""

    def selected_child(args, **kwargs):
        child_calls.append((args, kwargs))
        return subprocess.CompletedProcess(args, 0 if proof_present else 1)

    monkeypatch.setattr(package, "git", selected_git)
    monkeypatch.setattr(package.subprocess, "run", selected_child)
    checkout = tmp_path / "producer"
    package.checkout_producer(tmp_path, checkout)
    assert ("checkout", "--quiet", "--detach", package.registry.REVISION) in git_calls
    assert (
        "merge-base",
        "--is-ancestor",
        package.registry.REVISION,
        package.COMPANION_REVISION,
    ) in git_calls
    assert ("merge-base", "--is-ancestor", package.COMPANION_REVISION, "HEAD") in git_calls
    assert child_calls[0][0][-1] == "f" * 40 + "^{commit}"
    if proof_present:
        assert len(child_calls) == 1
    else:
        command, settings = child_calls[1]
        assert command[1:] == [
            "scripts/fetch_native_proof_history.py",
            "--manifest",
            "conf/frozen-release-proof-history.json",
        ]
        assert settings["check"] and settings["cwd"] == checkout
