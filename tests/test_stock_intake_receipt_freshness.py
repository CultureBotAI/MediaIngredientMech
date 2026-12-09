"""Mutation regressions for diagnostic evidence freshness findings #1986/#1987."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/adhoc"))
import probe_stock_4178_intake as probe
import verify_stock_intake_regressions_1981 as replay


def test_companion_replaced_after_baseline_is_refused_before_receipt(tmp_path, monkeypatch):
    companion = tmp_path / "companion.tar.gz"
    companion.write_bytes(b"synthetic original paired input")
    monkeypatch.setitem(probe.current.PINS, "companion", probe.current.sha(companion.read_bytes()))
    # Synthetic baseline stand-in isolates the receipt race; it is not source
    # or scientific evidence and does not run the real mapping intake.
    baseline = b"WOLIN = None\ndef stock_owner(companion, *args):\n    companion.write_bytes(b'changed after baseline')\n    raise ValueError('New external assertion')\n"
    monkeypatch.setattr(probe.subprocess, "check_output", lambda *a, **k: baseline)
    monkeypatch.setattr(probe, "replace", lambda *a, **k: None)
    output = tmp_path / "receipt.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "probe",
            "--companion",
            str(companion),
            "--sssom",
            str(tmp_path / "absent.tar.gz"),
            "--out",
            str(output),
        ],
    )
    with pytest.raises(ValueError, match="Companion changed during baseline probe"):
        probe.main()
    assert not output.exists()


@pytest.mark.parametrize("when", ["before", "during"])
def test_replay_refuses_helper_changed_across_native_invocation(tmp_path, monkeypatch, when):
    helper = tmp_path / "producer.py"
    captured = b"original helper"
    helper.write_bytes(captured)
    invoked = []

    def run(*args, **kwargs):
        invoked.append(True)
        helper.write_bytes(b"changed helper")
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr(replay.subprocess, "run", run)
    if when == "before":
        helper.write_bytes(b"changed before invocation")
    with pytest.raises(ValueError, match="Intake helper changed during native replays"):
        replay.native_replay(["synthetic-native"], helper, captured)
    assert bool(invoked) == (when == "during")


def test_unchanged_helper_permits_native_result(tmp_path, monkeypatch):
    helper = tmp_path / "producer.py"
    helper.write_bytes(b"unchanged")
    result = SimpleNamespace(returncode=0)
    monkeypatch.setattr(replay.subprocess, "run", lambda *args, **kwargs: result)
    assert replay.native_replay(["synthetic-native"], helper, b"unchanged") is result


def test_actual_child_executes_captured_body_during_transient_path_replacement(
    tmp_path, monkeypatch
):
    helper = tmp_path / "producer.py"
    captured = b"print('captured producer body')\n"
    helper.write_bytes(captured)
    actual_run = replay.subprocess.run

    def transient_replacement(*args, **kwargs):
        helper.write_bytes(b"raise RuntimeError('mutable pathname executed')\n")
        try:
            return actual_run(*args, **kwargs)
        finally:
            helper.write_bytes(captured)

    monkeypatch.setattr(replay.subprocess, "run", transient_replacement)
    result = replay.native_replay([sys.executable, str(helper)], helper, captured)
    assert result.returncode == 0
    assert result.stdout == b"captured producer body\n"
    assert helper.read_bytes() == captured
