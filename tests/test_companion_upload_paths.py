"""Exercise the actual #2220 companion upload boundary with temporary unpacked files."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/qc-reviewed-sssom.yaml"


@pytest.mark.parametrize("state", ["clean", "private", "missing"])
def test_companion_upload_requires_explicit_clean_scan(tmp_path, state):
    steps = yaml.safe_load(WORKFLOW.read_bytes())["jobs"]["reviewed-sssom"]["steps"]
    scan = next(s for s in steps if s.get("id") == "privacy")
    groups = {"scoped": "mim-reviewed-ingredient-bundle"}
    if any("--export-companion" in s.get("run", "") for s in steps):
        groups["historical"] = "mim-historical-ingredient-proof"
    for key, name in groups.items():
        upload = next(s for s in steps if s.get("with", {}).get("name") == name)
        assert upload["if"] == f"steps.privacy.outputs.{key} == 'true'"
        assert steps.index(scan) < steps.index(upload)
        directory = tmp_path / upload["with"]["path"] / "nested"
        if state != "missing":
            directory.mkdir(parents=True)
            text = "CultureMech/data/recipe.yaml"
            if state == "private":
                text = "/" + "Users/" + "sample-account/" + text
            (directory / "input.json").write_text(text)
    out = tmp_path / "outputs"
    out.touch()
    result = subprocess.run(
        ["bash", "-e", "-o", "pipefail", "-s"],
        input=scan["run"],
        text=True,
        capture_output=True,
        cwd=tmp_path,
        env={**os.environ, "GITHUB_OUTPUT": str(out)},
        check=False,
    )
    assert (result.returncode == 0) == (state != "missing")
    assert "sample-account" not in result.stdout + result.stderr
    expected = {key + "=true" for key in groups} if state == "clean" else set()
    assert set(out.read_text().splitlines()) == expected
