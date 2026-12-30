"""Versioned reader for bounded direct-adoption successors (#2157).

Select only in a separate controlled process. Keep the original publisher's
guard, paired reviews, output scope, operational limits and release checks.
"""

import types
from hashlib import sha256
from pathlib import Path
from typing import Any

BASE = "src/mediaingredientmech/curate/"
LOADER = BASE + "bounded_publication_producer.py"
ENTRY = "mediaingredientmech.curate.stable_sssom_publication"
PINS = {
    "adoption_producer.py": "c98f6080a53b0db34d0582cd7e7e1d665c052774ace3a691f46e7e36002787f1",
    "stable_publication_producer.py": "2696a6de2ce573e53d0c10af397f79e3196512930c80011a2c4386bc76c8c8fa",
    "stable_sssom_publication.py": "bfdb3a52d2974f232900e51098104a4b6b877d9f7e74a595482e86e0f65c03d0",
    "curation_successor.py": "6b34ede05a681531d07715ea68a847692b90c51f25a0884d6f8a577eecd13766",
    "bounded_successor_producer.py": "7f128217d2eebbe3ec68d8e001ff4510f0ffca4c0033ee40d3312464dfabb604",
    "bounded_preparation.py": "627b2f33f1e650cbba7abc431b11c1b7e1f6755c14be63a16bd71c6c2e38e331",
    "checked_preparation.py": "c9dcfe88135f5d80404e1c3760b6aaed0bbabad675ff5da27912b43b90645953",
    "checked_review_pass.py": "d7fcb5a2ef66e92d347462023ed8084cd2c3fe660e04dafae585a8c654759646",
    "review_metrics.py": "73de65aac98fe0b76fa6de4aab4e8bda4e74f3f2ad114a56bac383d7ae349ae0",
}


def _pins(root):
    files = {}
    for name, pin in PINS.items():
        path = root / BASE / name
        if path.resolve(strict=True) != path or path.stat().st_nlink != 1:
            raise ValueError("Noncanonical publication source " + name)
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != pin:
            raise ValueError("Unsupported publication source " + name)
        files[BASE + name] = raw
    return files


def load(root: Path, loader_bytes: bytes):
    """Use fixed local producer choices independent of the endpoint's claims."""
    pins = _pins(root)
    if (root / LOADER).read_bytes() != loader_bytes:
        raise ValueError("Different bounded publication loader")

    def module(name) -> Any:
        private: Any = types.ModuleType("_bounded_reader_" + name)
        private.__file__ = str(root / BASE / name)
        exec(compile(pins[BASE + name], private.__file__, "exec"), private.__dict__)
        return private

    original = module("stable_publication_producer.py")
    ordinary, _ = original.load(root, pins[original.LOADER])
    bounded = module("bounded_successor_producer.py")
    source, successor = bounded.load(root, pins[bounded.LOADER])
    helper = module("adoption_producer.py")
    helper.ENTRY, helper.LOADER = ENTRY, LOADER
    helper.MODULES = tuple(ordinary.sources)
    helper.SCRIPTS = tuple(dict.fromkeys((*ordinary.files, *source.files)))
    capture, publisher = helper.load(root, loader_bytes)

    def successor_native():
        for item in (capture, ordinary, source):
            item.verify()
        publisher.require(
            all(capture.files[name][0] == raw for name, raw in pins.items())
            and all(
                capture.files[name] == member
                for parent in (ordinary, source)
                for name, member in parent.files.items()
            )
            and publisher.SOURCE_HANDOFF_SOURCE_SHA == PINS["curation_successor.py"]
            and capture.runtime == ordinary.runtime == source.runtime,
            "bounded publication producer mismatch",
        )
        successor._bounded()._capture(successor, installed=True)
        return successor

    successor_native()
    # Only this fresh publisher namespace gains the new reader. Source code
    # and publication code keep separate attestations and execution roots.
    publisher.successor_native = successor_native
    return capture, publisher
