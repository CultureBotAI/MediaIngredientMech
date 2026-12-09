"""Check the assembled pair against the two independent edition references."""

import hashlib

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
        outer_name + ".sha256": package.checksum(outer_name, outer),
    }
    monkeypatch.setattr(package.registry, "ARCHIVE_SHA", hashlib.sha256(inner).hexdigest())

    def fixed_reference(repository, command, selector):
        assert repository == tmp_path and command == "show"
        prefix = f"{package.COMPANION_REVISION}:{package.REFERENCES}/"
        assert selector.startswith(prefix)
        return references[selector.removeprefix(prefix)]

    monkeypatch.setattr(package, "git", fixed_reference)
    return tmp_path, standalone, companion


def test_complete_pair_exposes_only_fixed_physical_archives_and_sums(archive_pair):
    files = package.verified_archives(*archive_pair, canary=False)
    for name in package.registry.ARCHIVE, package.registry.COMPANION:
        assert files[name + ".sha256"] == package.checksum(name, files[name])
    assert len(files) == 4


@pytest.mark.parametrize("changed", ["standalone", "inner_member", "outer", "manifest"])
def test_rehashed_substitute_has_no_frozen_authority(archive_pair, changed):
    _, standalone, companion = archive_pair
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


def test_existing_pair_refuses_before_acquiring_or_overwriting(tmp_path):
    output = tmp_path / "published"
    output.mkdir()
    (output / "saved").write_bytes(b"original")
    with pytest.raises(ValueError, match="must be new"):
        package.build(tmp_path, output)
    assert (output / "saved").read_bytes() == b"original"
