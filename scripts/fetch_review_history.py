"""Acquire declared public archival bases before the unchanged native review gate."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PUBLIC_REPOSITORY = "https://github.com/CultureBotAI/MediaIngredientMech.git"
MANIFEST = "conf/review-history.json"


class HistoryError(ValueError):
    """Required archival history is missing or disagrees with its declaration."""


def git(root: Path, *args: str, timeout: int = 30) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args], capture_output=True, text=True,
        timeout=timeout, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )
    if result.returncode:
        raise HistoryError(f"git {args[0]} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def read_manifest(root: Path) -> list[dict]:
    document = json.loads((root / MANIFEST).read_text())
    if (set(document) != {"version", "bases"} or type(document["version"]) is not int
            or document["version"] != 1):
        raise HistoryError("unsupported review-history manifest")
    bases = document["bases"]
    if not isinstance(bases, list) or not bases:
        raise HistoryError("review-history bases must be a nonempty list")
    revisions, refs, paths = set(), set(), set()
    for base in bases:
        if set(base) != {"git_revision", "retained_ref", "reviews"}:
            raise HistoryError("unexpected review-history base fields")
        revision, ref = base["git_revision"], base["retained_ref"]
        if not isinstance(revision, str) or not re.fullmatch(r"[0-9a-f]{40}", revision):
            raise HistoryError("review base must be a full commit ID")
        if not isinstance(ref, str) or not re.fullmatch(r"refs/tags/review-source/[0-9]{8}-" + revision[:8], ref):
            raise HistoryError("review base must use its exact archival tag namespace")
        if revision in revisions or ref in refs:
            raise HistoryError("duplicate review-history base")
        revisions.add(revision)
        refs.add(ref)
        if not isinstance(base["reviews"], list) or not base["reviews"]:
            raise HistoryError("review base has no declared bundles")
        for review in base["reviews"]:
            if set(review) != {"review_id", "yaml_sha256", "markdown_sha256"}:
                raise HistoryError("unexpected review-history bundle fields")
            review_id = review["review_id"]
            if not isinstance(review_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,159}", review_id):
                raise HistoryError("unsafe review ID")
            if review_id in paths:
                raise HistoryError("duplicate review-history bundle")
            paths.add(review_id)
            for name, field in (("review.yaml", "yaml_sha256"), ("review.md", "markdown_sha256")):
                expected = review[field]
                if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
                    raise HistoryError("review bundle requires a full SHA-256")
                path = root / "reviews/structured" / review_id / name
                if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                    raise HistoryError(f"declared review bytes changed: {path.relative_to(root)}")
    return bases


def acquire_base(root: Path, base: dict) -> None:
    revision, ref = base["git_revision"], base["retained_ref"]
    # This URL is never taken from a review, manifest, CLI or origin.
    # A PR head can bootstrap maintainer tag publication, but is not an archive.
    try:
        advertised = git(root, "ls-remote", "--exit-code", "--tags", PUBLIC_REPOSITORY, ref, ref + "^{}")
    except HistoryError as exc:
        raise HistoryError(f"required public archival tag unavailable: {ref}: {exc}") from exc
    objects = {}
    for line in advertised.splitlines():
        fields = line.split()
        if (len(fields) != 2 or not re.fullmatch(r"[0-9a-f]{40}", fields[0])
                or fields[1] not in {ref, ref + "^{}"} or fields[1] in objects):
            raise HistoryError("unexpected archival tag advertisement")
        objects[fields[1]] = fields[0]
    if ref not in objects or objects.get(ref + "^{}", objects[ref]) != revision:
        raise HistoryError(f"public archival tag does not resolve to {revision}: {ref}")
    existing = git(root, "for-each-ref", "--format=%(refname)", ref).splitlines()
    if existing:
        if existing != [ref] or git(root, "rev-parse", "--verify", ref + "^{commit}") != revision:
            raise HistoryError(f"local archival tag disagrees: {ref}")
        return
    # Fetch the advertised exact commit, not a movable branch or untrusted URL.
    # Do not change FETCH_HEAD, HEAD, the index, worktree, or an existing tag.
    git(root, "fetch", "--no-tags", "--no-write-fetch-head", "--depth=1",
        PUBLIC_REPOSITORY, revision, timeout=180)
    if git(root, "rev-parse", "--verify", revision + "^{commit}") != revision:
        raise HistoryError(f"fetched review base is not the declared commit: {revision}")
    git(root, "update-ref", ref, revision, "0" * 40)
    if git(root, "rev-parse", "--verify", ref + "^{commit}") != revision:
        raise HistoryError(f"local archival tag did not retain the declared commit: {ref}")


def acquire_history(root: Path) -> list[dict]:
    bases = read_manifest(root)
    for base in bases:
        acquire_base(root, base)
    if read_manifest(root) != bases:
        raise HistoryError("review-history manifest changed during acquisition")
    return [{"git_revision": base["git_revision"], "retained_ref": base["retained_ref"]} for base in bases]


def main() -> int:
    try:
        result = acquire_history(Path(__file__).resolve().parents[1])
    except (HistoryError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print(f"review history acquisition failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"retained_bases": result, "scientific_approval": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
