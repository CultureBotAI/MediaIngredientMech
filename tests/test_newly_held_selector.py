"""The published row diagnostic runs its nested bootstrap from private Git files."""

import subprocess

import pytest

from scripts.adhoc import diagnose_newly_held_publication_selection as diagnostic


def test_changed_private_bootstrap_is_rejected_before_loading(tmp_path):
    head = subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(diagnostic.ROOT), "rev-parse", "HEAD"], text=True
    ).strip()
    name = "src/mediaingredientmech/curate/adoption_producer.py"
    with diagnostic.private_operator(head, tmp_path) as root:
        private = root / name
        shared = diagnostic.ROOT / name
        assert not private.samefile(shared)
        original = diagnostic.blob(head, name)
        assert private.read_bytes() == shared.read_bytes() == original
        private.write_bytes(original + b"\n")
        with pytest.raises(ValueError, match="Private operator bootstrap differs"):
            diagnostic.selector(head, root)
        assert shared.read_bytes() == original
