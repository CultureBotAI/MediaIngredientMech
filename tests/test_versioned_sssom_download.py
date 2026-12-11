"""Regression checks for the versioned release handoff (#2087–2089)."""

import hashlib
import json
import runpy
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/adhoc/verify_versioned_sssom_download.py"
TAG = "mim-sssom-2026-12-05"
COMMIT = "a" * 40


@pytest.mark.parametrize("mutation", ["missing", "extra", "changed", "replaced_attachment", "none"])
def test_release_download_uses_original_validation(tmp_path, monkeypatch, mutation):
    payload = b"reviewed"
    artifacts = {
        f"file-{n}": {"sha256": hashlib.sha256(payload).hexdigest(), "bytes": len(payload)}
        for n in range(10)
    }
    receipt = tmp_path / "validation.json"
    receipt.write_text(
        json.dumps({"integrity": "PASS", "producer_commit": COMMIT, "artifacts": artifacts})
    )
    destination = tmp_path / "download"
    monkeypatch.setattr(
        sys,
        "argv",
        [str(SCRIPT), str(receipt), COMMIT, "download", TAG, "37", "draft", str(destination)],
    )

    def gh(command):
        if command[1] == "release":
            value = {"databaseId": 37, "tagName": TAG, "isDraft": True, "isPrerelease": False}
        elif "--paginate" in command:
            replaced = mutation == "replaced_attachment" and destination.exists()
            value = [
                [
                    {
                        "id": n + int(replaced),
                        "name": name,
                        "size": len(payload),
                        "state": "uploaded",
                        "digest": "sha256:" + metadata["sha256"],
                    }
                    for n, (name, metadata) in enumerate(artifacts.items())
                ]
            ]
        else:
            value = {"sha": COMMIT}
        return json.dumps(value).encode()

    def download(command, *, check):
        assert command[:3] == ["gh", "release", "download"] and check
        for name in artifacts:
            (destination / name).write_bytes(payload)
        if mutation == "extra":
            (destination / ".extra").touch()
        elif mutation == "missing":
            (destination / "file-1").unlink()
        elif mutation == "changed":
            (destination / "file-1").write_bytes(b"REVIEWED")

    monkeypatch.setattr(subprocess, "check_output", gh)
    monkeypatch.setattr(subprocess, "run", download)
    if mutation == "none":
        runpy.run_path(str(SCRIPT), run_name="__main__")
    else:
        with pytest.raises(
            ValueError, match="Package members differ|Package hash differs|attachments changed"
        ):
            runpy.run_path(str(SCRIPT), run_name="__main__")


def test_documented_new_version_tag_preserves_existing_refs(tmp_path):
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=tmp_path, text=True).strip()

    git("init", "-q")
    git("init", "--bare", "-q", "remote.git")
    git(
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "first",
    )
    first = git("rev-parse", "HEAD")
    git(
        "-c",
        "user.name=Fixture",
        "-c",
        "user.email=fixture@example.invalid",
        "-c",
        "commit.gpgsign=false",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        "second",
    )
    second = git("rev-parse", "HEAD")
    doc = (ROOT / "docs/SSSOM_RELEASE.md").read_text()
    block = doc[
        doc.index('ref="refs/tags/$RELEASE_TAG"') : doc.index('gh release create "$RELEASE_TAG"')
    ]
    # Local bare remote supplies the tag lookup that the live command sends to GitHub.
    script = (
        """set -euo pipefail
remote=remote.git
repo=fixture
APPROVED_MAIN=$1
RELEASE_TAG=$2
gh() { git --git-dir=remote.git rev-parse "$ref^{commit}"; }
"""
        + block
    )
    for expected, status in [(first, 0), (first, 0), (second, 1)]:
        result = subprocess.run(["bash", "-c", script, "fixture", expected, TAG], cwd=tmp_path)
        assert result.returncode == status
        assert git("--git-dir=remote.git", "rev-parse", f"refs/tags/{TAG}") == first
