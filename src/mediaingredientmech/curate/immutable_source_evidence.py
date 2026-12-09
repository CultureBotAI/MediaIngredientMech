"""Immutable reviewed source evidence, scoped to one native evidence directory."""

import fcntl
import os
import secrets
from pathlib import Path

from mediaingredientmech.curate.publication_guard import FrozenFile


def store(root, directory, relative, raw, terminal, review_files):
    """Serialize cooperating readers/writers and rollback only our installed inode."""
    relative = Path(relative)
    if relative.parent.as_posix() != directory:
        raise ValueError("evidence must belong directly to the selected directory")
    with review_files._directory(root, directory, create=True) as folder:
        fcntl.flock(folder, fcntl.LOCK_EX)
        temporary = ".stage-" + secrets.token_hex(12)
        review_files._write_new(folder, temporary, raw)
        owned = os.open(temporary, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=folder)
        installed = False
        try:
            try:
                terminal()
                try:
                    os.link(
                        temporary,
                        relative.name,
                        src_dir_fd=folder,
                        dst_dir_fd=folder,
                        follow_symlinks=False,
                    )
                    installed = True
                except FileExistsError:
                    pass
            finally:
                os.unlink(temporary, dir_fd=folder)
            os.fsync(folder)
            result = FrozenFile.capture(root / relative)
            if result.content != raw:
                raise ValueError("stored evidence differs from the selected source")
            terminal()
            result.verify()
        except BaseException:
            if installed:
                try:
                    current = os.stat(relative.name, dir_fd=folder, follow_symlinks=False)
                    if os.path.samestat(current, os.fstat(owned)):
                        os.unlink(relative.name, dir_fd=folder)
                        os.fsync(folder)
                except FileNotFoundError:
                    pass
            raise
        finally:
            os.close(owned)
