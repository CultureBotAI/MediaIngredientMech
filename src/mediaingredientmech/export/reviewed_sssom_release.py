"""Standalone release wrapper: immutable native proof, then negative-only holds.

The historical exporter stays byte-identical. Graph and companion consumers
continue using their own unchanged proofs. Output must be a fresh directory.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export import sssom_successor
from mediaingredientmech.export.sssom_current_selection import select_current
from mediaingredientmech.export.sssom_withdrawals import apply_withdrawals, require
from mediaingredientmech.identity_projection import MAPPING_REVIEW
from mediaingredientmech.validation.frozen_release_proof import load_frozen_review


def load_historical_release(root: Path) -> dict:
    """Prove the pinned historical inventory and apply only its sixteen holds."""
    loaded = load_frozen_review(root)
    require(
        "identity_projection" in loaded["review"], "release requires the frozen projected review"
    )
    frozen_root = loaded["review_path"].parents[2]
    return apply_withdrawals(frozen_root, loaded, policy_root=root)


def load_release_review(root: Path, review_path: Path) -> dict:
    selected = review_path if review_path.is_absolute() else root / review_path
    if selected.absolute() == (root / sssom_successor.MAPPING).absolute():
        return sssom_successor.load_successor(root, load_historical_release(root))
    require(selected.resolve() == (root / MAPPING_REVIEW).resolve(), "unexpected release review")
    return select_current(root, load_historical_release(root))


def products(loaded: dict) -> tuple[dict[str, bytes], dict]:
    output, manifest = native._products(loaded)
    require(manifest["counts"]["supported"] > 0, "release refuses zero supported rows")
    manifest["withdrawals"] = loaded["withdrawals"]
    if "current_selection" in loaded:
        manifest["current_selection"] = loaded["current_selection"]
    if "successor_selection" in loaded:
        manifest["successor_selection"] = loaded["successor_selection"]
    if "frozen_checker" in loaded:
        # Portable checker binding; the local capture directory is not a product identity.
        manifest["frozen_checker"] = {
            key: value for key, value in loaded["frozen_checker"].items() if key != "src"
        }
    output["manifest.json"] = (json.dumps(manifest, sort_keys=True, indent=2) + "\n").encode()
    return output, manifest


def expected_products(root: Path, review_path: Path) -> tuple[dict[str, bytes], dict]:
    return products(load_release_review(root, review_path))


def validate_reviewed(root: Path, review_path: Path, output: Path) -> dict:
    loaded = load_release_review(root, review_path)
    expected, manifest = products(loaded)
    require(not output.is_symlink() and output.is_dir(), "output must be a regular directory")
    require({p.name for p in output.iterdir()} == set(expected), "unexpected or missing output")
    for name, raw in expected.items():
        path = output / name
        require(
            not path.is_symlink() and path.is_file() and path.read_bytes() == raw,
            "output differs from proved selection: " + name,
        )
    native._check_snapshot(loaded)
    return manifest


def export_reviewed(root: Path, review_path: Path, output: Path) -> dict:
    loaded = load_release_review(root, review_path)
    expected, _ = products(loaded)
    require(not any(p.is_symlink() for p in (output, *output.parents)), "aliased output")
    require(not output.exists(), "output must be new; preserve previous attempts")
    native._check_snapshot(loaded)
    output.mkdir(parents=True, exist_ok=False)
    for name, raw in expected.items():
        with (output / name).open("xb") as stream:
            stream.write(raw)
    native._check_snapshot(loaded)
    return validate_reviewed(root, review_path, output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--review", type=Path, default=Path(MAPPING_REVIEW))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    action = validate_reviewed if args.validate_only else export_reviewed
    print(json.dumps(action(args.root, args.review, args.output), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
