"""Run the explicitly selected registry-sibling native publication counterpart."""

import types
from pathlib import Path


def implementation():
    root = Path(__file__).resolve().parents[3]
    path = root / "src/mediaingredientmech/curate/registry_publication_producer.py"
    raw = path.read_bytes()
    loader = types.ModuleType("_registry_stable_publication")
    loader.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), loader.__dict__)
    return loader.load(root, raw)


if __name__ == "__main__":
    implementation()[1].main()
