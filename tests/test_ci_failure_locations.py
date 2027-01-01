"""Check the opt-in early CI diagnostics with serial pytest and the installed CI runner."""

import os
import shutil
import subprocess
import sys
from importlib.util import find_spec
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from tests import ci_failure_locations as locations

ROOT = Path(__file__).parents[1]


@pytest.fixture(autouse=True)
def _isolate_collection_locations(monkeypatch):
    monkeypatch.setattr(locations, "_collection_locations", set())
    monkeypatch.setattr(locations, "_worker", False)


def test_ci_enables_failure_locations():
    workflow = ROOT / ".github/workflows/tests.yaml"
    steps = yaml.safe_load(workflow.read_text())["jobs"]["pytest"]["steps"]
    assert [
        s["env"]["MIM_CI_FAILURE_LOCATIONS"] for s in steps if s.get("name") == "Run pytest"
    ] == ["1"]


@pytest.mark.parametrize(
    "node",
    [
        "/private/test_input.py",
        "tests/../test_input.py",
        "tests/test_input.py::test_id\n::warning::secret",
        "tests/test_input.py::test_id::x=y",
    ],
)
def test_private_locations_are_omitted(node, monkeypatch, capsys):
    report = SimpleNamespace(failed=True, nodeid=node, when="setup")
    monkeypatch.setenv("MIM_CI_FAILURE_LOCATIONS", "1")
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    locations.pytest_runtest_logreport(report)
    assert capsys.readouterr().err == "\npytest failure setup unknown\n"


def test_only_the_controller_reports_failures_when_enabled(monkeypatch, capsys):
    report = SimpleNamespace(failed=True, nodeid="tests/test_example.py")
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    monkeypatch.delenv("MIM_CI_FAILURE_LOCATIONS", raising=False)
    locations.pytest_collectreport(report)
    monkeypatch.setenv("MIM_CI_FAILURE_LOCATIONS", "1")
    monkeypatch.setenv("PYTEST_XDIST_WORKER", "gw0")
    locations.pytest_collectreport(report)
    monkeypatch.delenv("PYTEST_XDIST_WORKER")
    locations.pytest_collectreport(report)
    report.failed = False
    locations.pytest_collectreport(report)
    assert capsys.readouterr().err == "\npytest failure collection tests/test_example.py\n"


@pytest.mark.parametrize("node", ["tests/input-files/conftest.py", "tests/reader_test.py"])
def test_safe_collection_paths(node, monkeypatch, capsys):
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    monkeypatch.setenv("MIM_CI_FAILURE_LOCATIONS", "1")
    locations.pytest_collectreport(SimpleNamespace(failed=True, nodeid=node))
    assert capsys.readouterr().err == f"\npytest failure collection {node}\n"


def test_distinct_unprintable_collectors_are_reported_once_each(monkeypatch, capsys):
    monkeypatch.delenv("PYTEST_XDIST_WORKER", raising=False)
    monkeypatch.setenv("MIM_CI_FAILURE_LOCATIONS", "1")
    nodes = ("tests/__init__.py", "tests/sub", "tests/a[1]", "tests/a[2]")
    for node in (*nodes, *nodes):
        locations.pytest_collectreport(SimpleNamespace(failed=True, nodeid=node))
    assert capsys.readouterr().err == "\npytest failure collection unknown\n" * len(nodes)


def test_worker_stays_silent_if_a_test_removes_its_environment_marker(monkeypatch, capsys):
    monkeypatch.setenv("MIM_CI_FAILURE_LOCATIONS", "1")
    monkeypatch.setenv("PYTEST_XDIST_WORKER", "gw0")
    locations.pytest_sessionstart(SimpleNamespace(config=SimpleNamespace(workerinput={})))
    monkeypatch.delenv("PYTEST_XDIST_WORKER")
    locations.pytest_runtest_logreport(
        SimpleNamespace(failed=True, nodeid="tests/test_example.py::test_failure", when="call")
    )
    assert capsys.readouterr().err == ""


@pytest.mark.parametrize("parallel", [False, True], ids=["serial", "xdist"])
@pytest.mark.parametrize("testpaths", [False, True], ids=["discovered", "configured"])
@pytest.mark.parametrize("collection", [False, True], ids=["phases", "collection"])
def test_default_discovery_keeps_failure_locations_private(
    tmp_path, parallel, testpaths, collection
):
    if parallel and not find_spec("xdist"):
        pytest.skip("xdist is installed in CI")
    if testpaths:
        (tmp_path / "pytest.ini").write_text("[pytest]\ntestpaths = tests\n")
    tests = tmp_path / "tests"
    tests.mkdir()
    for name in ("conftest.py", "tests/__init__.py", "tests/ci_failure_locations.py"):
        shutil.copyfile(ROOT / name, tmp_path / name)
    source = (
        "import pytest\n"
        "@pytest.fixture\n"
        "def bad_setup():\n"
        "    raise ValueError('private setup')\n"
        "@pytest.fixture\n"
        "def bad_teardown():\n"
        "    yield\n"
        "    raise ValueError('private teardown')\n"
        "class TestExample:\n"
        "    def test_setup(self, bad_setup): pass\n"
        "    def test_teardown(self, bad_teardown): pass\n"
        "    @pytest.mark.parametrize('value', [1], ids=['private/path'])\n"
        "    def test_failure(self, value, monkeypatch):\n"
        "        monkeypatch.delenv('PYTEST_XDIST_WORKER', raising=False)\n"
        "        assert value == 0, 'private message'\n"
    )
    if collection:
        source = "raise ValueError('private collection')\n"
    (tests / "test_example.py").write_text(source)
    env = {key: value for key, value in os.environ.items() if not key.startswith("PYTEST_")}
    env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", MIM_CI_FAILURE_LOCATIONS="1")
    options = ["-p", "xdist.plugin", "-n", "2", "--dist", "loadfile"] if parallel else []
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", *options],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=90,
    )
    if collection:
        assert result.returncode in (pytest.ExitCode.INTERRUPTED, pytest.ExitCode.TESTS_FAILED)
        assert result.stderr.strip() == "pytest failure collection tests/test_example.py"
    else:
        assert result.returncode == pytest.ExitCode.TESTS_FAILED
        assert sorted(line for line in result.stderr.splitlines() if line) == [
            "pytest failure call tests/test_example.py::TestExample::test_failure",
            "pytest failure setup tests/test_example.py::TestExample::test_setup",
            "pytest failure teardown tests/test_example.py::TestExample::test_teardown",
        ]
