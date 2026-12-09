"""Reopen the real current preparation through the integrated publisher, MIM #1762, 2026-12-09.

Inputs are the detached generation target, source roots and original prepared
manifest digest. Output is a verified preparation digest and owner count.
"""

import argparse
import json
from pathlib import Path

from mediaingredientmech.curate import stable_sssom_publication as publication


def check_producer(target, source, manifest_sha256, *, ancestor_loader=False):
    from mediaingredientmech.curate import qualified_publication

    combined, publisher = qualified_publication.implementation()
    api = publisher.native()
    inputs = api.Inputs(api.root_path(target, "integrated release operator"))
    combined.bind(inputs)
    op = publisher._intake_implementation(source).source
    original = op.successor._CAPTURE
    prepared = api.Inputs(original.root)
    raw = prepared.read(op.MANIFEST, manifest_sha256)
    expected = api.document(raw)
    pins = {p: api.sha(b) for p, (b, _) in original.files.items()}
    op.require(
        inputs.read(op.MANIFEST, manifest_sha256) == raw
        and len(pins) == 29
        and pins == expected["source_producer"]
        and expected["source_acquisition"] == op.successor._identity(original.root)
        and original.runtime == expected["runtime"],
        "signed original intake producer differs",
    )
    name = "scripts/aggregate_records.py"
    original.script(name)
    original.verify()
    combined.verify()
    inputs.verify()
    prepared.verify()
    result = {
        "scope": "original_intake_producer_only",
        "target_commit": api.git(inputs.root, "rev-parse", "HEAD").decode().strip(),
        "prepared_sha256": api.sha(raw),
        "original_source_commit": expected["source_acquisition"]["head"],
        "source_producer_files": pins,
        "source_producer_files_sha256": api.sha(api.encoded(pins)),
        "original_aggregate_sha256": pins[name],
        "combined_aggregate_sha256": api.sha(publisher._CAPTURE.files[name][0]),
    }
    if ancestor_loader:
        successor = op.successor
        references = successor._ancestry(original.root, expected["predecessor"])
        reference = references[0]
        op.require(reference["kind"] == "successor", "expected the genuine original successor")
        root = api.root_path(reference["identity"]["root"], "first recorded ancestor")
        guard = successor._producer_bytes(references)
        capture, ancestor = guard.load(
            root, "src/mediaingredientmech/curate/curation_successor_producer.py"
        )
        code = {name: api.sha(raw) for name, (raw, _) in capture.files.items()}
        op.require(
            ancestor._CAPTURE is capture
            and code == reference["producer"]["files"]
            and capture.runtime == reference["producer"]["runtime"],
            "different ancestor loader, files or runtime",
        )
        guard.verify()
        original.verify()
        combined.verify()
        inputs.verify()
        prepared.verify()
        result.update(
            scope="original_intake_and_recorded_ancestor_loader",
            ancestor_commit=reference["identity"]["head"],
            ancestor_files=len(code),
            ancestor_producer_files_sha256=api.sha(api.encoded(code)),
            ancestor_runtime_sha256=api.sha(api.encoded(capture.runtime)),
            ancestry_length=len(references),
        )
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("target", "source"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--receipts", type=Path)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--producer-only", action="store_true")
    parser.add_argument("--ancestor-loader-only", action="store_true")
    args = parser.parse_args()
    if args.producer_only or args.ancestor_loader_only:
        print(
            json.dumps(
                check_producer(
                    args.target,
                    args.source,
                    args.manifest_sha256,
                    ancestor_loader=args.ancestor_loader_only,
                ),
                sort_keys=True,
            )
        )
        return
    if args.receipts is None or args.archive is None:
        parser.error("--receipts and --archive are required for full preparation verification")
    api = publication.native()
    target = api.root_path(args.target, "integrated generation target")
    inputs = api.Inputs(target)
    publication._CAPTURE.bind(inputs)
    op = publication._intake_implementation(args.source).source
    current = op.Acquisition(args.source, args.receipts, args.archive)
    expected = inputs.read(op.MANIFEST, args.manifest_sha256)
    op.require(
        expected
        == current.inputs.read(op.MANIFEST, args.manifest_sha256)
        == api.encoded(current.prepared()),
        "publisher did not reconstruct the original preparation",
    )
    head = api.git(target, "rev-parse", "HEAD").decode().strip()
    api.git(target, "merge-base", "--is-ancestor", op.scope.HEAD, head)
    op.require(
        api.baseline_inventory(target, head) == current.owners,
        "integrated Git owner inventory differs",
    )
    op.transition.check_live_owner_inventory(api.inventory(target), current.owners)
    for name, pin in current.lineage["live_source_sha256"].items():
        if pin is None:
            op.require(
                not (target / name).exists() and not (target / name).is_symlink(),
                "expected absent product",
            )
        else:
            op.require(
                inputs.read(name, pin) == op.scope._tracked(target, head, name),
                "maintained generation input differs",
            )
    current.check()
    publication._CAPTURE.verify()
    inputs.verify()
    print("PREPARED", head, len(current.owners), api.sha(expected))


if __name__ == "__main__":
    main()
