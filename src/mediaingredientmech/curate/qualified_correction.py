"""Run native inspect, prepare, apply and verify for the four-owner December source profile."""

import types
from pathlib import Path


def implementation():
    root = Path(__file__).resolve().parents[3]
    relative = "src/mediaingredientmech/curate/qualified_correction_producer.py"
    raw = (root / relative).read_bytes()
    loader = types.ModuleType("_qualified_correction_capture")
    loader.__file__ = str(root / relative)
    exec(compile(raw, loader.__file__, "exec"), loader.__dict__)
    return loader.load(root, raw)


def main():
    _, native = implementation()
    native.main()


if __name__ == "__main__":
    main()
