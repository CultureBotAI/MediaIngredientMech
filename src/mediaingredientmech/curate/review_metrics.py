"""Per-stage wall time, CPU and process high-water RSS for serial qualification."""

import resource
import sys
import time
from contextlib import contextmanager


def peak_bytes():
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss if sys.platform == "darwin" else rss * 1024


class Measurements:
    """Inclusive totals. Nested stages overlap. RSS is process-wide, not allocations."""

    def __init__(self):
        self.totals = {}

    @contextmanager
    def stage(self, name):
        start = time.perf_counter_ns()
        cpu = time.process_time_ns()
        before = peak_bytes()
        ok = False
        try:
            yield
            ok = True
        finally:
            after = peak_bytes()
            row = self.totals.setdefault(
                name,
                {
                    "calls": 0,
                    "failed": 0,
                    "wall_ns": 0,
                    "cpu_ns": 0,
                    "peak_rss_bytes": 0,
                    "peak_growth_bytes": 0,
                },
            )
            row["wall_ns"] += time.perf_counter_ns() - start
            row["cpu_ns"] += time.process_time_ns() - cpu
            row["peak_rss_bytes"] = max(after, row["peak_rss_bytes"])
            row["peak_growth_bytes"] += max(0, after - before)
            row["calls"] += 1
            row["failed"] += int(not ok)
