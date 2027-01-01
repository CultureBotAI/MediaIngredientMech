"""Replay a staged CultureMech intake with the native MIM producer (#1616, 2026-12-05).

Inputs: a checkout with the pinned CultureMech transport files, a repository-relative
package manifest, and its SHA-256. Output: a JSON component receipt on stdout. The
native implementation writes isolated replay artifacts under the checkout's .temp/.
"""

import argparse
import json
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("package", help="repository-relative path to the accepted package.json")
    parser.add_argument("sha256", help="expected SHA-256 of the accepted package.json")
    args = parser.parse_args()

    root = args.root.resolve(strict=True)
    sys.path.insert(0, str(root / "src"))
    from mediaingredientmech.export import source_bindings

    capture = source_bindings._require_capture()
    if capture.root != root:
        raise ValueError("Executed producer and selected checkout differ")
    native = capture.load("mediaingredientmech.export.culturemech_replay")
    inputs = source_bindings._Inputs(root)
    reference = {"path": args.package, "sha256": args.sha256}
    selected = native.Selection(inputs, reference)
    proof = native.replay(selected)
    capture.verify()
    print(
        json.dumps(
            {
                "component": native.CAPABILITY,
                "producer": capture.git,
                "package": reference,
                "selected_inputs": len(selected.required_inputs),
                "replay": proof,
            },
            sort_keys=True,
        )
    )


if __name__ == "__main__":
    main()
