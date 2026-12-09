"""Stage a complete release on its destination filesystem before exposing it."""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

from mediaingredientmech.curate.adoption_filesystem import _rename_exclusive
from mediaingredientmech.curate.publication_guard import no_alias


@contextmanager
def staged_release(output: Path, files: dict[str, bytes]) -> Iterator[Path]:
    """Publish the staged files exclusively after the caller validates them."""
    output = output.absolute()
    no_alias(output)
    if output.exists():
        raise ValueError("Release output must be new")
    parent = output.parent
    parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        with TemporaryDirectory(prefix=".sssom-release-", dir=parent) as temporary:
            stage = Path(temporary) / "payload"
            stage.mkdir()
            for name, raw in files.items():
                with (stage / name).open("xb") as stream:
                    stream.write(raw)
            yield stage
            no_alias(output)
            if not os.path.samestat(parent.stat(), os.fstat(fd)):
                raise ValueError("Release output parent changed")
            try:
                _rename_exclusive(fd, stage.relative_to(parent).as_posix(), fd, output.name)
            except FileExistsError as exc:
                raise ValueError("Release output must be new") from exc
    finally:
        os.close(fd)
