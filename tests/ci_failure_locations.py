"""Report test locations before a CI interruption can discard pytest's summary (#2236)."""

import os
import re
import sys

_LOCATION = re.compile(
    r"tests/(?:[A-Za-z0-9_][A-Za-z0-9_-]*/)*"
    r"(?:conftest|test_[A-Za-z0-9_]+|[A-Za-z0-9_]+_test)\.py(?:::[A-Za-z0-9_]+)*"
)
_collection_locations: set[str] = set()
_worker = False


def pytest_sessionstart(session):
    global _worker
    _worker = hasattr(session.config, "workerinput")
    _collection_locations.clear()


def _report_failure(report, phase):
    if os.environ.get("MIM_CI_FAILURE_LOCATIONS") != "1" or not report.failed:
        return
    if _worker or "PYTEST_XDIST_WORKER" in os.environ:
        return  # The controller receives the worker's report too.
    # Parameter IDs, captured streams and exceptions may contain private data.
    location = report.nodeid
    if phase == "collection":
        # Two workers may report a collection failure at the same location
        # with different tracebacks. Never coalesce parametrized test failures.
        if location in _collection_locations:
            return
        _collection_locations.add(location)
    else:
        location = location.partition("[")[0]
    if not _LOCATION.fullmatch(location):
        location = "unknown"
    print(f"\npytest failure {phase} {location}", file=sys.stderr, flush=True)


def pytest_runtest_logreport(report):
    phase = report.when if report.when in ("setup", "call", "teardown") else "unknown"
    _report_failure(report, phase)


def pytest_collectreport(report):
    _report_failure(report, "collection")
