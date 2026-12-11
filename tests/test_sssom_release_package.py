"""Deterministic packaging does not turn candidate evidence into publication."""

import hashlib
import io
import subprocess
import tarfile
from pathlib import Path

import pytest

from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export import sssom_release_package as package


def fixture_products():
    files = {
        name: (name + "\n").encode()
        for name in (
            "ingredient_mappings.sssom.tsv",
            "withheld_mappings.sssom.tsv",
            "mapping-dispositions.tsv",
            "manifest.json",
        )
    }
    manifest = {
        "counts": {"source": 3, "supported": 1, "withhold": 2},
        "source_sha256": "1" * 64,
        "review_sha256": "2" * 64,
        "withdrawals": {"manifest_sha256": "3" * 64},
    }
    return files, manifest


def test_archive_and_checksums_are_complete_deterministic_and_bound():
    files, manifest = fixture_products()
    first = package.package_products(
        files, manifest, "a" * 40, b"Known notes\n", b"old\tnew\n", b"CC-BY-4.0\n"
    )
    second = package.package_products(
        dict(reversed(list(files.items()))),
        manifest,
        "a" * 40,
        b"Known notes\n",
        b"old\tnew\n",
        b"CC-BY-4.0\n",
    )
    assert first == second
    assert len(first) == 10
    for line in first["SHA256SUMS"].decode().splitlines():
        digest, name = line.split("  ")
        assert hashlib.sha256(first[name]).hexdigest() == digest
    with tarfile.open(fileobj=io.BytesIO(first[package.ARCHIVE]), mode="r:gz") as archive:
        members = archive.getmembers()
        assert [m.name for m in members] == sorted(
            [*files, "README.md", "subject-id-migration.tsv", "LICENSE-DATA", "SHA256SUMS"]
        )
        for member in members:
            assert member.isfile() and member.mtime == member.uid == member.gid == 0
            assert member.mode == 0o644 and member.uname == member.gname == ""
            assert archive.extractfile(member).read() == first[member.name]
    assert b"local candidate" not in first["README.md"]
    assert b"CC-BY-4.0" in first["README.md"]
    digest, name = first[package.ARCHIVE + ".sha256"].decode().strip().split("  ")
    assert name == package.ARCHIVE and hashlib.sha256(first[name]).hexdigest() == digest
    assert first != package.package_products(
        files, manifest, "b" * 40, b"Known notes\n", b"old\tnew\n", b"CC-BY-4.0\n"
    )
    assert first != package.package_products(
        files, manifest, "a" * 40, b"Changed notes\n", b"old\tnew\n", b"CC-BY-4.0\n"
    )


def test_successor_readme_links_the_registries_and_review_at_the_producer_commit():
    files, manifest = fixture_products()
    review = "reports/successor_sssom_20261208/mapping-review.json"
    manifest["successor_selection"] = {
        "mapping_review": review,
        "kept": 1,
        "new": 0,
        "withdrawn_from_supported": 0,
    }
    head = "a" * 40
    outputs = package.package_products(files, manifest, head, b"", b"", b"CC-BY-4.0")
    readme = outputs["README.md"].decode()
    source_url = f"https://raw.githubusercontent.com/CultureBotAI/MediaIngredientMech/{head}"
    for path in ("data/ids/mim_id_registry.tsv", "data/ids/mim_id_lifecycle.tsv", review):
        assert f"({source_url}/{path})" in readme


def test_clean_head_refuses_uncommitted_or_untracked_source(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tmp_path).decode().strip()

    git("init", "-q")
    git("config", "user.name", "Fixture")
    git("config", "user.email", "fixture@example.invalid")
    p = tmp_path / "file"
    p.write_text("first")
    git("add", "file")
    git("commit", "-qm", "fixture")
    assert package.clean_head(tmp_path) == git("rev-parse", "HEAD")
    p.write_text("second")
    with pytest.raises(ValueError, match="clean checkout"):
        package.clean_head(tmp_path)
    p.write_text("first")
    (tmp_path / "unexpected").write_text("untracked")
    with pytest.raises(ValueError, match="clean checkout"):
        package.clean_head(tmp_path)


