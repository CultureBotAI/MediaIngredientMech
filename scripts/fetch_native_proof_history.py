"""Acquire the declared native graph-proof archive without moving current history.

The proposed archive is a lightweight tag. Publishing it is a separate owner
operation; running this helper only acquires it after exact public verification.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import argparse
from pathlib import Path, PurePosixPath

if __package__:
    from .fetch_review_history import PUBLIC_REPOSITORY, HistoryError, git
else:
    from fetch_review_history import PUBLIC_REPOSITORY, HistoryError, git

MANIFEST = "conf/native-proof-history.json"


def read_manifest(root: Path, manifest_path: str = MANIFEST) -> dict:
    if manifest_path not in {MANIFEST, "conf/frozen-release-proof-history.json"}:
        raise HistoryError("unexpected native proof manifest path")
    value = json.loads((root / manifest_path).read_text())
    if (
        set(value)
        != {
            "version",
            "git_revision",
            "retained_ref",
            "tag_kind",
            "consumer",
            "consumer_sha256",
            "source_files",
        }
        or type(value["version"]) is not int
        or value["version"] != 1
    ):
        raise HistoryError("invalid native proof manifest")
    revision, ref = value["git_revision"], value["retained_ref"]
    if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
        raise HistoryError("native proof requires exact commit")
    if (
        value["tag_kind"] != "lightweight"
        or not isinstance(ref, str)
        or not re.fullmatch(r"refs/tags/review-source/[0-9]{8}-" + revision[:8], ref)
    ):
        raise HistoryError("native proof requires exact lightweight archival ref")
    sources = value["source_files"]
    if not isinstance(sources, dict) or not sources:
        raise HistoryError("native proof source files are required")
    for name, digest in {**sources, value["consumer"]: value["consumer_sha256"]}.items():
        path = PurePosixPath(name)
        if (
            path.is_absolute()
            or ".." in path.parts
            or str(path) != name
            or not re.fullmatch(r"[A-Za-z0-9_./-]+", name)
        ):
            raise HistoryError("unsafe native proof path")
        if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise HistoryError("native proof requires SHA256")
    consumer = root / value["consumer"]
    if (
        consumer.is_symlink()
        or hashlib.sha256(consumer.read_bytes()).hexdigest() != value["consumer_sha256"]
    ):
        raise HistoryError("native proof consumer changed")
    return value


def verify_sources(root: Path, manifest: dict) -> None:
    revision = manifest["git_revision"]
    for name, expected in manifest["source_files"].items():
        # Byte output is required: the general git text helper strips whitespace.
        raw = subprocess.run(
            ["git", "-C", str(root), "show", revision + ":" + name],
            check=True,
            capture_output=True,
            timeout=30,
            env={**os.environ, "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"},
        ).stdout
        if hashlib.sha256(raw).hexdigest() != expected:
            raise HistoryError("native proof source differs: " + name)


def acquire(root: Path, manifest_path: str = MANIFEST) -> dict:
    manifest = read_manifest(root, manifest_path)
    revision, ref = manifest["git_revision"], manifest["retained_ref"]
    advertised = git(
        root, "ls-remote", "--exit-code", "--tags", PUBLIC_REPOSITORY, ref, ref + "^{}"
    )
    if [line.split() for line in advertised.splitlines()] != [[revision, ref]]:
        raise HistoryError("native proof archive must be the exact lightweight tag")
    existing = git(root, "for-each-ref", "--format=%(refname)", ref).splitlines()
    if existing:
        if existing != [ref] or git(root, "rev-parse", "--verify", ref) != revision:
            raise HistoryError("conflicting native proof archival ref")
    else:
        git(
            root,
            "fetch",
            "--no-tags",
            "--no-write-fetch-head",
            PUBLIC_REPOSITORY,
            ref + ":" + ref,
            timeout=180,
        )
    if (
        git(root, "rev-parse", "--verify", ref) != revision
        or git(root, "rev-parse", "--verify", ref + "^{commit}") != revision
    ):
        raise HistoryError("acquired native proof ref differs")
    verify_sources(root, manifest)
    if read_manifest(root, manifest_path) != manifest:
        raise HistoryError("native proof manifest changed during acquisition")
    return {"git_revision": revision, "retained_ref": ref, "scientific_approval_added": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", default=MANIFEST)
    args = parser.parse_args()
    try:
        result = acquire(Path(__file__).resolve().parents[1], args.manifest)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print(f"Native proof history acquisition failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
