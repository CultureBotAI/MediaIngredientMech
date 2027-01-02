"""Replay native metadata on the saved M5 coordinates and compare with published counts.

Inputs: one corrected layout, its M5 predecessor, and the checkout's public indexes.
Output: a count of verified owners, or an error identifying a discrepancy. #1721, 2026-12-09.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from generate_ingredient_umap import build_visualization_data  # noqa: E402

M5_LAYOUT_COMMIT = "3dc30501a00d53195335c627ff8ee0cb3c1c15ae"
FIELDS = (
    "media_count",
    "total_occurrences",
    "occurrence_statistics_state",
    "occurrence_statistics_reason",
    "occurrence_statistics_provenance",
)


def verify(layout: Path, record_id: str | None) -> None:
    original_path = f"docs/data/{layout.name}"
    before = json.loads(
        subprocess.check_output(["git", "show", f"{M5_LAYOUT_COMMIT}:{original_path}"], cwd=ROOT)
    )
    after = json.loads(layout.read_text())
    if record_id is not None:
        before = [row for row in before if row["id"] == record_id]
        after = [row for row in after if row["id"] == record_id]
    if not before or len({row["id"] for row in after}) != len(after):
        raise ValueError(f"{layout}: empty selection or duplicated permanent IDs")
    coords = pd.DataFrame(
        [
            {"ingredient_id": row["id"], "umap_x": row["umap_x"], "umap_y": row["umap_y"]}
            for row in before
        ]
    )
    replay = build_visualization_data(coords, ROOT / "data/ingredients")
    if replay != after or len(before) != len(after):
        raise ValueError(f"{layout}: native metadata replay or original M5 coordinates differ")
    docs = ROOT / "docs/data"
    flat = {row["mim_id"]: row for row in json.loads((docs / "all_ingredients.json").read_text())}
    browser = {
        row["record_id"]: row
        for row in json.loads((docs / "ingredients.json").read_text())["ingredients"]
    }
    for row in after:
        for source in (flat, browser):
            for field in FIELDS:
                if row.get(field) != source[row["id"]].get(field):
                    raise ValueError(f"{layout}: {row['id']} differs for {field}")
    print(
        f"{layout.name}: {len(after)} owners reproduce native metadata and M5 coordinates and match both indexes"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("layout", type=Path)
    parser.add_argument("--record-id")
    args = parser.parse_args()
    verify(args.layout, args.record_id)
