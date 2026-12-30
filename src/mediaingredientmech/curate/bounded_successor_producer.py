"""Explicit successor capture for #2150. Never replace the adoption loader."""

import types
from pathlib import Path
from typing import Any

ENTRY = "mediaingredientmech.curate.curation_successor"
LOADER = "src/mediaingredientmech/curate/bounded_successor_producer.py"
BASE = "src/mediaingredientmech/curate/adoption_producer.py"
MODULES = (
    "mediaingredientmech.curate.bounded_preparation",
    "mediaingredientmech.curate.checked_review_pass",
    "mediaingredientmech.curate.checked_preparation",
    "mediaingredientmech.curate.review_metrics",
)


def load(root: Path, loader_bytes: bytes):
    """Run the selected checkout's loader, never an older imported implementation."""
    path = root / "src/mediaingredientmech/curate/bounded_successor_producer.py"
    if (
        path.resolve(strict=True) != path
        or path.stat().st_nlink != 1
        or path.read_bytes() != loader_bytes
    ):
        raise ValueError("Different bounded successor loader")
    selected: Any = types.ModuleType("_bounded_successor_bootstrap")
    selected.__file__ = str(path)
    exec(compile(loader_bytes, selected.__file__, "exec"), vars(selected))
    return selected._load(root, loader_bytes)


def _load(root: Path, loader_bytes: bytes):
    """Select the bounded successor only through this distinct captured loader."""
    raw = (root / BASE).read_bytes()
    helper: Any = types.ModuleType("_bounded_successor_capture")
    helper.__file__ = str(root / BASE)
    exec(compile(raw, helper.__file__, "exec"), helper.__dict__)
    helper.ENTRY, helper.LOADER = ENTRY, LOADER
    helper.MODULES = (ENTRY, *MODULES, *helper.MODULES)
    helper.SCRIPTS = (*helper.SCRIPTS, BASE, "docs/CURATION_SUCCESSOR.md")
    capture, implementation = helper.load(root, loader_bytes)
    if capture.files[BASE][0] != raw or capture.files[LOADER][0] != loader_bytes:
        raise ValueError("Bounded successor capture helper changed")
    policy = capture.load(MODULES[0])
    policy.install(implementation)
    capture.verify()
    return capture, implementation
