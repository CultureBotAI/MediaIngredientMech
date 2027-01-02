"""Check the private intake loader's immutable native-file boundary (#1645)."""

import importlib.util
from pathlib import Path
from types import SimpleNamespace

import pytest


def test_reviewed_claw_refuses_an_already_changed_member_before_loading(monkeypatch):
    """A changed harmless fixture must be refused before the underlying loader runs."""
    path = Path(__file__).resolve().parents[1] / "scripts/adhoc/intake_defined_assay_substrate.py"
    spec = importlib.util.spec_from_file_location("reviewed_substrate_test_helper", path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    fixture = helper.ReviewedClaw.__new__(helper.ReviewedClaw)
    fixture.head = helper.CLAW_SHA
    fixture.root = path.parent
    fixture.modules = {}
    fixture.files = {"notice.txt": SimpleNamespace(content=b"local explanatory note")}
    calls = []
    monkeypatch.setattr(helper, "git", lambda *args, **kwargs: b"committed explanatory note")
    monkeypatch.setattr(helper.Claw, "load", lambda self, name: calls.append(name))
    with pytest.raises(ValueError, match="captured Claw file differs"):
        fixture.load("locks")
    assert calls == []
    fixture.files["notice.txt"].content = b"committed explanatory note"
    fixture.load("locks")
    assert calls == ["locks"]
