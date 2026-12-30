"""Versioned reader for bounded direct-adoption successors (#2157).

Select only in a separate controlled process. Keep the original publisher's
guard, paired reviews, output scope, operational limits and release checks.
"""

import inspect
import os
import re
import types
from contextlib import suppress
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
    "bounded_successor_producer.py": "0555d59fd46b43a0fb59e54a90a806dfbf94fa00be792e5b6ae07431106192de",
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


def _promote(publisher, stage, manifest, content):
    """Install the completion marker only after the provisional file has passed readback."""
    api = publisher.native()
    directory = stage / "bounded-ready"
    tree = api.PreparationTree(stage, directory)
    tree.files["manifest"] = manifest
    pending = tree.put("pending.json", content)
    rename = publisher._CAPTURE.load(
        "mediaingredientmech.curate.adoption_filesystem"
    )._rename_exclusive
    fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        opened = os.fstat(fd)
        publisher.require(
            tree.directories[directory] == (opened.st_dev, opened.st_ino)
            and pending.content == content
            and not os.path.lexists(stage / "FAILED.json"),
            "bounded publication completion changed",
        )
        tree.check()
        rename(fd, "pending.json", fd, "completion.json")
    finally:
        # The exclusive rename is the commit point. Closing this read-only
        # directory descriptor cannot change the outcome of the transaction.
        with suppress(OSError):
            os.close(fd)


def load(root: Path, loader_bytes: bytes):
    """Run the selected loader from the exact captured bytes."""
    path = root / "src/mediaingredientmech/curate/bounded_publication_producer.py"
    if (
        path.resolve(strict=True) != path
        or path.stat().st_nlink != 1
        or path.read_bytes() != loader_bytes
    ):
        raise ValueError("Different bounded publication loader")
    selected: Any = types.ModuleType("_bounded_publication_bootstrap")
    selected.__file__ = str(path)
    exec(compile(loader_bytes, selected.__file__, "exec"), vars(selected))
    return selected._load(root, loader_bytes)


def _load(root, loader_bytes):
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
    generation, check_generation = publisher.generate, publisher._generation_check
    prepare, prepared, apply = publisher.prepare, publisher._prepared, publisher.apply
    require = publisher.require
    api = publisher.native()
    read_ref = publisher._read_ref

    def digest(pin):
        require(
            isinstance(pin, str) and re.fullmatch("[0-9a-f]{64}", pin),
            "bounded publication requires a SHA-256 digest",
        )

    def pinned(inputs, ref):
        api.keys(ref, {"path", "sha256"})
        digest(ref["sha256"])
        return read_ref(inputs, ref)

    def explicit(*args, **kwargs):
        values = inspect.signature(generation).bind(*args, **kwargs).arguments
        require(
            values.get("curation_successor") and values.get("curation_successor_sha256"),
            "explicit bounded successor required",
        )
        digest(values["curation_successor_sha256"])
        return generation(*args, **kwargs)

    def checked_generation(root, receipt, files, *, before=None):
        require(
            receipt.get("adoption") is None and isinstance(receipt.get("curation_successor"), dict),
            "explicit bounded successor required",
        )
        digest(receipt["curation_successor"].get("sha256"))
        return check_generation(root, receipt, files, before=before)

    def ready(stage, content):
        require(not os.path.lexists(stage / "FAILED.json"), "failed bounded publication")
        return api.encoded({"manifest": api.sha(content), "loader": api.sha(loader_bytes)})

    def seal(root, request_path, stage):
        root = api.root_path(root, "target")
        stage = publisher._path(root, stage)
        result = prepare(root, request_path, stage)
        capture.verify()
        held = publisher.FrozenFile.capture(stage / "manifest.json")
        require(held.content == api.encoded(result), "publication manifest changed")
        _promote(publisher, stage, held, ready(stage, held.content))
        return result

    def reopen(root, stage, **kwargs):
        root = api.root_path(root, "target")
        stage = publisher._path(root, stage)
        ready(stage, b"")
        completion = publisher.FrozenFile.capture(stage / "bounded-ready/completion.json")
        result = prepared(root, stage, **kwargs)
        loaded, _, held, _, _ = result
        original = loaded.check

        def check_seal():
            held.verify()
            completion.verify()
            require(
                completion.content == ready(stage, held.content),
                "bounded publication completion differs",
            )

        def check(*args, **opts):
            original(*args, **opts)
            check_seal()

        check_seal()
        loaded.check = check
        return result

    def checked_apply(root, stage, acceptance_path, receipt_dir, *, enabled=False):
        root = api.root_path(root, "target")
        directory = publisher._path(root, receipt_dir)
        expected = {}

        def before_writes(*args, **kwargs):
            selected = reopen(*args, **kwargs)
            for index, item in enumerate(selected[0].before.values()):
                if item is not None:
                    expected[directory / f"before-{index:03d}.bin"] = item.content
            return selected

        class Recovery:
            @staticmethod
            def capture(path):
                frozen = publisher.FrozenFile.capture(path)
                if path.parent == directory and path.name.startswith("before-"):
                    require(
                        expected.get(path) == frozen.content, "publication recovery copy differs"
                    )
                return frozen

        guarded = successor._bounded().reviews._private(
            apply, _prepared=before_writes, FrozenFile=Recovery
        )
        return guarded(root, stage, acceptance_path, directory, enabled=enabled)

    publisher.generate = explicit
    publisher._read_ref = pinned
    publisher._generation_check = checked_generation
    publisher.prepare = seal
    publisher._prepared = reopen
    publisher.apply = checked_apply
    return capture, publisher
