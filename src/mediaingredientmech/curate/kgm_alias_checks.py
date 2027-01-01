"""Verify the files used by a KG-Microbe lookup rehearsal (#2137–2139).

No installation or scientific decision is made here. The caller derives the
expected outputs from independent evidence and supplies FrozenFile snapshots
for those outputs, never just filenames read from a directory.
"""

from __future__ import annotations

import csv
import hashlib
import io
import os
import platform
import stat
import sys
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from mediaingredientmech.curate.publication_guard import FrozenFile, no_alias

REDIRECTS = "mappings/mim_curie_aliases.tsv"
# The exact resolver table at both the original correction and public 468999a21.
REDIRECT_SHA256 = "110c0ad8d5e3e0cd899be83d3f9a5366b51d37977ce1c18525f82ceee3df23c4"


def _digest(item: FrozenFile) -> str:
    return hashlib.sha256(item.content).hexdigest()


def _check_redirects(raw: bytes, additions: set[str]) -> None:
    """Also refuse a chain ending at a new key, which would activate more aliases."""
    rows = csv.DictReader(io.StringIO(raw.decode("utf-8")), delimiter="\t", strict=True)
    if not rows.fieldnames or rows.fieldnames[:2] != ["old_curie", "current_curie"]:
        raise ValueError("Unexpected historical lookup columns")
    for row in rows:
        source, destination = row["old_curie"], row["current_curie"]
        if not source or not destination or additions.intersection((source, destination)):
            raise ValueError("Missing or competing historical redirect")


def _runtime() -> tuple[str, ...]:
    binary = hashlib.sha256(Path(sys.executable).read_bytes()).hexdigest()
    return platform.python_implementation(), sys.version, binary


@dataclass(frozen=True)
class AliasInputs:
    """Hold inputs across derivation, serialization and final readback."""

    code: tuple[FrozenFile, ...]
    redirects: FrozenFile
    runtime: tuple[str, ...]

    @classmethod
    def capture(cls, modules: Iterable[Path], root: Path) -> AliasInputs:
        runtime = _runtime()
        code = tuple(FrozenFile.capture(path) for path in modules)
        if not code or len({item.path.name for item in code}) != len(code):
            raise ValueError("Empty or duplicate operator module list")
        table = FrozenFile.capture(root / REDIRECTS)
        if _digest(table) != REDIRECT_SHA256:
            raise ValueError("Unexpected historical lookup table")
        held = cls(code, table, runtime)
        held._read_back()
        return held

    def check_keys(self, additions: set[str]) -> None:
        if not additions:
            raise ValueError("No alias additions")
        _check_redirects(self.redirects.content, additions)

    def verify(self) -> None:
        if self.runtime != _runtime():
            raise ValueError("Operator runtime changed")
        for item in (*self.code, self.redirects):
            item.verify()
        self._read_back()

    def _read_back(self) -> None:
        """Close the forward capture or verification in the opposite order."""
        self.redirects.verify()
        for item in reversed(self.code):
            item.verify()
        if self.runtime != _runtime():
            raise ValueError("Operator runtime changed")

    def fingerprint(self) -> dict:
        self.verify()
        return {
            "operator": {item.path.name: _digest(item) for item in self.code},
            "runtime": list(self.runtime),
            "redirects": {REDIRECTS: _digest(self.redirects)},
        }


def verify_stage(stage: Path, expected: Mapping[str, FrozenFile]) -> None:
    """Require exactly the expected directories, regular files and original bytes.

    Walk only expected directories and open them relative to retained parent
    descriptors. A failed enumeration or stat is fatal even on the last level.
    FrozenFile verifies the original parent identities and rejects hard links.
    Bracket two byte passes with change metadata. A second read catches
    persistent changes even when a coarse clock or dirty mapped page hides
    them from stat. Use an offline stage. These checks do not lock out a
    concurrent writer or provide a filesystem snapshot.
    """
    no_alias(stage)
    if not expected or ".." in stage.parts:
        raise ValueError("Missing or invalid stage")
    children: dict[Path, set[str]] = {}
    for name, item in expected.items():
        path = Path(name)
        if (
            not path.parts
            or path.is_absolute()
            or ".." in path.parts
            or path.as_posix() != name
            or item.path != stage / path
        ):
            raise ValueError("Invalid stage member")
        while path.parts:
            children.setdefault(path.parent, set()).add(path.name)
            path = path.parent

    def version(info: os.stat_result) -> tuple[int, ...]:
        return info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns

    def walk(parent: int | None, path: Path, versions: dict[Path, tuple[int, ...]]) -> None:
        fd = os.open(
            stage if parent is None else path.name,
            os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
            dir_fd=parent,
        )
        try:
            versions[path] = version(os.fstat(fd))
            names = children[path]
            if set(os.listdir(fd)) != names:
                raise ValueError(f"Unexpected stage contents under {path}")
            for name in names:
                child = path / name
                if child in children:
                    walk(fd, child, versions)
                else:
                    info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                        raise ValueError(f"Nonregular or linked stage member {child}")
                    if (info.st_dev, info.st_ino) != expected[child.as_posix()].identity:
                        raise ValueError(f"Replaced stage member {child}")
                    versions[child] = version(info)
            if set(os.listdir(fd)) != names:
                raise ValueError(f"Late stage membership change under {path}")
            if version(os.fstat(fd)) != versions[path]:
                raise ValueError(f"Stage directory changed during verification: {path}")
        finally:
            os.close(fd)

    before: dict[Path, tuple[int, ...]] = {}
    after: dict[Path, tuple[int, ...]] = {}
    walk(None, Path(), before)
    members = tuple(expected.values())
    for item in members:
        item.verify()
    # Revisit the earliest reads last. Do not rely on timestamps alone.
    for item in reversed(members):
        try:
            item.verify()
        except ValueError as exc:
            raise ValueError("Stage changed during verification") from exc
    walk(None, Path(), after)
    if before != after:
        raise ValueError("Stage changed during verification")
