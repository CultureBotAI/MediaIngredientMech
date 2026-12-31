"""Exercise the actual #2220 companion upload boundary with temporary unpacked files."""

import os
import subprocess
from pathlib import Path

import pytest
import yaml

WORKFLOW = Path(__file__).resolve().parents[1] / ".github/workflows/qc-reviewed-sssom.yaml"


@pytest.mark.parametrize(
    "scoped,historical",
    [
        ("clean", "clean"),
        ("mac", "linux"),
        ("missing", "missing"),
        ("linux", "clean"),
        ("clean", "mac"),
        ("clean", "missing"),
        ("linked", "clean"),
    ],
)
def test_companion_upload_requires_explicit_clean_scan(tmp_path, scoped, historical):
    steps = yaml.safe_load(WORKFLOW.read_bytes())["jobs"]["reviewed-sssom"]["steps"]
    scan = next(s for s in steps if s.get("id") == "privacy")
    groups = {}
    ordinary = {"mim-reviewed-sssom"}
    if any("--export-companion" in s.get("run", "") for s in steps):
        groups["historical"] = "mim-historical-ingredient-proof"
        ordinary.add("mim-reviewed-sssom-package")
    groups["scoped"] = "mim-reviewed-ingredient-bundle"
    uploads = [s for s in steps if s.get("uses", "").startswith("actions/upload-artifact@")]
    assert len(uploads) == len(groups) + len(ordinary)
    assert {u["with"]["name"] for u in uploads} == ordinary | set(groups.values())
    for upload in uploads:
        assert upload["with"]["path"] == "output/" + upload["with"]["name"] + "/"
    expected = set()
    missing = False
    for key, name in groups.items():
        upload = next(s for s in uploads if s["with"]["name"] == name)
        assert upload["if"] == f"steps.privacy.outputs.{key} == 'true'"
        assert steps.index(scan) < steps.index(upload)
        directory = tmp_path / upload["with"]["path"] / "nested"
        state = scoped if key == "scoped" else historical
        if state == "missing":
            missing = True
            continue
        directory.mkdir(parents=True)
        text = "CultureMech/data/recipe.yaml"
        if state in ("mac", "linux"):
            root = "Users" if state == "mac" else "home"
            text = f"/{root}/sample-account/{text}"
        elif state == "linked":
            (directory / "link").symlink_to("input.json")
        elif not missing:
            expected.add(key + "=true")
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
    assert (result.returncode != 0) == missing
    assert "sample-account" not in result.stdout + result.stderr
    assert set(out.read_text().splitlines()) == expected
