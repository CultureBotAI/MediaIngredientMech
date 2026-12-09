"""Prepare the rejected-alias corrections for MIM #1431 and #1698 (2026-12-09).

Read the reviewed canonical source, native owners and invariant receipt. Write
a trial SSSOM and position-indexed correction proposal under a fresh directory.
"""

import argparse
import csv
import hashlib
import io
import json
import os
import tempfile
from pathlib import Path

import yaml
from review_successor_new_rows import canonical

from mediaingredientmech.export.reviewed_sssom import row_sha256
from mediaingredientmech.export.sssom_current_selection import raw_cells

ROOT = Path(__file__).resolve().parents[2]
REPORT = ROOT / "reports/successor_sssom_20261208"
SOURCE = ROOT / "mappings/ingredient_mappings.sssom.tsv"
SOURCE_SHA = "915cc2362ccbcc698bba5b69d819d4b19ccb3c5823b28250a5e266d24a2a775e"
REVIEW_SHA = "6374af91fe7d9243923b0b46e6b4c6d3328682826766b07d22b27bdbeb6adea2"
QC_SHA = "a6ee10ca1f8518d0e98f56719ae61c2f68e5cac118bc765cd913d6468c48267c"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def checked_bytes(path, expected):
    raw = path.read_bytes()
    require(sha(raw) == expected, f"Input digest differs for {path}")
    return raw


def replace_other(literal, index, old_value, new_value):
    cells, ending = raw_cells(literal)
    require(
        next(csv.reader([cells[index]], delimiter="\t")) == [old_value],
        "Literal alias cell differs",
    )
    stream = io.StringIO(newline="")
    csv.writer(stream, delimiter="\t", lineterminator="\r\n").writerow([new_value])
    cells[index] = stream.getvalue()[:-2]
    return "\t".join(cells) + ending


def project(only):
    source = checked_bytes(SOURCE, SOURCE_SHA)
    review = json.loads(checked_bytes(REPORT / "mapping-review.json", REVIEW_SHA))
    receipt = json.loads(checked_bytes(REPORT / "successor-term-qc.json", QC_SHA))
    require(
        receipt["source_sha256"] == SOURCE_SHA and receipt["review_sha256"] == REVIEW_SHA,
        "Unrelated QC receipt",
    )
    positions = receipt["positions"]["WITHHOLD"]["native_rule_E"]
    require(len(positions) == len(set(positions)) == 75, "Unexpected Rule E cases")
    if only is not None:
        require(only in positions, "Position is outside the native Rule E findings")
        positions = [only]
    header, rows, literals = canonical(source)
    require(len(rows) == len(review["decisions"]) == 9620, "Unexpected source inventory")
    original_literals = tuple(literals)
    index = list(rows[0]).index("other")
    proposals = []
    for pos in positions:
        row = rows[pos - 1]
        decision = review["decisions"][pos - 1]
        before = row_sha256(row)
        require(
            decision["source_position"] == pos
            and decision["row_sha256"] == before
            and decision["disposition"] == "WITHHOLD",
            f"Unverified current withheld decision at {pos}",
        )
        path = decision["owner_record"]
        owner_sha = review["record_inputs"][path]
        owner = yaml.safe_load(checked_bytes(ROOT / path, owner_sha))
        require(owner["mim_id"] == row["subject_id"], f"Wrong owner at {pos}")
        rejected = {
            s["synonym_text"].strip().casefold()
            for s in owner.get("synonyms", [])
            if s.get("synonym_type") == "REJECTED_LABEL"
        }
        aliases = row["other"].split("|")
        removed = [name for name in aliases if name.strip().casefold() in rejected]
        require(removed, f"No explicitly rejected name in the canonical row at {pos}")
        after = dict(
            row, other="|".join(name for name in aliases if name.strip().casefold() not in rejected)
        )
        literals[pos - 1] = replace_other(literals[pos - 1], index, row["other"], after["other"])
        rows[pos - 1] = after
        proposals.append(
            (
                pos,
                row["subject_id"],
                row["predicate_id"],
                row["object_id"],
                owner_sha,
                before,
                row_sha256(after),
                json.dumps(removed, ensure_ascii=False),
                "WITHHOLD",
                "WITHHOLD",
            )
        )
    trial = (header + "".join(literals)).encode()
    require(canonical(trial)[1] == rows, "Serialized CSV changed another assertion field")
    changed = {
        i
        for i, (old, new) in enumerate(zip(original_literals, literals, strict=True), 1)
        if old != new
    }
    require(changed == set(positions), "Literal changes do not match selected withheld positions")
    return trial, proposals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only-position", type=int)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    dest = args.output.absolute()
    require(not dest.exists(), "Choose a fresh output directory")
    trial, proposals = project(args.only_position)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp) / "products"
        stage.mkdir()
        (stage / "trial.sssom.tsv").write_bytes(trial)
        with (stage / "proposed-corrections.tsv").open("x", encoding="utf-8", newline="") as stream:
            out = csv.writer(stream, delimiter="\t", lineterminator="\n")
            out.writerow(
                (
                    "source_position",
                    "subject_id",
                    "predicate_id",
                    "object_id",
                    "owner_sha256",
                    "original_row_sha256",
                    "proposed_row_sha256",
                    "removed_tokens",
                    "reviewed_disposition",
                    "proposed_disposition",
                )
            )
            out.writerows(proposals)
        os.rename(stage, dest)
    tokens = sum(len(json.loads(row[7])) for row in proposals)
    owners = len({row[1] for row in proposals})
    print(f"{len(proposals)} withheld rows, {owners} owners, {tokens} rejected alias occurrences")
    print(f"Trial SHA-256 {sha(trial)}")


if __name__ == "__main__":
    main()
