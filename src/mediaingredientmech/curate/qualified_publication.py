"""Run native SSSOM generation and publication against the completed four-owner correction."""

import types
from pathlib import Path


def implementation():
    root = Path(__file__).resolve().parents[3]
    path = root / "src/mediaingredientmech/curate/qualified_publication_producer.py"
    raw = path.read_bytes()
    loader = types.ModuleType("_qualified_stable_publication")
    loader.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), loader.__dict__)
    return loader.load(root, raw)


if __name__ == "__main__":
    implementation()[1].main()
