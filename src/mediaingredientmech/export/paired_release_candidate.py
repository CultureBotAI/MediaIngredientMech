"""Reproduce the two checksum-bound December candidate archives from their native producers."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from mediaingredientmech.curate.publication_guard import no_alias
from mediaingredientmech.export import registered_owner_kgx as registry
from mediaingredientmech.export.release_directory import staged_release

# This commit supplies the independently checked complete and one-owner reference products.
COMPANION_REVISION = "ecd76c0fd17113a321a302590ea6899c3729f754"
SSSOM_TREE = "50a361508cd7fbedcdf7707d449a0a1713e8580b"
REVIEW = "reports/successor_sssom_20261208/mapping-review.json"
REFERENCES = "reports/successor_sssom_20261208/registered-owner-kgx"
CANARY = "MIM:0002957"


def git(root: Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "--no-replace-objects", "-C", str(root), *args])


def checkout_producer(repository: Path, checkout: Path) -> None:
    """Create a fresh private checkout from the source objects in the candidate repository."""
    git(repository, "merge-base", "--is-ancestor", registry.REVISION, COMPANION_REVISION)
    git(repository, "merge-base", "--is-ancestor", COMPANION_REVISION, "HEAD")
    git(repository, "clone", "--quiet", "--no-checkout", "--shared", str(repository), str(checkout))
    git(checkout, "checkout", "--quiet", "--detach", registry.REVISION)
    selected = git(checkout, "rev-parse", "HEAD", "HEAD^{tree}").decode().splitlines()
    if selected != [registry.REVISION, SSSOM_TREE]:
        raise ValueError("Different reviewed SSSOM producer commit or tree")
    history = "conf/frozen-release-proof-history.json"
    revision = json.loads(git(checkout, "show", f"{registry.REVISION}:{history}"))["git_revision"]
    available = subprocess.run(
        [
            "git",
            "--no-replace-objects",
            "-C",
            str(checkout),
            "cat-file",
            "-e",
            revision + "^{commit}",
        ],
        capture_output=True,
    )
    if available.returncode:
        subprocess.run(
            [sys.executable, "scripts/fetch_native_proof_history.py", "--manifest", history],
            cwd=checkout,
            env={**os.environ, "GIT_NO_REPLACE_OBJECTS": "1", "PYTHONPATH": str(checkout / "src")},
            check=True,
        )


def build_sssom(checkout: Path, output: Path) -> None:
    """Run the byte-pinned native package operator with its own source and dependencies."""
    environment = {
        **os.environ,
        "GIT_NO_REPLACE_OBJECTS": "1",
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": str(checkout / "src"),
    }
    command = [
        sys.executable,
        "-P",
        "-m",
        "mediaingredientmech.export.sssom_release_package",
        "--root",
        str(checkout),
        "--review",
        REVIEW,
        "--output",
        str(output),
    ]
    subprocess.run(command, cwd=checkout, env=environment, check=True)
    subprocess.run([*command, "--validate-only"], cwd=checkout, env=environment, check=True)


def checksum(name: str, raw: bytes) -> bytes:
    return f"{hashlib.sha256(raw).hexdigest()}  {name}\n".encode()


def verified_archives(
    repository: Path,
    standalone: Path,
    companion: Path,
    native_members: dict[str, bytes],
    *,
    canary: bool,
) -> dict[str, bytes]:
    """Check the two physical products against the frozen edition before publishing the pair."""
    inner = (standalone / registry.ARCHIVE).read_bytes()
    inner_sum = checksum(registry.ARCHIVE, inner)
    if (
        hashlib.sha256(inner).hexdigest() != registry.ARCHIVE_SHA
        or (standalone / (registry.ARCHIVE + ".sha256")).read_bytes() != inner_sum
        or (companion / registry.ARCHIVE).read_bytes() != inner
    ):
        raise ValueError("Different physical SSSOM archive or checksum")
    manifest = "canary-manifest.json" if canary else "full-manifest.json"
    if (companion / "manifest.json").read_bytes() != git(
        repository, "show", f"{COMPANION_REVISION}:{REFERENCES}/{manifest}"
    ):
        raise ValueError("Different registry companion reference manifest")
    name = "mim-registered-owner-canary.tar.gz" if canary else registry.COMPANION
    outer = (companion / name).read_bytes()
    outer_sum = checksum(name, outer)
    if outer != native_members[name] or (companion / (name + ".sha256")).read_bytes() != outer_sum:
        raise ValueError("Different registry companion archive or checksum")
    if not canary and outer_sum != git(
        repository, "show", f"{COMPANION_REVISION}:{REFERENCES}/{name}.sha256"
    ):
        raise ValueError("Different frozen registry companion archive")
    return {
        registry.ARCHIVE: inner,
        registry.ARCHIVE + ".sha256": inner_sum,
        name: outer,
        name + ".sha256": outer_sum,
    }


def build(repository: Path, output: Path, *, canary: bool = False) -> None:
    repository, output = repository.resolve(), output.absolute()
    no_alias(output)
    if output.exists():
        raise ValueError("Release output must be new")
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".mim-paired-candidate-", dir=output.parent) as temporary:
        work = Path(temporary)
        checkout = work / "producer"
        checkout_producer(repository, checkout)
        standalone = work / "sssom"
        build_sssom(checkout, standalone)
        companion = work / "registry"
        package = (standalone / registry.ARCHIVE).read_bytes()
        owner = CANARY if canary else None
        files, _ = registry.products(repository, package, owner)
        with staged_release(companion, files) as stage:
            registry.readback(stage, files)
        # Reconstruct independently from the actual saved inner archive, as the native QC does.
        reread, _ = registry.products(
            repository, (companion / registry.ARCHIVE).read_bytes(), owner
        )
        registry.readback(companion, reread)
        pair = verified_archives(repository, standalone, companion, reread, canary=canary)
        with staged_release(output, pair) as stage:
            registry.readback(stage, pair)
        registry.readback(output, pair)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--scope", choices=("canary", "complete"), default="complete")
    args = parser.parse_args()
    build(args.repository, args.output, canary=args.scope == "canary")


if __name__ == "__main__":
    main()
