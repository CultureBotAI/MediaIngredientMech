"""Read each selected material from its exact reviewed Git blob."""

import hashlib
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "adhoc"))
import export_reviewed_reaction_flat_rows as reaction  # noqa: E402
import verify_reviewed_reaction_flat_rows as readback  # noqa: E402


def test_category_schema_checks_physical_columns_and_each_row_width():
    header = "\t".join(reaction.COLUMNS) + "\n"
    row = "\t".join(["identifier"] * len(reaction.COLUMNS)) + "\n"
    assert len(readback.category_rows((header + row).encode())) == 1
    for changed in (
        header.replace("native_identifier", "native_identifier\tnative_identifier"),
        header.replace("mim_id\tnative_identifier", "native_identifier\tmim_id"),
    ):
        with pytest.raises(ValueError, match="physical category header"):
            readback.category_rows((changed + row).encode())
    for changed in ("one\tcell\n", row.rstrip("\n") + "\tadditional\n"):
        with pytest.raises(ValueError, match="physical category row width"):
            readback.category_rows((header + row + changed).encode())


def test_ordered_native_material_reads_keep_separate_owner_pins(monkeypatch):
    raws = [b"mim_id: MIM:0000001\n", b"mim_id: MIM:0000002\n"]
    members = [
        (
            f"MIM:{i:07d}",
            {
                "owner_path": f"data/ingredients/mapped/{i}.yaml",
                "owner_sha256": hashlib.sha256(raw).hexdigest(),
            },
        )
        for i, raw in enumerate(raws, 1)
    ]

    def batch(command, *, input):
        assert command[-2:] == ["cat-file", "--batch"]
        assert input.decode().splitlines() == [
            reaction.REVISION + ":" + r["owner_path"] for _, r in members
        ]
        return b"".join(b"abc blob " + str(len(raw)).encode() + b"\n" + raw + b"\n" for raw in raws)

    monkeypatch.setattr(reaction.subprocess, "check_output", batch)
    assert [r["mim_id"] for _, _, r in reaction.records(members)] == [i for i, _ in members]
    members[-1][1]["owner_sha256"] = members[0][1]["owner_sha256"]
    with pytest.raises(ValueError, match="digest"):
        list(reaction.records(members))
