"""Replay original native intake receipts with independently located MIM Git objects (#1793, 2026-12-09).

Read evidence from the original intake checkout and verify Git history in the selected
consumer checkout (#2053). Output contains only historical source and canonical summaries.
"""

import argparse
import json
from pathlib import Path

from mediaingredientmech.curate.publication_guard import FrozenFile
from mediaingredientmech.validation.semantic_transition import _QualifiedReaders


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, required=True, help="checkout with the prepared intake manifest"
    )
    parser.add_argument(
        "--consumer-root",
        type=Path,
        help="checkout whose Git history should verify (defaults to --root)",
    )
    parser.add_argument("--originals", type=Path, required=True)
    parser.add_argument("--canary", action="store_true")
    args = parser.parse_args()
    root = args.root.resolve()
    consumer = args.consumer_root.resolve() if args.consumer_root is not None else root
    readers = _QualifiedReaders(Path(__file__).resolve().parents[2])
    history = readers.steps.history
    intake = history.intake
    api = intake.api
    frozen = {}
    manifest = api.document(api.git(root, "show", "HEAD:" + intake.MANIFEST))
    source = manifest["source_acquisition"]["root"]
    originals = manifest["source_drafts_root"]

    def read(origin, ref):
        name = api.relative(ref["path"])
        if origin == originals:
            path = args.originals.resolve() / name
            if path not in frozen:
                frozen[path] = FrozenFile.capture(path)
            raw = frozen[path].content
        else:
            intake.require(origin == source, "unknown original evidence root")
            raw = api.git(root, "show", "HEAD:" + str(name))
        intake.require(api.sha(raw) == ref["sha256"], "different copied source bytes: " + str(name))
        return raw

    source_inputs = history.OriginalInputs(source, read)
    selected = source_inputs.ref(manifest["selector"])
    lineage = source_inputs.ref(manifest["lineage"])
    if args.canary:
        step = selected["steps"][0]
        intake.compare_original(
            consumer, history.OriginalInputs(originals, read), step, lineage["source_steps"][0]
        )
        result = {
            "scope": "one-original-pair",
            "revision": step["revision"],
            "changed_owner_paths": step["changed_owner_paths"],
        }
    else:
        result = history.verify(
            consumer,
            source,
            read,
            lineage["publication_snapshots"][0]["sha256_by_path"],
            lineage["publication_snapshots"][-1]["sha256_by_path"],
        )
    for f in frozen.values():
        f.verify()
    readers.check()
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
