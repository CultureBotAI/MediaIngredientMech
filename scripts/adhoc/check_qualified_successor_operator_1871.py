"""Check the committed MIM correction and publication operators for #1871 (2026-12-09).

Optionally replay a pinned ordinary Claw generation. Print a portable JSON receipt.
"""

import argparse
import json
from pathlib import Path

from replay_primary_method_generation_1856 import replay

from mediaingredientmech.curate import qualified_correction, qualified_publication


def describe(capture, api):
    native = capture.receipt(api.Inputs(capture.root))
    context = native["selected_context"]
    if context["state"] != "git_commit" or context["changed_inputs"]:
        raise ValueError("The operator must match its committed dependency files")
    return {
        "git_revision": context["git_revision"],
        "files": native["files"],
        "runtime": native["runtime"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("inspect", help="verify both native operator captures")
    rehearsal = commands.add_parser("replay", help="verify a pinned diagnostic from real inputs")
    for name in ("mim", "claw", "kg", "manifest"):
        rehearsal.add_argument(name, type=Path)
    rehearsal.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()

    source_capture, _ = qualified_correction.implementation()
    release_capture, publication = qualified_publication.implementation()
    api = publication.native()
    source = describe(source_capture, api)
    release = describe(release_capture, api)
    if source["git_revision"] != release["git_revision"] or source["runtime"] != release["runtime"]:
        raise ValueError(
            "The correction and publication operators must share a revision and runtime"
        )
    if any(release["files"].get(path) != pin for path, pin in source["files"].items()):
        raise ValueError("The publisher does not capture the complete source operator")
    result = {
        "scope": "committed correction and publication operators",
        "operator_revision": release["git_revision"],
        "source_files": source["files"],
        "publication_files": release["files"],
        "runtime": release["runtime"],
    }
    if args.command == "replay":
        result["diagnostic_generation"] = replay(
            args.mim.resolve(),
            args.claw.resolve(),
            args.kg.resolve(),
            args.manifest.resolve(),
            publisher=publication,
            expected_manifest_sha256=args.manifest_sha256,
        )
    for capture in (source_capture, release_capture):
        capture.check_context(capture.root, release["git_revision"])
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
