"""The unified snapshot follows the release's owner/target withdrawals (#2260)."""

import csv
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TABLE = ROOT / "UNIFIED_INGREDIENT_MAPPING.tsv"
HEADER = TABLE.read_bytes().splitlines(keepends=True)[0]
if b"mim_record_id" not in HEADER:
    HEADER = HEADER.rstrip(b"\r\n") + b"\tmim_record_id\n"


def test_checked_in_table_marks_the_withdrawn_examples():
    with TABLE.open(newline="") as stream:
        rows = {r["ingredient_name"]: r for r in csv.DictReader(stream, delimiter="\t")}
    for label in ("PIPES", "Oatmeal (Quaker White Oats)", "clarified rumen fluid"):
        assert rows[label]["mapping_status"] == "WITHDRAWN"
        assert rows[label]["mim_id"]
        assert rows[label]["kg_microbe_node_id"] == rows[label]["chebi_id"] == ""
    assert rows["PIPES"]["culturemech_term_id"] == ""


def test_rebuild_filters_before_stamping():
    command = subprocess.check_output(
        ["just", "--dry-run", "rebuild-unified"], cwd=ROOT, stderr=subprocess.STDOUT, text=True
    )
    assert (
        command.index("build_unified_ingredient_mapping.py")
        < command.index("--apply-withdrawals")
        < command.index("stamp-unified-freshness")
    )


def test_only_the_withdrawn_pair_is_held_including_aliases():
    from mediaingredientmech.export.unified_withdrawals import filter_table

    # Include noncanonical quoting and CRLF to catch rewrites of untouched rows.
    other = b'"Other"\t1\tCHEBI:2\t\t\tCHEBI:2\t\tMAPPED\t\t\tMIM:0000002\r\n'
    same_owner = b"A\t1\tCHEBI:3\t\t\tCHEBI:3\t\tMAPPED\t\t\tMIM:0000001\n"
    alias = (
        b"Alias\t3\tCHEBI:2\t123-45-6\tCHEBI:2\tCHEBI:2\tCHEBI:2\tMAPPED\tA\tExample\tMIM:0000001\n"
    )
    held = b"Alias\t3\t\t123-45-6\t\tCHEBI:2\t\tWITHDRAWN\tA\tExample\tMIM:0000001\n"
    pairs = {("MIM:0000001", "CHEBI:2")}
    source = HEADER + other + alias + same_owner
    result = filter_table(source, pairs)
    assert result == HEADER + other + held + same_owner
    assert filter_table(result, pairs) == result


def test_new_withdrawal_from_the_same_manifest(tmp_path):
    from mediaingredientmech.export.reviewed_sssom import read_sssom, row_sha256
    from mediaingredientmech.export.sssom_withdrawals import MANIFEST
    from mediaingredientmech.export.unified_withdrawals import withdrawn_pairs
    from mediaingredientmech.identity_projection import SOURCE

    for path in (MANIFEST, SOURCE):
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / path, tmp_path / path)
    path = tmp_path / MANIFEST
    manifest = json.loads(path.read_bytes())
    _, _, rows = read_sssom(tmp_path / SOURCE)
    extra = rows[0]
    pair = (extra["subject_id"], extra["object_id"])
    before = withdrawn_pairs(tmp_path)
    assert pair not in before
    manifest["entries"].append(
        dict(manifest["entries"][0], source_position=1, row_sha256=row_sha256(extra))
    )
    path.write_text(json.dumps(manifest))
    assert withdrawn_pairs(tmp_path) == before | {pair}
    manifest["entries"][-1]["row_sha256"] = "0" * 64
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="row"):
        withdrawn_pairs(tmp_path)


def test_cas_withdrawal_preserves_unrelated_chebi_id():
    from mediaingredientmech.export.unified_withdrawals import filter_table

    row = b"A\t1\tCHEBI:2\t123-45-6\t\tCHEBI:2\t\tMAPPED\t\t\tMIM:0000001\n"
    result = filter_table(HEADER + row, {("MIM:0000001", "cas:123-45-6")})
    (entry,) = csv.DictReader(io.StringIO(result.decode()), delimiter="\t")
    assert entry["cas_rn"] == ""
    assert entry["chebi_id"] == entry["mim_id"] == "CHEBI:2"
    assert entry["mapping_status"] == "WITHDRAWN"


def test_rebuild_requires_an_owner_column_and_complete_rows():
    from mediaingredientmech.export.unified_withdrawals import filter_table

    with pytest.raises(ValueError, match="mim_record_id"):
        filter_table(HEADER.replace(b"\tmim_record_id", b""), set())
    with pytest.raises(ValueError, match="row 2"):
        filter_table(HEADER + b"short\trow\n", set())


def test_check_refuses_legacy_and_current_unfiltered_pairs(tmp_path):
    gate = ROOT / "scripts/check_unified_rejections.py"
    row = b"PIPES\t1\tCHEBI:39033\t\t\tCHEBI:39033\t\tMAPPED\t\tExample"
    artifact = tmp_path / "table.tsv"
    for header, suffix in (
        (HEADER.replace(b"\tmim_record_id", b""), b""),
        (HEADER, b"\tMIM:0002061"),
    ):
        raw = header + row + suffix + b"\n"
        artifact.write_bytes(raw)
        run = subprocess.run(
            [sys.executable, gate, "--artifact", artifact], text=True, capture_output=True
        )
        assert run.returncode != 0 and "withdrawn" in run.stderr
        assert artifact.read_bytes() == raw


def test_withdrawal_preserves_the_identity_required_by_the_rejection_ledger(tmp_path):
    gate = ROOT / "scripts/check_unified_rejections.py"
    raw = (
        b"Cr2(SO4)3 x n H2O\t3\t\t\t\tkgmicrobe.compound:cr2_so43_x_n_h2o"
        b"\t\tMAPPED\t\tExample\tMIM:0000760\n"
    )
    artifact = tmp_path / "table.tsv"
    artifact.write_bytes(HEADER + raw)
    command = [sys.executable, gate, "--artifact", artifact]
    subprocess.run([*command, "--apply-withdrawals"], check=True)
    subprocess.run(command, check=True)
    with artifact.open(newline="") as stream:
        (entry,) = csv.DictReader(stream, delimiter="\t")
    assert entry["mapping_status"] == "WITHDRAWN"
    assert entry["mim_id"] == "kgmicrobe.compound:cr2_so43_x_n_h2o"
    assert entry["mim_record_id"] == "MIM:0000760"
    artifact.write_bytes(
        artifact.read_bytes().replace(b"kgmicrobe.compound:cr2_so43_x_n_h2o", b"CHEBI:53471")
    )
    assert subprocess.run(command).returncode != 0
