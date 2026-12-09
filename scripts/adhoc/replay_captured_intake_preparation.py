"""Reopen the real current preparation through the integrated publisher, MIM #1762, 2026-12-09.

Inputs are the detached generation target, source roots and original prepared
manifest digest. Output is a verified preparation digest and owner count.
"""

import argparse
from pathlib import Path

from mediaingredientmech.curate import stable_sssom_publication as publication


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("target", "source", "receipts", "archive"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    api = publication.native()
    target = api.root_path(args.target, "integrated generation target")
    inputs = api.Inputs(target)
    publication._CAPTURE.bind(inputs)
    op = publication._intake_implementation().source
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