def test_package_member_changes_and_existing_output_refused(tmp_path, monkeypatch):
    files, manifest = fixture_products()
    files = package.package_products(
        files, manifest, "a" * 40, b"Notes\n", b"old\tnew\n", b"CC-BY-4.0\n"
    )
    monkeypatch.setattr(
        package, "expected", lambda root, review: (files, manifest, {"input_snapshot": {}})
    )
    monkeypatch.setattr(package, "clean_head", lambda root: "a" * 40)
    output = tmp_path / "new"
    result = package.build(tmp_path, output)
    assert result["integrity"] == "PASS" and result["counts"] == manifest["counts"]
    with pytest.raises(ValueError, match="must be new"):
        package.build(tmp_path, output)
    (output / "README.md").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="package differs: README"):
        package.validate(tmp_path, output)
    (output / "README.md").write_bytes(files["README.md"])
    (output / "unexpected").write_bytes(b"x")
    with pytest.raises(ValueError, match="unexpected or missing"):
        package.validate(tmp_path, output)


@pytest.fixture(params=["standalone", "package"])
def release_writer(request, tmp_path, monkeypatch):
    files, manifest = fixture_products()
    loaded = {"input_snapshot": {}}
    review = Path("mapping-review.json")
    if request.param == "standalone":
        monkeypatch.setattr(release, "load_release_review", lambda *args: loaded)
        monkeypatch.setattr(release, "products", lambda data: (files, manifest))

        def write(output):
            return release.export_reviewed(tmp_path, review, output)

        return write, release, "validate_reviewed"
    monkeypatch.setattr(package, "expected", lambda *args: (files, manifest, loaded))
    monkeypatch.setattr(package, "clean_head", lambda root: "a" * 40)

    def write(output):
        return package.build(tmp_path, output, review=review)

    return write, package, "validate"


def test_release_to_relative_parent_directory(tmp_path, monkeypatch, release_writer):
    write, _, _ = release_writer
    working = tmp_path / "working"
    working.mkdir()
    monkeypatch.chdir(working)
    write(Path("../result"))
    assert (tmp_path / "result" / "manifest.json").read_bytes() == b"manifest.json\n"


def test_release_rejects_relative_path_through_symlink(tmp_path, monkeypatch, release_writer):
    write, _, _ = release_writer
    real = tmp_path / "real" / "child"
    real.mkdir(parents=True)
    (tmp_path / "link").symlink_to(real, target_is_directory=True)
    monkeypatch.chdir(tmp_path)
    with pytest.raises(ValueError, match="alias refused"):
        write(Path("link/../result"))
    assert not (real.parent / "result").exists()
    assert not (tmp_path / "result").exists()


def test_interrupted_release_never_exposes_partial_output_and_can_retry(
    tmp_path, monkeypatch, release_writer
):
    write, _, _ = release_writer
    output = tmp_path / "result"
    original = Path.open

    def fail_mid_write(path, mode="r", *args, **kwargs):
        if path.name == "withheld_mappings.sssom.tsv" and mode == "xb":
            assert (path.parent / "ingredient_mappings.sssom.tsv").is_file()
            assert not output.exists()
            raise OSError("simulated partial write")
        return original(path, mode, *args, **kwargs)

    with monkeypatch.context() as m:
        m.setattr(Path, "open", fail_mid_write)
        with pytest.raises(OSError, match="simulated partial write"):
            write(output)
    assert list(tmp_path.iterdir()) == []
    write(output)
    assert (output / "manifest.json").is_file()


