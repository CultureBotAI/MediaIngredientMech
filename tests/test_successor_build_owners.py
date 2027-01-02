"""Exercise the build admission boundary for the reviewed successor."""

import io
import json
import runpy
import tarfile
from pathlib import Path

import pytest

CHECKER = Path(__file__).resolve().parents[1] / "scripts/adhoc/check_successor_build_owners.py"


@pytest.mark.parametrize(
    ("truncated", "error"),
    [(True, "complete reviewed successor"), (False, "Reviewed package bytes differ")],
)
def test_rejects_incomplete_and_tampered_candidate(truncated, error):
    check = runpy.run_path(str(CHECKER))
    row = b"source_position\tdisposition\n1\tSUPPORTED\n"
    tables = dict.fromkeys(check["EXPECTED_TABLES"], row)
    manifest = {
        "counts": check["EXPECTED_COUNTS"],
        "source_sha256": check["SOURCE_SHA"],
        "review_sha256": check["REVIEW_SHA"],
        "successor_selection": {"selection_sha256": check["SELECTION_SHA"]},
        "files": check["EXPECTED_TABLES"],
    }
    if truncated:
        manifest["counts"] = {"source": 1, "supported": 1, "withhold": 0}
        manifest["files"] = {name: check["sha"](data) for name, data in tables.items()}
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w") as output:
        for name, raw in {
            "manifest.json": json.dumps(manifest).encode(),
            **tables,
        }.items():
            info = tarfile.TarInfo(name)
            info.size = len(raw)
            output.addfile(info, io.BytesIO(raw))
    buffer.seek(0)
    with (
        tarfile.open(fileobj=buffer) as package,
        pytest.raises(ValueError, match=error),
    ):
        check["checked_decisions"](package, {"1": {}, "2": {}})
