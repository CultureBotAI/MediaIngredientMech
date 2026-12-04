"""Build a deterministic local SSSOM candidate; never publish or install it."""

from __future__ import annotations

import argparse
import gzip
import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.curie import mim_curie_for_stem
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export.sssom_withdrawals import require
from mediaingredientmech.identity_projection import MAPPING_REVIEW
from mediaingredientmech.validation.frozen_release_proof import frozen_root

NOTES = "docs/sssom-release-20261203-notes.md"
ARCHIVE = "mim-reviewed-sssom.tar.gz"


def clean_head(root: Path) -> str:
    def git(*args: str) -> str:
        return subprocess.check_output(["git", *args], cwd=root, timeout=30).decode().strip()

    require(
        not git("status", "--porcelain", "--untracked-files=normal"),
        "package requires a clean checkout",
    )
    return git("rev-parse", "HEAD")


def archive(files: dict[str, bytes]) -> bytes:
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", filename="", mtime=0) as compressed:
        with tarfile.open(fileobj=compressed, mode="w", format=tarfile.USTAR_FORMAT) as tar:
            for name, raw in sorted(files.items()):
                item = tarfile.TarInfo(name)
                item.size, item.mtime, item.mode = len(raw), 0, 0o644
                item.uid = item.gid = 0
                item.uname = item.gname = ""
                tar.addfile(item, io.BytesIO(raw))
    return output.getvalue()


def package_products(
    files: dict[str, bytes],
    manifest: dict,
    head: str,
    notes: bytes,
    subject_ids: bytes,
    license_data: bytes,
) -> dict[str, bytes]:
    counts = manifest["counts"]
    readme = f"""# MediaIngredientMech reviewed SSSOM

Producer commit: `{head}`.
Source SSSOM SHA256: `{manifest['source_sha256']}`.
Frozen review SHA256: `{manifest['review_sha256']}`.
Withdrawal manifest SHA256: `{manifest['withdrawals']['manifest_sha256']}`.

Source rows: {counts['source']}; supported: {counts['supported']}; withheld: {counts['withhold']}.
The complete original row payloads occur exactly once across the two tables.
Use only `ingredient_mappings.sssom.tsv` as supported mappings.
`withheld_mappings.sssom.tsv` is an unapproved review backlog.
`mapping-dispositions.tsv` preserves every position, owner, row hash, reason and evidence reference.
`manifest.json` binds the native selection, withdrawal inputs and table hashes.

The exact producer and disposition evidence determine this package's contents.
Publication authorization is separate from integrity validation.
No imported positive scientific decisions, KGX installation or production update are implied.
The supported graph is a separate, unchanged product and is not certified by this package.

`subject-id-migration.tsv` maps legacy filename subject IDs to permanent MIM IDs
using the proved identity-only migration, including mapped and unmapped owners.
The table does not approve external ontology mappings or merge concepts.
Project-authored data are CC-BY-4.0; see `LICENSE-DATA`. Attribute MediaIngredientMech
and contributors, retain source attributions and indicate changes. Third-party
material retains its own terms; earlier releases retain their offered licences.

`SHA256SUMS` covers the seven payload files and is included inside the archive.
The archive contains payloads plus `SHA256SUMS`, in sorted order, with fixed metadata.
`{ARCHIVE}.sha256` separately checks the archive, avoiding a checksum cycle.
Check with `shasum -a 256 -c SHA256SUMS`.
Reproduce from this clean producer commit using:
`just package-reviewed-sssom <new-output-directory>`.

""".encode() + notes
    result = {
        **files,
        "README.md": readme,
        "subject-id-migration.tsv": subject_ids,
        "LICENSE-DATA": license_data,
    }
    result["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(raw).hexdigest()}  {name}\n" for name, raw in sorted(result.items())
    ).encode()
    result[ARCHIVE] = archive(result)
    result[ARCHIVE + ".sha256"] = (
        hashlib.sha256(result[ARCHIVE]).hexdigest() + "  " + ARCHIVE + "\n"
    ).encode()
    return result


def subject_migration(root: Path) -> bytes:
    frozen = frozen_root(root)
    entries = ip.document((frozen / ip.MANIFEST).read_bytes())["records"]
    rows = [
        {
            "old_subject_id": mim_curie_for_stem(Path(r["path"]).stem),
            "new_subject_id": r["mim_id"],
            "owner_record": r["path"],
        }
        for r in entries
    ]
    require(len({r["old_subject_id"] for r in rows}) == len(rows), "ambiguous historical subject")
    return native._tsv(["old_subject_id", "new_subject_id", "owner_record"], rows)


def expected(root: Path) -> tuple[dict[str, bytes], dict, dict]:
    root = root.resolve()
    head = clean_head(root)
    loaded = release.load_release_review(root, Path(MAPPING_REVIEW))
    files, manifest = release.products(loaded)
    notes = (root / NOTES).read_bytes()
    loaded["input_snapshot"][root / NOTES] = hashlib.sha256(notes).hexdigest()
    license_data = (root / "LICENSE-DATA").read_bytes()
    loaded["input_snapshot"][root / "LICENSE-DATA"] = hashlib.sha256(license_data).hexdigest()
    result = package_products(files, manifest, head, notes, subject_migration(root), license_data)
    native._check_snapshot(loaded)
    require(clean_head(root) == head, "producer changed during packaging")
    return result, manifest, loaded


def validate(root: Path, output: Path) -> dict:
    files, manifest, loaded = expected(root)
    require(not output.is_symlink() and output.is_dir(), "package must be a regular directory")
    require(
        {p.name for p in output.iterdir()} == set(files), "unexpected or missing package member"
    )
    for name, raw in files.items():
        path = output / name
        require(
            not path.is_symlink() and path.is_file() and path.read_bytes() == raw,
            "package differs: " + name,
        )
    native._check_snapshot(loaded)
    return {
        "integrity": "PASS",
        "producer_commit": clean_head(root),
        "counts": manifest["counts"],
        "artifacts": {
            name: {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}
            for name, raw in sorted(files.items())
        },
    }


def build(root: Path, output: Path) -> dict:
    files, _, loaded = expected(root)
    require(not any(p.is_symlink() for p in (output, *output.parents)), "aliased package output")
    require(not output.exists(), "package output must be new")
    native._check_snapshot(loaded)
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in files.items():
        with (output / name).open("xb") as stream:
            stream.write(raw)
    native._check_snapshot(loaded)
    return validate(root, output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    result = (validate if args.validate_only else build)(args.root, args.output)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