@pytest.mark.parametrize("competing_directory", [False, True])
def test_release_validates_before_publication_and_preserves_concurrent_winner(
    tmp_path, monkeypatch, release_writer, competing_directory
):
    write, module, name = release_writer
    output = tmp_path / "result"
    original = getattr(module, name)

    def validate_then_race(*args, **kwargs):
        stage = args[-1]
        assert stage != output and not output.exists()
        if competing_directory:
            # An ordinary directory rename silently replaces an empty directory.
            output.mkdir()
            return original(*args, **kwargs)
        (stage / "manifest.json").write_bytes(b"corrupted stage")
        return original(*args, **kwargs)

    monkeypatch.setattr(module, name, validate_then_race)
    with pytest.raises(ValueError, match="must be new" if competing_directory else "differs"):
        write(output)
    if competing_directory:
        assert list(output.iterdir()) == []
    else:
        assert not output.exists()


def test_notes_keep_five_alias_only_rows_explicit():
    notes = (Path(__file__).resolve().parents[1] / package.NOTES).read_text()
    for position in (1082, 1122, 1196, 1822, 2108):
        assert f"| {position} |" in notes
    assert "scientifically unapproved import" in notes
    assert "mim-sssom-2026-09-21" in notes and "Every subject ID has changed" in notes
    assert "CC-BY-4.0" in notes and "MIM:0000836" in notes and "MIM:0002339" in notes


def test_subject_migration_preserves_all_frozen_owner_addresses():
    import csv

    from mediaingredientmech import identity_projection as ip
    from mediaingredientmech.validation.frozen_release_proof import frozen_root

    root = Path(__file__).resolve().parents[1]
    rows = list(
        csv.DictReader(io.StringIO(package.subject_migration(root).decode()), delimiter="\t")
    )
    records = ip.document((frozen_root(root) / ip.MANIFEST).read_bytes())["records"]
    assert len(rows) == len(records) == 2956
    assert len({r["old_subject_id"] for r in rows}) == len(rows)
    assert len({r["new_subject_id"] for r in rows}) == len(rows)
    assert {r["owner_record"]: r["new_subject_id"] for r in rows} == {
        r["path"]: r["mim_id"] for r in records
    }
    assert all(
        r["old_subject_id"] in entry["legacy_identifiers"]
        for r, entry in zip(rows, records, strict=True)
    )


def test_package_refuses_zero_supported_rows():
    files, manifest = fixture_products()
    manifest["counts"] = {"source": 3, "supported": 0, "withhold": 3}
    with pytest.raises(ValueError, match="zero supported"):
        package.package_products(files, manifest, "a" * 40, b"notes", b"old\tnew\n", b"licence")


def test_previous_release_counts_are_derived_and_follow_selection():
    from mediaingredientmech.export import reviewed_sssom as native
    from mediaingredientmech.export import reviewed_sssom_release as release

    root = Path(__file__).resolve().parents[1]
    loaded = release.load_historical_release(root)
    files, manifest = release.products(loaded)
    ids = package.subject_migration(root)
    comparison = package.previous_release_comparison(root, files, ids)
    assert {k: comparison[k] for k in ["kept", "gone", "new"]} == {
        "kept": 1692,
        "gone": 71,
        "new": 31,
    }
    assert comparison["asymmetric_count"] == 2
    notes = (root / package.NOTES).read_bytes()
    outputs = package.package_products(
        files, manifest, "a" * 40, notes, ids, b"CC-BY-4.0", comparison
    )
    readme = outputs["README.md"].decode()
    assert "1692 mappings are kept, 71 are" in readme and "31 are new" in readme
    assert "CC0 to CC BY 4.0" in readme and "replaces `mim-sssom-2026-09-21`" in readme
    assert (
        "$kept" not in readme
        and "this candidate" not in readme
        and "in this checkpoint" not in readme
    )
    metadata, fields, rows = native.read_sssom(
        root / "mappings/ingredient_mappings.sssom.tsv",
        content=files["ingredient_mappings.sssom.tsv"],
    )
    import yaml

    header = "".join(
        "# " + line + "\n" for line in yaml.safe_dump(metadata, sort_keys=False).splitlines()
    )
    fewer = dict(
        files, **{"ingredient_mappings.sssom.tsv": header.encode() + native._tsv(fields, rows[1:])}
    )
    changed = package.previous_release_comparison(root, fewer, ids)
    assert changed["kept"] + changed["new"] == len(rows) - 1
    assert changed != comparison
