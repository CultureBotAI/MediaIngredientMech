"""Check the native test recipe with real pytest and a private scratch tree."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest


@pytest.mark.skipif(not shutil.which("just"), reason="requires just")
def test_native_scratch_retains_only_failed_runs(tmp_path):
    for name in ("justfile", "pyproject.toml"):
        shutil.copyfile(Path(__file__).parents[1] / name, tmp_path / name)
    # Use the current interpreter instead of provisioning a second environment.
    uv = tmp_path / "uv"
    uv.write_text('#!/bin/sh\nshift 4\nexec "$TEST_PYTHON" -m "$@"\n')
    uv.chmod(0o755)
    (tmp_path / "test_example.py").write_text(
        "from pathlib import Path\n"
        "def test_pass(tmp_path):\n"
        "    (tmp_path / 'passed.txt').touch()\n"
        "def test_run(tmp_path_factory, tmp_path):\n"
        "    tmp_path_factory.mktemp('native').joinpath('shared.txt').touch()\n"
        "    (tmp_path / 'evidence.txt').touch()\n"
        "    assert not Path('fail').exists()\n"
    )

    def run(report):
        return subprocess.run(
            ["just", "test-native", "test_example.py", "-o", "addopts=", "--junitxml=" + report],
            cwd=tmp_path, text=True, capture_output=True,
            env={**os.environ, "TEST_PYTHON": sys.executable, "PYTEST_ADDOPTS": "",
                 "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"],
                 "PYTEST_DISABLE_PLUGIN_AUTOLOAD": "1"},
        )

    flag = tmp_path / "fail"
    flag.touch()
    failure = run("failure.xml")
    assert failure.returncode != 0 and "1 failed, 1 passed" in failure.stdout, failure.stderr
    scratch = tmp_path / ".temp"
    failed, = scratch.iterdir()
    assert list(failed.rglob("shared.txt")) and list(failed.rglob("evidence.txt"))
    assert not list(failed.rglob("passed.txt"))

    flag.unlink()
    success = run("success.xml")
    assert success.returncode == 0 and "2 passed" in success.stdout, success.stderr
    assert list(scratch.iterdir()) == [failed]
    assert list(failed.rglob("evidence.txt"))
    assert (tmp_path / "failure.xml").is_file() and (tmp_path / "success.xml").is_file()
