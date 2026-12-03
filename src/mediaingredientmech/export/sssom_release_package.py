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

from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export.sssom_withdrawals import require
from mediaingredientmech.identity_projection import MAPPING_REVIEW

NOTES = "docs/sssom-release-20261203-notes.md"
ARCHIVE = "mim-reviewed-sssom.tar.gz"


def clean_head(root: Path) -> str:
    def git(*args):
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
    files: dict[str, bytes], manifest: dict, head: str, notes: bytes
) -> dict[str, bytes]:
    counts = manifest["counts"]
    readme = f"""# MediaIngredientMech reviewed SSSOM candidate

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

This is a local candidate awaiting independent review and owner approval.
Rebuild from the merged main commit before any eventual publication.
No imported positive scientific decisions, KGX installation or production update are implied.
The supported graph is a separate, unchanged product and is not certified by this package.

`SHA256SUMS` covers the five payload files and the archive.
The archive contains only the five payload files, in sorted order, with fixed metadata.
It excludes itself and `SHA256SUMS` to avoid a checksum cycle.
Check with `shasum -a 256 -c SHA256SUMS`.
Reproduce from this clean producer commit using:
`just package-reviewed-sssom <new-output-directory>`.

""".encode() + notes
    result = {**files, "README.md": readme}
    result[ARCHIVE] = archive(result)
    result["SHA256SUMS"] = "".join(
        f"{hashlib.sha256(raw).hexdigest()}  {name}\n" for name, raw in sorted(result.items())
    ).encode()
    return result


def expected(root: Path) -> tuple[dict[str, bytes], dict, dict]:
    root = root.resolve()
    head = clean_head(root)
    loaded = release.load_release_review(root, Path(MAPPING_REVIEW))
    files, manifest = release.products(loaded)
    notes = (root / NOTES).read_bytes()
    loaded["input_snapshot"][root / NOTES] = hashlib.sha256(notes).hexdigest()
    result = package_products(files, manifest, head, notes)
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
