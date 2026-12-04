"""Ordinary ingredient work cannot break the frozen proof or inherit approval."""

import json
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest

from mediaingredientmech import identity_projection as ip
from mediaingredientmech.export import reviewed_sssom as native
from mediaingredientmech.export import reviewed_sssom_release as release
from mediaingredientmech.export import sssom_current_selection as current
from mediaingredientmech.export.sssom_withdrawals import MANIFEST
from mediaingredientmech.validation.frozen_release_proof import frozen_root

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def historical():
    return release.load_historical_release(ROOT)


@pytest.fixture
def corpus(tmp_path, historical):
    frozen = historical["review_path"].parents[2]
    shutil.copytree(frozen / "data", tmp_path / "data")
    (tmp_path / "mappings").mkdir()
    (tmp_path / ip.SOURCE).write_bytes((frozen / ip.SOURCE).read_bytes())
    return tmp_path


def supported(loaded):
    return {
        native.row_sha256(row)
        for row, d in zip(loaded["rows"], loaded["decisions"], strict=True)
        if d["disposition"] == "SUPPORTED"
    }


@pytest.mark.parametrize("change", ["unmapped", "mapped", "added", "removed", "duplicate_owner"])
def test_current_record_changes_withhold_only_affected_owners(corpus, historical, change):
    owner = next(
        d["owner_record"] for d in historical["decisions"] if d["disposition"] == "SUPPORTED"
    )
    affected = owner
    if change == "unmapped":
        path = next((corpus / "data/ingredients/unmapped").glob("*.yaml"))
        affected = path.relative_to(corpus).as_posix()
        path.write_bytes(path.read_bytes() + b"\n")
    elif change == "mapped":
        (corpus / owner).write_bytes((corpus / owner).read_bytes() + b"\n")
    elif change == "removed":
        (corpus / owner).rename(corpus / "removed-owner.retained")
    else:
        path = corpus / "data/ingredients/unmapped/new-material.yaml"
        path.write_bytes(
            (corpus / owner).read_bytes()
            if change == "duplicate_owner"
            else b"mim_id: MIM:9999999\npreferred_term: Unreviewed new material\nmapping_status: UNMAPPED\n"
        )
        if change == "added":
            affected = path.relative_to(corpus).as_posix()
    selected = current.select_current(corpus, historical)
    before = supported(historical)
    lost = {
        d["row_sha256"]
        for d in historical["decisions"]
        if d["owner_record"] == affected and d["disposition"] == "SUPPORTED"
    }
    assert supported(selected) == before - lost
    assert selected["current_selection"]["scientific_approval_added"] is False
    assert selected["current_selection"]["record_changes"]
    assert all(
        d["disposition"] == "WITHHOLD" for d in selected["current_selection"]["record_changes"]
    )


@pytest.mark.parametrize(
    "change", ["payload", "raw_bytes", "new_row", "removed_row", "duplicate_row", "prefix"]
)
def test_current_row_changes_never_promote(corpus, historical, change):
    metadata, fields, rows = native.read_sssom(corpus / ip.SOURCE)
    index = next(
        i for i, d in enumerate(historical["decisions"]) if d["disposition"] == "SUPPORTED"
    )
    old_row = deepcopy(rows[index])
    if change == "raw_bytes":
        raw = (corpus / ip.SOURCE).read_bytes()
        old = native._tsv(fields, [old_row]).split(b"\n", 1)[1]
        assert raw.count(old) == 1
        # Equivalent TSV field values but different literal row bytes.
        altered = b'"' + old.split(b"\t", 1)[0] + b'"\t' + old.split(b"\t", 1)[1]
        (corpus / ip.SOURCE).write_bytes(raw.replace(old, altered))
    else:
        if change == "payload":
            rows[index]["other"] += "|unreviewed addition"
        elif change == "new_row":
            rows.append(dict(rows[index], object_id="CHEBI:999999999"))
        elif change == "removed_row":
            rows.pop(index)
        elif change == "duplicate_row":
            rows.append(dict(rows[index]))
        else:
            metadata["curie_map"]["MIM"] = "https://invalid.example/"
        import yaml

        header = "".join(
            "# " + line + "\n" for line in yaml.safe_dump(metadata, sort_keys=False).splitlines()
        )
        (corpus / ip.SOURCE).write_bytes(header.encode() + native._tsv(fields, rows))
    selected = current.select_current(corpus, historical)
    assert supported(selected) <= supported(historical)
    if change != "new_row":
        assert native.row_sha256(old_row) not in supported(selected)
    else:
        assert selected["decisions"][-1]["disposition"] == "WITHHOLD"
    if change in {"removed_row", "payload"}:
        assert any(
            r["row"] == old_row and r["disposition"] == "WITHHOLD"
            for r in selected["current_selection"]["retired_rows"]
        )


def test_unchanged_current_export_has_exact_counts(corpus, historical, tmp_path):
    selected = current.select_current(corpus, historical)
    _, manifest = release.products(selected)
    assert manifest["counts"] == {"source": 3014, "supported": 1723, "withhold": 1291}
    assert manifest["current_selection"]["record_changes"] == []
    assert manifest["current_selection"]["row_changes"] == []
    assert manifest["current_selection"]["retired_rows"] == []


@pytest.mark.parametrize("change", ["owner", "added", "removed", "source", "registry"])
def test_input_changes_during_export_are_refused(corpus, historical, change):
    loaded = current.select_current(corpus, historical)
    if change == "added":
        (corpus / "data/ingredients/unmapped/late.yaml").write_text("mim_id: MIM:9999999\n")
    else:
        name = (
            ip.SOURCE
            if change == "source"
            else (
                ip.REGISTRY
                if change == "registry"
                else next(iter(historical["review"]["record_inputs"]))
            )
        )
        p = corpus / name
        if change == "removed":
            p.rename(corpus / "late-removal.retained")
        else:
            p.write_bytes(p.read_bytes() + b"\n")
    with pytest.raises(ValueError, match="changed during"):
        native._check_snapshot(loaded)


def test_real_frozen_proof_and_export_survive_unmapped_edit(tmp_path):
    root = tmp_path / "repository"
    subprocess.run(
        ["git", "clone", "--shared", "--no-checkout", "--quiet", str(ROOT), str(root)], check=True
    )
    frozen = frozen_root(ROOT)
    shutil.copytree(frozen / "data", root / "data")
    for name in (ip.SOURCE, MANIFEST, "reports/sssom_release_20261203/withdrawal-evidence.json"):
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes((ROOT / name).read_bytes())
    owner = next((root / "data/ingredients/unmapped").glob("*.yaml"))
    owner.write_bytes(owner.read_bytes() + b"\n")
    output = tmp_path / "output"
    result = release.export_reviewed(root, Path(ip.MAPPING_REVIEW), output)
    assert result["counts"] == {"source": 3014, "supported": 1723, "withhold": 1291}
    assert result == release.validate_reviewed(root, Path(ip.MAPPING_REVIEW), output)
    assert (
        json.loads((output / "manifest.json").read_text())["current_selection"]["record_changes"][
            0
        ]["reason"]
        == "owner_bytes_changed"
    )
