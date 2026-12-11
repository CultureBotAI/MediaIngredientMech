"""Verify local or downloaded assets against a native SSSOM validation receipt.

Inputs: producer receipt/commit and package directory or versioned GitHub release.
Output: verified local files or a fresh download directory. MIM #2088/#2089, 2026-12-11.
"""

import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

REPO = "CultureBotAI/MediaIngredientMech"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_directory(directory, artifacts):
    require(directory.is_dir() and not directory.is_symlink(), f"Invalid directory: {directory}")
    require({p.name for p in directory.iterdir()} == artifacts.keys(), "Package members differ")
    for name, metadata in artifacts.items():
        path = directory / name
        require(path.is_file() and not path.is_symlink(), f"Invalid file: {name}")
        data = path.read_bytes()
        require(len(data) == metadata["bytes"], f"Package size differs: {name}")
        require(
            hashlib.sha256(data).hexdigest() == metadata["sha256"], f"Package hash differs: {name}"
        )


def gh_json(*args):
    return json.loads(subprocess.check_output(["gh", *args]))


def snapshot(tag, commit, release_id, state, artifacts):
    # A release target may name a moving branch. Resolve the version tag itself.
    resolved = gh_json("api", f"repos/{REPO}/commits/refs%2Ftags%2F{tag}")["sha"]
    require(resolved == commit, "Release tag differs from the approved commit")
    release = gh_json(
        "release", "view", tag, "--repo", REPO, "--json", "databaseId,tagName,isDraft,isPrerelease"
    )
    require(
        release
        == {
            "databaseId": release_id,
            "tagName": tag,
            "isDraft": state == "draft",
            "isPrerelease": False,
        },
        "Release identity or publication state differs",
    )
    pages = gh_json(
        "api", "--paginate", "--slurp", f"repos/{REPO}/releases/{release_id}/assets?per_page=100"
    )
    ids = {}
    for page in pages:
        for asset in page:
            name = asset["name"]
            require(name in artifacts and name not in ids, f"Unexpected release asset: {name}")
            require(asset["state"] == "uploaded", f"Incomplete upload: {name}")
            require(asset["size"] == artifacts[name]["bytes"], f"Remote size differs: {name}")
            require(
                asset["digest"] == "sha256:" + artifacts[name]["sha256"],
                f"Remote hash differs: {name}",
            )
            ids[name] = asset["id"]
    require(ids.keys() == artifacts.keys(), "Missing release assets")
    return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("commit")
    subcommands = parser.add_subparsers(dest="command", required=True)
    subcommands.add_parser("local").add_argument("directory", type=Path)
    download = subcommands.add_parser("download")
    download.add_argument("tag")
    download.add_argument("release_id", type=int)
    download.add_argument("state", choices=("draft", "public"))
    download.add_argument("directory", type=Path)
    args = parser.parse_args()
    require(re.fullmatch(r"[0-9a-f]{40}", args.commit), "Expected full producer commit")
    receipt = json.loads(args.receipt.read_bytes())
    require(
        receipt["integrity"] == "PASS" and receipt["producer_commit"] == args.commit,
        "Wrong validation receipt",
    )
    artifacts = receipt["artifacts"]
    require(len(artifacts) == 10, "Expected ten native package members")
    if args.command == "local":
        check_directory(args.directory, artifacts)
        return
    require(re.fullmatch(r"mim-sssom-[0-9]{4}-[0-9]{2}-[0-9]{2}", args.tag), "Invalid version tag")
    remote = args.tag, args.commit, args.release_id, args.state, artifacts
    before = snapshot(*remote)
    args.directory.mkdir()
    subprocess.run(
        ["gh", "release", "download", args.tag, "--repo", REPO, "--dir", str(args.directory)],
        check=True,
    )
    check_directory(args.directory, artifacts)
    require(snapshot(*remote) == before, "Release attachments changed during download")
    print(f"Verified {args.state} release {args.release_id} at {args.tag} ({args.commit})")


if __name__ == "__main__":
    main()
