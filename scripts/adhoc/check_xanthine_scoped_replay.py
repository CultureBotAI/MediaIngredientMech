"""Check the Xanthine #1924/#1926 review pair against the historical TSV and archive, 2026-12-09."""

import argparse
from pathlib import Path

from scripts.adhoc.check_rifamycin_scoped_replay import ROOT, replay_proposal, write_receipt

FOLDER = ROOT / "reports/xanthine_unscored_1921"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generation", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    receipt = replay_proposal(
        args.generation,
        args.archive,
        FOLDER / "rehearsal-index-v3.json",
        "xanthine",
        "MIM:0002647",
        FOLDER / "xanthine-no-confidence.json",
        "8897c3d70eb7add134db6998e52ce6130c47ebf84a410afb7884081539f94ce5",
        index_sha256="892baa4caa54f8476fd0362fdf8edae23bd8c41836de7ef6a26c5f21e9e85751",
    )
    write_receipt(args.receipt, receipt)
