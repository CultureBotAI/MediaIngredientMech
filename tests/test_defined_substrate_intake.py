"""Check the private intake loader's immutable native-file boundary (#1645)."""

import csv
import importlib.util
import io
from pathlib import Path
from types import SimpleNamespace

import pytest


def test_native_encoder_uses_declared_method_and_omits_unscored_confidence():
    path = Path(__file__).resolve().parents[1] / "scripts/adhoc/intake_defined_assay_substrate.py"
    spec = importlib.util.spec_from_file_location("reviewed_substrate_encoder", path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)
    source = (path.parents[2] / helper.SSSOM).read_bytes().splitlines(keepends=True)
    header = next(line for line in source if not line.startswith(b"#"))
    record = helper.as_record("2026-12-08T00:00:00+00:00")
    record["mim_id"] = "MIM:0003369"
    written = helper.assay_sssom(header, record, "2026-12-08")
    (row,) = csv.DictReader(io.StringIO(written.decode()), delimiter="\t")
    assert (row["predicate_id"], row["mapping_justification"], row["confidence"]) == (
        "skos:exactMatch",
        "semapv:CompositeMatching",
        "",
    )
    assert (
        row["source"]
        == "MIM:BacDive_assay_catalog|MIM:ChEBI|MIM:curator=codex_defined_substrate_intake"
    )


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
